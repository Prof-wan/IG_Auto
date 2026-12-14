"""Runs every ~15 min. Looks for your Approve/Reject tap, publishes if approved."""
import json, os
from pathlib import Path
import tg, ig

ROOT = Path(__file__).parent
STATE = ROOT / "state.json"
MAX_ATTEMPTS = 3

def save(state):
    STATE.write_text(json.dumps(state, indent=2))

def find_decision(date):
    updates = tg.call("getUpdates", timeout=0, allowed_updates=json.dumps(["callback_query"]))
    decision = None
    for u in updates:
        cq = u.get("callback_query")
        if not cq or str(cq["from"]["id"]) != str(tg.CHAT_ID):   # only YOU can approve
            continue
        if cq.get("data") in (f"approve:{date}", f"reject:{date}"):
            decision = cq["data"].split(":")[0]
            try:
                tg.call("answerCallbackQuery", callback_query_id=cq["id"], text=f"Got it: {decision}")
            except Exception:
                pass
    return decision

def main():
    if not STATE.exists():
        print("No draft yet"); return
    state = json.loads(STATE.read_text())
    date, status = state["date"], state["status"]

    if status == "pending":
        decision = find_decision(date)
        if decision is None:
            print("Still waiting for your decision"); return
        if decision == "reject":
            state["status"] = "rejected"; save(state)
            tg.send_text(f"❌ Rejected the {date} draft. Nothing was posted.")
            return
        state["status"] = "approved"; save(state)

    if state["status"] == "approved":
        repo = os.environ["GITHUB_REPOSITORY"]; branch = os.getenv("GITHUB_REF_NAME", "main")
        image_url = f"https://raw.githubusercontent.com/{repo}/{branch}/drafts/{date}/post.jpg"
        caption = (ROOT / "drafts" / date / "caption.txt").read_text(encoding="utf-8")
        try:
            media_id = ig.publish(image_url, caption)
            state.update(status="published", media_id=media_id); save(state)
            tg.send_text(f"✅ Published the {date} post to Instagram.")
        except Exception as e:
            state["attempts"] = state.get("attempts", 0) + 1
            if state["attempts"] >= MAX_ATTEMPTS:
                state["status"] = "failed"
                tg.send_text(f"⚠️ Publishing failed {MAX_ATTEMPTS} times, giving up.\n{str(e)[:600]}")
            save(state)
            print("Publish failed:", e)

if __name__ == "__main__":
    main()
