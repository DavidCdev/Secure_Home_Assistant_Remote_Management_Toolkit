"""Health and status reporting for entities managed by Home Assistant."""
import aiohttp
import logging

logger = logging.getLogger(__name__)


async def get_entities(instance, domains=None):
    url = instance.host.rstrip("/") + "/api/states"
    headers = {"Authorization": f"Bearer {instance.token}"}
    async with aiohttp.ClientSession() as sess:
        async with sess.get(url, headers=headers, ssl=instance.verify_tls) as resp:
            if resp.status != 200:
                text = await resp.text()
                logger.warning("Failed to fetch states: %s %s", resp.status, text)
                return []
            states = await resp.json()
            if domains:
                return [s for s in states if s.get("entity_id", "").split(".")[0] in domains]
            return states


async def get_camera_status(instance):
    cams = await get_entities(instance, domains=["camera"])
    result = []
    for c in cams:
        r = {"entity_id": c.get("entity_id"), "state": c.get("state"), "attributes": c.get("attributes", {})}
        # If camera provides a still image URL, try to fetch it
        img = r['attributes'].get('entity_picture_local') or r['attributes'].get('entity_picture')
        r['image_ok'] = False
        if img:
            # Best-effort fetch; some HA setups require relative path handling
            url = instance.host.rstrip("/") + img if img.startswith("/") else img
            try:
                async with aiohttp.ClientSession() as sess:
                    async with sess.get(url, headers={"Authorization": f"Bearer {instance.token}"}, ssl=instance.verify_tls, timeout=5) as resp:
                        r['image_ok'] = resp.status == 200
            except Exception:
                r['image_ok'] = False
        result.append(r)
    return result

