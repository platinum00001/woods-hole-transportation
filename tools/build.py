#!/usr/bin/env python3
"""Builds the Woods Hole Transportation static site. Usage: python3 tools/build.py [--base https://example.com]
Edit tools/config.json (public values only) for phone, email, base URL and social links, then rebuild."""
import json, os, sys, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "tools", "config.json")))
if "--base" in sys.argv:
    CFG["base_url"] = sys.argv[sys.argv.index("--base") + 1].rstrip("/")
BASE = CFG["base_url"].rstrip("/")
B, OP, PH, TEL, EM = CFG["brand"], CFG["operator"], CFG["phone_display"], CFG["phone_tel"], CFG["email"]
TODAY = datetime.date.today().isoformat()
e = html.escape

NAV = [("woods-hole-ferry-rides.html", "Ferry rides"), ("airport-transfers.html", "Airports"), ("courier-delivery.html", "Courier"),
       ("service-area.html", "Service area"), ("faq.html", "FAQ")]

TOWNS_CORE = ["Woods Hole", "Falmouth", "East Falmouth", "West Falmouth", "North Falmouth", "Teaticket", "Hatchville", "Waquoit", "Mashpee", "Bourne", "Cataumet", "Pocasset", "Monument Beach", "Buzzards Bay", "Sandwich"]
TOWNS_REQ = ["Cotuit", "Osterville", "Marstons Mills", "Centerville", "Hyannis", "Barnstable", "Yarmouth", "Plymouth"]


ICONS = {
 "anchor": '<circle cx="12" cy="5" r="2.4"/><path d="M12 7.4V21M5 13a7 7 0 0 0 14 0M3.5 13.5 5 12l1.5 1.5M17.5 13.5 19 12l1.5 1.5M8.5 10.5h7"/>',
 "plane": '<path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z" fill="currentColor" stroke="none"/>',
 "box": '<path d="M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10"/>',
 "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
}
def ico(name):
    return '<span class="ico" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + ICONS[name] + '</svg></span>'

def logo(cls=""):
    return '<img src="img/logo.svg" width="46" height="46" alt="" ' + cls + '>'

def head(title, desc, path, jsonld=None, rel=True, noindex=False):
    url = BASE + "/" + path if path else BASE + "/"
    pre = "" if rel else BASE + "/"
    ld = "".join('<script type="application/ld+json">' + json.dumps(j, separators=(",", ":")) + "</script>\n" for j in (jsonld or []))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{'<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">'}
<meta name="theme-color" content="#0b2545">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{B}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/img/og-image.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{B}: ferry rides, airport transfers and courier service from Woods Hole and Falmouth, Cape Cod">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{BASE}/img/og-image.png">
<link rel="icon" href="{pre}favicon.ico" sizes="any">
<link rel="icon" href="{pre}img/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{pre}img/apple-touch-icon.png">
<link rel="manifest" href="{pre}site.webmanifest">
<link rel="stylesheet" href="{pre}css/style.css">
{ld}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''

def header(active=""):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{t}</a>' for h, t in NAV)
    return f'''<header class="hdr"><div class="wrap">
<a class="brand" href="index.html" aria-label="{B} home"><img src="img/logo.svg" width="46" height="46" alt=""><span>{B}<small>Operated by {OP}</small></span></a>
<button class="burger" aria-expanded="false" aria-controls="site-nav" type="button">Menu</button>
<nav id="site-nav" class="nav" aria-label="Main">{links}<a href="tel:{TEL}">{PH}</a><a class="btn sm" href="request-a-ride.html">Request a ride</a></nav>
</div></header>
<main id="main">
'''

def fix_rel(s, rel):
    if rel: return s
    for a in ('href="', 'src="'):
        for t in ("index.html", "woods-hole", "airport", "courier", "service-area", "about", "faq", "request-a", "privacy", "img/", "css/", "js/"):
            s = s.replace(a + t, a + BASE + "/" + t)
    return s

def social_links():
    out = []
    for k, lab in (("facebook", "Facebook"), ("instagram", "Instagram"), ("google_business", "Google reviews")):
        if CFG.get(k): out.append(f'<li><a href="{e(CFG[k])}" rel="noopener" target="_blank">{lab}</a></li>')
    return "".join(out)

def footer():
    return f'''</main>
<footer class="ftr"><div class="wrap">
<div class="cols">
<div><div class="brand" style="color:#fff"><img src="img/logo.svg" width="46" height="46" alt=""><span>{B}<small>Operated by {OP}</small></span></div>
<p style="margin-top:1rem">Ferry rides, airport transfers and courier service from Woods Hole, Falmouth and the Upper Cape, Massachusetts.</p></div>
<div><h4>Services</h4><ul><li><a href="woods-hole-ferry-rides.html">Woods Hole ferry rides</a></li><li><a href="airport-transfers.html">Airport transfers</a></li><li><a href="courier-delivery.html">Courier &amp; delivery</a></li><li><a href="service-area.html">Service area</a></li></ul></div>
<div><h4>Company</h4><ul><li><a href="about.html">About us</a></li><li><a href="faq.html">FAQ</a></li><li><a href="request-a-ride.html">Request a ride</a></li><li><a href="privacy.html">Privacy</a></li></ul></div>
<div><h4>Contact</h4><ul><li><a href="tel:{TEL}">{PH}</a></li><li><a href="mailto:{EM}">{EM}</a></li><li>Falmouth, MA</li>{social_links()}</ul></div>
</div>
<p class="legal">&copy; {datetime.date.today().year} {B}, operated by {OP}, Falmouth, Massachusetts. We are not affiliated with or endorsed by the Woods Hole, Martha's Vineyard and Nantucket Steamship Authority, Hy-Line Cruises or any airline. Ferry and parking details are from the Steamship Authority's public website and can change: check <a href="https://www.steamshipauthority.com" rel="noopener" target="_blank">steamshipauthority.com</a> before you travel.</p>
</div></footer>
<div class="mbar"><a class="btn" href="tel:{TEL}">Call now</a><a class="btn alt" href="request-a-ride.html">Request a ride</a></div>
<script src="config.js"></script>
<script src="js/main.js" defer></script>
<script src="js/fare-core.js" defer></script>
<script src="js/fare-widget.js" defer></script>
</body></html>
'''

