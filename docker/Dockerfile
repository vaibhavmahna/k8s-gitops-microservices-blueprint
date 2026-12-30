# Multi-stage build: dependencies are installed in one stage and copied into a clean runtime image
FROM python:3.12-slim AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim

WORKDIR /app
COPY --from=builder /install /usr/local
COPY app.py .

ENV PYTHONDONTWRITEBYTECODE=1
EXPOSE 5000
USER 10001

# One worker keeps the Prometheus counters consistent; scale with replicas
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "--worker-tmp-dir", "/tmp", "app:app"]
