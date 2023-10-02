"""Minimal WebSocket relay for agents and admin clients.
This is intentionally small and meant to be run behind TLS and protected by tokens.
"""
import asyncio
import json
import logging
from aiohttp import web
import websockets

logger = logging.getLogger(__name__)

AGENTS = {}


async def ws_handler(request):
    # Very small auth using header token
    token = request.headers.get("Authorization")
    if not token or token != f"Bearer {request.app['token']}":
        return web.Response(status=401, text="Unauthorized")

    ws = web.WebSocketResponse()
    await ws.prepare(request)
    addr = request.remote
    logger.info("New client connected %s", addr)

    async for msg in ws:
        if msg.type == web.WSMsgType.TEXT:
            try:
                data = json.loads(msg.data)
            except Exception:
                logger.exception("Invalid JSON")
                continue
            if data.get("type") == "register":
                name = data.get("instance")
                AGENTS[name] = ws
                logger.info("Registered agent %s", name)
                await ws.send_json({"type": "registered", "name": name})
    return ws


async def start_relay(host: str = "0.0.0.0", port: int = 8443, token: str = "REPLACE"):
    app = web.Application()
    app['token'] = token
    app.router.add_get('/ws', ws_handler)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host, port)
    await site.start()
    logger.info("Relay listening on %s:%s", host, port)
    while True:
        await asyncio.sleep(3600)
