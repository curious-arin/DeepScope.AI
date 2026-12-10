from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import search_web, scrape_webpage
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)

# Search Agent
def build_search_agent():
    """Search the web for relevant research sources."""
    return create_agent(model=llm, tools=[search_web])

search_agent = build_search_agent()

result = search_agent.invoke({"messages": [("user", "Find research papers about AGI")]})

print(result["messages"][-1].content)