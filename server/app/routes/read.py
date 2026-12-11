import re
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from server.app.routes.auth import get_session
from tools import scrape_webpage

router = APIRouter(prefix="/api")


class ReadRequest(BaseModel):
    token: str = Field(min_length=1, max_length=100)
    search_results: str = Field(min_length=1, max_length=30000)

    @field_validator("token", "search_results")
    @classmethod
    def validate_fields(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value


@router.post("/read")
def read(req: ReadRequest):

    session = get_session(req.token)

    # extract URLs from search results
    urls = re.findall(
        r"Source URL:\s*(https?://\S+)",
        req.search_results,
    )

    # allow only URLs returned by this user's search
    allowed_urls = set(session.get("search_urls", []))

    urls = list(dict.fromkeys(url for url in urls if url in allowed_urls))[:5]

    if not urls:
        raise HTTPException(400, "No valid source URLs found. Please search first.")

    pages = []

    # extract webpage content
    for url in urls:
        try:
            content = scrape_webpage.invoke({"url": url})

            if (
                isinstance(content, str)
                and content.strip()
                and not content.startswith("Unable to extract")
            ):
                pages.append(
                    f"Source URL: {url}\n\n" f"Extracted Content:\n{content[:12000]}"
                )

        except Exception:
            continue

    if not pages:
        raise HTTPException(502, "Unable to extract content from the sources.")

    scraped_content = ("\n\n========== SOURCE BREAK ==========\n\n").join(pages)

    return {
        "scraped_content": scraped_content,
        "total_pages": len(pages),
    }
