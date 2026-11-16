"""Starts the app and wires the folders together. Keep under 60 lines."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.browser_api import browser
from config.settings import get_settings
from routes import answers_routes, applications_routes, documents_routes, fill_routes, letters_routes, profile_routes, skill_routes, status_routes
from routes.local_only import local_only
from routes import assistant_routes, extension_routes, resume_routes, setup_routes

WEBSITE = get_settings().website_dir  # the desktop app points this inside its own folder


@asynccontextmanager
async def lifespan(_app):
    yield
    await browser.close()


app = FastAPI(title="Get a job", lifespan=lifespan)
app.middleware("http")(local_only)
for routes in (status_routes, profile_routes, answers_routes, documents_routes, applications_routes, fill_routes, skill_routes, letters_routes, resume_routes, setup_routes, assistant_routes, extension_routes):
    app.include_router(routes.router)

if WEBSITE.exists():
    app.mount("/assets", StaticFiles(directory=WEBSITE / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def website(path: str):
        return FileResponse(WEBSITE / "index.html")
