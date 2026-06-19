import os
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv

# Load environment variables first to configure Langfuse and Nebius
current_dir = os.path.dirname(os.path.abspath(__file__))
dotenv_path = os.path.join(current_dir, '.env')
load_dotenv(dotenv_path)

# Ensure LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, and LANGFUSE_HOST are in the .env file
langfuse_handler = CallbackHandler()

""" # for local run
    llm = ChatOpenAI(
    model="deepseek-ai/DeepSeek-V3.2",
    openai_api_key=os.getenv("NEBIUS_API_KEY"),
    openai_api_base="https://api.studio.nebius.ai/v1/",
    max_tokens=512,
    temperature=0.1
) """

# for vLLM run
llm = ChatOpenAI(
    model="Qwen/Qwen3-Coder-30B-A3B-Instruct", 
    openai_api_key="EMPTY",
    openai_api_base="http://vllm:8000/v1",
    max_tokens=512,
    temperature=0.1
)
class AgentState(TypedDict):
    messages: list[str]

def call_model(state: AgentState):
    user_message = state["messages"][-1]
    
    # Inject Langfuse handler for observability
    response = llm.invoke(user_message, config={"callbacks": [langfuse_handler]})
    
    return {"messages": state["messages"] + [response.content]}

workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.add_edge(START, "agent")
workflow.add_edge("agent", END)

app = workflow.compile()

if __name__ == "__main__":
    print("Starting LangGraph Agent...")
    initial_state = {"messages": ["Hello! Write a short Python script to calculate Fibonacci."]}
    
    result = app.invoke(initial_state)
    print("\n--- Agent Response ---")
    print(result["messages"][-1])