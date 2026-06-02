
import os
import psycopg2
from flask import Flask, request, jsonify
# Correction de l'importation ici :
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)

# Initialisation des métriques juste après la création de l'app Flask
metrics = PrometheusMetrics(app)

# Fonction de connexion à PostgreSQL (via les variables d'environnement)
def get_db_connection():
    return psycopg2.connect(
        host=os.getenv('POSTGRES_HOST', 'postgres-db'),
        database=os.getenv('POSTGRES_DB', 'greenops_db'),
        user=os.getenv('POSTGRES_USER', 'greenops_user'),
        password=os.getenv('POSTGRES_PASSWORD', 'greenops_secure_pass')
    )

@app.route('/carbon/add', methods=['POST'])
def add_carbon_data():
    data = request.get_json()
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO carbon_data (username, consumption) VALUES (%s, %s)", 
                    (data['username'], data['consumption']))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"message": "Donnée carbone ajoutée !"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)