def form(prefix="f", heading="Request a ride or delivery", sub="Tell us where and when. We will call or text to confirm availability and your fare.", service="ferry"):
    opts = [("ferry", "Woods Hole ferry ride"), ("airport", "Airport transfer"), ("local", "Local ride"), ("courier", "Courier / delivery"), ("other", "Something else")]
    o = "".join(f'<option value="{v}"{" selected" if v == service else ""}>{t}</option>' for v, t in opts)
    return f'''<form class="formcard ride-form" id="{prefix}-form">
<h2 style="font-size:1.6rem">{heading}</h2>
<p class="fine" style="margin-bottom:1rem">{sub}</p>
<div class="fgrid">
<div class="full"><label for="{prefix}-svc">What do you need?</label><select id="{prefix}-svc" name="service_type" required>{o}</select></div>
<div><label for="{prefix}-name">Your name</label><input id="{prefix}-name" name="name" autocomplete="name" required maxlength="120"></div>
<div><label for="{prefix}-phone">Phone (for confirmation)</label><input id="{prefix}-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" required minlength="7" maxlength="30"></div>
<div class="full"><label for="{prefix}-email">Email <span class="opt">(optional)</span></label><input id="{prefix}-email" name="email" type="email" autocomplete="email" maxlength="200"></div>
<div><label for="{prefix}-from">Pickup location</label><input id="{prefix}-from" name="pickup_location" required maxlength="300" placeholder="Address, hotel or place"></div>
<div><label for="{prefix}-to">Drop-off location</label><input id="{prefix}-to" name="dropoff_location" required maxlength="300" placeholder="e.g. Woods Hole ferry terminal"></div>
<div><label for="{prefix}-date">Date</label><input id="{prefix}-date" name="pickup_date" type="date"></div>
<div><label for="{prefix}-time">Pickup time</label><input id="{prefix}-time" name="pickup_time" maxlength="40" placeholder="e.g. 8:15 AM"></div>
<div><label for="{prefix}-pax">Passengers</label><input id="{prefix}-pax" name="passengers" type="number" min="1" max="30" inputmode="numeric" placeholder="1"></div>
<div><label for="{prefix}-bags">Bags</label><input id="{prefix}-bags" name="bags" type="number" min="0" max="60" inputmode="numeric" placeholder="0"></div>
<div class="full"><label for="{prefix}-ref"><span data-ref-label>Ferry sailing </span><span class="opt">(optional)</span></label><input id="{prefix}-ref" name="ferry_or_flight" maxlength="120"></div>
<div class="full"><label for="{prefix}-notes">Anything else? <span class="opt">(optional: luggage, wheelchair, child seat, pets)</span></label><textarea id="{prefix}-notes" name="notes" maxlength="3000"></textarea></div>
<div class="hp" aria-hidden="true"><label>Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label></div>
<div class="full"><button class="btn" type="submit">Send request</button> <span class="fine">or call <a href="tel:{TEL}">{PH}</a></span></div>
</div>
<div class="status" role="status" aria-live="polite"></div>
<p class="fine" style="margin-top:1rem">Sending this form is a request, not a confirmed booking. We use your details only to answer your request. See our <a href="privacy.html">privacy notice</a>.</p>
</form>'''

HERO_SVG = '''<svg viewBox="0 0 420 360" role="img" aria-label="Illustration of a ferry, lighthouse and waves at Woods Hole" xmlns="http://www.w3.org/2000/svg">
<circle cx="320" cy="82" r="46" fill="#f7b500" opacity=".95"/>
<path d="M0 250 q35 -16 70 0 t70 0 t70 0 t70 0 t70 0 t70 0 V360 H0z" fill="#0e6f93"/>
<path d="M0 285 q35 -16 70 0 t70 0 t70 0 t70 0 t70 0 t70 0 V360 H0z" fill="#0b2545" opacity=".55"/>
<g transform="translate(40 40)"><path d="M52 190 L58 70 H88 L94 190z" fill="#fff"/><path d="M56 128 H90 L89 150 H57z" fill="#d6342c"/><rect x="50" y="60" width="46" height="10" rx="2" fill="#0b2545" stroke="#fff" stroke-width="2"/><path d="M54 60 a19 19 0 0 1 38 0z" fill="#f7b500"/><path d="M73 22 l13 15 h-26z" fill="#fff"/><rect x="40" y="188" width="66" height="14" rx="3" fill="#cfd8e0"/></g>
<g transform="translate(170 175)"><path d="M0 60 H210 L190 95 H20z" fill="#fff"/><rect x="0" y="52" width="210" height="10" fill="#f7b500"/><rect x="26" y="20" width="150" height="34" rx="4" fill="#fff"/><rect x="60" y="2" width="76" height="22" rx="4" fill="#e6f3f8"/><g fill="#0b2545"><rect x="36" y="30" width="16" height="12" rx="2"/><rect x="62" y="30" width="16" height="12" rx="2"/><rect x="88" y="30" width="16" height="12" rx="2"/><rect x="114" y="30" width="16" height="12" rx="2"/><rect x="140" y="30" width="16" height="12" rx="2"/></g><rect x="150" y="-14" width="14" height="28" fill="#d6342c"/><rect x="150" y="-14" width="14" height="6" fill="#0b2545"/></g>
<path d="M150 292 q22 -10 44 0 t44 0 t44 0 t44 0" fill="none" stroke="#fff" stroke-width="3" opacity=".6" stroke-linecap="round"/>
</svg>'''

