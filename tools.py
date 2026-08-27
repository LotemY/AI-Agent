import os
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def search_web(query: str) -> str:
    results = tavily.search(query=query, max_results=5)
    output = ""
    for r in results["results"]:
        output += f"Title: {r['title']}\nURL: {r['url']}\nSummary: {r['content']}\n\n"
    return output


def read_page(url: str) -> str:
    response = requests.get(url, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")
    
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    
    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)[:5000]


def write_report(content: str, filename: str = "report.md") -> str:
    with open(filename, "w") as f:
        f.write(content)
    return f"Report saved to {filename}"
