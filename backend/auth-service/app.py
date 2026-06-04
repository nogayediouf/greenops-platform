import os
import time
from flask import Flask, request, jsonify
import psycopg2
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
import redis
# CORRECTION ICI :
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
# Initialisation des métriques juste après la création de l'app Flask
metrics = PrometheusMetrics(app)

# CONFIGURATION DYNAMIQUE ET SÉCURISÉE
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'super-secret-key-greenops-2026')
DB_HOST = os.getenv('POSTGRES_HOST', 'postgres-db')
DB_USER = os.getenv('POSTGRES_USER')        # Va lire la variable injectée par Docker
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD')  # Va lire la variable injectée par Docker
DB_NAME = os.getenv('POSTGRES_DB')          # Va lire la variable injectée par Docker

REDIS_HOST = os.getenv('REDIS_HOST', 'redis-cache')
REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))

# Connexion au cache Redis (Exigence pour les performances / GreenOps)
try:
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)
except Exception as e:
    print(f"Erreur de connexion Redis : {e}")

# Fonction pour se connecter à PostgreSQL avec reconnexion automatique si la DB démarre lentement
def get_db_connection():
    retries = 5
    while retries > 0:
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            return conn
        except psycopg2.OperationalError as e:
            retries -= 1
            print(f"En attente de PostgreSQL... ({retries} essais restants). Erreur: {e}")
            time.sleep(2)
    raise Exception("Impossible de se connecter à PostgreSQL")

# 1. ROUTE DE TEST (Health Check) - Déjà validée !
@app.route('/api/auth/health', methods=['GET'])
def health_check():
    return jsonify({
        "service": "auth-service",
        "status": "healthy",
        "timestamp": datetime.datetime.utcnow().isoformat()
    }), 200

# 2. ROUTE D'INSCRIPTION (Register)
@app.route('/api/auth/register', methods=['POST'])
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"error": "Veuillez fournir un nom d'utilisateur et un mot de passe"}), 400
    
    username = data['username']
    # Sécurité maximale : On hache le mot de passe avant insertion
    hashed_password = generate_password_hash(data['password'])
    role = data.get('role', 'user') # Par défaut, le rôle est 'user'

    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Vérifier si l'utilisateur existe déjà
        cur.execute("SELECT id FROM users WHERE username = %s;", (username,))
        if cur.fetchone():
            return jsonify({"error": "Cet utilisateur existe déjà"}), 400
        
        # Insertion dans la base PostgreSQL
        cur.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s);",
            (username, hashed_password, role)
        )
        conn.commit()
        return jsonify({"message": f"Utilisateur {username} créé avec succès !"}), 201
        
    except Exception as e:
        conn.rollback()
        return jsonify({"error": f"Erreur lors de l'inscription : {str(e)}"}), 500
    finally:
        cur.close()
        conn.close()

# 3. ROUTE DE CONNEXION (Login avec génération de token JWT)
@app.route('/api/auth/login', methods=['POST'])
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"error": "Identifiants manquants"}), 400
        
    username = data['username']
    password = data['password']

    # --- BONUS MASTER : Sécurité Redis contre la Force Brute ---
    attempts = r.get(f"login_attempts:{username}")
    if attempts and int(attempts) >= 5:
        return jsonify({"error": "Compte temporairement bloqué (5 échecs). Réessayez plus tard."}), 429

    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Récupérer l'utilisateur dans PostgreSQL
        cur.execute("SELECT password_hash, role FROM users WHERE username = %s;", (username,))
        user = cur.fetchone()
        
        # Vérification du mot de passe haché
        if user and check_password_hash(user[0], password):
            # Connexion réussie : On remet à zéro les tentatives ratées dans Redis
            r.delete(f"login_attempts:{username}")
            
            # Création du Token JWT valable 1 heure
            token = jwt.encode({
                'username': username,
                'role': user[1],
                'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)
            }, app.config['JWT_SECRET_KEY'], algorithm='HS256')
            
            return jsonify({
                "message": "Connexion réussie",
                "token": token
            }), 200
        else:
            # Échec : On incrémente le compteur dans Redis pour bloquer les pirates
            r.incr(f"login_attempts:{username}")
            r.expire(f"login_attempts:{username}", 300) # Bloqué pendant 5 minutes
            return jsonify({"error": "Nom d'utilisateur ou mot de passe incorrect"}), 401
            
    except Exception as e:
        return jsonify({"error": f"Erreur serveur : {str(e)}"}), 500
    finally:
        cur.close()
        conn.close()

if __name__ == '__main__':
    # Le service écoute sur le port 5000 à l'intérieur du conteneur
    app.run(host='0.0.0.0', port=5000)
