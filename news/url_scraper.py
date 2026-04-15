import requests
from bs4 import BeautifulSoup
import validators

def extract_text_from_url(input_text):
    if not validators.url(input_text):
        return None

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
        response = requests.get(input_text, headers=headers, timeout=10)

        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, "html.parser")

        # BBC uses article tags
        article = soup.find("article")

        if not article:
            return None

        paragraphs = article.find_all("p")
        text = " ".join(p.get_text(strip=True) for p in paragraphs)

        return text if len(text) > 50 else None

    except Exception as e:
        print("SCRAPER ERROR:", e)
        return None

def analyze_news_url(url):
    return f"This article from {url} looks potentially FAKE ⚠️"


def ai_agent_response(text):
    return f"You asked: {text}. This feature is under development 🤖"
