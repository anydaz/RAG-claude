import logging
import sys

from app.repositories.google_credentials_repository import CalendarAuthError, credentials_repository

logger = logging.getLogger(__name__)


def refresh_calendar_token() -> bool:
    """Refresh the Google Calendar token if it has expired (also surfaces revoked tokens early)."""
    try:
        credentials_repository.get()
        logger.info("Calendar token is valid")
        return True
    except CalendarAuthError as e:
        logger.error(f"Calendar token refresh failed: {e}")
        return False


if __name__ == "__main__":
    # Usable from cron: `python -m app.tasks.token_refresh_task` (non-zero exit on failure).
    logging.basicConfig(level=logging.INFO)
    sys.exit(0 if refresh_calendar_token() else 1)
