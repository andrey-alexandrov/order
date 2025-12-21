FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1


COPY pyproject.toml /app/
COPY poetry.lock* /app/

RUN apt-get -y update && apt-get -y install curl

RUN pip install --upgrade pip setuptools wheel \
    && pip install poetry \
    && poetry config virtualenvs.create false --local \
    && poetry install --only main --no-root

COPY . /app/

EXPOSE 8008
HEALTHCHECK CMD curl --fail http://localhost:8008/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8008"]
