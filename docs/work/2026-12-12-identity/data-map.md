# What goes in and what comes back

12 December 2026 · MostaQL · Source revision `3301b2e`

The limits below are application defaults unless marked as observed. Nine categories appeared on the live signup page, which allowed up to ten selections. All paths below are relative to `backend/`. No subscriber data was inspected.

## From choices to a match

| What a person enters | What the service does | What they should understand |
| --- | --- | --- |
| `email` | The browser trims it. The API validates the address. It is required even if only Telegram is selected. A repeat signup sends the appropriate email without changing the account's saved choices. | Explain access by email near the field. Show the submitted address in a directionally isolated span. Direct existing subscribers to their settings. |
| `category_ids` | Search works on category names. The API sorts and deduplicates numeric IDs. Signup needs at least one, up to the configured cap. An omitted list in a preferences request preserves the existing list. | Keep selections during search and show the count. Offer recovery for an unavailable catalog. Do not silently clear saved categories. |
| `receive_email`, `receive_telegram` | Both default on. At least one must be selected. Email also requires verification and Telegram requires a linked chat. A pause blocks both. | Display each channel separately. Selected, connected and ready to deliver mean different things. |
| `email_delivery` | The default `instant` path has a ten minute email cooldown. Hourly uses the oldest pending match. Daily uses 9 a.m. in Africa/Cairo. Telegram has no email digest. Followed client matches can skip digest waits. | Do not promise immediate delivery. Hide email timing when email is off and preserve the selection for later. |
| `require_verified_client` | Off by default. When enabled, identity or payment verification qualifies. | Show the exact verification type when known. Distinguish unknown from unverified. |
| `require_projects_in_progress`, `require_ongoing_communications` | Off by default. Each selected condition needs a positive count. All selected conditions apply together. | Name which client activity each filter requires. Missing evidence fails a required condition. |
| `min_hiring_rate` | An inclusive percentage from 0 to 100. Blank disables the filter. | Preserve zero, allow decimals, distinguish missing data and isolate the percent sign with its number. |
| `min_budget_usd` | A nonnegative threshold on the **upper** end of the budget. A project from $100 to $250 passes a $200 threshold. | Say that the top of the range must reach this amount. Keep both USD amounts in one LTR run. |
| `max_project_age_minutes` | Whole minutes, at least one. Age is measured from publication when matching. A later digest can show a greater age. | Accept 30 minutes without a step mismatch. Explain that the age limit applies when the project is found. |
| `keywords_include`, `keywords_exclude` | Each field permits 2,000 raw characters and up to 20 unique phrases of 40 characters each. Newlines, Arabic and English commas and semicolons are separators. The matcher normalizes case, marks, tatweel and Arabic letter variants. Any included substring in the title passes. Any excluded substring vetoes a regular match. | Explain title matching and field limits beside the input. Omit empty filters from the summary. Never treat user text as markup. |
| `profile_url`, `label` | A client profile URL from 8 to 500 characters is canonicalized to the Mostaql profile. The optional name permits 120 characters. Reusing the same canonical URL updates or clears its label. The default limit is 50 clients. Add and remove take effect immediately. | Show what will change, communicate limits and put failures beside the relevant client. A followed profile match bypasses categories **and all filters**, including excluded words. A missing owner URL cannot trigger that exception. |

Sources include `models.py:16–36,165–176`, `config.py:40–41`, `services/subscription_service.py:102–121,146–210`, `services/client_tracking.py:23–63,83–123`, `services/text.py:10–41`, `services/notifier.py:53–60,88–171,403–434`, `services/notification_queue.py:38–44` and `static/app.js:166–317`.

## From Mostaql to a delivered project

