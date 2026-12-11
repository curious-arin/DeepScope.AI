from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from server.app.routes.auth import get_session, run_chain
from agents import writer_prompt

router = APIRouter(prefix="/api")


class WriteRequest(BaseModel):
    token: str = Field(min_length=1, max_length=100)
    topic: str = Field(min_length=1, max_length=1000)
    search_results: str = Field(default="", max_length=30000)
    scraped_content: str = Field(default="", max_length=60000)

    @field_validator("token", "topic")
    @classmethod
    def validate_fields(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value


@router.post("/write")
def write(req: WriteRequest):

    # Authenticate user
    session = get_session(req.token)

    # Check research material
    if not req.search_results.strip() and not req.scraped_content.strip():
        raise HTTPException(
            400, "Research material is required. Please search or read sources first."
        )

    # Combine research material
    research = (
        f"Search Results:\n{req.search_results}\n\n"
        f"Scraped Content:\n{req.scraped_content}"
    )

    # Generate research report
    try:
        report = run_chain(
            writer_prompt,
            session,
            {
                "topic": req.topic,
                "research": research,
            },
        )

    except Exception:
        raise HTTPException(502, "Report generation failed. Please try again.")

    return {"report": report, "message": "Research report generated successfully."}
