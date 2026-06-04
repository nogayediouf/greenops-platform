import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const apiBase = "";

function App() {
  const [metrics, setMetrics] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [health, setHealth] = useState("verification");
  const [form, setForm] = useState({ username: "demo", consumption: "42" });
  const [message, setMessage] = useState("");

  async function loadData() {
    try {
      const [healthResponse, metricsResponse, alertsResponse] = await Promise.all([
        fetch(`${apiBase}/api/auth/health`),
        fetch(`${apiBase}/api/carbon/metrics/latest`),
        fetch(`${apiBase}/api/carbon/alerts`),
      ]);

      setHealth(healthResponse.ok ? "operationnel" : "degrade");
      setMetrics(metricsResponse.ok ? await metricsResponse.json() : []);
      setAlerts(alertsResponse.ok ? await alertsResponse.json() : []);
    } catch {
      setHealth("indisponible");
    }
  }

  async function submitMetric(event) {
    event.preventDefault();
    setMessage("");
    const response = await fetch(`${apiBase}/api/carbon/add`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        username: form.username,
        consumption: Number(form.consumption),
      }),
    });
    setMessage(response.ok ? "Mesure ajoutee" : "Erreur lors de l'ajout");
    await loadData();
  }

  useEffect(() => {
    loadData();
    const timer = window.setInterval(loadData, 10000);
    return () => window.clearInterval(timer);
  }, []);

  const max = Math.max(100, ...metrics.map((item) => Number(item.consumption)));

  return (
    <main className="shell">
      <section className="topbar">
        <div>
          <p className="eyebrow">GreenOps Platform</p>
          <h1>Supervision energetique</h1>
        </div>
        <span className={`status ${health}`}>{health}</span>
      </section>

      <section className="grid">
        <form className="panel" onSubmit={submitMetric}>
          <h2>Ajouter une mesure</h2>
          <label>
            Utilisateur
            <input
              value={form.username}
              onChange={(event) => setForm({ ...form, username: event.target.value })}
            />
          </label>
          <label>
            Consommation
            <input
              type="number"
              min="0"
              step="0.1"
              value={form.consumption}
              onChange={(event) => setForm({ ...form, consumption: event.target.value })}
            />
          </label>
          <button type="submit">Enregistrer</button>
          {message && <p className="message">{message}</p>}
        </form>

        <section className="panel wide">
          <h2>Dernieres mesures</h2>
          <div className="bars">
            {metrics.length === 0 && <p className="muted">Aucune mesure pour le moment.</p>}
            {metrics.map((item, index) => (
              <div className="bar-row" key={`${item.username}-${index}`}>
                <span>{item.username}</span>
                <div className="bar-track">
                  <div style={{ width: `${(Number(item.consumption) / max) * 100}%` }} />
                </div>
                <strong>{item.consumption}</strong>
              </div>
            ))}
          </div>
        </section>

        <section className="panel">
          <h2>Alertes</h2>
          {alerts.length === 0 ? (
            <p className="muted">Aucune alerte critique.</p>
          ) : (
            <ul>
              {alerts.map((alert, index) => (
                <li key={`${alert}-${index}`}>{alert}</li>
              ))}
            </ul>
          )}
        </section>

        <section className="panel links">
          <h2>Observabilite</h2>
          <a href="http://localhost:3000">Grafana</a>
          <a href="http://localhost:9090">Prometheus</a>
        </section>
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
