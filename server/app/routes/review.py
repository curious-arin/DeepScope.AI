from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from server.app.routes.auth import get_session, run_chain
from agents import critic_prompt

router = APIRouter(prefix="/api")


class ReviewRequest(BaseModel):
    token: str = Field(min_length=1, max_length=100)
    topic: str = Field(min_length=1, max_length=1000)
    report: str = Field(min_length=1, max_length=60000)

    @field_validator("token", "topic", "report")
    @classmethod
    def validate_fields(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value


@router.post("/review")
def review(req: ReviewRequest):
    session = get_session(req.token)

    try:
        feedback = run_chain(
            critic_prompt,
            session,
            {
                "topic": req.topic,
                "report": req.report,
            },
        )
    except Exception:
        raise HTTPException(status_code=502, detail="Report review failed. Please try again.")

    return {"feedback": feedback, "message": "Report reviewed successfully."}
