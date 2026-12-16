FROM python:3.11-slim
WORKDIR /app
COPY requirements-minimal.txt .
RUN pip install --no-cache-dir -r requirements-minimal.txt
COPY . .
ENV PYTHONPATH=/app/src
CMD ["python", "-m", "livestock_etl.cli"]
