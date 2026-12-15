"""
Phase 1 + 2: write an original dark & moody poem with Gemini,
render it as a 1080x1350 Instagram image with Pillow.

Run:   GEMINI_API_KEY=xxx python generate_post.py
Test:  python generate_post.py          (no key -> uses a built-in sample poem)
"""
import json, os, random, datetime, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).parent
FONT_REG = ROOT / "fonts" / "IMFeENrm28P.ttf"
FONT_ITA = ROOT / "fonts" / "IMFeENit28P.ttf"
HISTORY = ROOT / "history.json"
HANDLE = os.getenv("IG_HANDLE", "@yourhandle")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

W, H = 1080, 1350

THEMES = [
    "midnight and insomnia", "grief that learned to be quiet", "ruins and ash",
    "the sea at night", "a house with the lights off", "fading memory",
    "shadows that follow", "winter that never ends", "letting go of someone",
    "the weight of silence", "ghosts of old versions of yourself", "storms inside",
    "moonlight and loneliness", "a cold dawn", "scars as maps",
    "burning bridges", "the hollow hours before sunrise", "roots in dark soil",
]

SAMPLE = {
    "title": "Night Shift",
    "poem": ("The moon keeps count of all I've lost,\n"
             "a quiet ledger, silver-lined.\n"
             "I learned to carry every frost\n"
             "and call the darkness mine."),
    "caption": "Some nights keep a ledger. 🌑",
    "hashtags": ["#poetry", "#darkpoetry", "#poetrycommunity", "#poem", "#moodypoetry"],
}


# ---------- 1. WRITE ----------
def load_history():
    return json.loads(HISTORY.read_text()) if HISTORY.exists() else []

def write_poem(history):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        print("No GEMINI_API_KEY found -> using sample poem")
        return SAMPLE
    from google import genai
    client = genai.Client(api_key=key)
    theme = random.choice(THEMES)
    recent = "\n".join(f"- {h['first_line']}" for h in history[-20:]) or "(none yet)"
    prompt = f"""You are a poet for a dark, moody Instagram poetry account.
Write ONE original poem of 4 to 8 lines about: {theme}.

Rules:
- Fully original. Do not quote or imitate any specific existing poem or poet.
- Dark, atmospheric, emotional; concrete imagery over cliches.
- Each line under 50 characters so it fits an image.
- Do not start with any of these recent first lines:
{recent}

Return ONLY JSON with keys:
"title" (2-4 words), "poem" (lines separated by \\n),
"caption" (one short line, may include one emoji),
"hashtags" (list of 8 relevant hashtags starting with #)."""
    resp = client.models.generate_content(
        model=MODEL, contents=prompt,
        config={"response_mime_type": "application/json", "temperature": 1.0},
    )
    data = json.loads(resp.text)
    lines = [l for l in data["poem"].split("\n") if l.strip()]
    if not 4 <= len(lines) <= 8:
        raise ValueError(f"Poem has {len(lines)} lines, expected 4-8")
    data["poem"] = "\n".join(lines)
    return data


# ---------- 2. DESIGN ----------
def make_background():
    """Dark gradient + soft glow + vignette + film grain."""
    img = Image.new("RGB", (W, H))
    px = img.load()
    top, bottom = (14, 14, 20), (30, 22, 34)
    for y in range(H):
        t = y / H
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = c
    # faint moon-like glow
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W*0.55, H*0.06, W*0.95, H*0.06 + W*0.40), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(Image.new("RGB", (W, H), (120, 110, 150)), img, glow)
    # vignette
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse((-W*0.25, -H*0.2, W*1.25, H*1.2), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    img = Image.composite(img, Image.new("RGB", (W, H), (4, 4, 8)), vig)
    # grain
    noise = Image.effect_noise((W, H), 22).convert("RGB")
    return Image.blend(img, noise, 0.04)

def fit_font(lines, max_w, max_h):
    for size in range(64, 28, -2):
        font = ImageFont.truetype(str(FONT_REG), size)
        lh = int(size * 1.55)
        widest = max(font.getlength(l) for l in lines)
        if widest <= max_w and lh * len(lines) <= max_h:
            return font, lh
    return ImageFont.truetype(str(FONT_REG), 28), 44

def render(data, out_path):
    img = make_background()
    d = ImageDraw.Draw(img)
    lines = data["poem"].split("\n")
    font, lh = fit_font(lines, W - 220, 700)

    title_font = ImageFont.truetype(str(FONT_ITA), 40)
    small = ImageFont.truetype(str(FONT_ITA), 30)

    block_h = lh * len(lines)
    y = (H - block_h) // 2 + 20
    # title
    t = data["title"].lower()
    d.text((W/2, y - 110), t, font=title_font, fill=(150, 140, 175), anchor="mm")
    d.line((W/2 - 40, y - 70, W/2 + 40, y - 70), fill=(110, 100, 135), width=2)
    # poem
    for line in lines:
        d.text((W/2, y), line, font=font, fill=(232, 228, 238), anchor="lm" if False else "mt")
        y += lh
    # handle
    d.text((W/2, H - 90), HANDLE, font=small, fill=(120, 112, 140), anchor="mm")
    img.save(out_path, "JPEG", quality=95)  # Instagram publishing wants JPEG


# ---------- RUN ----------
def main():
    history = load_history()
    data = write_poem(history)
    today = datetime.date.today().isoformat()
    out = ROOT / "drafts" / today
    out.mkdir(parents=True, exist_ok=True)
    render(data, out / "post.jpg")
    caption = f"{data['caption']}\n\n.\n.\n{' '.join(data['hashtags'])}"
    (out / "caption.txt").write_text(caption, encoding="utf-8")
    (out / "post.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    (ROOT / "state.json").write_text(json.dumps({"date": today, "status": "pending", "attempts": 0, "message_id": None}, indent=2))
    history.append({"date": today, "first_line": data["poem"].split("\n")[0], "title": data["title"]})
    HISTORY.write_text(json.dumps(history, indent=2), encoding="utf-8")
    print(f"Saved -> {out}")

if __name__ == "__main__":
    main()
