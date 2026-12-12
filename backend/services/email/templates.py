"""
Email templates: one shared layout, and for every email an HTML body plus a plain-text twin.

Each renderer returns (subject, html, text). All user and scraped text is escaped here.
"""
from html import escape
from typing import Any, Dict, List, Optional, Tuple

from backend.config import settings
from backend.services.messages import (
    ANNOUNCEMENT_TITLE,
    EMAIL_UNSUBSCRIBE,
    FOLLOWED_CLIENT_NOTE,
    MANAGE_ALERTS,
    SERVICE_NAME,
    VIEW_PROJECT,
    count_projects,
    email_unsubscribe_url,
    fact_direction,
    fact_text,
    home_url,
    job_facts,
    job_reason,
    manage_url,
    more_projects,
    order_jobs,
    projects_url,
    unsubscribe_request_url,
    valid_for_hours,
)

MAX_PROJECTS_IN_EMAIL = 20
SUBJECT_TITLE_LENGTH = 70

_INK = "#133B34"
_ACCENT = "#B63A22"
_MUTED = "#49645B"
_LINE = "#C8D1C5"
_PAGE = "#FAF7EF"
_FONT = "'Readex Pro', 'Noto Sans Arabic', Tahoma, Arial, sans-serif"
_DISPLAY = "'Noto Naskh Arabic', 'Geeza Pro', 'Traditional Arabic', 'Times New Roman', serif"
_TABLE = 'width="100%" cellpadding="0" cellspacing="0" border="0" dir="rtl" lang="ar"'
_LINK = f"color:{_INK};text-decoration:underline;text-underline-offset:4px;"


def _href(url: str) -> str:
    return escape(str(url), quote=True)


class _Parts:
    """HTML and plain text of one section, written together so they cannot drift apart."""

    def __init__(self) -> None:
        self.html: List[str] = []
        self.text: List[str] = []

    def add(self, html: str, text: str) -> "_Parts":
        self.html.append(html)
        self.text.append(text)
        return self

    def paragraph(self, text: str, *, small: bool = False) -> "_Parts":
        size, color, theme = ("14px", _MUTED, "muted") if small else ("17px", _INK, "ink")
        return self.add(
            f'<p class="{theme}" style="margin:0 0 12px;font-size:{size};line-height:1.8;color:{color};">'
            f"{escape(text)}</p>",
            text,
        )

    def button(self, label: str, url: str) -> "_Parts":
        return self.add(
            f'<p style="margin:16px 0;"><a class="action" href="{_href(url)}" style="display:inline-block;'
            f"padding:11px 24px;background-color:{_INK};color:{_PAGE};text-decoration:none;"
            f'border-radius:6px;font-size:16px;line-height:1.6;font-weight:bold;">{escape(label)}</a></p>',
            f"{label}\n{url}",
        )

    def link(self, label: str, url: str) -> "_Parts":
        return self.add(
            f'<p style="margin:0 0 16px;font-size:16px;line-height:1.8;">'
            f'<a class="ink" href="{_href(url)}" style="{_LINK}">{escape(label)}</a></p>',
            f"{label}\n{url}",
        )


