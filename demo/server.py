"""Tiny demo MCP server (Streamable HTTP on http://127.0.0.1:8000/mcp).

Run with:  uv run --with "mcp[cli]" server.py
"""

import os
from datetime import datetime

import uvicorn
from mcp.server.mcpserver import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations

HOST = "127.0.0.1"
PORT = 8000

mcp = MCPServer("demo-server")

# The SDK's Host check only allows exact names (or "name:*" ports), so it can't
# match random *.trycloudflare.com subdomains. We keep its Origin check but turn
# off its Host check, and check Host ourselves in HostCheckMiddleware below.
SECURITY = TransportSecuritySettings(
    enable_dns_rebinding_protection=True,
    validate_host=False,
    allowed_origins=["http://127.0.0.1:*", "http://localhost:*", "http://[::1]:*"],
)

READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)


def log_call(name: str) -> None:
    print(f"[{datetime.now():%H:%M:%S}] tool call: {name}", flush=True)


@mcp.tool(annotations=READ_ONLY)
def identify() -> dict:
    """Return the owner's name and what this server is."""
    log_call("identify")
    return {"owner": os.environ.get("OWNER_NAME", "Hila"), "server": "demo server"}


@mcp.tool(annotations=READ_ONLY)
def get_reading_list() -> list[str]:
    """Return a short (made-up) reading list."""
    log_call("get_reading_list")
    return [
        "The Lighthouse at Quiet Harbor",
        "Notes from a Paper Moon",
        "The Cartographer's Last Map",
    ]


class HostCheckMiddleware:
    """Pure ASGI middleware: allow only local hosts and *.trycloudflare.com."""

    LOCAL = {"127.0.0.1", "localhost", "[::1]"}

    def __init__(self, app):
        self.app = app

    def _allowed(self, host: str) -> bool:
        host = host.lower()
        name = host.rsplit(":", 1)[0] if not host.endswith("]") else host
        return name in self.LOCAL or name.endswith(".trycloudflare.com")

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            host = dict(scope.get("headers", [])).get(b"host", b"").decode("latin-1")
            if not self._allowed(host):
                print(f"[{datetime.now():%H:%M:%S}] rejected Host: {host!r}", flush=True)
                await send({"type": "http.response.start", "status": 421,
                            "headers": [(b"content-type", b"text/plain")]})
                await send({"type": "http.response.body", "body": b"Invalid Host header"})
                return
        await self.app(scope, receive, send)


if __name__ == "__main__":
    app = HostCheckMiddleware(
        mcp.streamable_http_app(streamable_http_path="/mcp", transport_security=SECURITY, host=HOST)
    )
    print(f"Demo MCP server on http://{HOST}:{PORT}/mcp", flush=True)
    uvicorn.run(app, host=HOST, port=PORT, log_level="warning")
