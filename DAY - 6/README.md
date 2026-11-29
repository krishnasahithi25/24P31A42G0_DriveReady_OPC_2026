# Day 6 - Workflows, Planning and LangGraph
## About
This is my Day 6 work from the AI Agents Workshop. In this session, I learned how workflows are used to organize the steps of an AI application and how LangGraph helps to build and run those workflows.
I also worked with LangChain tools and created a simple chatbot workflow using LangGraph in Google Colab.
## Topics Covered
- Difference between Workflows and AI Agents
- Planning techniques:
  - Chain of Thought (CoT)
  - ReAct
  - Plan-and-Execute
- Creating a router using Python `if-else`
- Understanding LangGraph State
- Nodes and Edges
- Conditional Edges
- Graph Visualization
- Streaming graph execution
- Using tools with an LLM
## Practical Work
### 1. Installing Libraries
Installed the required Python libraries for working with LangGraph, LangChain, Groq, Wikipedia and Arxiv.
### 2. Working with Wikipedia and Arxiv
- Imported `WikipediaAPIWrapper` and `ArxivAPIWrapper`.
- Created a Wikipedia tool using `WikipediaQueryRun`.
- Tested the Wikipedia tool with a sample query about Virat Kohli.
- Initialized the Arxiv API wrapper to understand how research-paper search can be connected.
### 3. Creating a LangGraph State
Used `TypedDict` and `MessagesState` to understand how messages and other data are maintained inside a graph.
### 4. Connecting Groq LLM
- Configured the Groq API using a Colab secret.
- Used the `openai/gpt-oss-120b` model.
- Connected the LLM with the available Wikipedia tool using `bind_tools()`.
### 5. Building a Chatbot Graph
Used LangGraph components to create a chatbot workflow.
- Created a chatbot node.
- Added a tool node using `ToolNode`.
- Added conditional routing using `tools_condition`.
- Connected the nodes using graph edges.
### 6. Graph Visualization
Used `draw_mermaid_png()` to display the graph structure and understand how the nodes are connected.
### 7. Streaming the Graph
Used `graph.stream()` with `stream_mode="values"` to process user messages and view the messages produced during execution.
Tested the chatbot with sample inputs such as greetings and questions about RLHF.
## Technologies Used
- Python
- Google Colab
- LangChain
- LangGraph
- Groq API
- Wikipedia API
- Arxiv API
## What I Learned
Through this session, I understood how workflows and agents are different, how LangGraph manages state, and how nodes and edges control the execution flow.
I also got practical experience with connecting an LLM to tools, visualizing a graph, and streaming its execution.
## Conclusion
Day 6 helped me understand the basics of workflow building with LangGraph. It was useful to see how different components can be connected and how a chatbot can process messages through a graph.
