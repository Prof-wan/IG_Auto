# Dark Poetry Bot — Phase 1 + 2

Writes an original dark & moody poem (Gemini) and renders a 1080x1350 image (Pillow).

## Run on GitHub (no computer needed)
1. Create a new GitHub repo and upload all files in this folder (keep the `fonts/` folder).
2. Repo -> Settings -> Secrets and variables -> Actions -> New secret:
   - Name: GEMINI_API_KEY   Value: your key from aistudio.google.com
3. (Optional) Add a repo *variable* IG_HANDLE with your handle, e.g. @darkverses
4. Actions tab -> "Generate post" -> Run workflow.
5. When it finishes, open the run -> Artifacts -> download "post". You get post.png + caption.txt.

## Run locally
pip install -r requirements.txt
GEMINI_API_KEY=xxx IG_HANDLE=@you python generate_post.py
