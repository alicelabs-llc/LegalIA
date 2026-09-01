FROM python:3.12-slim AS builder
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends gcc libffi-dev \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils \
    && rm -rf /var/lib/apt/lists/*
COPY . .
ENV PORT=8080 PYTHONPATH=/app PYTHONUNBUFFERED=1 PATH=/root/.local/bin:$PATH
RUN useradd -m appuser && chown -R appuser /app
USER appuser
CMD exec gunicorn main:app --bind 0.0.0.0:$PORT \
    --workers 1 --worker-class uvicorn.workers.UvicornWorker \
    --timeout 120 --max-requests 1000
