import os
from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
from dotenv import load_dotenv
from rich import print

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


# Fetch realtime data
@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information
    on a topic. Returns titles, URLs, and snippets.
    """

    results = tavily.search(query=query, max_results=5)

    out = []

    for result in results["results"]:
        out.append(
            f" Title: {result['title']} \n URL: {result['url']} \n Snippet: {result['content'][:300]}"
        )

    return "\n----------\n".join(out)

result = web_search.invoke({"query": "How far are we from AGI?"})
print(result)