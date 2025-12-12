# Builder stage
FROM python:3.11-slim AS builder
WORKDIR /app
RUN apt-get update && apt-get install -y build-essential gcc libpq-dev --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --upgrade pip
RUN pip wheel --no-cache-dir -r requirements.txt -w /wheels

# Final stage
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y libpq5 --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/*
COPY . .
ENV PYTHONUNBUFFERED=1
CMD ["python", "-m", "src.main"]
HEALTHCHECK --interval=1m --timeout=10s --retries=3 CMD python -c "import sys; sys.exit(0)"

