FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app/backend

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements/ /app/backend/requirements/
RUN pip install --no-cache-dir -r /app/backend/requirements/dev.txt

COPY backend/ /app/backend/
COPY ml/ /app/ml/

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