def _layout(title: str, preheader: str, body_html: str, footer_html: str, *, bulletin: bool) -> str:
    """Use inline fallbacks for mail readers that strip styles or block remote images."""
    mark = _href(f"{home_url()}assets/mail-mark.png")
    cell = f"font-family:{_FONT};text-align:right;word-wrap:break-word;overflow-wrap:anywhere;"
    # In a bulletin the count shares the masthead so the first project leads.
    count = heading = ""
    if bulletin:
        count = (
            f'<td align="left" style="padding-right:8px;font-family:{_FONT};">'
            f'<h1 class="muted count" style="margin:0;color:{_MUTED};font-size:15px;line-height:1.6;">'
            f"{escape(title)}</h1></td>"
        )
    else:
        heading = (
            f'<h1 class="ink" style="margin:0 0 12px;font-family:{_DISPLAY};color:{_INK};'
            f'font-size:29px;line-height:1.5;">{escape(title)}</h1>'
        )
    return f"""<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{escape(title)}</title>
<style>
:root {{ color-scheme:light dark; }}
a:focus-visible {{ outline:3px solid {_ACCENT}; outline-offset:4px; }}
@media (max-width:360px) {{
  .outer {{ padding:16px 14px !important; }}
  .brand {{ font-size:21px !important; }}
  .mark {{ max-width:34px !important; }}
  .count {{ font-size:14px !important; }}
}}
@media (prefers-color-scheme:dark) {{
  .paper {{ background-color:#10231F !important; }}
  .ink {{ color:#FAF7EF !important; }}
  .muted {{ color:#BECEC5 !important; }}
  .reason {{ color:#FF9A80 !important; }}
  .rule {{ border-color:#516D62 !important; }}
  .action {{ color:#10231F !important; background-color:#FAF7EF !important; }}
  a:focus-visible {{ outline-color:#FF9A80; }}
}}
</style>
</head>
<body class="paper" style="margin:0;padding:0;background-color:{_PAGE};">
<span style="display:none;visibility:hidden;opacity:0;color:transparent;height:0;width:0;max-height:0;max-width:0;overflow:hidden;mso-hide:all;">{escape(preheader)}</span>
<table role="presentation" {_TABLE} class="paper" style="background-color:{_PAGE};">
<tr><td class="outer" align="center" style="padding:24px 20px;">
<table role="presentation" {_TABLE} style="max-width:600px;table-layout:fixed;">
<tr><td class="rule" style="padding-bottom:16px;border-bottom:2px solid {_INK};">
<table role="presentation" {_TABLE}><tr>
<td class="ink brand" style="text-align:right;font:bold 24px/1.4 {_DISPLAY};color:{_INK};">
<img class="mark" src="{mark}" alt="" style="max-width:44px;height:auto;vertical-align:middle;border:0;">
<span style="display:inline-block;vertical-align:middle;">{escape(SERVICE_NAME)}</span></td>
{count}
</tr></table>
</td></tr>
<tr><td style="padding:22px 0 8px;{cell}">{heading}{body_html}</td></tr>
<tr><td class="rule" style="padding:18px 0 8px;{cell}border-top:1px solid {_LINE};">{footer_html}</td></tr>
</table>
</td></tr>
</table>
</body>
</html>"""


def _finish(
    subject: str, title: str, preheader: str, body: _Parts, footer: _Parts, *, bulletin: bool = False
) -> Tuple[str, str, str]:
    footer.paragraph("خدمة مستقلة غير رسمية، لا ترتبط بموقع مستقل.", small=True)
    html = _layout(title, preheader, "\n".join(body.html), "\n".join(footer.html), bulletin=bulletin)
    text = "\n\n".join([f"{SERVICE_NAME}\n{title}", *body.text, *footer.text])
    return subject, html, text


def _ignore_footer() -> _Parts:
    return _Parts().paragraph("إذا لم تطلب هذه الرسالة، تجاهلها ولا تشارك الرابط مع أحد.", small=True)


def _subscriber_footer(token: Optional[str]) -> _Parts:
    """Why you got this, how to manage alerts, how to stop email."""
    footer = _Parts().paragraph(f"وصلتك هذه الرسالة لأنك اشتركت في {SERVICE_NAME}.", small=True)
    if not token:
        return footer.link("طلب رابط لإدارة التنبيهات أو إيقافها", unsubscribe_request_url())
    links = [(MANAGE_ALERTS, manage_url(token)), (EMAIL_UNSUBSCRIBE, email_unsubscribe_url(token))]
    html = "".join(
        f'<a class="ink" href="{_href(url)}" style="{_LINK}display:inline-block;'
        f'margin-left:20px;padding:8px 0;">{escape(label)}</a>' for label, url in links
    )
    return footer.add(
        f'<p style="margin:0 0 12px;font-size:15px;line-height:1.8;">{html}</p>',
        "\n\n".join(f"{label}\n{url}" for label, url in links),
    )


def render_verification_email(verify_url: str, expiry_hours: Optional[int] = None) -> Tuple[str, str, str]:
    hours = settings.verification_token_expiry_hours if expiry_hours is None else expiry_hours
    expiry = f"{valid_for_hours(hours)} من وقت إنشائه."
    body = (
        _Parts()
        .paragraph("أهلًا بك. أكّد أن هذا بريدك لحماية إعداداتك، حتى لو اخترت تيليجرام وحده.")
        .paragraph("إذا ربطت تيليجرام من قبل، سنفصله عند التأكيد. يمكنك ربطه من جديد من صفحة التأكيد.")
        .button("تأكيد البريد الإلكتروني", verify_url)
        .paragraph(expiry, small=True)
        .paragraph("إذا كررت طلب الاشتراك، تبقى اختياراتك السابقة كما هي.", small=True)
    )
    return _finish(
        f"تأكيد بريدك في {SERVICE_NAME}",
        "أكّد بريدك الإلكتروني",
        expiry,
        body,
        _ignore_footer(),
    )


