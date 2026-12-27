FROM python:3.12-slim

WORKDIR /app

COPY analyzer ./analyzer
COPY templates ./templates
COPY formatter ./formatter
COPY app ./app
COPY examples ./examples
COPY tests ./tests

CMD ["python", "app/service.py"]