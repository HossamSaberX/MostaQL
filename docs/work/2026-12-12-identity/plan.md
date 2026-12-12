# MostaQL identity and delivery plan

Status: Done

12 December 2026 · Based on `origin/main` at `3301b2e`
[Brief](feature.md) · [Evidence](audit.md) · [Data map](data-map.md)

## Approved scope

The owner approved the full redesign on 12 December, including the release of the [MostaQL service](https://mostaql.officerk.online/). Keep the existing name **تنبيهات مستقل** everywhere.

## Direction

Make the service feel like a personal Arabic project bulletin. The familiar element should be the project a freelancer is deciding whether to open. A compact Arabic wordmark and a custom folded letter mark identify the service. A warm paper background, dark green ink and a restrained vermilion mark beside the reason for a match give the site and the email a common appearance. Use a matching dark palette. Reserve the accent for the selected action or relevant reason and keep warnings explicit in words and icons.

Use expressive Arabic type for the masthead and project titles, with an Arabic sans face for reading and controls. Keep compact surfaces precise. Reproduce the hierarchy in plain text where fonts, colors or images are unavailable. Avoid decoration that could be confused with an action. Keep numerals, Latin names and links readable inside RTL sentences.

A visitor selecting **تصميم، فيديو وصوتيات** sees an example titled **تصميم شعار وهوية بصرية لمتجر قهوة**. Beneath the title, explain **لأنك تتابع تصنيف تصميم، فيديو وصوتيات**. Show the budget range and age as separate facts. When illustrating a followed client, use **مشروع جديد من متجر البن** and explain why the category may differ. Clearly label both examples. Keep preview text local to the browser. A static example must never claim to satisfy an arbitrary combination of filters.

## Build in this order for the approved scope

1. **Establish shared identity.** Start from the current production revision on a feature branch. Reuse FastAPI, Jinja, CSS, native browser modules and the existing message helpers. Record product and design decisions. Centralize the name in `backend/services/messages.py` and expose it through `backend/templating.py`. Update `templates/base.html`, `_macros.html`, `static/styles.css`, the favicon, font assets and a dedicated public share image. Keep metadata off private routes. Bump the asset version.
2. **Start with matching.** In `templates/subscribe.html`, `static/app.js` and `home.js`, put the category picker and a working management link in the first viewport. Pair choices with the labeled project example on desktop and position it near the selection on a phone. Make quality filters optional. Explain the budget rule, whole minutes, keyword limits, email requirement and Cairo delivery time. Let search, retries and validation preserve choices. Guard against unintended form submission if scripts fail.
3. **Make every handoff honest.** Adapt the created and repeat signup outcomes, verification, expired links, recovery, email stop and legacy pages. Keep the existing trust boundary. Prioritize email confirmation and clarify early Telegram linking and relinking. Show management whenever a real management link is available. Provide a safe route back when it is unavailable.
4. **Separate saved status from edits.** Update `templates/preferences.html`, `static/preferences.js` and shared controls. Derive channel readiness using the status already returned by the API. Keep unsaved choices through pause, resume and unlink. Give followed clients a visible explanation, accessible actions, limits and local errors. Preserve cancellation, keyboard return and the distinction between stopping email and pausing all alerts.
5. **Carry the same identity into delivery.** Use `services/email/templates.py`, `services/messages.py`, the existing Telegram presentation functions in `services/notifier.py` and bot copy in `api/webhook.py`. Align subjects, preview text, alerts, confirmation, management, announcements and help. Use a consistent match reason and isolate ranges in RTL. Preserve escaping, text alternatives, sender address, links, counts, batching, message size and unsubscribe headers.
6. **Review and release.** Inspect the rendered changes and use an independent reviewer for behavior and documentation. Check documentation status and update `agent-metadata.md` for any relevant architectural change.

## Verification

Use an isolated rendering environment with synthetic data, no production subscriber records, external sends, queue workers or scraper. Do not start the normal application against its local environment for previews. Check edited Python and JS syntax. Use Impeccable detect on the actual changed files and Chromium captures at 1440 × 900 and 390 × 844. Follow category search by keyboard, filter editing, channel choice, recovery, paused confirmation, unsaved settings and the email stop confirmation. Compare email HTML, plain text and the Telegram rendering with the same projects. Inspect light and dark modes, long labels, empty results, invalid inputs, focus placement, clipping and navigation.

Review the [browser and rendering evidence](qa.md). Do not send messages to subscribers during the review.

## Production safety and rollback

The workflow on main recreates all services. Confirm the running state and release revision before publishing. Choose a release path that avoids triggering a simultaneous full stack deployment. Preserve host overrides, shared services, data volumes and worker settings. Keep the current image and revision available, then replace only the application. Do not change infrastructure, schema, authentication, polling, matching or actual subscriber settings.

Verify the JSON status at `/api/health`, the category response, new asset URLs and both public viewport sizes. Check the running revision, worker health and neighboring service state without sending messages. If the release fails, restore the prior app image and revision, then repeat those checks. No data rollback is planned.

## Approval

Approved on 12 December 2026. Keep the name تنبيهات مستقل.