WAVE = '<svg class="wave" viewBox="0 0 1440 70" preserveAspectRatio="none" aria-hidden="true"><path d="M0 40 C240 90 480 0 720 36 C960 72 1200 10 1440 44 V70 H0z" fill="#fff"/></svg>'

def breadcrumb(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + "/" + p} for i, (n, p) in enumerate(items)]}

SERVICE_NAMES = ["Woods Hole ferry terminal rides", "Airport transfers (Hyannis, Boston Logan, Providence T.F. Green)", "Courier and delivery service", "Local rides in Falmouth, Mashpee, Bourne and Sandwich"]

def business_ld():
    areas = [{"@type": "City", "name": t + ", MA"} for t in ["Woods Hole", "Falmouth", "Mashpee", "Bourne", "Sandwich"]]
    ld = {"@context": "https://schema.org", "@type": "LocalBusiness", "@id": BASE + "/#business", "name": B,
          "alternateName": "Woods Hole Taxi & Ferry Rides",
          "description": "Ferry terminal rides, airport transfers, local rides and courier service from Woods Hole, Falmouth and the Upper Cape, Massachusetts. Operated by " + OP + ".",
          "url": BASE + "/", "telephone": TEL, "email": EM, "image": BASE + "/img/og-image.png", "logo": BASE + "/img/logo.svg",
          "address": {"@type": "PostalAddress", "addressLocality": "Falmouth", "addressRegion": "MA", "addressCountry": "US"},
          "areaServed": areas + [{"@type": "AdministrativeArea", "name": "Upper Cape Cod, Massachusetts"}],
          "parentOrganization": {"@type": "Organization", "name": OP},
          "knowsAbout": ["Woods Hole ferry terminal", "Steamship Authority", "Martha's Vineyard ferry connections", "Airport transfers", "Courier service"],
          "potentialAction": {"@type": "ReserveAction", "name": "Request a ride", "target": {"@type": "EntryPoint", "urlTemplate": BASE + "/request-a-ride.html", "actionPlatform": ["http://schema.org/DesktopWebPlatform", "http://schema.org/MobileWebPlatform"]}},
          "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services", "itemListElement": [
              {"@type": "Offer", "itemOffered": {"@type": "TaxiService", "name": n, "areaServed": "Cape Cod, MA"}} for n in SERVICE_NAMES]}}
    sameas = [CFG[k] for k in ("facebook", "instagram", "google_business") if CFG.get(k)]
    if sameas: ld["sameAs"] = sameas
    return ld

def hero(h1, lead, crumbs):
    c = " / ".join(f'<a href="{p}">{n}</a>' for n, p in crumbs[:-1]) + (" / " if len(crumbs) > 1 else "") + crumbs[-1][0]
    return f'<section class="page-hero" style="padding-bottom:3.4rem"><div class="wrap"><div class="crumbs">{c}</div><h1>{h1}</h1><p>{lead}</p><div class="cta"><a class="btn" href="request-a-ride.html">Request a ride</a><a class="btn ghost" href="tel:{TEL}">Call {PH}</a></div></div></section>'

pages = {}

# ---------------- HOME
home = head(f"{B} | Woods Hole Ferry Rides, Airport Transfers & Courier, Falmouth MA",
            f"Rides to the Woods Hole ferry, Hyannis, Boston Logan and Providence airports, plus courier and delivery across Falmouth, Mashpee, Bourne and the Upper Cape. Call {PH}.",
            "", [business_ld(), {"@context": "https://schema.org", "@type": "WebSite", "name": B, "url": BASE + "/"}]) + header()
