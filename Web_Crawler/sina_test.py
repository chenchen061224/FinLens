import requests
from bs4 import BeautifulSoup
import csv
import os

def get_sina_finance_news():
    url = "https://finance.sina.com.cn/"
    headers = {
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36 Edg/142.0.0.0"
    }

    response = requests.get(url, headers=headers)
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.text, 'html.parser')

    news_list = []

    for a in soup.find_all("a"):
        title = a.get_text().strip()
        href = a.get("href")
        if title and href and href.startswith("http") and "finance.sina.com.cn" in href:
            news_list.append((title, href))

    return news_list


if __name__ == "__main__":
    news = get_sina_finance_news()
    for i, (title, link) in enumerate(news[:20], start=1):
        print(f"{i}. {title}\n   {link}")

with open("D:/Waterloo/Activities/projects/FinLens/FinLens/Web_Crawler/data/sina_news.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["title", "link"])
    writer.writerows(news[:50])