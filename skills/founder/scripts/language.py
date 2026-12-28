"""Select a report language without touching user-supplied data."""
import os

RUSSIAN = os.environ.get("FOUNDER_LANG", "en").lower().startswith("ru")


def tr(en, ru):
    return ru if RUSSIAN else en