home += f'''<section class="hero"><div class="wrap"><div>
<span class="eyebrow">Woods Hole &middot; Falmouth &middot; Upper Cape</span>
<h1>Your ride to the <em>Woods Hole ferry</em>, the airport and anywhere on the Upper Cape.</h1>
<p class="lead">Local drivers who know the ferry schedule, the summer traffic and the back roads. Ferry terminal drop-offs and pickups, airport transfers, and courier runs for people and businesses.</p>
<div class="cta"><a class="btn" href="request-a-ride.html">Request a ride</a><a class="btn ghost" href="tel:{TEL}">Call {PH}</a></div>
<p class="hero-note">Operated by {OP}, Falmouth, Massachusetts.</p></div>
<div class="art">{HERO_SVG}</div></div>{WAVE}</section>
<div class="strip"><div class="wrap"><ul>
<li>{ico("anchor")}<div>Ferry-day know-how<span>Drop-off and pickup at the Woods Hole terminal</span></div></li>
<li>{ico("plane")}<div>Airport runs<span>Hyannis, Boston Logan, Providence</span></div></li>
<li>{ico("box")}<div>Courier &amp; delivery<span>Documents, parcels and catering</span></div></li>
<li>{ico("phone")}<div>Call or request online<span>We confirm by phone or text</span></div></li></ul></div></div>
<section><div class="wrap"><div class="sec-head"><h2>What we do</h2><p>One local team for the trips that connect Cape Cod to the islands, the airports and each other.</p></div>
<div class="grid g3">
<article class="card">{ico("anchor")}<h3>Woods Hole ferry rides</h3><p>Door-to-terminal rides for Martha's Vineyard travelers, timed to your sailing, plus meet-the-boat pickups when you return. There is no parking at the Woods Hole terminal, so a ride is the easy way in.</p><a class="more" href="woods-hole-ferry-rides.html">Ferry ride details &rarr;</a></article>
<article class="card">{ico("plane")}<h3>Airport transfers</h3><p>Scheduled trips between Falmouth, Woods Hole and the Upper Cape and Cape Cod Gateway Airport in Hyannis, Boston Logan and Providence T.F. Green.</p><a class="more" href="airport-transfers.html">Airport transfer details &rarr;</a></article>
<article class="card">{ico("box")}<h3>Courier &amp; delivery</h3><p>Same-day runs for documents, parcels, catering orders and forgotten items, including drop-offs at the ferry terminal for travelers.</p><a class="more" href="courier-delivery.html">Courier details &rarr;</a></article>
</div></div></section>
<section class="sky-bg" id="fare-estimate" aria-labelledby="fare-estimate-title"><div class="wrap"><div class="sec-head"><h2 id="fare-estimate-title">Fare estimate</h2><p>Enter your pickup and drop-off address to see an estimated fare for your trip.</p></div>
      <form class="fe-card" data-fare-estimator novalidate>
        <div class="fe-grid">
          <div class="fe-field">
            <label for="fe-pickup">Pickup address</label>
            <input id="fe-pickup" data-fe-pickup type="text" autocomplete="street-address" placeholder="e.g. 100 Ter Heun Dr, Falmouth, MA" enterkeyhint="next">
            <button type="button" class="fe-locate" data-fe-locate>&#9678; Use my location</button>
          </div>
          <div class="fe-field">
            <label for="fe-dropoff">Drop-off address</label>
            <input id="fe-dropoff" data-fe-dropoff type="text" autocomplete="off" placeholder="e.g. Woods Hole ferry terminal, Woods Hole, MA" enterkeyhint="go">
          </div>
        </div>
        <div class="fe-field fe-manual" data-fe-manual hidden>
          <label for="fe-miles">Trip distance in miles</label>
          <input id="fe-miles" data-fe-miles type="number" min="0" step="0.1" inputmode="decimal" placeholder="e.g. 4">
        </div>
        <label class="fe-check"><input type="checkbox" data-fe-discount> <span>Transportation insecurity discount (25% off)</span></label>
        <div class="fe-actions"><button type="submit" class="btn  fe-go" data-fe-go>Get estimate</button></div>
        <p class="fe-status" data-fe-status role="status" aria-live="polite"></p>
        <div class="fe-result" data-fe-result aria-live="polite" hidden></div>
        <p class="fe-fine">Estimate only; final fare by meter. Addresses are looked up with OpenStreetMap.</p>
      </form>
    </div>
  </section>

<section class="alt-bg"><div class="wrap"><div class="sec-head"><h2>How it works</h2></div>
<ol class="steps"><li><h3>Tell us the trip</h3><p>Use the form or call {PH}. Give us pickup, drop-off, date, and your ferry or flight if you have one.</p></li>
<li><h3>We confirm</h3><p>We call or text to confirm availability, pickup time and fare.</p></li>
<li><h3>We plan the timing</h3><p>For ferries and flights we work backward from your departure and leave room for traffic.</p></li>
<li><h3>Ride</h3><p>Your driver meets you at the pickup spot. Questions on the day? Call us.</p></li></ol></div></section>
<section><div class="wrap two"><div><div class="sec-head" style="margin-bottom:1rem"><h2>Catching the Martha's Vineyard ferry?</h2></div>
<p>The Steamship Authority's Woods Hole terminal has no passenger parking dockside. Walk-on passengers park in a Steamship Authority lot in Falmouth or Cataumet and take a free shuttle, and the Authority suggests arriving about an hour before your sailing in the busy season. A taxi or friend can drop you at the terminal.</p>
<ul class="checks"><li>Skip the lot and the shuttle: ride straight to the terminal</li><li>Returning? Tell us your arrival boat and we will meet you</li><li>Heavy bags, kids, a late boat: a ride takes the stress out</li></ul>
<a class="btn" href="woods-hole-ferry-rides.html">Read the ferry-day guide</a></div>
<div class="callout"><h3>Heading out today?</h3><p>Call <a href="tel:{TEL}">{PH}</a> for the fastest answer, or send a request and we will get back to you.</p><p style="margin-top:.6rem">For vehicle reservations and sailing times, use the <a href="https://www.steamshipauthority.com" rel="noopener" target="_blank">Steamship Authority</a> website.</p></div></div></section>
<section class="sky-bg"><div class="wrap"><div class="sec-head"><h2>Where we go</h2><p>Based in Falmouth, serving Woods Hole and the Upper Cape. Other Cape towns by request.</p></div>
<ul class="towns">{"".join(f"<li>{t}</li>" for t in TOWNS_CORE)}</ul><a href="service-area.html"><strong>See the full service area &rarr;</strong></a></div></section>
<section><div class="wrap two"><div><div class="sec-head" style="margin-bottom:1rem"><h2>Quick questions</h2></div>
<details><summary>Can I park at the Woods Hole ferry terminal?</summary><p>Not for Martha's Vineyard travel: the Steamship Authority says parking is not available dockside and directs passengers to its off-site lots with a free shuttle. A taxi can drop you at the terminal.</p></details>
<details><summary>Do you go to the airport?</summary><p>Yes, by request: Hyannis, Boston Logan and Providence T.F. Green. Book ahead so we can plan your departure time.</p></details>
<details><summary>How much does it cost?</summary><p>Fares depend on distance, time of day, luggage and wait time. Send a request or call and we will quote the fare when we confirm.</p></details>
<p><a href="faq.html"><strong>All FAQs &rarr;</strong></a></p></div>
<div id="request">{form("home", "Request a ride")}</div></div></section>
'''
home += footer()
pages["index.html"] = home

