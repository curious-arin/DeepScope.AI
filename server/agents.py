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


# Reader Agent
def build_reader_agent():
    """Extract detailed content from webpages."""
    return create_agent(model=llm, tools=[scrape_webpage])

reader_agent = build_reader_agent()
result = reader_agent.invoke({"messages": [("user", "Extract detailed demanding skills in ai in industries from https://www.google.com/")]})

print(result["messages"][-1].content)