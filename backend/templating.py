"""The one Jinja environment for every page, so shared values are set once."""
import os

from fastapi.templating import Jinja2Templates

from backend.config import settings
from backend.services.messages import (
    FOLLOWED_CLIENT_NOTE,
    MANAGE_ALERTS,
    SERVICE_NAME,
    home_url,
    job_facts,
    job_reason,
)

# Bump when anything under /assets changes, so browsers fetch the new files.
ASSET_VERSION = 7

templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))
templates.env.globals.update(
    asset_version=ASSET_VERSION,
    site_name=SERVICE_NAME,
    manage_label=MANAGE_ALERTS,
    max_clients=settings.max_followed_clients_per_user,
    home_url=home_url,
    job_facts=job_facts,
    job_reason=job_reason,
    followed_client_note=FOLLOWED_CLIENT_NOTE,
)
