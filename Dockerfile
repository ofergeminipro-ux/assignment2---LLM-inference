FROM python:3.10-slim

WORKDIR /app

# Copy dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY agent.py .
COPY run_evals.py .
COPY .env .

# Default command
CMD ["python", "agent.py"]