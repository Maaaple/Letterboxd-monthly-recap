import os
from datetime import datetime, timedelta, timezone
import feedparser
from google import genai
import requests

USERNAMES = ["Maaaple", "hanxelizabeth"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
DISCORD_WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]

cutoff = datetime.now(timezone.utc) - timedelta(days=30)
entries_by_user = {}

for user in USERNAMES:
  feed = feedparser.parse(f"https://letterboxd.com/{user}/rss/")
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

today_str = datetime.now(timezone.utc).strftime("%B %Y")
raw_log = "\n\n".join(f"**{u}**:\n{log}" for u, log in entries_by_user.items())
client = genai.Client(api_key=GEMINI_API_KEY)
resp = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=(
        f"Today is {today_str}. Write a fun, punchy monthly Letterboxd recap "
        "for our Discord server. Include:\n"
        "- Total watches per person\n"
        "- Highest and lowest rated films\n"
        "- A 'Best Quotes / Review Highlights' section pulling short, funny, "
        "or memorable direct quotes from our actual reviews\n"
        "- One playful superlative\n"
        "Keep it under 1,900 characters so it fits in one Discord message.\n\n"
        f"{raw_log}"
    ),
)

requests.post(DISCORD_WEBHOOK_URL, json={"content": resp.text})