def render_unsubscribe_email(token: str) -> Tuple[str, str, str]:
    """Sent for an access request or repeated signup, including a paused account."""
    body = (
        _Parts()
        .paragraph("لديك اشتراك بهذا البريد. إذا طلبت الاشتراك مرة أخرى، لم تتغيّر اختياراتك السابقة.")
        .paragraph("من صفحة الإدارة يمكنك تعديل التصنيفات ومواعيد البريد أو إيقاف التنبيهات واستئنافها.")
        .button(MANAGE_ALERTS, manage_url(token))
    )
    return _finish(
        f"رابط إدارة {SERVICE_NAME}",
        "رابطك الخاص لإدارة التنبيهات",
        "افتح إعداداتك لتعديلها أو إيقاف التنبيهات أو استئنافها.",
        body,
        _ignore_footer(),
    )


def render_announcement_email(message: str, *, token: Optional[str] = None) -> Tuple[str, str, str]:
    safe_message = escape(message).replace("\n", "<br>")
    body = _Parts().add(
        f'<div class="ink" style="margin-bottom:18px;font-size:17px;line-height:1.9;color:{_INK};">'
        f"{safe_message}</div>", message,
    )
    return _finish(ANNOUNCEMENT_TITLE, "إعلان للمشتركين", message[:100], body, _subscriber_footer(token))


def _project_card(job: Dict[str, Any]) -> Tuple[str, str]:
    title = str(job["title"])
    url = str(job["url"])
    facts = job_facts(job)
    reason = job_reason(job)
    section = _Parts().add(
        f'<h2 style="margin:0 0 4px;font: bold 26px/1.5 {_DISPLAY};">'
        f'<a class="ink" href="{_href(url)}" style="color:{_INK};text-decoration:none;">'
        f'<span dir="auto">{escape(title)}</span></a></h2>',
        title,
    )
    if reason:
        section.add(
            f'<p class="reason" style="margin:0 0 6px;font-size:16px;line-height:1.7;'
            f'color:{_ACCENT};font-weight:bold;">{escape(reason)}</p>',
            reason,
        )
    if job.get("followed_client"):
        section.paragraph(FOLLOWED_CLIENT_NOTE, small=True)

    if facts:
        rows = []
        for label, value in facts:
            # The table remains RTL. Only the amount or percentage switches direction.
            direction = fact_direction(value)
            rows.append(
                f'<tr><th scope="row" class="muted rule" width="44%" style="text-align:right;'
                f'padding:5px 0 5px 8px;font-weight:normal;color:{_MUTED};border-top:1px solid {_LINE};">'
                f'{escape(label)}</th><td class="ink rule" style="text-align:left;padding:5px 0;'
                f'font-weight:bold;color:{_INK};border-top:1px solid {_LINE};">'
                f'<span dir="{direction}" style="unicode-bidi:isolate;">{escape(value)}</span></td></tr>'
            )
        section.add(
            f'<table {_TABLE} style="margin-top:14px;table-layout:fixed;font-family:{_FONT};font-size:15px;'
            f'line-height:1.7;font-variant-numeric:tabular-nums;">{"".join(rows)}</table>',
            "\n".join(fact_text(label, value) for label, value in facts),
        )
    section.button(VIEW_PROJECT, url)
    return "".join(section.html), "\n".join(section.text)


def _shorten(title: str, limit: int = SUBJECT_TITLE_LENGTH) -> str:
    title = " ".join(title.split())
    return title if len(title) <= limit else title[: limit - 1].rstrip() + "…"


def render_alert_email(jobs: List[Dict[str, Any]], *, token: Optional[str]) -> Tuple[str, str, str]:
    """Show up to 20 projects, followed clients first. Count all matches in the subject."""
    if not jobs:
        raise ValueError("render_alert_email needs at least one project")

    ordered = order_jobs(jobs)
    shown = ordered[:MAX_PROJECTS_IN_EMAIL]
    total = len(ordered)
    hidden = total - len(shown)
    first = shown[0]
    count = count_projects(total)
    lead = count
    if first.get("followed_client"):
        lead = "مشروع جديد من عميل تتابعه" if total == 1 else f"{count} · عميل تتابعه نشر مشروعًا"
    subject = f"{lead}: {_shorten(str(first['title']))}"

    body = _Parts()
    for index, job in enumerate(shown):
        if index:
            body.html.append(f'<hr class="rule" style="border:0;border-top:2px solid {_INK};margin:24px 0;">')
        body.add(*_project_card(job))
    if hidden > 0:
        body.link(f"{more_projects(hidden)} · تصفّح مشاريع مستقل", projects_url())

    preview = [job_reason(first), *(fact_text(label, value) for label, value in job_facts(first)[:2])]
    preheader = " · ".join(part for part in preview if part) or str(first["title"])
    return _finish(subject, count, preheader, body, _subscriber_footer(token), bulletin=True)
