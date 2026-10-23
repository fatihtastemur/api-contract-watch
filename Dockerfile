FROM python:3.13-slim
WORKDIR /app
COPY contract_watch.py .
ENTRYPOINT ["python", "contract_watch.py"]
