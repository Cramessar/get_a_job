"""Everything about the browser the app drives: starting it, attaching to it, opening tabs."""
from playwright.async_api import BrowserContext, Page, async_playwright

from config.settings import get_settings


class BrowserUnavailable(Exception):
    """Raised with a plain-language reason when the browser cannot be started or reached."""


class BrowserApi:
    def __init__(self) -> None:
        self._playwright = None
        self._context: BrowserContext | None = None

    async def open_tab(self, url: str) -> Page:
        context = await self._ready_context()
        blank = [tab for tab in context.pages if tab.url == "about:blank"]
        page = blank[0] if blank else await context.new_page()  # reuse the empty tab a new browser starts with
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        except Exception as error:
            await page.close()
            raise BrowserUnavailable(f"The page did not load: {_first_line(error)}") from error
        return page

    async def close(self) -> None:
        settings = get_settings()
        if self._context and not settings.browser_cdp_url:  # never close a browser the owner started
            await self._context.close()
        if self._playwright:
            await self._playwright.stop()
        self._context = self._playwright = None

    async def _ready_context(self) -> BrowserContext:
        if self._context and self._still_open(self._context):
            return self._context
        settings = get_settings()
        if self._playwright is None:
            self._playwright = await async_playwright().start()
        chromium = self._playwright.chromium
        try:
            if settings.browser_cdp_url:
                browser = await chromium.connect_over_cdp(settings.browser_cdp_url)
                self._context = browser.contexts[0] if browser.contexts else await browser.new_context()
            else:
                settings.browser_profile_dir.mkdir(parents=True, exist_ok=True)
                self._context = await chromium.launch_persistent_context(
                    str(settings.browser_profile_dir), **launch_options(settings))
        except Exception as error:
            raise BrowserUnavailable(_why(error, settings)) from error
        return self._context

    @staticmethod
    def _still_open(context: BrowserContext) -> bool:
        try:
            return context.browser is None or context.browser.is_connected()
        except Exception:
            return False


def launch_options(settings) -> dict:
    """How to start the app's own browser: an exact path wins, then an installed browser by name, then Playwright's."""
    options = {"headless": settings.headless, "no_viewport": True,
               "args": ["--start-maximized", "--hide-crash-restore-bubble"]}
    if settings.browser_path:
        options["executable_path"] = settings.browser_path
    elif settings.browser_channel:
        options["channel"] = settings.browser_channel
    return options


def _why(error: Exception, settings) -> str:
    if settings.browser_cdp_url:
        return (f"Could not attach to a browser at {settings.browser_cdp_url}. Start it with "
                f"--remote-debugging-port first, or clear GAJ_BROWSER_CDP_URL in .env.")
    if settings.browser_path:
        return f"Could not start the browser at {settings.browser_path}: {_first_line(error)}"
    if settings.browser_channel == "msedge":
        return f"Could not start Microsoft Edge, which this app fills applications in. Install or update Edge. ({_first_line(error)})"
    if settings.browser_channel:
        return f"Could not start the browser “{settings.browser_channel}”: {_first_line(error)}"
    return f"Could not start the app's browser. Run scripts/start.ps1 again to install it. ({_first_line(error)})"


def _first_line(error: Exception) -> str:
    return str(error).splitlines()[0] if str(error) else type(error).__name__


browser = BrowserApi()
