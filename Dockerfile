FROM python:3.14-slim

RUN apt-get update && apt-get install -y default-libmysqlclient-dev pkg-config gcc supervisor

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

WORKDIR /app

COPY ./app_django .
