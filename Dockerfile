FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV RUNNING_IN_DOCKER=true

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY main.py config.py openai_client.py ./
COPY handlers ./handlers
COPY services ./services
COPY utils ./utils
COPY docs ./docs
COPY README.md ./README.md

CMD ["python", "main.py"]
