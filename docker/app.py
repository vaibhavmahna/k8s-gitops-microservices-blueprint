from flask import Flask, jsonify
import os

app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify(status="UP", service="microservice-api", version="1.0.0"), 200

@app.route('/ready')
def ready():
    return jsonify(status="READY"), 200

@app.route('/')
def root():
    return jsonify(
        message="Kubernetes GitOps Blueprint API",
        environment=os.getenv("ENV", "production")
    ), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
