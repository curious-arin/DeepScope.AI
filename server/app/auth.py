import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from tavily import TavilyClient
from langchain_groq import ChatGroq

router = APIRouter(prefix="/api")

sessions = {}


class LoginRequest(BaseModel):
    groq_api_key: str
    model_name: str
    tavily_api_key: str


class StepRequest(BaseModel):
    token: str
    topic: str = ""
    search_results: str = ""
    scraped_content: str = ""
    report: str = ""


def get_session(token: str):
    session = sessions.get(token)
    if not session:
        raise HTTPException(401, "Session expired. Please connect again.")
    return session


def run_chain(prompt, session, inputs):
    from langchain_core.output_parsers import StrOutputParser

    llm = ChatGroq(
        model=session["model"],
        api_key=session["groq_key"],
        temperature=0,
    )
    return (prompt | llm | StrOutputParser()).invoke(inputs)


@router.post("/login")
def login(req: LoginRequest):

    if not all(
        [
            req.groq_api_key.strip(),
            req.model_name.strip(),
            req.tavily_api_key.strip(),
        ]
    ):
        raise HTTPException(400, "All three fields are required.")

    session = {
        "groq_key": req.groq_api_key.strip(),
        "model": req.model_name.strip(),
        "tavily_key": req.tavily_api_key.strip(),
        "search_urls": [],
    }

    try:
        llm = ChatGroq(
            model=session["model"],
            api_key=session["groq_key"],
            temperature=0,
        )
        llm.invoke("test")

        TavilyClient(api_key=session["tavily_key"]).search("test", max_results=1)

    except Exception:
        raise HTTPException(400, "Invalid Groq API key, model name, or Tavily API key.")

    token = uuid.uuid4().hex
    sessions[token] = session

    return {
        "token": token,
        "model": session["model"],
        "message": "Connected successfully.",
    }


@router.post("/logout")
def logout(req: StepRequest):
    sessions.pop(req.token, None)
    return {"ok": True}
