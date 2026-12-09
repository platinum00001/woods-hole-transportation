// Woods Hole Transportation: public ride-request API (Edge Function "woods-hole-transportation-api", verify_jwt = false).
// Stores ride/courier requests in schema "woods_hole_transportation", running the insert as role "anon" so Row Level
// Security applies (insert-only for the public). The service-role key is never used.
// Optional email: set function secrets RESEND_API_KEY + NOTIFY_TO (+ NOTIFY_FROM) to be emailed each request.
import postgres from "npm:postgres@3.4.5";

const sql = postgres(Deno.env.get("SUPABASE_DB_URL")!, { prepare: false, max: 2, idle_timeout: 20 });
const SALT = Deno.env.get("WHT_HASH_SALT") ?? "wht-v1";
const RESEND_KEY = Deno.env.get("RESEND_API_KEY") ?? "";
const NOTIFY_TO = Deno.env.get("NOTIFY_TO") ?? "";
const NOTIFY_FROM = Deno.env.get("NOTIFY_FROM") ?? "Woods Hole Transportation <onboarding@resend.dev>";

const ALLOWED = [
  /^https:\/\/platinum00001\.github\.io$/,
  /^https:\/\/(www\.)?woodsholetransportation\.(com|net)$/,
  /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/,
];
function cors(req: Request) {
  const o = req.headers.get("origin") ?? "";
  return {
    "Access-Control-Allow-Origin": ALLOWED.some((r) => r.test(o)) ? o : "https://platinum00001.github.io",
    "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Vary": "Origin",
  };
}
class UserError extends Error {}
const str = (v: unknown, max: number) => {
  if (v == null) return null;
  const s = String(v).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, max);
  return s === "" ? null : s;
};
const need = (v: unknown, max: number, label: string) => {
  const s = str(v, max);
  if (!s) throw new UserError("Please fill in: " + label + ".");
  return s;
};
const num = (v: unknown, min: number, max: number) => {
  if (v == null || v === "") return null;
  const n = Math.round(Number(v));
  return Number.isFinite(n) && n >= min && n <= max ? n : null;
};
const emailRe = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const dateRe = /^\d{4}-\d{2}-\d{2}$/;
const SERVICES = ["ferry", "airport", "local", "courier", "other"];

async function clientHash(req: Request) {
  const ip = (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim() || "unknown";
  const day = new Date().toISOString().slice(0, 10);
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(SALT + "|" + day + "|" + ip));
  return Array.from(new Uint8Array(buf)).slice(0, 16).map((b) => b.toString(16).padStart(2, "0")).join("");
}
function asAnon<T>(fn: (tx: postgres.TransactionSql) => Promise<T>) {
  return sql.begin(async (tx) => {
    await tx`select set_config('request.jwt.claims', ${JSON.stringify({ role: "anon" })}, true)`;
    await tx.unsafe("set local role anon");
    return await fn(tx);
  });
}
const esc = (s: string) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));
async function sendEmail(subject: string, lines: [string, string][], replyTo: string | null) {
  if (!RESEND_KEY || !NOTIFY_TO) return "not_configured";
  const text = lines.map(([k, v]) => k + ": " + v).join("\n");
  const html = '<table cellpadding="6" style="font-family:sans-serif">' + lines.map(([k, v]) => "<tr><td><b>" + esc(k) + "</b></td><td>" + esc(v).replace(/\n/g, "<br>") + "</td></tr>").join("") + "</table>";
  try {
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { "Authorization": "Bearer " + RESEND_KEY, "Content-Type": "application/json" },
      body: JSON.stringify({ from: NOTIFY_FROM, to: NOTIFY_TO.split(",").map((s) => s.trim()), subject, text, html, reply_to: replyTo ?? undefined }),
    });
    if (!r.ok) { console.error("resend failed", r.status, await r.text()); return "failed"; }
    return "sent";
  } catch (e) { console.error("resend error", e); return "failed"; }
}

async function handle(req: Request, b: Record<string, unknown>) {
  if (str(b.website, 200)) return { ok: true, emailed: false }; // honeypot: pretend success, store nothing
  const hash = await clientHash(req);
  const id = crypto.randomUUID();
  const service = String(b.service_type ?? "");
  if (!SERVICES.includes(service)) throw new UserError("Please choose a service.");
  const phone = need(b.phone, 30, "phone");
  if (phone.replace(/\D/g, "").length < 7) throw new UserError("That phone number looks too short.");
  const email = str(b.email, 200)?.toLowerCase() ?? null;
  if (email && !emailRe.test(email)) throw new UserError("That email address doesn't look right.");
  const date = str(b.pickup_date, 10);
  if (date && !dateRe.test(date)) throw new UserError("That date doesn't look right.");
  const row = {
    name: need(b.name, 120, "name"),
    pickup: need(b.pickup_location, 300, "pickup location"),
    dropoff: need(b.dropoff_location, 300, "drop-off location"),
    time: str(b.pickup_time, 40), passengers: num(b.passengers, 1, 30), bags: num(b.bags, 0, 60),
    ref: str(b.ferry_or_flight, 120), notes: str(b.notes, 3000), page: str(b.source_page, 200),
  };
  await asAnon((tx) => tx`insert into woods_hole_transportation.ride_requests
    (id,service_type,name,phone,email,pickup_location,dropoff_location,pickup_date,pickup_time,passengers,bags,ferry_or_flight,notes,source_page,client_hash)
    values (${id},${service},${row.name},${phone},${email},${row.pickup},${row.dropoff},${date},${row.time},${row.passengers},${row.bags},${row.ref},${row.notes},${row.page},${hash})`);
  const st = await sendEmail("New ride request: " + service + " (" + row.name + ")", [
    ["Service", service], ["Name", row.name], ["Phone", phone], ["Email", email ?? "-"], ["Pickup", row.pickup], ["Drop-off", row.dropoff],
    ["Date", date ?? "-"], ["Time", row.time ?? "-"], ["Passengers", String(row.passengers ?? "-")], ["Bags", String(row.bags ?? "-")],
    ["Ferry / flight", row.ref ?? "-"], ["Notes", row.notes ?? "-"],
  ], email);
  return { ok: true, id, emailed: st === "sent" };
}

Deno.serve(async (req) => {
  const h = { ...cors(req), "Content-Type": "application/json", "Cache-Control": "no-store", "Referrer-Policy": "no-referrer" };
  if (req.method === "OPTIONS") return new Response("ok", { headers: h });
  if (req.method !== "POST") return new Response(JSON.stringify({ ok: true, service: "woods-hole-transportation-api", email: Boolean(RESEND_KEY && NOTIFY_TO) }), { headers: h });
  try {
    const text = await req.text();
    if (text.length > 20000) throw new UserError("Request too large.");
    return new Response(JSON.stringify(await handle(req, JSON.parse(text || "{}"))), { headers: h });
  } catch (e) {
    const err = e as { code?: string; message?: string };
    let msg = "Something went wrong. Please try again or call us.";
    let status = 500;
    if (e instanceof UserError) { msg = e.message; status = 400; }
    else if (err.code === "54000") { msg = err.message ?? msg; status = 429; }
    else console.error("wht api error", err.code, err.message);
    return new Response(JSON.stringify({ ok: false, error: msg }), { status, headers: h });
  }
});
