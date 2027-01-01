
import os
import re
import html
import hashlib
import requests
import feedparser
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

BOT_TOKEN = os.environ["EITAA_TOKEN"]
CHANNEL_ID = os.environ["EITAA_CHANNEL"]

SOURCES = {
    "ایرنا": "https://www.irna.ir/rss",
    "ایسنا": "https://www.isna.ir/rss",
    "مهر": "https://www.mehrnews.com/rss",
    "تسنیم": "https://www.tasnimnews.com/fa/rss/feed/0/7/0"
}

FOOTER = """
━━━━━━━━━━━━━━
📌 دفتر پیشخوان مهندس فیضی
📰 تازه‌ترین اخبار و اطلاعیه‌های مهم
🔹 اطلاع‌رسانی سریع، دقیق و به‌روز

📣 با ارسال لینک زیر ما را به دوستانتان معرفی کنید:
https://eitaa.com/feyzi65
"""

def clean(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = html.unescape(text)
    return " ".join(text.split())

def collect_news():
    news = []
    seen = set()

    for source, url in SOURCES.items():
        try:
            feed = feedparser.parse(url)

            for item in feed.entries[:15]:
                title = clean(item.get("title", ""))
                summary = clean(item.get("summary", ""))

                if len(title) < 10:
                    continue

                key = hashlib.md5(title.lower().encode()).hexdigest()

                if key in seen:
                    continue

                seen.add(key)
                news.append((source, title, summary))

        except Exception as error:
            print(source, error)

    return news

def send_message(message):
    url = f"https://eitaayar.ir/api/{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        data={
            "chat_id": CHANNEL_ID,
            "text": message
        },
        timeout=30
    )

    response.raise_for_status()
    return response.json()

def main():
    news = collect_news()

    if not news:
        print("خبر جدیدی دریافت نشد.")
        return

    message = "📰 گزیده تازه‌ترین اخبار\n"
    message += "📅 " + datetime.now().strftime("%Y/%m/%d") + "\n"
    message += "━━━━━━━━━━━━━━\n\n"

    for index, (source, title, summary) in enumerate(news[:20], 1):
        message += f"{index}. {title}\n"
        if summary:
            message += summary[:350] + "\n"
        message += f"🔹 منبع: {source}\n\n"

    message += FOOTER

    send_message(message)
    print("اخبار با موفقیت ارسال شدند.")

if __name__ == "__main__":
    main()
