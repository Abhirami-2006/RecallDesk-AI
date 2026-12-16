# RecallDesk AI

**AI Customer Intelligence & Retention Platform**

RecallDesk AI is a multi-agent customer support prototype designed to help businesses retain customer context, identify potential support risks, and understand customer churn signals.

## Key Features

- **AI Customer Support:** Generates contextual support responses using Groq.
- **Persistent Customer Memory:** Uses Hindsight to store and retrieve customer-specific long-term memories.
- **Customer History:** Stores interactions in a local SQLite database.
- **Risk Detection:** Identifies potential customer complaints and high-risk messages.
- **Retention Intelligence:** Estimates churn risk using a rule-based scoring system.
- **Customer Dashboard:** Displays interaction history, memory activity, risk analytics, and retention insights.
- **Multi-Agent Architecture:** Separates support, memory, risk, retention, and learning responsibilities.

## Technology Stack

- Python
- Streamlit
- Groq API
- Hindsight
- SQLite
- python-dotenv

## Project Structure

```text
RecallDesk-AI/
+-- agents/
¦   +-- learning_agent.py
¦   +-- memory_agent.py
¦   +-- orchestrator.py
¦   +-- retention_agent.py
¦   +-- risk_agent.py
¦   +-- support_agent.py
+-- backend/
¦   +-- agent_tools.py
¦   +-- customer_manager.py
¦   +-- history_manager.py
+-- memory/
¦   +-- hindsight_manager.py
+-- data/
+-- tests/
+-- app.py
+-- requirements.txt
+-- .env.example
+-- README.md
```

## Setup

1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file using `.env.example` as a template.
5. Add your own Groq and Hindsight API credentials.
6. Start the application:

```bash
streamlit run app.py
```

## Environment Variables

- `GROQ_API_KEY`
- `HINDSIGHT_API_KEY`
- `HINDSIGHT_API_URL`
- `HINDSIGHT_BANK_ID`
- `GROQ_MODEL`

Never commit API keys or `.env` files.

## Retention Risk Disclaimer

The current churn-risk score is a rule-based prototype estimate derived from available interaction history. It is not a trained machine-learning model and should not be treated as a definitive prediction.

## Prototype Notice

RecallDesk AI is an educational and demonstration prototype. Human review is recommended for sensitive complaints, cancellations, payment disputes, and other high-risk situations.
