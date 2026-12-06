
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY scripts ./scripts

COPY data/knowledge_base ./data/knowledge_base
COPY data/processed ./data/processed

RUN mkdir -p /app/storage

ENV DATABASE_URL=sqlite:////app/storage/opsage.db

EXPOSE 8000

CMD ["sh", "-c", "python scripts/seed_database.py && uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"]