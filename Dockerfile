FROM python:3.14-slim

COPY requirements.txt .

RUN apt-get update && apt-get install -y default-libmysqlclient-dev pkg-config gcc && pip install -r requirements.txt

WORKDIR /app

COPY . .