| Stage | Data and destination |
| --- | --- |
| Discovery | Category ID, name and source URL drive polling. Last scrape, failures, counts, durations and error details support operations. The public category API exposes IDs, names and job counts. The picker uses IDs and names. A count is not proof a project is still open. |
| Project | Title, detail URL, content hash, category, publication time and scrape time identify each record. The detail page supplies budget endpoints, hiring rate, active projects, active communications and owner profile. Profile verification and its check time are cached. Unknown facts must stay unknown. |
| Match | A saved client has priority. Otherwise the category and enabled filters must match. The channel decision also accounts for verification, link state and pause. Each notification connects one user, project and channel with timestamps, status and any error. |
| Dispatch | Pending matches are grouped by recipient and channel. Delivery applies timing, eligibility and project rechecks. A pending record is not a sent message. The preferences count covers distinct sent project IDs over the trailing seven days, across channels. |
| Alert | Title links to the project. Shared facts include range or single budget, hiring percentage, project and communication counts, verification and project age. Omit missing values. The match reason is the followed client label or URL, otherwise the category when known. Preserve zero values. |
| Email | Subject and preview text, HTML body and plain text. A past client can lead the subject. Up to 20 projects appear before a link to the broader project list. Preserve the management link, email stop link and existing one click unsubscribe headers. Confirmation, management access and announcements use the same renderer family. |
| Telegram | Escaped linked titles and text use a common order. Allow 4,096 characters per message and up to three messages per cycle, preserving the remaining count and management action. The bot also handles linking, help and disconnection. Never put personal account details into public previews. |

Sources include `database.py:20–189`, `services/scraper.py`, `services/notifier.py:174–355,403–541`, `services/messages.py:71–133`, `services/email/templates.py:107–240`, `services/email/base.py:37–49,221–249` and `api/webhook.py:23–55,96–183`.

## Paths and handoffs

| Entry | Action and return |
| --- | --- |
| `/`, `/#subscribe`, `GET /api/categories` | Header, form, sample and return link. Handle loading, no results for this query, empty catalog, failure, cap reached, busy and retry. |
| `POST /api/subscribe` | Confirmation or management email. A new Telegram subscriber can receive an early link. Preserve duplicate signup protection, rate limiting and the change address action. |
| `GET /api/verify/{code}`, `/verify.html` | Email ownership confirmation. Success invalidates earlier access and removes a previously linked chat by design. Show relink and management where available. Handle paused, already confirmed, expired, invalid and failed states. Legacy display pages alone prove no account action. |
| `/unsubscribe-request.html`, `POST /api/unsubscribe-request` | Recovery by email for active or paused accounts. Keep the same public response whether an account exists or not. |
| `GET /api/unsubscribe/{token}`, `GET /api/preferences/{token}` | Private management page and its JSON. Address, saved filters, status, Telegram readiness, delivery count and clients. Handle loading, invalid link, no deliveries, empty clients and service errors. |
| `POST /api/preferences` | Save categories, filters, delivery and channel choices together. Show success or the actionable failure. Saved state and pending edits should remain distinct. |
| `POST /api/preferences/telegram/unlink`, `POST /api/webhook/telegram` | Disconnect immediately or connect through a one time bot link. Handle invalid or used links, conflicts, help, stop and paused states. A disconnected chat cannot deliver even if Telegram is selected. |
| `POST /api/preferences/clients`, `DELETE /api/preferences/clients/{id}` | Add, rename or remove a followed client. Each action is separate from the main settings save. |
| `POST /api/unsubscribe/{token}`, `POST /api/resubscribe/{token}`, `/unsubscribe.html` | Confirm pausing all alerts, allow cancellation and resumption, retain saved selections. Preserve the legacy result screen. |
| `GET` and `POST /api/unsubscribe/{token}/email` | A browser GET offers confirmation. POST stops email and leaves linked, enabled Telegram running. Otherwise all alerts pause. Preserve mail client compatibility. |
| `/robots.txt`, `/sitemap.xml`, social tags and icon | Public discovery belongs to the homepage. Private URLs must stay out of share metadata. Keep the independent service disclosure visible. |
| `/api`, `/api/health`, broadcast and developer routes | The service name appears in API information. Health, announcements and development tools have operational uses. Do not publish account metrics, enable hidden tools or trigger messages during review. |

Sources include `main.py:114–196`, `api/subscribe.py`, `api/verify.py:56–404`, `api/health.py`, `api/seo.py`, `api/broadcast.py`, `templates/` and `static/preferences.js`.
