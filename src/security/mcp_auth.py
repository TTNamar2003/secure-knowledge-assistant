from contextvars import ContextVar
from src.api.auth import resolve_employee_team
from src.security.audit_logger import log_tool_call

# Stores the authenticated team for the current request.
current_employee_team: ContextVar[str | None] = ContextVar(
    "current_employee_team",
    default=None
)

def set_current_employee_team(team: str):
    return current_employee_team.set(team)

def get_current_employee_team() -> str:
    team = current_employee_team.get()
    if not team:
        raise PermissionError("Unauthorized")
    return team


def reset_current_employee_team(token):
    current_employee_team.reset(token)

class MCPAPIKeyMiddleware:
    """Authenticate every incoming MCP HTTP request."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        api_key_bytes = headers.get(b"x-api-key")

        api_key = (
            api_key_bytes.decode("utf-8").strip()
            if api_key_bytes
            else None
        )

        try:
            employee_team = resolve_employee_team(api_key)

        except ValueError:
            log_tool_call(
                team="unknown",
                tool="mcp_authentication",
                query="missing_api_key" if not api_key else "invalid_api_key",
                outcome="unauthorized"
            )

            body = b'{"detail":"Unauthorized"}'

            await send({
                "type": "http.response.start",
                "status": 401,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode())
                ]
            })

            await send({
                "type": "http.response.body",
                "body": body
            })

            return

        token = set_current_employee_team(employee_team)

        try:
            await self.app(scope, receive, send)
        finally:
            reset_current_employee_team(token)
