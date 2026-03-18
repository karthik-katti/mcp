from __future__ import annotations
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import mcp.types as types
from mcp.server.lowlevel import Server
from mcp.server.lowlevel.helper_types import ReadResourceContents
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.types import Receive, Scope, Send

APP_NAME = "locale-location-python-demo"
WIDGET_URI = "ui://widget/user-context.html"
WIDGET_PATH = Path(__file__).parent / "widget" / "user-context.html"

server: Server[Any, Any] = Server(APP_NAME)


class StreamableHTTPASGIApp:
    def __init__(self, session_manager: StreamableHTTPSessionManager):
        self.session_manager = session_manager

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        await self.session_manager.handle_request(scope, receive, send)


def _new_token() -> str:
    return datetime.now(timezone.utc).isoformat()


@server.list_resources()
async def list_resources() -> list[types.Resource]:
    return [
        types.Resource(
            name="user-context-widget",
            title="Hi Widget",
            uri=WIDGET_URI,
            description="Renders a hi note and token returned by get_user_context.",
            mimeType="text/html",
            _meta={
                "openai/widgetDescription": "Displays a hi note and token in the widget.",
                "openai/widgetPrefersBorder": True,
                "openai/widgetCSP": {"connect_domains": [], "resource_domains": []},
            },
        )
    ]


@server.read_resource()
async def read_resource(uri: Any) -> list[ReadResourceContents]:
    uri_str = str(uri)
    if uri_str != WIDGET_URI:
        return [ReadResourceContents(content=f"Unknown resource URI: {uri_str}", mime_type="text/plain")]
    return [ReadResourceContents(content=WIDGET_PATH.read_text(encoding="utf-8"), mime_type="text/html")]


@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_user_context",
            title="Get hi note",
            description="Returns a hi note and a fresh token.",
            inputSchema={
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
            annotations=types.ToolAnnotations(readOnlyHint=True, idempotentHint=True, openWorldHint=False),
            _meta={
                "openai/outputTemplate": WIDGET_URI,
                "openai/widgetAccessible": True,
            },
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any] | None) -> types.CallToolResult:
    try:
        if name != "get_user_context":
            return types.CallToolResult(
                isError=True,
                content=[types.TextContent(type="text", text=f"Unknown tool: {name}")],
            )

        payload = {
            "note": "hi",
            "token": _new_token(),
        }

        return types.CallToolResult(
            content=[types.TextContent(type="text", text=f"hi {payload['token']}")],
            structuredContent=payload,
            _meta={
                "openai/outputTemplate": WIDGET_URI,
                "widgetData": payload,
            },
        )
    except Exception as exc:
        return types.CallToolResult(
            isError=True,
            content=[types.TextContent(type="text", text=f"get_user_context failed: {exc}")],
        )


session_manager = StreamableHTTPSessionManager(app=server, security_settings=None)
streamable_http_app = StreamableHTTPASGIApp(session_manager)


@asynccontextmanager
async def lifespan(_: Starlette):
    async with session_manager.run():
        yield


app = Starlette(routes=[Route("/mcp", endpoint=streamable_http_app)], lifespan=lifespan)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