# ---------------- FERRY
ferry = head(f"Woods Hole Ferry Taxi & Rides to the Steamship Authority Terminal | {B}",
             f"Rides to and from the Woods Hole Steamship Authority terminal for Martha's Vineyard. No terminal parking? Skip the shuttle. Call {PH}.",
             "woods-hole-ferry-rides.html", [business_ld(), breadcrumb([("Home", ""), ("Woods Hole ferry rides", "woods-hole-ferry-rides.html")])]) + header("woods-hole-ferry-rides.html")
ferry += hero("Woods Hole ferry rides", "Door-to-terminal rides for Martha's Vineyard travelers, plus a driver waiting when your boat comes back in.", [("Home", "index.html"), ("Ferry rides", "")])
ferry += f'''<section><div class="wrap two"><div class="prose">
<h2>Ride to the terminal, skip the parking puzzle</h2>
<p>The Steamship Authority's Woods Hole terminal is at 1 Cowdry Road, Woods Hole. For passengers headed to Martha's Vineyard, the Authority says parking is not available dockside. Cars are parked in off-site lots in Falmouth or Cataumet, with a free shuttle bus to the terminal. A taxi or friend can drop you off.</p>
<h3>What we can do</h3>
<ul class="checks"><li><strong>Drop-offs at the terminal</strong> from Falmouth, Mashpee, Bourne, Sandwich, hotels, B&amp;Bs and rentals</li><li><strong>Meet-the-boat pickups</strong> when you return from the island</li><li><strong>Bags and groups:</strong> tell us how many people and how much luggage so we send the right vehicle</li><li><strong>Connections:</strong> to or from Cape Cod Gateway Airport in Hyannis, Boston Logan or Providence, around your boat</li><li><strong>Early or late sailings</strong> by request: ask when you book</li></ul>
<h3>Ferry-day tips (from the Steamship Authority)</h3>
<ul class="checks"><li>In summer and on holiday weekends, plan to be at the parking lot about an hour before your sailing. If you ride with us, you skip the lot and shuttle.</li><li>The Woods Hole Parking Information Line is (508) 457-7275 if you do plan to drive and park.</li><li>Parking lots: Palmer Avenue (286 Palmer Ave, Falmouth), Thomas B. Landers (22 Technology Park Dr, East Falmouth) and Cataumet (Route 28A).</li><li>Reserving a vehicle for the crossing, or buying tickets, is done with the Steamship Authority, not with us.</li></ul>
<p class="note">We are not affiliated with the Steamship Authority. Schedules, rules and parking rates change, so check <a href="https://www.steamshipauthority.com/traveling_today/parking" rel="noopener" target="_blank">their parking page</a> before you travel.</p>
<h3>Other Cape ferry docks</h3>
<p>We also run to the Falmouth Harbor dock (seasonal Island Queen service) and to the Hyannis docks used by the Steamship Authority and Hy-Line Cruises. Tell us which dock and operator when you book.</p>
</div><div>{form("ferry", "Request a ferry ride", "Add your sailing time and we will plan your pickup around it.", "ferry")}</div></div></section>
<section class="alt-bg"><div class="wrap"><div class="sec-head"><h2>How we time your pickup</h2></div><div class="grid g3">
<div class="card"><h3>Going to the island</h3><p>Give us your sailing time. We work back from it, leave room for Route 28 and Woods Hole traffic, and set a pickup time when we confirm.</p></div>
<div class="card"><h3>Coming back</h3><p>Give us your arriving boat. We meet you at the terminal and take you to your car, hotel, home or airport.</p></div>
<div class="card"><h3>Late boat or change</h3><p>If your trip changes, call {PH}. We will do our best to adjust.</p></div></div></div></section>
'''
ferry += footer()
pages["woods-hole-ferry-rides.html"] = ferry

