import os

from flask import Flask, Response, jsonify
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

app = Flask(__name__)
REQUESTS = Counter("api_requests_total", "Requests served by the API", ["endpoint"])


@app.route("/health")
def health():
    return jsonify(status="UP", service="microservice-api", version="1.0.0"), 200


@app.route("/ready")
def ready():
    return jsonify(status="READY"), 200


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), content_type=CONTENT_TYPE_LATEST)


@app.route("/")
def root():
    REQUESTS.labels(endpoint="root").inc()
    return jsonify(
        message="Kubernetes GitOps Blueprint API",
        environment=os.getenv("ENV", "production"),
    ), 200
