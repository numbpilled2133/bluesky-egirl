# Bluesky Egirl Automation

A fully automated, free-to-run GitHub Actions bot that posts to Bluesky with an "egirl" persona.

## Setup

1.  **Fork or Repo:** Create a new private repository on GitHub and upload these files.
2.  **Get Keys:**
    *   **Bluesky:** Go to Settings > App Passwords > Add App Password. (Do not use your main login password).
    *   **Gemini AI:** Go to [Google AI Studio](https://aistudio.google.com/), create a free API key.
3.  **GitHub Secrets:**
    *   Go to your Repo Settings > Secrets and variables > Actions.
    *   Add `BSKY_HANDLE` (e.g., `user.bsky.social`).
    *   Add `BSKY_PASSWORD` (the app password from step 2).
    *   Add `GEMINI_API_KEY`.
4.  **Activate:**
    *   Go to the "Actions" tab in your repo.
    *   Click "Bluesky Egirl Bot" on the left.
    *   Click "Run workflow" to test it immediately.
    *   It will now run automatically every 4 hours.

## Customization

Edit `bot.py` to change the `SYSTEM_PROMPT` variable. This controls the personality, style, and "vibe" of the bot.

## Safety Note

*   **Rate Limits:** The script is throttled to avoid spamming.
*   **Transparency:** It is recommended to put "bot" somewhere in your bio to avoid bans for impersonation.
