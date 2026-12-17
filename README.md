\# RecallDesk AI

\### A Customer Support AI That Remembers, Learns, and Personalizes Every Interaction



RecallDesk AI is an AI-powered customer support and intelligence platform built using Python, Groq, Hindsight, and Streamlit.



Unlike traditional chatbots that treat every conversation independently, RecallDesk uses persistent customer memory to remember previous interactions, understand changing preferences, and generate personalized support responses.



\## 🚀 What We Built



\- AI-powered customer support using Groq.

\- Persistent customer memory using Hindsight.

\- Customer preference tracking and updates.

\- Risk and escalation analysis.

\- Customer retention insights.

\- Six specialized agents working together.

\- Customer history and interaction storage using SQLite.

\- Analytics dashboard with eight chart-based views.

\- Administrator and restricted judge access.



\## 🧠 Hindsight Integration — Our Core Innovation



Hindsight is the long-term memory layer of RecallDesk AI.



It enables our AI system to retain and recall important customer information across multiple interactions, allowing the support agent to respond using previous customer context.



\### How We Use Hindsight



1\. Retain: Important customer interactions and preferences are stored in Hindsight.

2\. Recall: Relevant memories are retrieved when a customer starts a new interaction.

3\. Contextualize: The orchestrator provides the recalled information to the support agent.

4\. Respond: Groq generates a personalized response using the current request and recalled memory.

5\. Update: New information and changed preferences are retained for future interactions.



We use customer-specific memory banks to maintain separate customer contexts.



\### Real Example — Customer Preference Update



Consider a customer who initially prefers email support but later changes their preference to phone support.



RecallDesk:

\- Retains the original preference.

\- Recognizes the updated preference.

\- Retrieves the latest customer context.

\- Responds using phone support instead of the outdated email preference.



During development, we identified and fixed a preference-update issue involving preference recognition, memory context, and response generation.



This demonstrates how Hindsight helps AI agents maintain continuity and respond consistently as customer preferences change.



\## 🏗️ System Architecture



```text

&#x20;             Customer

&#x20;                |

&#x20;                v

&#x20;        Streamlit Dashboard

&#x20;                |

&#x20;                v

&#x20;           Orchestrator

&#x20;                |

&#x20;      +---------+---------+

&#x20;      |         |         |

&#x20;      v         v         v

&#x20;   Memory    Support     Risk

&#x20;    Agent     Agent     Agent

&#x20;      |         |         |

&#x20;      v         v         v

&#x20;  Hindsight   Groq    Risk Analysis

&#x20;      |

&#x20;  Retain / Recall

&#x20;      |

&#x20;      v

&#x20;Customer Context

&#x20;      |

&#x20;      v

&#x20;Personalized Response



&#x20;Additional Agents:

&#x20;- Retention Agent

&#x20;- Learning Agent



&#x20;SQLite:

&#x20;Customer and Interaction History

```



\## 🤖 Specialized AI Agents



| Agent | Responsibility |

|---|---|

| Orchestrator | Coordinates the complete workflow |

| Memory Agent | Handles customer memory using Hindsight |

| Support Agent | Generates personalized support responses |

| Risk Agent | Identifies potential risks and escalations |

| Retention Agent | Provides customer retention insights |

| Learning Agent | Supports insights from previous interactions |



\## 📊 Key Features and Outcomes



\- Persistent memory across conversations.

\- Customer-specific memory retrieval.

\- Updated preference recognition.

\- Context-aware AI responses.

\- Customer interaction history.

\- Risk and retention insights.

\- Eight chart-based dashboard views.

\- Role-based access for administrators and judges.



\## 🛠️ Technology Stack



| Component | Technology |

|---|---|

| Frontend and Dashboard | Streamlit |

| AI Language Model | Groq |

| Persistent Agent Memory | Hindsight |

| Programming Language | Python |

| Database | SQLite |

| Authentication | Password hashing, OTP and sessions |

| Configuration | Environment variables |



\## ⚙️ Run Locally



\### 1. Clone the repository



```bash

git clone https://github.com/Abhirami-2006/RecallDesk-AI.git

cd RecallDesk-AI

```



\### 2. Create a virtual environment



```bash

python -m venv .venv

```



Activate it on Windows:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Configure environment variables



Create a `.env` file containing the required:



\- Groq API key.

\- Hindsight connection configuration.

\- Application authentication settings.

\- Demo account credentials.



Never upload API keys, passwords, or `.env` files to GitHub.



\### 5. Run the application



```bash

python -m streamlit run app.py

```



\## ☁️ Hindsight Integration and Deployment



\### Hindsight Integration



RecallDesk integrates Hindsight through its Python client.



Hindsight provides:

\- Long-term memory retention.

\- Relevant customer memory retrieval.

\- Customer-specific memory context.

\- Persistent information across interactions.



The Hindsight connection is configured using environment variables.



\### Application Deployment



The verified local application run command is:



```bash

python -m streamlit run app.py

```



Application hosting details:



\- Hosting platform: Add your actual deployment platform.

\- Live application URL: Add your working public URL.



A local Streamlit address is not accessible to remote judges. Make sure the deployed application is publicly accessible before submission.



\## 🔐 JUDGE DEMO ACCESS



\### Evaluation Login Credentials



| Detail | Value |

|---|---|

| Application URL | Your deployed application URL |

| Username | `judge` |

| Password | GFX4FpWlveUEW6zVIq1d-Hyy57Q0MMQq |



\### What Judges Can Explore



\- Sample customer profiles.

\- AI-powered customer support.

\- Hindsight memory retention and recall.

\- Customer preference updates.

\- Customer insights and analytics.



\### Access Permissions



\- Restricted demo access.

\- No administrator settings.

\- No unrestricted customer management.

\- No administrator OTP required.



The judge account is separate from the administrator account and is intended for project evaluation.



\*\*Welcome to RecallDesk AI — experience customer support with persistent AI memory!\*\*



\## 🏆 Hackathon Submission Deliverables



Our submission demonstrates the practical application of Hindsight-powered agent memory.



| Hackathon Requirement | Deliverable |

|---|---|

| GitHub Repository | Clean and documented source code |

| Demo Video | 2–5 minute project walkthrough |

| Live Project Demo | Interactive application demonstration |

| Technical Article | Project implementation and Hindsight integration |

| LinkedIn Post | Project introduction and article promotion |

| Hindsight Explanation | Demonstration of memory retention and recall |



\### What Our Demonstration Highlights



1\. The customer support problem we address.

2\. How Hindsight retains customer information.

3\. How the agent recalls previous customer context.

4\. How preference changes are recognized.

5\. How the orchestrator and specialized agents work together.

6\. How persistent memory improves the customer support experience.



\## ⚠️ Current Prototype Limitations



\- Risk and retention insights currently use rule-based logic.

\- The prototype requires further production security testing.

\- Deployment availability must be verified before evaluation.

\- Further testing is required for scalability and reliability.



\## 🔮 Future Scope



\- Advanced predictive customer-risk analysis.

\- Improved memory and learning workflows.

\- More detailed customer intelligence.

\- Production-grade security and deployment.

\- Scalable multi-customer support.



\## 🙌 Acknowledgements



\- \[Hindsight](https://github.com/hindsightai/hindsight) — Persistent AI agent memory.

\- \[Groq](https://groq.com/) — AI language model inference.



\---



\### RecallDesk AI



\*\*Support that remembers, understands, and improves.\*\*

