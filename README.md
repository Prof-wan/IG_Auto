# Dark Poetry Bot (generate -> Telegram approval -> Instagram)

Daily flow
1. 09:00 Bangladesh time: Gemini writes a poem, Pillow draws the card, draft is sent to your Telegram.
2. You tap Approve or Reject.
3. Every ~15 min a second job checks for your tap. Approve -> posted to Instagram. Reject -> nothing.

IMPORTANT: the repo must be PUBLIC (Instagram downloads the image from the repo's raw URL).
Secrets stay private; only poems and images are public.

Secrets (Settings -> Secrets and variables -> Actions -> Secrets)
  GEMINI_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, IG_USER_ID, IG_ACCESS_TOKEN
Variables
  IG_HANDLE  (e.g. @darkverses)
Optional variables: IG_AI_LABEL=false (skip AI label), IG_API_VERSION, GEMINI_MODEL

Test order
  1. Run "Daily draft" manually -> draft arrives in Telegram.
  2. Tap Approve -> run "Check approval" manually (or wait 15 min) -> post goes live.