# ---------------- AIRPORT
air = head(f"Airport Transfers from Falmouth & Woods Hole: Hyannis, Logan, Providence | {B}",
           f"Scheduled airport transfers from Woods Hole, Falmouth, Mashpee and Bourne to Hyannis (HYA), Boston Logan (BOS) and Providence T.F. Green (PVD). Call {PH}.",
           "airport-transfers.html", [business_ld(), breadcrumb([("Home", ""), ("Airport transfers", "airport-transfers.html")])]) + header("airport-transfers.html")
air += hero("Airport transfers", "Rides between Falmouth, Woods Hole and the Upper Cape and the airports you actually fly from.", [("Home", "index.html"), ("Airport transfers", "")])
air += f'''<section><div class="wrap two"><div class="prose">
<h2>Book ahead, leave on time</h2>
<p>Long-distance trips need a plan. Tell us your flight and we will work out a pickup time that fits traffic, the Bourne and Sagamore bridges, and the time of year.</p>
<div class="table-wrap"><table class="t"><thead><tr><th>Airport</th><th>Code</th><th>Notes</th></tr></thead><tbody>
<tr><td>Cape Cod Gateway Airport, Hyannis</td><td>HYA</td><td>Closest to the Upper Cape. Regional and seasonal flights.</td></tr>
<tr><td>Boston Logan International</td><td>BOS</td><td>Plan extra time for Bourne and Sagamore bridge traffic, especially on summer Fridays and Sundays.</td></tr>
<tr><td>Providence T.F. Green (Rhode Island)</td><td>PVD</td><td>A popular alternative to Logan for Upper Cape travelers.</td></tr></tbody></table></div>
<h3>What to tell us</h3>
<ul class="checks"><li>Airport, airline and flight number or time</li><li>Pickup address and number of passengers and bags</li><li>Any special needs, such as a child seat or wheelchair space</li></ul>
<h3>Arriving on Cape Cod?</h3>
<p>Landing at Hyannis, Logan or Providence and heading to Woods Hole, a hotel or a ferry? Send us your arrival and we will plan the ride, including a connection to the Steamship Authority terminal.</p>
<p class="note">Fares for longer trips depend on distance, time and tolls. We quote when we confirm your request.</p>
</div><div>{form("air", "Request an airport transfer", "Include your flight number so we can plan around it.", "airport")}</div></div></section>
'''
air += footer()
pages["airport-transfers.html"] = air

# ---------------- COURIER
cour = head(f"Courier & Delivery Service in Falmouth, Woods Hole & Upper Cape | {B}",
            f"Same-day courier for documents, parcels, catering and forgotten items in Falmouth, Woods Hole, Mashpee and Bourne. Ferry terminal drop-offs too. Call {PH}.",
            "courier-delivery.html", [business_ld(), breadcrumb([("Home", ""), ("Courier & delivery", "courier-delivery.html")])]) + header("courier-delivery.html")
cour += hero("Courier &amp; delivery", "Local runs for people and businesses: documents, parcels, catering orders and forgotten items, including drop-offs at the ferry terminal.", [("Home", "index.html"), ("Courier & delivery", "")])
cour += f'''<section><div class="wrap two"><div class="prose">
<h2>Delivery that fits around the ferry</h2>
<div class="grid g2" style="margin:1rem 0 1.5rem">
<div class="card"><h3>Documents &amp; parcels</h3><p>Contracts, keys, medication pick-ups with the right paperwork, small packages and supplies between Falmouth, Woods Hole, Mashpee and Bourne.</p></div>
<div class="card"><h3>Catering &amp; food delivery</h3><p>Hot or cold orders for local caterers, restaurants and event hosts, with delivery to homes, offices and venues.</p></div>
<div class="card"><h3>Forgotten something?</h3><p>Left a bag at the rental or a phone at the hotel? We can get it to the terminal before your boat.</p></div>
<div class="card"><h3>Business runs</h3><p>Regular or one-off runs for shops, offices, labs and property managers. Ask about a recurring schedule.</p></div></div>
<h3>Good to know</h3>
<ul class="checks"><li>Tell us what the item is, its size and weight, and who signs for it</li><li>We do not carry hazardous or illegal items, or cash on behalf of strangers</li><li>Fees depend on distance, urgency and wait time, and are quoted when we confirm</li></ul>
<p class="note">Delivering to someone traveling by ferry? Give us their name, sailing time and where they will be waiting.</p>
</div><div>{form("courier", "Request a courier run", "Describe the pickup, the drop-off and the item.", "courier")}</div></div></section>
'''
cour += footer()
pages["courier-delivery.html"] = cour

# ---------------- SERVICE AREA
sa = head(f"Service Area: Woods Hole, Falmouth, Mashpee, Bourne & Sandwich | {B}",
          f"{B} serves Woods Hole, Falmouth, Mashpee, Bourne and Sandwich, with airport and ferry-dock runs across Cape Cod by request.",
          "service-area.html", [business_ld(), breadcrumb([("Home", ""), ("Service area", "service-area.html")])]) + header("service-area.html")
