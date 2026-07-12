import requests
from config import config

def web_search(query: str, max_results: int = 3) -> str:
    """Performs a web search using a free API (DuckDuckGo or Tavily if configured)."""
    # For a purely free solution without keys, DuckDuckGo is often used.
    # We will simulate or use a simple requests approach if DuckDuckGo isn't installed.
    # Since tavily is in requirements, let's use it if available, else simple fallback.
    
    try:
        from langchain_community.tools.tavily_search import TavilySearchResults
        if config.tavily_api_key:
            tool = TavilySearchResults(max_results=max_results)
            results = tool.invoke({"query": query})
            return str(results)
    except ImportError:
        pass

    # Simple fallback using Wikipedia for completely free non-key search
    try:
        url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={query}&utf8=&format=json"
        response = requests.get(url)
        data = response.json()
        results = []
        for item in data['query']['search'][:max_results]:
            results.append(f"Title: {item['title']}\nSnippet: {item['snippet']}")
        return "\n\n".join(results)
    except Exception as e:
        return f"Search failed: {str(e)}"
