from __future__ import annotations

import html as html_lib
import logging
import os
import threading
import webbrowser
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.concurrency import run_in_threadpool

logger = logging.getLogger("claris")
_STATIC_DIR = Path(__file__).parent / "static"


def _to_display_text(value: Any) -> str:
    """Convert common chain/graph outputs into readable text."""
    if isinstance(value, str):
        return value
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    if isinstance(value, dict):
        for key in ("output", "answer", "response", "content"):
            if key in value:
                return _to_display_text(value[key])
    content = getattr(value, "content", None)
    if isinstance(content, str):
        return content
    if content is not None:
        return _to_display_text(content)
    model_dump = getattr(value, "model_dump", None)
    if callable(model_dump):
        return _to_display_text(model_dump())
    return str(value)


class ClarisApp:
    """A small ASGI application wrapper around an executable Python workflow."""

    def __init__(
        self,
        runnable: Any,
        *,
        title: str = "Claris Application",
        description: str | None = None,
        input_key: str | None = "input",
        branding: bool = True,
    ) -> None:
        if not callable(getattr(runnable, "invoke", None)) and not callable(
            getattr(runnable, "ainvoke", None)
        ):
            raise TypeError("runnable must provide a callable invoke() or ainvoke() method")
        if not isinstance(title, str) or not title.strip():
            raise TypeError("title must be a non-empty string")
        if description is not None and not isinstance(description, str):
            raise TypeError("description must be a string or None")
        if input_key is not None and not isinstance(input_key, str):
            raise TypeError("input_key must be a string or None")
        if not isinstance(branding, bool):
            raise TypeError("branding must be a bool")

        self.runnable = runnable
        self.title = title
        self.description = description
        self.input_key = input_key
        self.branding = branding
        self.asgi_app = FastAPI(title=title)
        self._register_routes()

    def _register_routes(self) -> None:
        @self.asgi_app.get("/", response_class=HTMLResponse)
        async def home() -> HTMLResponse:
            html = (_STATIC_DIR / "index.html").read_text(encoding="utf-8")
            html = html.replace("{{CLARIS_TITLE}}", html_lib.escape(self.title))
            html = html.replace(
                "{{CLARIS_DESCRIPTION}}",
                html_lib.escape(self.description or ""),
            )
            html = html.replace("{{CLARIS_BRANDING}}", "true" if self.branding else "false")
            return HTMLResponse(html)

        @self.asgi_app.get("/health")
        async def health() -> dict[str, str]:
            return {"status": "ok", "framework": "claris"}

        @self.asgi_app.post("/api/invoke")
        async def invoke(payload: dict[str, Any]) -> dict[str, str]:
            message = payload.get("message")
            if not isinstance(message, str) or not message.strip():
                raise HTTPException(status_code=422, detail="message must be a non-empty string")

            workflow_input: Any = message if self.input_key is None else {self.input_key: message}
            try:
                ainvoke = getattr(self.runnable, "ainvoke", None)
                if callable(ainvoke):
                    result = await ainvoke(workflow_input)
                else:
                    result = await run_in_threadpool(self.runnable.invoke, workflow_input)
                return {"output": _to_display_text(result)}
            except Exception as exc:  # Keep internal exception details out of browser responses.
                logger.exception("Workflow execution failed")
                raise HTTPException(
                    status_code=500,
                    detail="Workflow execution failed. Check the Claris server logs.",
                ) from exc

    def run(
        self,
        host: str = "127.0.0.1",
        port: int = 8000,
        open_browser: bool = True,
    ) -> None:
        """Run the local development server."""
        import uvicorn

        if not isinstance(host, str) or not host.strip():
            raise TypeError("host must be a non-empty string")
        if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
            raise ValueError("port must be an integer between 1 and 65535")
        if not isinstance(open_browser, bool):
            raise TypeError("open_browser must be a bool")

        display_host = "127.0.0.1" if host in {"0.0.0.0", "::"} else host
        url = f"http://{display_host}:{port}"
        if open_browser and os.environ.get("CI", "").lower() not in {"1", "true"}:
            # Uvicorn starts immediately after this callback; browser opening is intentionally simple in alpha.
            threading.Timer(0.5, webbrowser.open, args=(url,)).start()
        uvicorn.run(self.asgi_app, host=host, port=port)


def serve(
    runnable: Any,
    *,
    title: str = "Claris Application",
    description: str | None = None,
    input_key: str | None = "input",
    branding: bool = True,
) -> ClarisApp:
    """Create a Claris web application around an object exposing invoke/ainvoke.

    This alpha release intentionally implements a small, synchronous-request UI
    surface. Streaming, sessions, uploads, authentication, and persistence are
    not part of this release yet.
    """
    return ClarisApp(
        runnable,
        title=title,
        description=description,
        input_key=input_key,
        branding=branding,
    )
