import os
import re
import json
import base64
import urllib.request
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langfuse.langchain import CallbackHandler
from agent import app as agent_app

current_dir = os.path.dirname(os.path.abspath(__file__))
dotenv_path = os.path.join(current_dir, '.env')
load_dotenv(dotenv_path)

# Updated judge model to Llama-3.3-70B-Instruct from the new available list
judge_llm = ChatOpenAI(
    model="meta-llama/Llama-3.3-70B-Instruct",
    openai_api_key=os.getenv("NEBIUS_API_KEY"),
    openai_api_base="https://api.studio.nebius.ai/v1/",
    temperature=0.0,
    max_tokens=10
)

eval_prompt = PromptTemplate.from_template(
    """You are an expert code reviewer. 
Evaluate the following response based on correctness and clarity.
Score it from 1 to 5, where 1 is completely wrong and 5 is perfect.
Respond ONLY with the integer number.

Question: {question}
Response: {response}
"""
)

def log_score_via_api(trace_id, score):
    """Bypassing Langfuse SDK version issues by using their REST API directly"""
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com").rstrip('/')
    
    url = f"{host}/api/public/scores"
    auth_string = f"{public_key}:{secret_key}"
    encoded_auth = base64.b64encode(auth_string.encode('utf-8')).decode('utf-8')
    
    data = {
        "traceId": trace_id,
        "name": "code-quality-score",
        "value": score,
        "comment": "Evaluated by Llama-3.3-70B"
    }
    
    req = urllib.request.Request(
        url, 
        data=json.dumps(data).encode('utf-8'),
        headers={
            'Content-Type': 'application/json',
            'Authorization': f'Basic {encoded_auth}'
        }
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            print("Score successfully logged to Langfuse API!")
    except Exception as e:
        print(f"Failed to log score to Langfuse API: {e}")

def run_evaluation(question: str):
    print(f"Running Agent for question: '{question}'...")
    
    langfuse_handler = CallbackHandler()
    
    initial_state = {"messages": [question]}
    agent_result = agent_app.invoke(
        initial_state, 
        config={"callbacks": [langfuse_handler]}
    )
    agent_response = agent_result["messages"][-1]
    print("\nAgent finished. Running Judge Evaluation...")

    trace_id = langfuse_handler.last_trace_id

    eval_chain = eval_prompt | judge_llm
    judge_result = eval_chain.invoke({"question": question, "response": agent_response})
    
    # Robust extraction of the score
    numbers = re.findall(r'\d+', judge_result.content)
    if numbers:
        score = int(numbers[-1])
        score = max(1, min(5, score))
    else:
        print("Could not find a number in Judge's response. Defaulting to 0.")
        score = 0

    print(f"Judge Score: {score}/5")

    log_score_via_api(trace_id, score)

if __name__ == "__main__":
    test_question = "Write a Python function to check if a string is a palindrome."
    run_evaluation(test_question)