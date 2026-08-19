import { useEffect, useState } from "react";
import axios from "axios";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import NetworkGraph from "./components/NetworkGraph";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [summary, setSummary] = useState({
    total_alerts: 0,
    high_risk_alerts: 0,
    blocked: 0,
    under_review: 0,
    approved: 0,
  });

  const [alerts, setAlerts] = useState([]);
  const [selectedAlert, setSelectedAlert] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadDashboard = async () => {
    try {
      const response = await axios.get(
        `${API_URL}/api/v1/dashboard/summary`
      );

      setSummary(response.data);
    } catch (err) {
      console.error("Dashboard error:", err);
      setError("Unable to load dashboard summary.");
    }
  };

  const loadAlerts = async () => {
    try {
      const response = await axios.get(
        `${API_URL}/api/v1/fraud/alerts`
      );

      setAlerts(response.data);
    } catch (err) {
      console.error("Alerts error:", err);
      setError("Unable to load fraud alerts.");
    } finally {
      setLoading(false);
    }
  };

  const refreshDashboard = () => {
    setLoading(true);
    setError("");

    loadDashboard();
    loadAlerts();
  };

  useEffect(() => {
    loadDashboard();
    loadAlerts();
  }, []);

  const riskDistribution = [
    {
      name: "Low",
      count: alerts.filter(
        (alert) => alert.risk_level === "LOW"
      ).length,
    },
    {
      name: "Medium",
      count: alerts.filter(
        (alert) => alert.risk_level === "MEDIUM"
      ).length,
    },
    {
      name: "High",
      count: alerts.filter(
        (alert) => alert.risk_level === "HIGH"
      ).length,
    },
  ];

  return (
    <div className="app">
      {/* ================= HEADER ================= */}

      <header className="header">
        <div className="brand-row">
          <div className="brand-mark">L</div>

          <div>
            <h1>LendGuard</h1>
            <p>
              Real-Time Behavioral &amp; Network Fraud Intelligence
            </p>
          </div>
        </div>

        <div className="live-status">
          <span className="dot"></span>
          SYSTEM LIVE
        </div>
      </header>

      <main className="dashboard">
        {/* ================= SUMMARY CARDS ================= */}

        <section className="cards">
          <div className="card">
            <div className="card-label">Total Alerts</div>

            <div className="card-value">
              {summary.total_alerts}
            </div>

            <div className="card-subtext">
              Evaluated fraud events
            </div>
          </div>

          <div className="card">
            <div className="card-label">High Risk</div>

            <div className="card-value risk-text">
              {summary.high_risk_alerts}
            </div>

            <div className="card-subtext">
              Require immediate attention
            </div>
          </div>

          <div className="card">
            <div className="card-label">Blocked</div>

            <div className="card-value">
              {summary.blocked}
            </div>

            <div className="card-subtext">
              Transactions prevented
            </div>
          </div>

          <div className="card">
            <div className="card-label">Under Review</div>

            <div className="card-value">
              {summary.under_review}
            </div>

            <div className="card-subtext">
              Awaiting investigation
            </div>
          </div>

          <div className="card">
            <div className="card-label">Approved</div>

            <div className="card-value">
              {summary.approved}
            </div>

            <div className="card-subtext">
              Cleared transactions
            </div>
          </div>
        </section>

        {/* ================= ANALYTICS ================= */}

        <section className="analytics-grid">
          <div className="panel chart-panel">
            <div className="panel-header">
              <div>
                <div className="section-kicker">
                  RISK ANALYTICS
                </div>

                <h2>Risk Distribution</h2>

                <p>
                  Distribution of evaluated events by risk level.
                </p>
              </div>
            </div>

            <div className="chart-container">
              <ResponsiveContainer
                width="100%"
                height={280}
              >
                <BarChart
                  data={riskDistribution}
                  margin={{
                    top: 10,
                    right: 20,
                    left: 0,
                    bottom: 10,
                  }}
                >
                  <CartesianGrid strokeDasharray="3 3" />

                  <XAxis dataKey="name" />

                  <YAxis allowDecimals={false} />

                  <Tooltip />

                  <Bar
                    dataKey="count"
                    radius={[7, 7, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="panel insight-panel">
            <div className="section-kicker">
              LENDGUARD INTELLIGENCE
            </div>

            <h2>Contextual Risk Engine</h2>

            <p className="insight-description">
              LendGuard evaluates transactions using multiple
              independent signals instead of relying on a single
              transaction-level rule.
            </p>

            <div className="insight-list">
              <div className="insight-item">
                <div className="insight-number">01</div>

                <div>
                  <strong>
                    Transaction Intelligence
                  </strong>

                  <p>
                    Amount, timing and transaction activity.
                  </p>
                </div>
              </div>

              <div className="insight-item">
                <div className="insight-number">02</div>

                <div>
                  <strong>
                    Behavioral Intelligence
                  </strong>

                  <p>
                    Detects deviations from customer history.
                  </p>
                </div>
              </div>

              <div className="insight-item">
                <div className="insight-number">03</div>

                <div>
                  <strong>
                    Network Intelligence
                  </strong>

                  <p>
                    Identifies suspicious device and IP
                    relationships.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ================= NETWORK INTELLIGENCE ================= */}

        <section className="panel network-panel-wrapper">
          <NetworkGraph />
        </section>

        {/* ================= RECENT FRAUD ALERTS ================= */}

        <section className="panel">
          <div className="panel-header">
            <div>
              <div className="section-kicker">
                FRAUD OPERATIONS
              </div>

              <h2>Recent Fraud Alerts</h2>

              <p>
                Click an alert to investigate the decision,
                behavioral signals and network risk.
              </p>
            </div>

            <button
              className="refresh-button"
              onClick={refreshDashboard}
            >
              Refresh
            </button>
          </div>

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

          {loading ? (
            <div className="empty-state">
              <h3>Loading alerts...</h3>
            </div>
          ) : alerts.length === 0 ? (
            <div className="empty-state">
              <h3>No fraud alerts found</h3>

              <p>
                Run a fraud evaluation through the API to create
                an alert.
              </p>
            </div>
          ) : (
            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Transaction</th>
                    <th>Customer</th>
                    <th>Amount</th>
                    <th>Risk Score</th>
                    <th>Level</th>
                    <th>Decision</th>
                    <th>Time</th>
                  </tr>
                </thead>

                <tbody>
                  {alerts.map((alert) => (
                    <tr
                      key={alert.id}
                      className={`alert-row ${
                        selectedAlert?.id === alert.id
                          ? "selected-row"
                          : ""
                      }`}
                      onClick={() =>
                        setSelectedAlert(alert)
                      }
                    >
                      <td className="transaction-id">
                        {alert.transaction_id
                          ? `${alert.transaction_id.slice(
                              0,
                              8
                            )}...`
                          : "-"}
                      </td>

                      <td>{alert.customer_id}</td>

                      <td className="amount-cell">
                        ₹
                        {Number(
                          alert.amount
                        ).toLocaleString("en-IN")}
                      </td>

                      <td>
                        <span className="score">
                          {Number(
                            alert.risk_score
                          ).toFixed(1)}
                        </span>
                      </td>

                      <td>
                        <span
                          className={`risk-badge ${
                            alert.risk_level?.toLowerCase() || ""
                          }`}
                        >
                          {alert.risk_level}
                        </span>
                      </td>

                      <td>
                        <span
                          className={`decision-badge ${
                            alert.decision?.toLowerCase() || ""
                          }`}
                        >
                          {alert.decision}
                        </span>
                      </td>

                      <td className="time-cell">
                        {alert.created_at
                          ? new Date(
                              alert.created_at
                            ).toLocaleString("en-IN")
                          : "-"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        {/* ================= INVESTIGATION PANEL ================= */}

        {selectedAlert && (
          <div className="investigation-overlay">
            <div className="investigation-panel">
              <div className="investigation-header">
                <div>
                  <div className="section-kicker">
                    TRANSACTION INVESTIGATION
                  </div>

                  <h2>
                    {selectedAlert.transaction_id
                      ? `${selectedAlert.transaction_id.slice(
                          0,
                          12
                        )}...`
                      : "Transaction"}
                  </h2>

                  <p>
                    Customer {selectedAlert.customer_id}
                  </p>
                </div>

                <button
                  className="close-button"
                  onClick={() =>
                    setSelectedAlert(null)
                  }
                >
                  ×
                </button>
              </div>

              {/* Risk summary */}

              <div className="investigation-top">
                <div
                  className={`big-risk ${
                    selectedAlert.risk_level?.toLowerCase() || ""
                  }`}
                >
                  <span>RISK SCORE</span>

                  <strong>
                    {Number(
                      selectedAlert.risk_score
                    ).toFixed(1)}
                  </strong>

                  <small>/ 100</small>
                </div>

                <div className="decision-box">
                  <span>DECISION</span>

                  <strong
                    className={
                      selectedAlert.decision?.toLowerCase() || ""
                    }
                  >
                    {selectedAlert.decision}
                  </strong>

                  <div
                    className={`risk-badge ${
                      selectedAlert.risk_level?.toLowerCase() || ""
                    }`}
                  >
                    {selectedAlert.risk_level} RISK
                  </div>
                </div>
              </div>

              {/* Model signals */}

              <div className="signal-grid">
                <div className="signal-card">
                  <span>Fraud Probability</span>

                  <strong>
                    {(
                      Number(
                        selectedAlert.fraud_probability
                      ) * 100
                    ).toFixed(1)}
                    %
                  </strong>
                </div>

                <div className="signal-card">
                  <span>Anomaly Score</span>

                  <strong>
                    {(
                      Number(
                        selectedAlert.anomaly_score
                      ) * 100
                    ).toFixed(1)}
                    %
                  </strong>
                </div>

                <div className="signal-card">
                  <span>Network Risk</span>

                  <strong>
                    {Number(
                      selectedAlert.network_risk
                    ).toFixed(0)}
                  </strong>
                </div>

                <div className="signal-card">
                  <span>Behavior Risk</span>

                  <strong>
                    {Number(
                      selectedAlert.behavior_risk
                    ).toFixed(0)}
                  </strong>
                </div>
              </div>

              {/* Transaction context */}

              <div className="investigation-section">
                <div className="section-kicker">
                  TRANSACTION CONTEXT
                </div>

                <div className="context-grid">
                  <div>
                    <span>Customer</span>

                    <strong>
                      {selectedAlert.customer_id}
                    </strong>
                  </div>

                  <div>
                    <span>Amount</span>

                    <strong>
                      ₹
                      {Number(
                        selectedAlert.amount
                      ).toLocaleString("en-IN")}
                    </strong>
                  </div>

                  <div>
                    <span>Evaluated At</span>

                    <strong>
                      {selectedAlert.created_at
                        ? new Date(
                            selectedAlert.created_at
                          ).toLocaleString("en-IN")
                        : "-"}
                    </strong>
                  </div>
                </div>
              </div>

              {/* Reasons */}

              <div className="investigation-section">
                <div className="section-kicker">
                  DECISION EXPLANATION
                </div>

                <h3>
                  Why was this transaction flagged?
                </h3>

                <div className="reason-list">
                  {Array.isArray(
                    selectedAlert.reasons
                  ) &&
                    selectedAlert.reasons.map(
                      (reason, index) => (
                        <div
                          className="reason-item"
                          key={index}
                        >
                          <span className="reason-number">
                            {index + 1}
                          </span>

                          <span>
                            {reason}
                          </span>
                        </div>
                      )
                    )}
                </div>
              </div>

              {/* Risk interpretation */}

              <div className="investigation-section">
                <div className="section-kicker">
                  RISK INTERPRETATION
                </div>

                <div className="interpretation-box">
                  <p>
                    LendGuard combines supervised fraud
                    probability, anomaly detection,
                    behavioral deviation and network
                    intelligence to evaluate this event.
                  </p>

                  <p>
                    The transaction was classified as{" "}
                    <strong>
                      {selectedAlert.risk_level}
                    </strong>{" "}
                    risk and the recommended action is{" "}
                    <strong>
                      {selectedAlert.decision}
                    </strong>
                    .
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;