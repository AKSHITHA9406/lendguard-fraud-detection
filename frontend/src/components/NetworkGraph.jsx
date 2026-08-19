import { useEffect, useState } from "react";
import axios from "axios";

const API_URL = "http://127.0.0.1:8000";

function NetworkGraph() {
  const [network, setNetwork] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadNetwork = async () => {
      try {
        const response = await axios.get(
          `${API_URL}/api/v1/network/demo-ring`
        );

        setNetwork(response.data);
      } catch (err) {
        console.error("Network error:", err);
        setError("Unable to load fraud network.");
      } finally {
        setLoading(false);
      }
    };

    loadNetwork();
  }, []);

  if (loading) {
    return (
      <div className="network-loading">
        Loading fraud network...
      </div>
    );
  }

  if (error) {
    return (
      <div className="network-loading">
        {error}
      </div>
    );
  }

  if (!network || !network.nodes?.length) {
    return (
      <div className="network-loading">
        No network data available.
      </div>
    );
  }

  const customerNodes = network.nodes.filter(
    (node) => node.type === "customer"
  );

  const deviceNodes = network.nodes.filter(
    (node) => node.type === "device"
  );

  const ipNodes = network.nodes.filter(
    (node) => node.type === "ip"
  );

  const mainCustomer = customerNodes[0];

  // Keep the visualization focused on the strongest connections.
  const connectedCustomers = customerNodes.slice(1, 9);

  const width = 1000;
  const height = 480;

  const centerX = 500;
  const centerY = 220;

  const deviceX = 270;
  const deviceY = 220;

  const ipX = 730;
  const ipY = 220;

  const customerPositions = connectedCustomers.map(
    (_, index) => {
      const angle =
        (index / Math.max(connectedCustomers.length, 1)) *
        Math.PI *
        2;

      return {
        x: centerX + Math.cos(angle) * 330,
        y: centerY + Math.sin(angle) * 150,
      };
    }
  );

  return (
    <div className="network-section">

      <div className="network-header">
        <div>
          <div className="section-kicker">
            NETWORK INTELLIGENCE
          </div>

          <h2>Fraud Network Detection</h2>

          <p>
            Hidden relationships between customers,
            devices and IP infrastructure.
          </p>
        </div>

        <div className="network-risk">
          <span>FOCUS CUSTOMER</span>
          <strong>
            {mainCustomer?.label || network.customer_id}
          </strong>
        </div>
      </div>

      <div className="network-legend">
        <span>
          <i className="legend-dot customer-dot"></i>
          Customer
        </span>

        <span>
          <i className="legend-dot device-dot"></i>
          Shared Device
        </span>

        <span>
          <i className="legend-dot ip-dot"></i>
          IP Infrastructure
        </span>

        <span>
          <i className="legend-line"></i>
          Shared Relationship
        </span>
      </div>

      <div className="network-graph">

        <svg
          viewBox={`0 0 ${width} ${height}`}
          className="network-svg"
        >

          {/* Main customer → device/IP */}
          {deviceNodes.length > 0 && (
            <line
              x1={centerX}
              y1={centerY}
              x2={deviceX}
              y2={deviceY}
              className="network-edge"
            />
          )}

          {ipNodes.length > 0 && (
            <line
              x1={centerX}
              y1={centerY}
              x2={ipX}
              y2={ipY}
              className="network-edge"
            />
          )}

          {/* Customer connections */}
          {customerPositions.map(
            (position, index) => (
              <line
                key={`edge-${index}`}
                x1={centerX}
                y1={centerY}
                x2={position.x}
                y2={position.y}
                className="network-edge shared"
              />
            )
          )}

          {/* Main customer */}
          <g>
            <circle
              cx={centerX}
              cy={centerY}
              r="58"
              className="network-node customer"
            />

            <text
              x={centerX}
              y={centerY - 5}
              textAnchor="middle"
              className="node-label main"
            >
              {mainCustomer?.label || network.customer_id}
            </text>

            <text
              x={centerX}
              y={centerY + 17}
              textAnchor="middle"
              className="node-sublabel"
            >
              CUSTOMER
            </text>
          </g>

          {/* Device */}
          {deviceNodes.length > 0 && (
            <g>
              <circle
                cx={deviceX}
                cy={deviceY}
                r="48"
                className="network-node device"
              />

              <text
                x={deviceX}
                y={deviceY - 4}
                textAnchor="middle"
                className="node-label"
              >
                {deviceNodes[0].label}
              </text>

              <text
                x={deviceX}
                y={deviceY + 17}
                textAnchor="middle"
                className="node-sub-label-svg"
              >
                SHARED DEVICE
              </text>
            </g>
          )}

          {/* IP */}
          {ipNodes.length > 0 && (
            <g>
              <circle
                cx={ipX}
                cy={ipY}
                r="48"
                className="network-node ip"
              />

              <text
                x={ipX}
                y={ipY - 4}
                textAnchor="middle"
                className="node-label"
              >
                {ipNodes[0].label}
              </text>

              <text
                x={ipX}
                y={ipY + 17}
                textAnchor="middle"
                className="node-sub-label-svg"
              >
                IP
              </text>
            </g>
          )}

          {/* Related customers */}
          {connectedCustomers.map(
            (customer, index) => {
              const position =
                customerPositions[index];

              return (
                <g key={customer.id}>
                  <circle
                    cx={position.x}
                    cy={position.y}
                    r="31"
                    className="network-node related"
                  />

                  <text
                    x={position.x}
                    y={position.y + 4}
                    textAnchor="middle"
                    className="node-label small"
                  >
                    {customer.label}
                  </text>
                </g>
              );
            }
          )}
        </svg>

      </div>

      <div className="network-summary">

        <div>
          <span>Shared Device</span>
          <strong>
            {deviceNodes[0]?.label || "N/A"}
          </strong>
        </div>

        <div>
          <span>Connected Customers</span>
          <strong>
            {Math.max(customerNodes.length - 1, 0)}
          </strong>
        </div>

        <div>
          <span>Network Assessment</span>
          <strong className="network-danger">
            Potential Fraud Ring
          </strong>
        </div>

      </div>

    </div>
  );
}

export default NetworkGraph;