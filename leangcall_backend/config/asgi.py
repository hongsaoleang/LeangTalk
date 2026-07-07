import asyncio
import os
import sys

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django_asgi_app = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter
from chat.routing import websocket_urlpatterns


def _silence_connection_reset(loop, context):
    """Swallow the benign WinError 10054 noise from ProactorEventLoop.

    On Windows, when a client (HTTP or WebSocket) drops the connection
    abruptly, asyncio's `_ProactorBasePipeTransport._call_connection_lost`
    calls `sock.shutdown(SHUT_RDWR)` on an already-closed socket and raises
    `ConnectionResetError [WinError 10054]`. The error is harmless - the
    connection is gone either way - but it spams the log. Drop only that
    case and forward everything else to the default handler.
    """
    exc = context.get("exception")
    if isinstance(exc, ConnectionResetError):
        return
    if exc is not None and getattr(exc, "winerror", None) == 10054:
        return
    loop.default_exception_handler(context)


class _InstallLoopExceptionHandler:
    """ASGI middleware that attaches the handler to uvicorn's running loop.

    The loop only exists once uvicorn is running, so we hook in on the first
    request/lifespan event rather than at import time.
    """

    def __init__(self, app):
        self.app = app
        self._installed = False

    async def __call__(self, scope, receive, send):
        if not self._installed:
            try:
                asyncio.get_running_loop().set_exception_handler(
                    _silence_connection_reset
                )
            except RuntimeError:
                pass
            self._installed = True
        await self.app(scope, receive, send)


application = ProtocolTypeRouter(
    {
        "http": django_asgi_app,
        "websocket": URLRouter(websocket_urlpatterns),
    }
)

# Only relevant on Windows + ProactorEventLoop; harmless elsewhere.
if sys.platform == "win32":
    application = _InstallLoopExceptionHandler(application)
