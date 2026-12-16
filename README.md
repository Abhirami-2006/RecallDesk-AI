<div align="center">

# RecallDesk AI

### Customer Intelligence · Context-Aware Support · Retention Insights

A multi-agent customer-support prototype that combines LLM-generated responses with persistent customer context, interaction history, and lightweight risk signals.

</div>

---

## Overview

RecallDesk AI explores how customer-support teams can respond with continuity instead of treating every message as an isolated conversation. The application brings together specialised agents for support, memory, risk assessment, retention insights, and orchestration.

**Current status:** Working prototype. The churn-risk estimate is rule-based, not a trained predictive model.

## Core Capabilities

| Capability | Implementation |
|---|---|
| Context-aware support | Groq-powered response generation |
| Persistent customer context | Hindsight memory integration |
| Interaction history | Local SQLite storage |
| Message risk assessment | Rule-based complaint and risk signals |
| Retention insights | Rule-based churn-risk scoring |
| Customer workspace | Streamlit dashboard |
| Agent coordination | Orchestrator coordinating specialised agents |

## Architecture

```text
Customer message
      |
      v
Streamlit application
      |
      v
Agent orchestrator
  |       |       |        |
  v       v       v        v
Support  Memory  Risk   Retention
Agent    Agent   Agent    Agent
  |       |       |        |
  v       v       v        v
Groq   Hindsight SQLite  Risk signals
      |
      v
Contextual support response
```

The architecture separates responsibilities so individual workflows can be improved and tested independently.

## Technology Stack

- **Language:** Python
- **Application:** Streamlit
- **LLM integration:** Groq API
- **Long-term memory:** Hindsight
- **Local persistence:** SQLite
- **Configuration:** python-dotenv

## Repository Structure

```text
RecallDesk-AI/
├── agents/
│   ├── learning_agent.py
│   ├── memory_agent.py
│   ├── orchestrator.py
│   ├── retention_agent.py
│   ├── risk_agent.py
│   └── support_agent.py
├── backend/
│   ├── agent_tools.py
│   ├── customer_manager.py
│   └── history_manager.py
├── memory/
│   └── hindsight_manager.py
├── data/
├── tests/
├── app.py
├── requirements.txt
├── .env.example
└── README.md
```

## Run Locally

1. Clone the repository:

   ```bash
   git clone https://github.com/Abhirami-2006/RecallDesk-AI.git
   cd RecallDesk-AI
   ```

2. Create and activate a virtual environment.

   **Windows PowerShell**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a local `.env` file based on `.env.example` and add your own service credentials.

5. Start the app:

   ```bash
   streamlit run app.py
   ```

## Configuration

The application uses the following environment variables where configured:

- `GROQ_API_KEY`
- `GROQ_MODEL`
- `HINDSIGHT_API_KEY`
- `HINDSIGHT_API_URL`
- `HINDSIGHT_BANK_ID`

Never commit real credentials, tokens, or local `.env` files.

## Important Notes

- Retention and churn-risk outputs are prototype estimates based on rule-based signals; they are **not** predictions from a trained machine-learning model.
- Generated support responses should be reviewed by a human, especially for complaints, cancellations, payment disputes, and other sensitive cases.
- Hindsight and Groq require valid credentials and service availability.

## Roadmap

- Expand automated tests for agent workflows.
- Improve observability and error handling for external services.
- Evaluate risk signals against labelled examples before making predictive claims.
- Add deployment guidance and reproducible demo data.

---

<div align="center">

Built as an educational software project exploring agent orchestration, customer memory, and AI-assisted support.

</div>
