import os

import psycopg2
import redis
from flask import Flask, jsonify, request
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

REDIS_HOST = os.getenv("REDIS_HOST", "redis-cache")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))


def get_redis_client():
    return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)


def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "postgres-db"),
        database=os.getenv("POSTGRES_DB", "greenops_db"),
        user=os.getenv("POSTGRES_USER", "greenuser"),
        password=os.getenv("POSTGRES_PASSWORD", "greenpass"),
    )


@app.route("/carbon/health", methods=["GET"])
@app.route("/api/carbon/health", methods=["GET"])
def health_check():
    return jsonify({"service": "carbon-service", "status": "healthy"}), 200


@app.route("/carbon/add", methods=["POST"])
@app.route("/api/carbon/add", methods=["POST"])
def add_carbon_data():
    data = request.get_json()
    if not data or not data.get("username") or data.get("consumption") is None:
        return jsonify({"error": "username et consumption sont obligatoires"}), 400

    try:
        consumption = float(data["consumption"])
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO carbon_data (username, consumption) VALUES (%s, %s)",
            (data["username"], consumption),
        )
        conn.commit()
        cur.close()
        conn.close()

        if consumption >= 100:
            cache = get_redis_client()
            cache.lpush("greenops_alerts", f"Seuil critique pour {data['username']}: {consumption}")
            cache.ltrim("greenops_alerts", 0, 49)

        return jsonify({"message": "Donnee carbone ajoutee !"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/carbon/metrics/latest", methods=["GET"])
@app.route("/api/carbon/metrics/latest", methods=["GET"])
def latest_carbon_data():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT username, consumption FROM carbon_data ORDER BY id DESC LIMIT 10")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([{"username": row[0], "consumption": row[1]} for row in rows]), 200


@app.route("/carbon/alerts", methods=["GET"])
@app.route("/api/carbon/alerts", methods=["GET"])
def alerts():
    return jsonify(get_redis_client().lrange("greenops_alerts", 0, 20)), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
