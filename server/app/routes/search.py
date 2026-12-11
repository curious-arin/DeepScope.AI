from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator
from tavily import TavilyClient

from server.app.routes.auth import get_session

router = APIRouter(prefix="/api")


class SearchRequest(BaseModel):
    token: str = Field(min_length=1, max_length=100)
    topic: str = Field(min_length=1, max_length=1000)

    @field_validator("token", "topic")
    @classmethod
    def validate_fields(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value


@router.post("/search")
def search(req: SearchRequest):

    # Authenticate user
    session = get_session(req.token)

    try:
        results = (
            TavilyClient(api_key=session["tavily_key"])
            .search(
                req.topic,
                max_results=5,
            )
            .get("results", [])
        )

    except Exception:
        raise HTTPException(502, "Web search failed. Please try again.")

    if not results:
        raise HTTPException(404, "No research sources found.")

    # Save source URLs for the authenticated session
    session["search_urls"] = [r["url"] for r in results if r.get("url")]

    search_results = "\n\n----------\n\n".join(
        f"Title: {r.get('title', '')}\n"
        f"Source URL: {r['url']}\n"
        f"Content Snippet: {r.get('content', '')[:500]}"
        for r in results
        if r.get("url")
    )

    return {
        "search_results": search_results,
        "total_results": len(session["search_urls"]),
    }
