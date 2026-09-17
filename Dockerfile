FROM python:3.14-slim

COPY requirements.txt .

RUN apt-get update && apt-get install -y default-libmysqlclient-dev pkg-config gcc supervisor && pip install -r requirements.txt

WORKDIR /app

COPY ./app_django .