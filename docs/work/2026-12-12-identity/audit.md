# What gets in the way of choosing a project

12 December 2026 · [Live site](https://mostaql.officerk.online/) · Source `3301b2e` · [Data map](data-map.md) · [Plan](plan.md)

The strongest reason to use this service is easy to miss. A freelancer can follow a past client across categories, even when the client's next project falls outside the usual filters. Visitors first see a generic promise of immediate alerts. They only discover the client feature after requesting a private link and scrolling past their other settings.

## What a visitor sees

On a 390 × 844 phone viewport, the sample's blue button is the most prominent action. It is a span. The first category starts about 1,320 pixels down and the real submit button about 1,910 pixels down. Even at 1440 × 900, category choices start below the first viewport. The page asks for an email address before the visitor can try selecting the projects they want.

A visitor should be able to answer **ما المشاريع التي تهمك؟** immediately. Bring category choices to the top and show a short, clearly labeled example that responds to the choice. Put **إدارة تنبيهاتي** in the header. Show the past client exception beside a relevant example, then explain it again at the point of saving a client.

## Problems to fix first

| Priority | What happened | Why it matters and what to change |
| --- | --- | --- |
| P1 | In Chromium, typing تصميم, pressing Tab and Space selected the design category. Shift+Tab and Enter in search then moved focus to an email error. | Searching can trigger the signup or save path. Keep Enter in the picker, respect input composition and leave the selection intact. See `static/app.js` and `templates/_macros.html`. |
| P1 | Local settings displayed **التنبيهات مفعّلة** for an unpaused account with unverified email and no linked chat. | No channel could deliver. Derive the saved status from actual channel eligibility. Explain how to finish setup. See `static/preferences.js:19–40` and `services/notification_queue.py:38–44`. |
| P1 | A paused account after confirmation is told to resume from management. With a Telegram linking URL, only the Telegram button appears. Confirming also clears a chat linked during signup. | Always show an available management action, prioritize resume when paused, and explain any relinking before it surprises the user. Retain the ownership checks. See `templates/verify.html:8–29` and `api/verify.py:159–174`. |
| P1 | Stop, resume and unlink call the same full render as loading saved settings. | Unsaved filter changes can be silently replaced. Refresh just the affected status and keep the draft. Put focus on a useful status or control. See `static/preferences.js:19–40,96–145`. |
| P1 | Several JavaScript forms have no explicit method. The common layout repeats the current URL in social metadata on private pages. | A script failure can put form values into a GET URL. Disable submission until initialized or provide a safe fallback. Limit sharing metadata to the public homepage. This is a code finding, with no observed disclosure. See `templates/base.html:16–27`, `subscribe.html`, `preferences.html` and `unsubscribe_request.html`. |
| P2 | The sample has a fake action, the timing promise ignores digests, and setup always shows linking Telegram as a required step. | Give the first screen a real task. Base the instructions on selected delivery channels and actual timing. See `templates/subscribe.html:7–51`. |
| P2 | An HTML example email renders a USD range in the opposite visual order to the site. The bot and email use a shared facts list, while the sample has separate labels and layout. | Isolate the entire monetary range in LTR direction. Use the same project title, reason, facts and action order in every channel. See `services/email/templates.py:178–203` and `services/messages.py:71–100`. |
| P2 | The daily option omits Cairo time. The budget field hides the fact that it checks a range's upper end. The age field's step of five starts at one while the API accepts whole minutes. | Put the rules beside each control and keep browser validation consistent with the API. Show keyword and client limits when relevant. See `templates/_macros.html:57–158`, `models.py` and `services/notifier.py`. |
| P2 | Empty catalog and request failure can look the same. A failed client removal marks the add field invalid. | Offer a retry, keep valid edits and announce the error beside the affected action. See `api/health.py:28–46`, `static/app.js:291–306` and `static/preferences.js:187–196`. |
| P2 | The website hardcodes the service name apart from the message module. The social preview reuses the favicon. Help and link replies repeat the account email. | Share the name and wording. Give public previews their own artwork. Keep identity recognizable without displaying unnecessary personal data. Review bot replies in `api/webhook.py:23–55,158–169`. |

## Design review

| Area | Score out of 4 | Evidence |
| --- | --- | --- |
| Accessibility | 2 | Keyboard selection and focus rings work. Search submits the parent form and some error states lack an appropriate target. |
| Performance | 3 | Server rendered HTML, small browser modules and very little imagery. Rendering still depends on an external font. No field performance metrics were collected. |
| Theming | 2 | The site supports light and dark themes. The bell, social image, website and separate email palette lack a shared identity. |
| Responsive layout | 2 | The form fits the phone width. Tall stacks push the real choices far down the page. Email range direction differs from the website. |
| Implementation consistency | 2 | Shared controls and message formatting are useful foundations. The sample, timing promises and delivery indicators drift from actual behavior. |
| **Total** | **11 / 20** | The main changes concern the order of decisions and the accuracy of delivery feedback. |

Impeccable's rendered check flagged one accent border on the rounded sample. The screenshot confirms it. The local scan alone missed the stylesheet because the asset path is resolved by Jinja. Removing that border would leave the task and delivery problems untouched.

Keep the native controls, selection counter, skip link, visible keyboard focus, reduced motion, forced colors, RTL layout and native pause dialog. Retain plain text emails, the separate email stop action and the independent service disclosure.

## Evidence and limits

* Live read only captures cover the homepage on Chromium desktop and phone, recovery, the expired link display and the legacy error page. The keyboard walk blocked the subscription endpoint in the browser. No real signup or account action was submitted.
* Local renders used the current Jinja and email templates with synthetic account and project data. They cover management, paused verification, email stop, access, confirmation and a two project alert. The screenshots demonstrate those states, not their frequency among real subscribers. Real mail clients, the live bot, screen readers and physical phones were not exercised.
* The live health response reported healthy. No server was modified. See the [verification notes](qa.md) for the updated experience. Source paths in this report start under `backend/`.
