"""Sends /mcp to the MCP server and everything else to Django. Checks the bearer token first."""
import json

from asgiref.sync import sync_to_async
from mcp.server.transport_security import TransportSecuritySettings

from .server import db_call, mcp, user_from_authorization

# We authenticate with bearer tokens (not cookies), so DNS-rebinding protection is not needed
# and would block our real hostname once deployed.
mcp_app = mcp.streamable_http_app(
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
)


async def _send_401(send):
    body = json.dumps({"error": "unauthorized", "message": "Send 'Authorization: Bearer <token>'."}).encode()
    await send({"type": "http.response.start", "status": 401, "headers": [
        (b"content-type", b"application/json"),
        (b"www-authenticate", b'Bearer realm="twiggy"'),
        (b"content-length", str(len(body)).encode()),
    ]})
    await send({"type": "http.response.body", "body": body})


def build_application(django_app):
    async def application(scope, receive, send):
        if scope["type"] == "lifespan":
            await mcp_app(scope, receive, send)       # starts the MCP session manager
        elif scope["type"] == "http" and scope["path"] in ("/mcp", "/mcp/"):
            headers = dict(scope["headers"])
            auth = headers.get(b"authorization", b"").decode()
            if await sync_to_async(db_call)(user_from_authorization, auth) is None:
                await _send_401(send)
            else:
                await mcp_app(scope, receive, send)
        else:
            await django_app(scope, receive, send)

    return application