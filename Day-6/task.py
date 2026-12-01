!pip install langgraph langsmith langchain langchain_groq langchain_community
from typing import Annotated
from typing_extensions import TypedDict
!pip install wikipedia
!pip install "arxiv<2.0.0"

import sys
try:
    import cgi
except ImportError:
    import html
    import types
    cgi = types.ModuleType("cgi")
    cgi.escape = html.escape
    sys.modules["cgi"] = cgi

from langchain_community.utilities import ArxivAPIWrapper, WikipediaAPIWrapper

wiki_wrapper = WikipediaAPIWrapper()

from langchain_community.tools import ArxivQueryRun, WikipediaQueryRun

arxiv_wrapper = ArxivAPIWrapper(top_k_results=1, doc_content_chars_max=300)

wiki_tool = WikipediaQueryRun(api_wrapper=wiki_wrapper)
wiki_tool.invoke("who is virat kohli")

tools = [wiki_tool]

from langgraph.graph.message import add_messages

class State(TypedDict):
    messages: Annotated[list, add_messages]

from langgraph.graph import StateGraph, START, END

graph_builder = StateGraph(State)

from langchain_groq import ChatGroq
from google.colab import userdata

groq_api_key = userdata.get("GROQ_API_KEY")

llm = ChatGroq(
    groq_api_key=groq_api_key,
    model_name="openai/gpt-oss-120b"
)

llm_with_tools = llm.bind_tools(tools=tools)

def chatbot(state: State):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

from langgraph.prebuilt import ToolNode, tools_condition

graph_builder.add_node("chatbot", chatbot)

tool_node = ToolNode(tools=tools)
graph_builder.add_node("tools", tool_node)

graph_builder.add_conditional_edges("chatbot", tools_condition)
graph_builder.add_edge("tools", "chatbot")
graph_builder.add_edge(START, "chatbot")

# IMPORTANT: Compile the first graph
graph = graph_builder.compile()

from IPython.display import Image, display

try:
    graph_image = graph.get_graph().draw_mermaid_png()
    display(Image(graph_image))
except Exception as e:
    print("Error displaying graph:", e)

user_input = "Hi there!, My name is sahi"

events = graph.stream(
    {"messages": [("user", user_input)]},
    stream_mode="values"
)

for event in events:
    event["messages"][-1].pretty_print()

user_input = "what is RLHF."

events = graph.stream(
    {"messages": [("user", user_input)]},
    stream_mode="values"
)

for event in events:
    event["messages"][-1].pretty_print()

try:
    display(Image(graph.get_graph().draw_mermaid_png()))
except Exception:
    pass
