"""Simple agent that maintains a persistent WebSocket to a relay and proxies local Home Assistant API requests."""
import asyncio
import json
import time
import aiohttp
import websockets
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class Agent:
    def __init__(self, instance_config, relay_url: str, relay_token: str):
        self.instance = instance_config
        self.relay_url = relay_url
        self.relay_token = relay_token
        self.ws = None
        self._stop = False

    async def _proxy_request(self, data: dict):
        """Proxy an HTTP request to the local Home Assistant instance."""
        async with aiohttp.ClientSession() as sess:
            headers = {"Authorization": f"Bearer {self.instance.token}", "Content-Type": "application/json"}
            method = data.get("method", "GET").upper()
            path = data.get("path", "/api/")
            url = self.instance.host.rstrip("/") + path
            logger.debug("Proxying %s %s to %s", method, path, url)
            async with sess.request(method, url, headers=headers, json=data.get("json"), ssl=self.instance.verify_tls) as resp:
                text = await resp.text()
                return {"status": resp.status, "text": text}

    async def handle_message(self, msg: str):
        try:
            payload = json.loads(msg)
        except Exception:
            logger.exception("Failed to parse message")
            return
        if payload.get("type") == "proxy_request":
            resp = await self._proxy_request(payload.get("request", {}))
            await self.ws.send(json.dumps({"type": "proxy_response", "id": payload.get("id"), "response": resp}))
        elif payload.get("type") == "ping":
            await self.ws.send(json.dumps({"type": "pong", "ts": time.time()}))

    async def connect(self):
        headers = [("Authorization", f"Bearer {self.relay_token}")]
        while not self._stop:
            try:
                logger.info("Connecting to relay %s", self.relay_url)
                async with websockets.connect(self.relay_url, extra_headers=headers) as ws:
                    self.ws = ws
                    await ws.send(json.dumps({"type": "register", "instance": self.instance.name}))
                    async for message in ws:
                        await self.handle_message(message)
            except Exception:
                logger.exception("Connection to relay failed, retrying in 5s")
                await asyncio.sleep(5)

    def stop(self):
        self._stop = True

