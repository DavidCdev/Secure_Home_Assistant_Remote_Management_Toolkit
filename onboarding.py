"""Helpers to automate device onboarding using Home Assistant service calls."""
import aiohttp
import logging

logger = logging.getLogger(__name__)


async def permit_zigbee_join(instance):
    """Call the ZHA permit join service on the Home Assistant instance."""
    url = instance.host.rstrip("/") + "/api/services/zha/permit"
    headers = {"Authorization": f"Bearer {instance.token}", "Content-Type": "application/json"}
    async with aiohttp.ClientSession() as sess:
        async with sess.post(url, headers=headers, json={}) as resp:
            text = await resp.text()
            logger.info("permit_zigbee_join: %s %s", resp.status, text)
            return resp.status == 200


async def start_zwave_inclusion(instance):
    """Trigger Z-Wave inclusion via Z-Wave JS service if available."""
    url = instance.host.rstrip("/") + "/api/services/zwave_js/add_node"
    headers = {"Authorization": f"Bearer {instance.token}", "Content-Type": "application/json"}
    async with aiohttp.ClientSession() as sess:
        async with sess.post(url, headers=headers, json={}) as resp:
            text = await resp.text()
            logger.info("start_zwave_inclusion: %s %s", resp.status, text)
            return resp.status == 200