sa += hero("Service area", "Based in Falmouth, driving Woods Hole and the Upper Cape every day.", [("Home", "index.html"), ("Service area", "")])
sa += f'''<section><div class="wrap two"><div class="prose">
<h2>Main service area</h2><ul class="towns">{"".join(f"<li>{t}</li>" for t in TOWNS_CORE)}</ul>
<h2>By request</h2><p>Longer trips across Cape Cod and beyond are possible with advance notice.</p><ul class="towns">{"".join(f"<li>{t}</li>" for t in TOWNS_REQ)}</ul>
<h2>Popular pickup spots</h2>
<ul class="checks"><li>Steamship Authority Woods Hole terminal, 1 Cowdry Road</li><li>Falmouth Harbor and Falmouth Heights (seasonal Island Queen dock)</li><li>Woods Hole Oceanographic Institution, the Marine Biological Laboratory and NOAA's Woods Hole campus (rides for visitors and staff)</li><li>Hotels, inns, B&amp;Bs and vacation rentals in Falmouth, Woods Hole and Mashpee</li><li>Falmouth Hospital and local medical offices</li><li>Cape Cod Gateway Airport, Hyannis; Boston Logan; Providence T.F. Green</li></ul>
<p class="note">Not sure whether we cover your address? Call {PH} or send a request. We will tell you.</p>
</div><div>{form("area", "Request a ride", "Tell us where you need to go.", "local")}</div></div></section>
'''
sa += footer()
pages["service-area.html"] = sa

# ---------------- ABOUT
ab = head(f"About {B}: a Falmouth Taxi service for Woods Hole ferry travelers",
          f"{B} is operated by {OP} in Falmouth, MA, with ferry terminal rides, airport transfers and courier service for Woods Hole and the Upper Cape.",
          "about.html", [business_ld(), breadcrumb([("Home", ""), ("About", "about.html")])]) + header("about.html")
ab += hero(f"About {B}", f"A local ride and delivery service built around the Woods Hole ferry, operated by {OP} in Falmouth.", [("Home", "index.html"), ("About", "")])
ab += f'''<section><div class="wrap two"><div class="prose">
<h2>Local, and built around the boat</h2>
<p>{B} is the Woods Hole and ferry-travel brand of {OP}, a Falmouth, Massachusetts taxi business. Everything we do is shaped by how people really move around here: the 10:30 boat, the summer traffic on Route 28, the late flight into Hyannis, the parcel that has to be at the dock before departure.</p>
<h3>What we care about</h3>
<ul class="checks"><li><strong>Clear timing.</strong> We plan pickups around your boat or flight.</li><li><strong>Straight answers.</strong> We confirm availability and fare with you before the ride.</li><li><strong>Local knowledge.</strong> Falmouth, Woods Hole, Mashpee, Bourne and Sandwich are home.</li><li><strong>Respect for your day.</strong> Bags, kids, early starts and late returns are normal for us.</li></ul>
<h3>Contact</h3>
<p>Phone: <a href="tel:{TEL}">{PH}</a><br>Email: <a href="mailto:{EM}">{EM}</a><br>Based in Falmouth, Massachusetts.</p>
<p class="fine">Independent from the Steamship Authority and other ferry operators. If you plan to bring a vehicle to the island, reserve with the Steamship Authority.</p>
</div><div>{form("about", "Request a ride", "We will call or text to confirm.", "ferry")}</div></div></section>
'''
ab += footer()
pages["about.html"] = ab

# ---------------- FAQ
FAQ = [
 ("Can I park at the Woods Hole ferry terminal?", "For Martha's Vineyard travel, the Steamship Authority says parking is not available dockside at Woods Hole. Passengers park in an off-site Steamship Authority lot in Falmouth or Cataumet and ride a free shuttle. A taxi can drop you at the terminal, which is why many travelers book a ride."),
 ("How early should I get to the terminal?", "The Steamship Authority suggests allowing about an hour before departure in the busy season if you are parking and taking the shuttle. If you ride with us, give us your sailing time and we will set a pickup time when we confirm."),
 ("How do I book?", "Use the request form on this site or call " + PH + ". We will call or text to confirm availability, pickup time and fare. A form request is not a confirmed booking until we confirm it."),
 ("How much does a ride cost?", "Fares depend on distance, time of day, number of passengers and bags, and any wait time. We give you the fare when we confirm your request."),
 ("Do you go to Boston Logan, Hyannis or Providence?", "Yes, by request. Book ahead and send your flight details so we can plan your pickup time."),
 ("Can you meet my ferry when I come back?", "Yes. Tell us the arriving sailing and where you are headed and we will plan the pickup."),
 ("Do you deliver packages or catering orders?", "Yes. See our courier and delivery page. Tell us what the item is, its size, and who will receive it."),
 ("Do you take vehicles to Martha's Vineyard?", "No. We provide rides and deliveries on the Cape side. Vehicle reservations and tickets are handled by the Steamship Authority."),
 ("Can you accommodate wheelchairs, child seats or pets?", "Tell us what you need in the request notes or on the phone and we will confirm what we can arrange before your ride."),
 ("How do I pay?", "We confirm payment options when you book."),
 ("Are you part of the Steamship Authority?", "No. We are an independent ride and delivery service operated by " + OP + " in Falmouth, MA."),
]
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
fq = head(f"FAQ: Woods Hole Ferry Parking, Rides, Airports & Courier | {B}",
          "Answers about getting to the Woods Hole ferry, terminal parking, airport transfers, fares, booking and courier service.",
          "faq.html", [faq_ld, breadcrumb([("Home", ""), ("FAQ", "faq.html")])]) + header("faq.html")
