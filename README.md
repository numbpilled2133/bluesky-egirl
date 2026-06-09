# Bluesky Egirl Automation

A fully automated, free-to-run GitHub Actions bot that posts to Bluesky with an "egirl" persona.

## Setup

### Local

1.  Copy `.env.example` to `.env` and fill in your credentials.
2.  Optionally edit `persona.txt` to change the bot's voice.
3.  Run: `pip install -r requirements.txt && python bot.py`

### GitHub Actions

1.  Fork or create a private repo and upload these files.
2.  **Get Keys:**
    *   **Bluesky:** Settings > App Passwords > Add App Password.
    *   **Gemini AI:** [Google AI Studio](https://aistudio.google.com/) → free API key.
3.  **GitHub Secrets:** (Settings > Secrets and variables > Actions)
    *   `BSKY_HANDLE` (e.g., `user.bsky.social`)
    *   `BSKY_PASSWORD` (app password from step 2)
    *   `GEMINI_API_KEY`
4.  **Activate:** Actions tab → "Bluesky Egirl Bot" → "Run workflow" to test.
    Runs automatically every 4 hours.

## Customization

Edit `persona.txt` to change the bot's personality. The file is read on every run, so no code changes needed.

## What's Improved

- **Real reply context** — fetches the actual post being replied to, so replies are relevant, not generic.
- **`.env` support** — run locally with a simple `.env` file instead of setting env vars manually.
- **External persona file** — `persona.txt` is loaded at runtime. No need to edit `bot.py`.
- **Type hints** — full type annotations for readability and IDE support.
- **Proper AT Protocol models** — uses `models.*` objects instead of raw dicts.
- **Single `update_seen` call** — marks all notifications read at once instead of per-reply.
- **Graceful error handling** — individual failures don't crash the whole run.

## Safety Note

*   **Rate Limits:** The script is throttled to avoid spamming.
*   **Transparency:** It is recommended to put "bot" somewhere in your bio to avoid bans for impersonation.
