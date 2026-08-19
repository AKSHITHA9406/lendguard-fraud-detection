# LendGuard

## Real-Time Behavioral & Network Fraud Intelligence for Digital Lending

LendGuard is a fraud-intelligence prototype designed for digital lending ecosystems.

Instead of evaluating a transaction using isolated rules or a single machine-learning model, LendGuard combines:

- Transaction-level signals
- Customer behavioral history
- Device and IP network relationships
- Supervised fraud classification
- Unsupervised anomaly detection
- Hybrid risk scoring
- Explainable model outputs using SHAP
- PostgreSQL persistence
- PostgreSQL + pgvector semantic search
- React-based fraud operations dashboard

The system produces an explainable risk score and recommends one of three actions:

```text
LOW RISK       → APPROVE
MEDIUM RISK    → REVIEW
HIGH RISK      → BLOCK

1. Problem Statement

Digital lending ecosystems contain multiple interconnected entities including:

Customers
Loan applications
Transactions
Devices
IP addresses
Accounts
Historical behavior

Fraud may therefore appear as:

Account takeover
Shared-device abuse
High-velocity activity
Behavioral anomalies
Synthetic/application fraud
Coordinated fraud rings

A transaction may appear normal when considered independently but become suspicious when its behavioral and network context is examined.

Problem

How can a lending platform identify suspicious activity while:

Detecting known fraud patterns
Identifying previously unseen anomalies
Detecting coordinated activity across entities
Minimizing false positives
Providing understandable reasons for every decision
2. LendGuard Solution

LendGuard uses a layered fraud-intelligence architecture.

Transaction
     │
     ▼
Feature Engineering
     │
     ├── Transaction Signals
     ├── Behavioral Signals
     ├── Velocity Signals
     └── Network Signals
     │
     ▼
┌──────────────────────────────┐
│       Fraud Intelligence     │
│                              │
│  XGBoost                     │
│  Isolation Forest            │
│  Network Risk                │
│  Behavioral Risk             │
└──────────────┬───────────────┘
               │
               ▼
        Hybrid Risk Engine
               │
               ▼
       Risk Score (0–100)
               │
      ┌────────┼────────┐
      ▼        ▼        ▼
   APPROVE   REVIEW    BLOCK
               │
               ▼
       Explainable Investigation
               │
        ┌──────┼──────┐
        ▼      ▼      ▼
      Rules   SHAP   Network

The core design principle is to combine transaction, behavioral and network context before producing a risk decision.

3. Key Differentiator

The central idea behind LendGuard is:

Fraud detection should evaluate the transaction together with the customer's behavioral history and surrounding entity network.

A transaction is therefore evaluated using multiple dimensions.

Transaction Intelligence

Examples:

Amount
Historical amount
Transaction timing
Transaction velocity
Behavioral Intelligence

Examples:

Amount deviation from customer history
Time since previous activity
Number of transactions in the previous 24 hours
Unusual transaction hour
Network Intelligence

Examples:

Accounts per device
Accounts per IP
Shared device indicators
Shared IP indicators
Historical fraud associations

This allows LendGuard to identify patterns that isolated transaction scoring may miss.

4. Fraud Scenarios

The prototype dataset contains six controlled fraud scenarios.

4.1 Account Takeover

A legitimate account suddenly exhibits unusual activity such as:

New device
New IP
Unusual transaction hour
Large transaction relative to history
4.2 Shared Device Abuse

Multiple customer accounts use the same device.

This creates a network-level signal:

Device
 ├── Customer A
 ├── Customer B
 ├── Customer C
 └── Customer D
4.3 Velocity Attack

Multiple transactions occur within a short time period.

This creates transaction-frequency and timing anomalies.

4.4 Behavioral Anomaly

The transaction amount or behavior deviates significantly from the customer's historical pattern.

4.5 Synthetic/Application Fraud

Suspicious infrastructure and transaction behavior are associated with accounts that show limited or unusual historical activity.

4.6 Fraud Ring

Multiple customers share infrastructure such as:

Devices
IP addresses

This allows coordinated activity to be detected as a network rather than as isolated events.

The current prototype demonstrates a fraud-ring network centered on shared infrastructure and connected customer accounts.

5. Dataset

The prototype uses a scenario-driven synthetic lending dataset.

Transactions
Total transactions: 15,000
Legitimate:         14,100
Fraud:                 900
Fraud rate:             6%

The fraud dataset contains:

6 fraud scenarios
150 examples per scenario

The dataset is intended for prototype development and demonstration rather than production validation.

6. Machine Learning Architecture
6.1 XGBoost

XGBoost is used as the primary supervised fraud classifier.

It learns relationships between engineered behavioral, transaction and network features and predicts fraud probability.

6.2 Isolation Forest

Isolation Forest is used as an unsupervised anomaly detector.

This provides an additional signal for unusual activity that may not correspond exactly to known fraud patterns.

6.3 Hybrid Risk Engine

The final prototype score combines:

50%  XGBoost fraud probability
20%  Isolation Forest anomaly score
20%  Network risk
10%  Behavioral risk

The resulting value is converted to a 0–100 risk score.

7. Decision Policy

The prototype uses three decision bands:

0–29
LOW RISK
APPROVE


30–69
MEDIUM RISK
REVIEW


70–100
HIGH RISK
BLOCK

The decision engine is deterministic.

The investigation and semantic-search layers are intended to support explanation and investigator workflows; they do not override the fraud engine's decision.

8. Model Evaluation

The prototype was evaluated on a held-out test set generated from the scenario-driven synthetic dataset.

Hybrid model results
Metric	Result
Precision	95.15%
Recall	66.22%
F1 Score	78.09%
PR-AUC	80.44%
False Positive Rate	0.24%

These are prototype results on the scenario-driven synthetic dataset and should not be interpreted as production performance.

Threshold analysis

At a 0.35 hybrid-score threshold:

Precision: 87.70%
Recall:    72.30%
F1:        79.26%
FPR:        0.71%

This demonstrates the trade-off between detecting more fraudulent events and minimizing false positives.

The threshold can therefore be adjusted based on the business cost of missed fraud versus unnecessary intervention.

9. Feature Importance

The strongest XGBoost features in the prototype included:

device_fraud_count
network_risk_score
amount
customer_avg_amount
accounts_per_device
odd_hour
accounts_per_ip
customer_transaction_count
time_since_last_transaction_min
transactions_last_24h

A notable finding is that historical device fraud activity and network risk were among the strongest model features.

This supports the central LendGuard hypothesis that contextual network information can provide important fraud signals.

10. Explainability

LendGuard provides two complementary forms of explanation.

Rule-Based Evidence

Examples:

Transaction amount is significantly above customer history
Device is associated with multiple customers
IP is shared across customer accounts
Transaction occurred during an unusual hour
Device has previous fraud activity
High recent transaction velocity
SHAP Model Explanations

SHAP provides feature-level contributions from the XGBoost model.

Example model-level contributors from a high-risk evaluation included:

device_fraud_count
→ increased fraud risk


network_risk_score
→ increased fraud risk


amount
→ increased fraud risk

The system can also surface negative contributions when a feature reduces the model's predicted fraud risk for a particular observation.

This distinction is important because a feature can be suspicious in isolation while still having a negative SHAP contribution for a specific combination of features.

The system therefore distinguishes:

Observed evidence
        vs
Model contribution
        vs
Investigator interpretation
11. Network Intelligence

LendGuard models relationships between:

Customer → Device
Customer → IP

The fraud-ring visualization highlights shared infrastructure.

Example:

              Customer
                 │
        ┌────────┴────────┐
        ▼                 ▼
   Shared Device       Shared IP
        │                 │
   ┌────┼────┐        ┌───┼───┐
   ▼    ▼    ▼        ▼   ▼   ▼
  C1    C2   C3       C4  C5  C6

The current prototype includes a synthetic fraud-ring network centered on a shared device and connected customer accounts.

This allows investigators to identify coordinated behavior rather than evaluating events independently.

12. PostgreSQL

PostgreSQL is used for persistent storage of fraud alerts and investigation information.

Fraud alerts contain:

Transaction identifier
Customer identifier
Amount
Risk score
Risk level
Decision
Fraud probability
Anomaly score
Network risk
Behavioral risk
Rule-based reasons
SHAP explanations
Timestamp
13. Semantic Search with pgvector

LendGuard uses PostgreSQL with the pgvector extension for semantic retrieval.

Knowledge documents include:

fraud_typologies.txt
investigation_guidelines.txt
decision_policy.txt
responsible_ai.txt

The documents are embedded using:

sentence-transformers/all-MiniLM-L6-v2

which produces 384-dimensional embeddings.

The embeddings are stored in PostgreSQL and searched using vector similarity.

Example Retrieval

Query:

Why can multiple customers using the same device indicate coordinated fraud?

Top retrieved result:

Source: fraud_typologies.txt
Similarity: 0.6669

Additional retrieved context included:

investigation_guidelines.txt
Similarity: 0.5336

and:

responsible_ai.txt
Similarity: 0.3710

This demonstrates that the semantic retrieval layer can surface relevant fraud-investigation knowledge from the indexed knowledge base.

14. AI Investigation Layer

The prototype includes the retrieval foundation for an AI investigation workflow.

The intended architecture is:

Investigator Question
        │
        ▼
Semantic Retrieval
        │
        ▼
Relevant Fraud Knowledge
        │
        ├── Transaction Evidence
        ├── Rule Explanations
        ├── SHAP Contributions
        └── Network Context
        │
        ▼
Investigation Assistant
        │
        ▼
Grounded Investigation Summary
Current Prototype Status

The following AI components are implemented and demonstrated:

Embedding generation
PostgreSQL + pgvector storage
Semantic similarity retrieval
Fraud-policy knowledge base
SHAP model explanations
Network evidence
Rule-based investigation evidence

The final natural-language LLM generation layer is treated as a replaceable integration point for a production LLM service such as AWS Bedrock.

Responsible AI Boundary

The intended AI assistant is designed to:

Explain
Summarize
Retrieve relevant knowledge
Support investigators

It is not the final fraud decision-maker.

The deterministic risk engine remains responsible for:

APPROVE
REVIEW
BLOCK

This separation reduces the risk of an LLM directly overriding a high-impact lending decision.

15. Backend Architecture
backend/
│
├── app/
│   ├── ai/
│   │   ├── rag.py
│   │   ├── knowledge_loader.py
│   │   └── investigator.py
│   │
│   ├── api/
│   │   ├── fraud.py
│   │   ├── dashboard.py
│   │   ├── network.py
│   │   └── investigation.py
│   │
│   ├── database/
│   │   └── connection.py
│   │
│   ├── graph/
│   │   └── network.py
│   │
│   ├── ml/
│   │   ├── model_loader.py
│   │   ├── predictor.py
│   │   └── explainer.py
│   │
│   ├── models/
│   │   └── fraud_alert.py
│   │
│   ├── schemas/
│   │   └── fraud.py
│   │
│   └── services/
│       ├── risk_engine.py
│       └── explanation.py
│
├── scripts/
│   ├── seed_demo_alerts.py
│   └── index_knowledge.py
│
└── tests/
16. API Endpoints
Health
GET /
Fraud Evaluation
POST /api/v1/fraud/evaluate

Evaluates a transaction and returns:

Risk score
Risk level
Decision
Fraud probability
Anomaly score
Network risk
Behavioral risk
Rule-based reasons
SHAP explanation
Fraud Alerts
GET /api/v1/fraud/alerts

Returns recent fraud alerts.

Dashboard
GET /api/v1/dashboard/summary

Returns:

Total alerts
High-risk alerts
Blocked alerts
Review alerts
Approved alerts
Network
GET /api/v1/network/customer/{customer_id}
GET /api/v1/network/demo-ring

Returns customer-device-IP relationships.

Investigation
POST /api/v1/investigation/alert/{alert_id}

The endpoint is designed as the integration point for the investigator workflow using alert evidence, SHAP explanations, network context and retrieved knowledge.

17. Frontend

The frontend is built using:

React
Vite
Axios
Recharts

The dashboard provides:

Operations Dashboard
Total alerts
High-risk alerts
Blocked transactions
Under-review transactions
Approved transactions
Risk Analytics

Visualizes the distribution of low, medium and high-risk events.

Fraud Network

Visualizes connected customers, devices and IP infrastructure.

Investigation Panel

Provides:

Risk score
Decision
Fraud probability
Anomaly score
Network risk
Behavioral risk
Rule-based reasons
SHAP explanation
18. Security

The prototype follows basic secure engineering practices.

Secrets

Database credentials are stored in:

backend/.env

The .env file is excluded from Git.

Input Validation

FastAPI + Pydantic validate:

Positive transaction amounts
Hour range
Day-of-week range
Boolean-like indicators
Network risk range
Behavioral risk range
API Security Principles
No hardcoded database credentials
Input validation
Controlled CORS configuration
Secrets kept outside source code

Production deployment would additionally require authentication, authorization, stronger secret management and centralized audit logging.

19. Testing

The project includes automated tests covering:

Risk engine decisions
Low-risk approval
Medium-risk review
High-risk blocking
Score bounds
Explanation generation
Request validation
Invalid input handling
API health

Current test result:

10 passed

The tests are intended as basic prototype coverage and would be expanded with integration, database and end-to-end tests for production.

20. Project Structure
LendGuard/
│
├── backend/
│   ├── app/
│   ├── scripts/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── fraud_knowledge/
│
├── models/
│   ├── xgboost_fraud_model.pkl
│   ├── isolation_forest.pkl
│   └── normalization_params.json
│
├── notebooks/
│   ├── 01_data_generation.ipynb
│   ├── 02_eda.ipynb
│   ├── 03_feature_engineering.ipynb
│   └── 04_model_training.ipynb
│
├── docs/
├── README.md
└── .gitignore
21. Setup
Clone
git clone https://github.com/AKSHITHA9406/lendguard-fraud-detection.git
cd lendguard-fraud-detection
Backend Environment
python3 -m venv .venv
source .venv/bin/activate
Backend Dependencies
cd backend
pip install -r requirements.txt
Environment Variables

Create:

backend/.env

with:

DATABASE_URL=postgresql://USERNAME:PASSWORD@localhost:5432/lendguard

Never commit .env.

PostgreSQL

Create the database and enable pgvector:

CREATE DATABASE lendguard;


CREATE EXTENSION IF NOT EXISTS vector;

Create the knowledge-vector table and index the knowledge documents using:

python scripts/index_knowledge.py
Run Backend
python -m uvicorn app.main:app --reload

Swagger documentation:

http://127.0.0.1:8000/docs
22. Frontend Setup

From the project root:

cd frontend
npm install
npm run dev

Open:

http://localhost:5173
23. Demo Flow

The recommended demonstration sequence is:

1. Dashboard

Show:

Total alerts
Risk distribution
High-risk alerts
Review queue
2. Fraud Alert

Select a suspicious transaction.

3. Investigation Panel

Show:

Risk score
HIGH / BLOCK decision
Fraud probability
Anomaly score
Network risk
Behavioral risk
4. Explainability

Show:

Rule-based evidence
SHAP contributors
5. Fraud Network

Show:

Shared device
Connected customer accounts
Shared IP infrastructure
Potential fraud-ring pattern
6. Semantic Investigation

Demonstrate:

Investigator question
Semantic retrieval
Relevant fraud-knowledge sources
Retrieved similarity scores
24. Responsible AI

LendGuard follows these principles.

Explainability

High-impact decisions are supported by observable evidence and model-level explanations.

Human Oversight

Medium-risk events can be routed to manual review instead of automatically blocked.

Decision Boundary

The fraud decision remains with the deterministic risk engine.

Grounding

The investigation workflow uses:

Transaction evidence
Retrieved knowledge
Rule explanations
SHAP contributions
Network context
Transparency

The prototype distinguishes:

Observed Evidence
        ↓
Model Contribution
        ↓
Investigator Interpretation
Data Minimization

The investigation workflow should use only information necessary to assess the fraud event and should avoid exposing unnecessary customer information.

25. Prototype Limitations

This project is a prototype and should not be interpreted as a production fraud system.

The evaluation dataset is synthetic and scenario-driven.

The current semantic-search component demonstrates retrieval over a controlled fraud-knowledge base. A production implementation would require a fully integrated, monitored LLM service.

Production deployment would require:

Real historical fraud data
Temporal backtesting
Model monitoring
Drift detection
Probability calibration
Identity and access management
Audit logging
Privacy controls
Production LLM integration such as AWS Bedrock
Secure cloud deployment
Production observability
Rate limiting and API protection
26. Future Enhancements

Potential future improvements include:

AWS Bedrock integration
Production-grade RAG pipeline
Advanced graph analytics
Graph neural networks
Hybrid keyword + vector retrieval
Automated case management
Human feedback loops
Model drift monitoring
Real-time event streaming
Role-based investigator access
Cloud deployment on AWS
27. Core Design Principle

LendGuard is built around one principle:

Don't just ask whether a transaction looks suspicious. Ask what the transaction is connected to, how it differs from normal behavior, and whether the evidence supports the decision.