fq += hero("Frequently asked questions", "Ferry day, airports, fares and deliveries.", [("Home", "index.html"), ("FAQ", "")])
fq += '<section><div class="wrap two"><div class="prose">' + "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ) + f'<p style="margin-top:1.5rem">Still have a question? Call <a href="tel:{TEL}">{PH}</a> or email <a href="mailto:{EM}">{EM}</a>.</p></div><div>{form("faq", "Request a ride", "We will call or text to confirm.", "ferry")}</div></div></section>'
fq += footer()
pages["faq.html"] = fq

# ---------------- REQUEST
rq = head(f"Request a Ride or Delivery | {B}", f"Request a Woods Hole ferry ride, airport transfer, local ride or courier run. We confirm by phone or text. Call {PH}.",
          "request-a-ride.html", [breadcrumb([("Home", ""), ("Request a ride", "request-a-ride.html")])]) + header("")
rq += hero("Request a ride or delivery", "Fill in what you know. We will call or text to confirm availability, pickup time and fare.", [("Home", "index.html"), ("Request a ride", "")])
rq += f'''<section><div class="wrap two"><div>{form("req", "Ride &amp; delivery request", "Required fields are your name, phone, pickup and drop-off.", "ferry")}</div>
<div class="prose"><h2>Prefer to talk?</h2><p>Call <a href="tel:{TEL}"><strong>{PH}</strong></a>. For a ferry or flight, have your time ready.</p><h3>Helpful details</h3><ul class="checks"><li>Exact pickup spot (hotel lobby, house number, terminal)</li><li>Ferry sailing or flight number</li><li>Passengers and bags</li><li>Wheelchair, child seat or pet needs</li></ul><p class="note">Requests are not confirmed until we contact you.</p></div></div></section>'''
rq += footer()
pages["request-a-ride.html"] = rq

# ---------------- PRIVACY
pv = head(f"Privacy | {B}", f"How {B} handles the information you send in a ride request.", "privacy.html", [breadcrumb([("Home", ""), ("Privacy", "privacy.html")])]) + header("")
pv += hero("Privacy notice", "What we collect and why.", [("Home", "index.html"), ("Privacy", "")])
pv += f'''<section><div class="wrap prose"><h2>What we collect</h2><p>When you send a ride or delivery request we collect the details you type: name, phone, optional email, pickup and drop-off, date and time, passengers, bags, ferry or flight reference and notes. We also store a short, one-way hashed code derived from your connection, changed daily, to limit spam. We do not store your IP address in the request record.</p>
<h2>How we use it</h2><p>We use it to answer your request, plan the trip and contact you about it. We do not sell your information.</p>
<h2>Where it is stored</h2><p>Requests are stored in a database hosted by Supabase, and this website is hosted on GitHub Pages. Do not put payment card numbers or other sensitive information in the form.</p>
<h2>Your choices</h2><p>To ask us to correct or delete a request, email <a href="mailto:{EM}">{EM}</a> or call <a href="tel:{TEL}">{PH}</a>.</p>
<p class="fine">Last updated {TODAY}. This site does not use advertising cookies or third-party trackers.</p></div></section>'''
pv += footer()
pages["privacy.html"] = pv

# ---------------- 404
nf = head(f"Page not found | {B}", "That page does not exist.", "404.html", None, rel=False, noindex=True) + header("")
nf += '<section><div class="wrap prose" style="text-align:center;padding:3rem 0"><h1>Page not found</h1><p>That page may have moved. Try one of these.</p><div class="cta" style="justify-content:center"><a class="btn" href="index.html">Home</a><a class="btn alt" href="request-a-ride.html">Request a ride</a></div></div></section>'
nf += footer()
pages["404.html"] = fix_rel(nf, False)
# the header/footer of 404 need absolute config.js too
pages["404.html"] = pages["404.html"].replace('src="config.js"', 'src="' + BASE + '/config.js"')

for name, content in pages.items():
    open(os.path.join(ROOT, name), "w", encoding="utf-8").write(content)

# config.js (public values only)
open(os.path.join(ROOT, "config.js"), "w").write("window.WHT_CONFIG = " + json.dumps({
    "BUSINESS_NAME": B, "PHONE_DISPLAY": PH, "PHONE_TEL": TEL, "EMAIL": EM,
    "API_URL": CFG["api_url"], "SUPABASE_PUBLISHABLE_KEY": CFG["supabase_publishable_key"]}, indent=2) + ";\n")

urls = [("", "1.0", "weekly"), ("woods-hole-ferry-rides.html", "0.9", "monthly"), ("airport-transfers.html", "0.8", "monthly"), ("courier-delivery.html", "0.8", "monthly"),
        ("service-area.html", "0.7", "monthly"), ("request-a-ride.html", "0.7", "monthly"), ("faq.html", "0.6", "monthly"), ("about.html", "0.5", "yearly"), ("privacy.html", "0.2", "yearly")]
open(os.path.join(ROOT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"<url><loc>{BASE}/{p}</loc><lastmod>{TODAY}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>\n" for p, pr, cf in urls) + "</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
open(os.path.join(ROOT, "site.webmanifest"), "w").write(json.dumps({"name": B, "short_name": "Woods Hole Transport", "start_url": "./index.html", "display": "standalone",
    "background_color": "#0b2545", "theme_color": "#0b2545", "icons": [{"src": "img/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "img/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=2))
open(os.path.join(ROOT, ".nojekyll"), "w").write("")
print("built", len(pages), "pages; base", BASE)
