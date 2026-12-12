"""
The single source of user-facing words: names, counting, project facts and links.

Email, Telegram, the bot and the API all take their wording from here, so a
phrase is written once. Digits are always Western (1, 2, 3).
"""
from typing import Any, Dict, List, Optional, Tuple

from backend.config import settings

SERVICE_NAME = "تنبيهات مستقل"
ANNOUNCEMENT_TITLE = f"إعلان من {SERVICE_NAME}"
GENERIC_ERROR = "حدث خطأ غير متوقع، يرجى المحاولة لاحقاً"
UNAUTHORIZED = "غير مصرح"

VIEW_PROJECT = "فتح المشروع على مستقل"
MANAGE_ALERTS = "إدارة تنبيهاتي"
EMAIL_UNSUBSCRIBE = "إيقاف تنبيهات البريد"
FOLLOWED_CLIENT_NOTE = "تشمل المتابعة كل مشاريع هذا العميل، حتى خارج تصنيفاتك وشروطك."

BOT_COMMANDS = (
    ("start", "ابدأ واربط حسابك"),
    ("help", "مساعدة وإدارة التنبيهات"),
    ("stop", "إيقاف تنبيهات تيليجرام"),
)

# Arabic counting (CLDR): one, two, then by n % 100: 3-10 "few", 11-99 "many", else "other"
# (100, 101, 102, 200...). Each tuple is (one, two, few, many, other); used for every count.
_MORE_PROJECTS = ("مشروع آخر", "مشروعان آخران", "مشاريع أخرى", "مشروعًا آخر", "مشروع آخر")
_PROJECTS = ("مشروع جديد واحد", "مشروعان جديدان", "مشاريع جديدة", "مشروعًا جديدًا", "مشروع جديد")
_MINUTES = ("دقيقة واحدة", "دقيقتان", "دقائق", "دقيقة", "دقيقة")
_HOURS = ("ساعة واحدة", "ساعتان", "ساعات", "ساعة", "ساعة")
_HOURS_AFTER_FOR = ("ساعة واحدة", "ساعتين", "ساعات", "ساعة", "ساعة")


def _count(n: int, forms: Tuple[str, str, str, str, str]) -> str:
    one, two, few, many, other = forms
    if n == 1:
        return one
    if n == 2:
        return two
    rest = n % 100
    form = few if 3 <= rest <= 10 else many if 11 <= rest <= 99 else other
    return f"{n} {form}"


def more_projects(n: int) -> str:
    """The "and N more" line: ومشروع آخر, ومشروعان آخران, و5 مشاريع أخرى, و12 مشروعًا آخر."""
    return f"و{_count(n, _MORE_PROJECTS)}"


def count_projects(n: int) -> str:
    """1 -> مشروع جديد واحد, 2 -> مشروعان جديدان, 5 -> 5 مشاريع جديدة, 12 -> 12 مشروعًا جديدًا."""
    if n <= 0:
        return "لا مشاريع جديدة"
    return _count(n, _PROJECTS)


def valid_for_hours(hours: int) -> str:
    """The expiry sentence of the verification email."""
    return f"هذا الرابط صالح لمدة {_count(hours, _HOURS_AFTER_FOR)} فقط"


def _age(minutes: int) -> str:
    if minutes < 1:
        return "أقل من دقيقة"
    if minutes < 60:
        return _count(minutes, _MINUTES)
    return _count(minutes // 60, _HOURS)


def job_facts(payload: Dict[str, Any]) -> List[Tuple[str, str]]:
    """Ordered (label, value) facts about one project, shared by email and Telegram."""
    facts: List[Tuple[str, str]] = []

    def add(label: str, value: Any) -> None:
        if value is not None and value != "":
            facts.append((label, str(value)))

    add("الميزانية", payload.get("budget"))
    if payload.get("project_age_minutes") is not None:
        add("عمر المشروع", _age(int(payload["project_age_minutes"])))
    add("معدل التوظيف", payload.get("hiring_rate"))
    add("مشاريع قيد التنفيذ", payload.get("projects_in_progress"))
    add("التواصلات الجارية", payload.get("ongoing_communications"))
    add("توثيق العميل", payload.get("verification"))
    return facts


def fact_direction(value: str) -> str:
    """Isolate the entire USD range or percentage, including signs and separators."""
    return "ltr" if value.startswith("$") or value.endswith("%") else "rtl"


def fact_text(label: str, value: str) -> str:
    if fact_direction(value) == "ltr":
        value = f"\u2066{value}\u2069"
    return f"{label}: {value}"


def job_reason(payload: Dict[str, Any]) -> Optional[str]:
    """Why this person got this project, or None when we do not know."""
    if payload.get("followed_client"):
        return f"لأنك تتابع {payload['followed_client']}"
    if payload.get("category"):
        return f"لأنك تتابع تصنيف {payload['category']}"
    return None


def order_jobs(jobs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Projects from past clients first; otherwise the order is kept."""
    return sorted(jobs, key=lambda job: not job.get("followed_client"))


def _site(path: str) -> str:
    return f"{settings.base_url.rstrip('/')}{path}"


def home_url() -> str:
    return _site("/")


def projects_url() -> str:
    """Mostaql's project list, where "and N more" leads."""
    return f"{settings.mostaql_base_url.rstrip('/')}/projects"


def manage_url(token: str) -> str:
    """Page where the owner of this token manages or stops alerts."""
    return _site(f"/api/unsubscribe/{token}")


def email_unsubscribe_url(token: str) -> str:
    """Email-only unsubscribe: one-click POST for mail clients, a confirm page for people."""
    return _site(f"/api/unsubscribe/{token}/email")


def unsubscribe_request_url() -> str:
    """Page that asks for an email address and mails a manage link (used when we have no token)."""
    return _site("/unsubscribe-request.html")


def manage_button(token: str) -> Tuple[str, str]:
    """(label, url) of the Telegram button under alerts."""
    return (MANAGE_ALERTS, manage_url(token))
