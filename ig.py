"""Publish one image to Instagram (Instagram API with Instagram Login)."""
import os, time, requests

IG_USER_ID = os.getenv("IG_USER_ID", "")
IG_TOKEN = os.getenv("IG_ACCESS_TOKEN", "")
VERSION = os.getenv("IG_API_VERSION", "v23.0")
AI_LABEL = os.getenv("IG_AI_LABEL", "true")   # set to "false" to skip the AI-generated label
BASE = f"https://graph.instagram.com/{VERSION}"
HEAD = {"Authorization": f"Bearer {IG_TOKEN}"}

def _check(r):
    if not r.ok:
        raise RuntimeError(f"Instagram API error {r.status_code}: {r.text}")
    return r.json()

def publish(image_url, caption):
    payload = {"image_url": image_url, "caption": caption}
    if AI_LABEL == "true":
        payload["is_ai_generated"] = "true"
    container = _check(requests.post(f"{BASE}/{IG_USER_ID}/media",
                                     data=payload, headers=HEAD, timeout=60))["id"]
    for _ in range(12):                      # wait up to ~60s for processing
        status = _check(requests.get(f"{BASE}/{container}",
                        params={"fields": "status_code"}, headers=HEAD, timeout=30))
        code = status.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Container status: {code}")
        time.sleep(5)
    return _check(requests.post(f"{BASE}/{IG_USER_ID}/media_publish",
                                data={"creation_id": container},
                                headers=HEAD, timeout=60))["id"]
