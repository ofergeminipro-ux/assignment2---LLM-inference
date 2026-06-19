import asyncio
import random
from fastapi import FastAPI
from prometheus_client import make_asgi_app, Counter, Histogram
import uvicorn

app = FastAPI()

PROMPT_TOKENS = Counter('vllm:prompt_tokens_total', 'Number of prompt tokens processed')
GEN_TOKENS = Counter('vllm:generation_tokens_total', 'Number of generation tokens processed')
REQ_SUCCESS = Counter('vllm:request_success_total', 'Number of successful requests')
TTFT = Histogram('vllm:time_to_first_token_seconds', 'Time to first token in seconds')

metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

async def simulate_traffic():
    while True:
        PROMPT_TOKENS.inc(random.randint(10, 50))
        GEN_TOKENS.inc(random.randint(20, 100))
        REQ_SUCCESS.inc(1)
        TTFT.observe(random.uniform(0.1, 0.5))
        await asyncio.sleep(2)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(simulate_traffic())

if __name__ == "__main__":
    print("Starting mock vLLM metrics server on port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)