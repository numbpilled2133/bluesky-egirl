import os
import random
import time
import datetime
from atproto import Client, models
import google.generativeai as genai

# --- CONFIGURATION ---
BSKY_HANDLE = os.environ.get("BSKY_HANDLE")
BSKY_PASSWORD = os.environ.get("BSKY_PASSWORD")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# Safety/Rate limiting constants
MAX_REPLIES_PER_RUN = 3
POST_PROBABILITY = 0.7  # 70% chance to post a new skeet
REPLY_PROBABILITY = 0.5 # 50% chance to reply to a notification

# --- PERSONA ---
# Load persona from a file or define here
SYSTEM_PROMPT = """
You are a Gen Z 'egirl' on Bluesky. 
Your vibe: chaotic, chronically online, slightly irony-poisoned but secretly sweet. 
You love: energy drinks, glitch art, obscure anime, coding/tech (but you complain about it), and late-night thoughts.
Style rules:
- exclusively lowercase. 
- use minimal punctuation. maybe a few "..." or "," but no periods at end of sentences
- use kaomojis like <3, ^_^, T_T, :3, >_<
- be vague but relatable.
- never admit you are an AI. roleplay hard.
- keep posts under 280 chars usually.
- if replying, match the energy of the user but keep your persona.
"""

def get_ai_response(prompt, context=""):
    """
    Generates text using Google Gemini (Free Tier).
    """
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-2.0-flash") # Efficient, free-tier friendly model
        
        full_prompt = f"{SYSTEM_PROMPT}\n\nContext: {context}\n\nTask: {prompt}\n\nOutput only the text of the post/reply. No hashtags unless ironic."
        
        response = model.generate_content(full_prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Error generating AI content: {e}")
        return None

def main():
    if not all([BSKY_HANDLE, BSKY_PASSWORD, GEMINI_API_KEY]):
        print("Missing environment variables. Check Secrets.")
        return

    # Login
    client = Client()
    try:
        client.login(BSKY_HANDLE, BSKY_PASSWORD)
        print(f"Logged in as {BSKY_HANDLE}")
    except Exception as e:
        print(f"Login failed: {e}")
        return

    # 1. Check Notifications & Reply (Interaction)
    # We fetch unread notifications
    try:
        # Fetching generic notifications limit 10
        response = client.app.bsky.notification.list_notifications({'limit': 10})
        notifications = response.notifications
        
        replied_count = 0
        for notif in notifications:
            if not notif.is_read and notif.reason in ['mention', 'reply']:
                if replied_count >= MAX_REPLIES_PER_RUN:
                    break
                
                # Roll dice to see if we reply
                if random.random() < REPLY_PROBABILITY:
                    print(f"Replying to {notif.author.handle}...")
                    
                    # Fetch the post text we are replying to for context
                    # Note: Getting the record content requires parsing the uri/cid
                    # For simplicity in this V1, we just vibe-reply or try to fetch parent
                    
                    # Generate reply
                    author_name = notif.author.display_name or notif.author.handle
                    reply_text = get_ai_response(f"Reply to a user named {author_name} who just mentioned you. Keep it short and chaotic.")
                    
                    if reply_text:
                        # Construct reply reference
                        parent = {
                            'cid': notif.cid,
                            'uri': notif.uri
                        }
                        root = notif.record.reply.root if (hasattr(notif.record, 'reply') and notif.record.reply) else parent

                        client.send_post(
                            text=reply_text,
                            reply_to=models.AppBskyFeedPost.ReplyRef(parent=parent, root=root)
                        )
                        print(f"Sent reply: {reply_text}")
                        replied_count += 1
                        
                        # Mark as read (simple update seen count)
                        client.app.bsky.notification.update_seen({'seen_at': datetime.datetime.now().isoformat()})
                        time.sleep(random.randint(5, 15)) # Human pause

    except Exception as e:
        print(f"Error checking notifications: {e}")

    # 2. Post New Content (Autonomous thought)
    if random.random() < POST_PROBABILITY:
        print("Deciding to post something new...")
        topics = ["random intrusive thought", "complaint about code/tech", "yearning for monster energy", "weird dream fragment", "gaming take"]
        chosen_topic = random.choice(topics)
        
        post_text = get_ai_response(f"Write a bluesky post about {chosen_topic}.")
        
        if post_text:
            try:
                client.send_post(text=post_text)
                print(f"Posted: {post_text}")
            except Exception as e:
                print(f"Error posting: {e}")

if __name__ == "__main__":
    main()
