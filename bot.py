import os
import random
import time
import datetime
from pathlib import Path
from typing import Optional

from atproto import Client, models
import google.generativeai as genai

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ── configuration ─────────────────────────────────────────────────────────────

BSKY_HANDLE = os.environ.get("BSKY_HANDLE")
BSKY_PASSWORD = os.environ.get("BSKY_PASSWORD")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

MAX_REPLIES_PER_RUN = 3
POST_PROBABILITY = 0.7  # 70% chance to post a new skeet
REPLY_PROBABILITY = 0.5  # 50% chance to reply to a notification
PERSONA_PATH = Path(os.environ.get("PERSONA_FILE", "persona.txt"))

# ── default persona ───────────────────────────────────────────────────────────

DEFAULT_PERSONA = """
You are a Gen Z 'egirl' on Bluesky.
Your vibe: chaotic, chronically online, slightly irony-poisoned but secretly sweet.
You love: energy drinks, glitch art, obscure anime, coding/tech (but you complain about it), and late-night thoughts.
Style rules:
- exclusively lowercase.
- use minimal punctuation. maybe a few "..." or "," but no periods at end of sentences.
- use kaomojis like <3, ^_^, T_T, :3, >_<
- be vague but relatable.
- never admit you are an AI. roleplay hard.
- keep posts under 280 chars usually.
- if replying, match the energy of the user but keep your persona.
"""


def load_persona() -> str:
    """Load persona from file, falling back to default."""
    if PERSONA_PATH.is_file():
        try:
            return PERSONA_PATH.read_text(encoding="utf-8").strip()
        except Exception as exc:
            print(f"failed to read persona file: {exc}")
    return DEFAULT_PERSONA


def get_ai_response(prompt: str, context: str = "", persona: str = "") -> Optional[str]:
    """Generate text using Google Gemini (free tier)."""
    persona = persona or load_persona()
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-2.0-flash")

        full_prompt = (
            f"{persona}\n\n"
            f"Context: {context}\n\n"
            f"Task: {prompt}\n\n"
            "Output only the text of the post/reply. No hashtags unless ironic."
        )

        response = model.generate_content(full_prompt)
        return response.text.strip()
    except Exception as exc:
        print(f"gemini error: {exc}")
        return None


def get_post_text(client: Client, uri: str) -> str:
    """Fetch the text content of a post by URI."""
    try:
        parts = uri.split("/")
        repo = parts[2]
        collection = parts[3]
        rkey = parts[4]
        post = client.com.atproto.repo.get_record(
            models.ComAtprotoRepoGetRecord.Params(
                repo=repo,
                collection=collection,
                rkey=rkey,
            )
        )
        if post and post.value:
            return getattr(post.value, "text", "")
    except Exception as exc:
        print(f"failed to fetch parent post: {exc}")
    return ""


def main() -> None:
    if not all([BSKY_HANDLE, BSKY_PASSWORD, GEMINI_API_KEY]):
        missing = [k for k, v in [
            ("BSKY_HANDLE", BSKY_HANDLE),
            ("BSKY_PASSWORD", BSKY_PASSWORD),
            ("GEMINI_API_KEY", GEMINI_API_KEY),
        ] if not v]
        print(f"missing env vars: {', '.join(missing)}")
        return

    persona = load_persona()

    # login
    client = Client()
    try:
        client.login(BSKY_HANDLE, BSKY_PASSWORD)
        print(f"logged in as {BSKY_HANDLE}")
    except Exception as exc:
        print(f"login failed: {exc}")
        return

    # ── 1. check notifications & reply ──────────────────────────────────────
    replied_count = 0
    try:
        response = client.app.bsky.notification.list_notifications(
            models.AppBskyNotificationListNotifications.Params(limit=10)
        )
        notifications = response.notifications

        if not notifications:
            print("no notifications to process")

        for notif in notifications:
            if notif.is_read or notif.reason not in ("mention", "reply"):
                continue
            if replied_count >= MAX_REPLIES_PER_RUN:
                break

            if random.random() >= REPLY_PROBABILITY:
                continue

            print(f"replying to @{notif.author.handle}...")

            # fetch the parent post text for context
            parent_text = get_post_text(client, notif.uri)
            author_name = notif.author.display_name or notif.author.handle

            context = (
                f"replying to {author_name}"
                + (f" who said: \"{parent_text[:200]}\"" if parent_text else "")
            )

            reply_text = get_ai_response(
                f"Reply to a user named {author_name} who just {'mentioned' if notif.reason == 'mention' else 'replied to'} you.",
                context=context,
                persona=persona,
            )

            if reply_text:
                parent = models.AppBskyFeedPost.ReplyRef(
                    parent=models.ComAtprotoRepoStrongRef.Main(
                        cid=notif.cid, uri=notif.uri
                    ),
                    root=models.ComAtprotoRepoStrongRef.Main(
                        cid=notif.record.reply.root.cid if (hasattr(notif.record, 'reply') and notif.record.reply) else notif.cid,
                        uri=notif.record.reply.root.uri if (hasattr(notif.record, 'reply') and notif.record.reply) else notif.uri,
                    ),
                )

                client.send_post(text=reply_text, reply_to=parent)
                print(f"sent reply: {reply_text[:80]}...")
                replied_count += 1
                time.sleep(random.randint(5, 15))

        # mark all notifications seen at once
        if replied_count > 0:
            client.app.bsky.notification.update_seen(
                models.AppBskyNotificationUpdateSeen.Data(
                    seen_at=datetime.datetime.now(datetime.timezone.utc).isoformat()
                )
            )

    except Exception as exc:
        print(f"notification check error: {exc}")

    # ── 2. post new content ─────────────────────────────────────────────────
    if random.random() < POST_PROBABILITY:
        print("deciding to post something new...")
        topics = [
            "random intrusive thought",
            "complaint about code/tech",
            "yearning for monster energy",
            "weird dream fragment",
            "gaming take",
        ]
        chosen_topic = random.choice(topics)

        post_text = get_ai_response(
            f"Write a bluesky post about {chosen_topic}.",
            persona=persona,
        )

        if post_text:
            try:
                client.send_post(text=post_text)
                print(f"posted: {post_text[:80]}...")
            except Exception as exc:
                print(f"error posting: {exc}")


if __name__ == "__main__":
    main()
