"""Tells the website how this copy of the app is set up. Also what Docker's health check calls."""
from fastapi import APIRouter

from config.settings import get_settings

router = APIRouter(prefix="/api/status")


@router.get("")
def read_status():
    settings = get_settings()
    return {
        # None when the browser opens as a normal window on this computer.
        "browser_view_port": settings.browser_view_port,
        "browser": "attached" if settings.browser_cdp_url else "own",
    }
