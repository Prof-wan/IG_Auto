"""Send today's draft to Telegram with Approve / Reject buttons."""
import json
from pathlib import Path
import tg

ROOT = Path(__file__).parent
state = json.loads((ROOT / "state.json").read_text())
date = state["date"]
caption = (ROOT / "drafts" / date / "caption.txt").read_text(encoding="utf-8")
msg = tg.send_draft(ROOT / "drafts" / date / "post.jpg", caption, date)
state["message_id"] = msg["message_id"]
(ROOT / "state.json").write_text(json.dumps(state, indent=2))
print("Draft sent to Telegram")
