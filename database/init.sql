-- Création de la table des utilisateurs (Gestion des rôles applicatifs demandée)
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Création de la table pour stocker les métriques énergétiques de la GreenOps Platform
CREATE TABLE IF NOT EXISTS energy_metrics (
    id SERIAL PRIMARY KEY,
    device_id VARCHAR(50) NOT NULL,
    watt_consumption REAL NOT NULL,
    carbon_impact REAL NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insertion d'un utilisateur admin par défaut pour nos tests de connexion
INSERT INTO users (username, password_hash, role) 
VALUES ('admin', 'greenops2026', 'admin')
ON CONFLICT (username) DO NOTHING;



CREATE TABLE IF NOT EXISTS carbon_data (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50),
    consumption FLOAT
);