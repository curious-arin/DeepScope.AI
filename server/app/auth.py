import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from tavily import TavilyClient

from agents import critic_prompt

router = APIRouter(prefix="/api")
sessions = {}


class LoginRequest(BaseModel):
    xai_api_key: str = Field(min_length=1)
    tavily_api_key: str = Field(min_length=1)
    model: str = Field(default="openai/gpt-oss-120b", min_length=1)


class StepRequest(BaseModel):
    token: str = Field(min_length=1)
    topic: str = Field(default="", max_length=1000)
    search_results: str = Field(default="", max_length=30000)
    scraped_content: str = Field(default="", max_length=60000)
    report: str = Field(default="", max_length=60000)


def get_session(token: str):
    if token not in sessions:
        raise HTTPException(401, "Session expired. Please connect again.")
    return sessions[token]


def run_chain(prompt, session, inputs):
    llm = ChatGroq(
        model=session["model"],
        api_key=session["groq_key"],
        temperature=0,
    )
    return (prompt | llm | StrOutputParser()).invoke(inputs)


@router.post("/login")
def login(req: LoginRequest):
    session = {
        "groq_key": req.xai_api_key.strip(),
        "tavily_key": req.tavily_api_key.strip(),
        "model": req.model.strip(),
        "search_urls": [],
    }

    if not all(session.values()):
        raise HTTPException(400, "All fields are required.")

    try:
        run_chain(critic_prompt, session, {"topic": "test", "report": "test"})
        TavilyClient(api_key=session["tavily_key"]).search("test", max_results=1)
    except Exception:
        raise HTTPException(400, "Invalid API key or model.")

    token = uuid.uuid4().hex
    sessions[token] = session

    return {"token": token, "model": session["model"]}


@router.post("/logout")
def logout(req: StepRequest):
    sessions.pop(req.token, None)
    return {"ok": True}
