"""Starlette web application for Ophidia — an interactive Python coding platform."""

from __future__ import annotations

import platform
from pathlib import Path

import uvicorn
from pydantic import BaseModel, Field
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from challenges import CHALLENGE_MAP, CHALLENGES
from runner import run_challenge, run_playground

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


class PlaygroundRunRequest(BaseModel):
    code: str = Field(..., max_length=50_000)
    stdin: str = Field(default="", max_length=20_000)


class ChallengeRunRequest(BaseModel):
    code: str = Field(..., max_length=50_000)


async def index(request: Request) -> FileResponse:
    """Serve the main single-page web app."""
    return FileResponse(STATIC_DIR / "index.html")


async def health(request: Request) -> JSONResponse:
    """Return service health and Python runtime version."""
    return JSONResponse({
        "status": "ok",
        "python_version": platform.python_version(),
    })


async def list_challenges(request: Request) -> JSONResponse:
    """Return summary metadata for all challenges."""
    items = [
        {
            "id": c.id,
            "title": c.title,
            "difficulty": c.difficulty,
            "tags": c.tags,
            "total_tests": len(c.test_cases),
        }
        for c in CHALLENGES
    ]
    return JSONResponse({"challenges": items})


async def get_challenge(request: Request) -> JSONResponse:
    """Return full public details for a single challenge."""
    challenge_id = request.path_params["challenge_id"]
    challenge = CHALLENGE_MAP.get(challenge_id)
    if challenge is None:
        return JSONResponse({"detail": "Challenge not found."}, status_code=404)
    return JSONResponse(challenge.to_public_dict())


async def execute_playground(request: Request) -> JSONResponse:
    """Run arbitrary Python code in the playground."""
    try:
        body = await request.json()
        payload = PlaygroundRunRequest(**body)
    except Exception as exc:
        return JSONResponse({"detail": f"Invalid request: {exc}"}, status_code=400)

    result = run_playground(payload.code, stdin_data=payload.stdin)
    return JSONResponse(result)


async def _handle_challenge_exec(request: Request, include_hidden: bool) -> JSONResponse:
    challenge_id = request.path_params["challenge_id"]
    challenge = CHALLENGE_MAP.get(challenge_id)
    if challenge is None:
        return JSONResponse({"detail": "Challenge not found."}, status_code=404)

    try:
        body = await request.json()
        payload = ChallengeRunRequest(**body)
    except Exception as exc:
        return JSONResponse({"detail": f"Invalid request: {exc}"}, status_code=400)

    result = run_challenge(challenge, payload.code, include_hidden=include_hidden)
    return JSONResponse(result)


async def run_challenge_endpoint(request: Request) -> JSONResponse:
    """Run visible sample test cases for a challenge."""
    return await _handle_challenge_exec(request, include_hidden=False)


async def submit_challenge_endpoint(request: Request) -> JSONResponse:
    """Run all test cases (including hidden) for a challenge."""
    return await _handle_challenge_exec(request, include_hidden=True)


async def robots_txt(request: Request) -> PlainTextResponse:
    """Allow search engines to index the site."""
    base_url = str(request.base_url).rstrip("/")
    return PlainTextResponse(f"User-agent: *\nAllow: /\nSitemap: {base_url}/sitemap.xml\n")


async def sitemap_xml(request: Request) -> Response:
    """Provide a basic XML sitemap for search engine crawlers."""
    base_url = str(request.base_url).rstrip("/")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{base_url}/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>\n"
        "</urlset>\n"
    )
    return Response(content=xml, media_type="application/xml")


routes = [
    Route("/", index, methods=["GET"]),
    Route("/robots.txt", robots_txt, methods=["GET"]),
    Route("/sitemap.xml", sitemap_xml, methods=["GET"]),
    Route("/api/health", health, methods=["GET"]),
    Route("/api/challenges", list_challenges, methods=["GET"]),
    Route("/api/challenges/{challenge_id}", get_challenge, methods=["GET"]),
    Route("/api/challenges/{challenge_id}/run", run_challenge_endpoint, methods=["POST"]),
    Route("/api/challenges/{challenge_id}/submit", submit_challenge_endpoint, methods=["POST"]),
    Route("/api/playground/run", execute_playground, methods=["POST"]),
    Mount("/static", app=StaticFiles(directory=str(STATIC_DIR)), name="static"),
]

app = Starlette(debug=False, routes=routes)


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
