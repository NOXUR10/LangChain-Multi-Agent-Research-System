from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from ddgs import DDGS
from rich.console import Console
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re
import time
from ddgs import DDGS
from ddgs.exceptions import DDGSException

load_dotenv()
console = Console()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def search_with_retry(query: str, attempts: int = 3):
    for attempt in range(attempts):
        try:
            return DDGS(timeout=20).text(query, max_results=5)
        except DDGSException:  # includes timeouts and "no results"
            if attempt < attempts - 1:
                time.sleep(2 * (attempt + 1))
    return []

@tool
def web_search(query : str) -> str:
    """Search the web using DuckDuckGo."""
    results = search_with_retry(query)
    if not results:
        return "Search failed: no results. Do not answer from memory; say the search failed."
    console.print("[bold green]Agent started successfully![/bold green]")
    console.log("Searching for information...")
    # console.print(results)
    out = []
    for r in results:
        out.append(
            f"Title: {r['title']}\nURL: {r['href']}\nContent: {r['body']}\n"
        )
    return "\n----\n".join(out)

@tool
def scrape_url(url: str) -> str:
    """
    Scrape a webpage and extract its readable text using BeautifulSoup.
    """

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
    }

    try:
        # Send a request to the website
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        # Parse the HTML content
        soup = BeautifulSoup(response.text, "html.parser")

        # Extract the page title
        title = soup.title.get_text(strip=True) if soup.title else "No title found"

        # Remove unnecessary HTML elements
        for element in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "noscript"
        ]):
            element.decompose()

        # Extract readable text
        text = soup.get_text(separator=" ", strip=True)

        # Clean up excessive whitespace
        text = re.sub(r"\s+", " ", text)

        return f"Title: {title}\n\nContent:\n{text[:10000]}"

    except requests.exceptions.RequestException as e:
        return f"Error scraping website: {str(e)}"

    except Exception as e:
        return f"Unexpected error: {str(e)}"

