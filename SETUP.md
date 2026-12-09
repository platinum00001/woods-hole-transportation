# Woods Hole Transportation: setup & owner guide

Live: https://platinum00001.github.io/woods-hole-transportation/ . Repo: https://github.com/platinum00001/woods-hole-transportation

## What is real and what is a placeholder
| Item | Status |
|---|---|
| Phone (774) 247-5263 | Real, but it is the Cape Island Cafe line that the Falmouth Transport Facebook Page already uses. Replace in `tools/config.json` when a dedicated taxi line exists. |
| Email falmouthtaxima@gmail.com | Real (the Falmouth Taxi / Falmouth Transport address). |
| "Operated by Falmouth Taxi" | Based on Cape owning Falmouth Taxi. Confirm the brand/DBA relationship and any town license for the new name before advertising. |
| Fares / rates | **None published.** Site says fares are quoted when confirmed. |
| Hours, license, insurance, reviews, driver names | **Not published** (none verified). |
| Street address | Not published (Falmouth, MA only). The old Falmouth Taxi listings disagree (17 Walker St vs 424 East Falmouth Hwy). |
| Facebook / Instagram / Google review links | Blank in `tools/config.json` (hidden until set). |
| Domain | Using the GitHub Pages URL. woodsholetransportation.com/.net are not bought. |

## Ride-request form and Supabase
- Project **james-sites** (`oiousqgzqcjanikglkxl`), schema **woods_hole_transportation**, table **ride_requests** (migration in `supabase/migrations`).
- RLS is on. The `anon` role has INSERT only (policy: status must be 'new', admin_notes null). No SELECT for anon/authenticated. A rate-limit trigger allows 8 requests/hour per hashed client and 120/hour overall.
- The browser calls edge function **woods-hole-transportation-api** (source in `supabase/functions`), which inserts as role `anon` (service-role key is never used). The function also stores a daily-salted hash of the IP, not the IP.
- **Read requests:** Supabase dashboard > Table Editor > schema woods_hole_transportation > ride_requests.
- **Email alerts are NOT on yet.** Set Supabase function secrets `RESEND_API_KEY`, `NOTIFY_TO`, optionally `NOTIFY_FROM` (and verify a sending domain at Resend) and each request will be emailed. Until then, check the table or call-ins daily.

## Custom domain (when bought)
1. Buy the domain (not done). 2. DNS: apex A records 185.199.108.153/.109.153/.110.153/.111.153 and `www` CNAME to `platinum00001.github.io`. 3. Add a `CNAME` file with the domain, rebuild with `--base https://yourdomain`, push, tick Enforce HTTPS in repo Settings > Pages. 4. The edge function already allows woodsholetransportation.com/.net origins; add others in its ALLOWED list.
