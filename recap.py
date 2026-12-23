import os
from datetime import datetime, timedelta, timezone
import feedparser
from google import genai
import requests

USERNAMES = ["your_letterboxd_user", "hannah_letterboxd_user"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
DISCORD_WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]

cutoff = datetime.now(timezone.utc) - timedelta(days=30)
entries_by_user = {}

for user in USERNAMES:
  feed = feedparser.parse(f"https://letterboxd.com/Maaaple/rss/")
  recent = []
  for entry in feed.entries:
    if hasattr(entry, "published_parsed") and entry.published_parsed:
      pub_dt = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
      if pub_dt >= cutoff:
        recent.append(
            f"- {entry.title} (logged {pub_dt.strftime('%b %d')}):"
            f" {entry.summary[:200]}"
        )
  entries_by_user[user] = "\n".join(recent) if recent else "No movies logged."

raw_log = "\n\n".join(f"**{u}**:\n{log}" for u, log in entries_by_user.items())
client = genai.Client(api_key=GEMINI_API_KEY)
resp = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=(
        "Write a fun, punchy monthly Letterboxd recap for our Discord server."
        " Include total watches per person, highest/lowest rated, any shared"
        " movies, and a playful superlative. Keep it under 1,900"
        f" characters.\n\n{raw_log}"
    ),
)

requests.post(DISCORD_WEBHOOK_URL, json={"content": resp.text})
