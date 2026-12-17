
import os
import streamlit as st
from dotenv import load_dotenv

# Load local .env file
load_dotenv(override=True)

# Load Streamlit Cloud Secrets
try:
    for key in [
        "GROQ_API_KEY",
        "HINDSIGHT_API_KEY",
        "HINDSIGHT_API_URL",
        "HINDSIGHT_BANK_ID",
        "GROQ_MODEL",
        "DEMO_USERNAME",
        "DEMO_PASSWORD"
    ]:
        if key in st.secrets:
            os.environ[key] = str(st.secrets[key])
except Exception:
    pass

# Import agents after loading API keys
from agents.orchestrator import handle_customer_message
from backend.customer_manager import (
    get_sample_customers,
    validate_customer_id,
    add_customer
)
from backend.agent_tools import risk_color
from backend.history_manager import (
    initialize_history_db,
    save_interaction,
    get_customer_history
)

from backend.auth_manager import (
    initialize_auth_db,
    admin_exists,
    create_admin,
    verify_login,
    initialize_otp_db,
    get_admin_email,
    send_admin_otp,
    verify_admin_otp
)

initialize_auth_db()
initialize_otp_db()

# Initialize permanent SQLite interaction history.
initialize_history_db()

st.set_page_config(
    page_title="RecallDesk AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- DESIGN SYSTEM --------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #0b1120;
    color: #e5eaf5;
    font-family: 'Inter', sans-serif;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #111b30;
    border-right: 1px solid #25334d;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] p {
    color: #e5eaf5;
}

.hero {
    padding: 30px;
    border-radius: 20px;
    background: linear-gradient(120deg, #172554, #312e81, #164e63);
    border: 1px solid #40517e;
    margin-bottom: 25px;
    box-shadow: 0 12px 35px rgba(0,0,0,.2);
}

.hero h1 {
    font-size: 34px;
    font-weight: 800;
    color: white;
    margin-bottom: 5px;
}

.hero p {
    color: #d4e1ff;
    font-size: 15px;
}

.eyebrow {
    color: #93c5fd;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.metric-card {
    background: linear-gradient(145deg, #17243b, #121c30);
    border: 1px solid #2a3b59;
    padding: 20px;
    border-radius: 16px;
    min-height: 125px;
}

.metric-label {
    color: #9aacc8;
    font-size: 13px;
    font-weight: 500;
}

.metric-value {
    color: #f1f5ff;
    font-size: 29px;
    font-weight: 800;
    margin-top: 10px;
}

.metric-note {
    color: #7dd3fc;
    font-size: 11px;
    margin-top: 5px;
}

.panel {
    background: #131f34;
    border: 1px solid #293b57;
    padding: 20px;
    border-radius: 16px;
    margin-bottom: 15px;
}

.panel-title {
    color: #f1f5f9;
    font-size: 17px;
    font-weight: 700;
}

.muted {
    color: #94a3b8;
    font-size: 13px;
}

.status-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #22c55e;
    margin-right: 7px;
}

div[data-testid="stChatMessage"] {
    background: #142139;
    border: 1px solid #263957;
    border-radius: 14px;
    padding: 12px;
    margin-bottom: 12px;
}

.stButton button {
    border-radius: 10px;
    font-weight: 600;
}

.stTabs [data-baseweb="tab"] {
    color: #a9b8d0;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    color: #93c5fd !important;
}

div[data-testid="stExpander"] {
    background: #121e32;
    border: 1px solid #293b57;
    border-radius: 12px;
}

hr {
    border-color: #293b57;
}

</style>
""", unsafe_allow_html=True)


# -------------------- ADMIN + JUDGE AUTHENTICATION --------------------

if not admin_exists():
    st.subheader("Create administrator account")
    with st.form("create_admin_form"):
        new_username = st.text_input("Administrator username")
        new_password = st.text_input("Administrator password", type="password")
        submitted = st.form_submit_button("Create administrator")
    if submitted:
        success, message = create_admin(new_username, new_password)
        if success:
            st.success(message)
            st.rerun()
        else:
            st.error(message)
    st.stop()

if not st.session_state.get("authenticated_admin"):
    st.title("RecallDesk AI")
    st.subheader("Secure access")

    pending = st.session_state.get("pending_admin")

    if not pending:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in")
        if submitted:
            demo_user = os.getenv("DEMO_USERNAME", "")
            demo_pass = os.getenv("DEMO_PASSWORD", "")
            if demo_user and username == demo_user and password == demo_pass:
                st.session_state.authenticated_admin = demo_user
                st.session_state.user_role = "judge"
                st.rerun()
            else:
                success, message = verify_login(username, password)
                if success:
                    email = get_admin_email(username)
                    if not email:
                        st.error("Admin email is not configured. Contact the administrator.")
                    else:
                        st.session_state.pending_admin = username.strip().lower()
                        sent, msg = send_admin_otp(username)
                        if sent:
                            st.success("OTP sent to your registered email.")
                            st.rerun()
                        else:
                            st.error(msg)
                else:
                    st.error(message)
    else:
        st.info("Enter the six-digit OTP sent to your registered email.")
        with st.form("otp_form"):
            otp = st.text_input("Email OTP", max_chars=6)
            submitted = st.form_submit_button("Verify OTP")
        if submitted:
            success, message = verify_admin_otp(pending, otp.strip())
            if success:
                st.session_state.authenticated_admin = pending
                st.session_state.user_role = "admin"
                del st.session_state["pending_admin"]
                st.success("Admin login successful.")
                st.rerun()
            else:
                st.error(message)
        if st.button("Resend OTP"):
            sent, msg = send_admin_otp(pending)
            st.success(msg) if sent else st.error(msg)

    st.stop()


# -------------------- SESSION STATE --------------------

customers = get_sample_customers()

if "conversations" not in st.session_state:
    st.session_state.conversations = {}

if "active_customer" not in st.session_state:
    st.session_state.active_customer = "demo-customer-001"

if "history_loaded_customers" not in st.session_state:
    st.session_state.history_loaded_customers = set()


# -------------------- SIDEBAR --------------------

with st.sidebar:

    st.markdown("# ?? RecallDesk")
    st.caption("CUSTOMER INTELLIGENCE PLATFORM")
    st.caption(f"Signed in: {st.session_state.authenticated_admin}")

    if st.button("Log out", use_container_width=True):
        del st.session_state["authenticated_admin"]
        st.session_state.pop("user_role", None)
        st.session_state.pop("pending_admin", None)
        st.rerun()

    st.divider()
    if st.session_state.get('user_role') != 'judge':
        st.markdown("### Customer Management")

        with st.expander("? Add New Customer"):
            with st.form("add_customer_form", clear_on_submit=True):
                new_customer_id = st.text_input(
                    "Customer ID",
                    placeholder="e.g. customer-003"
                )
                new_customer_name = st.text_input("Customer Name")
                new_customer_email = st.text_input("Email")
                new_customer_phone = st.text_input("Phone")

                new_customer_segment = st.selectbox(
                    "Customer Segment",
                    ["New customer", "Returning customer", "VIP customer", "At risk"]
                )

                add_submitted = st.form_submit_button(
                    "Add Customer",
                    use_container_width=True
                )

                if add_submitted:
                    success, message = add_customer(
                        new_customer_id,
                        new_customer_name,
                        new_customer_email,
                        new_customer_phone,
                        new_customer_segment
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

    customers = get_sample_customers()
    if st.session_state.get("user_role") == "judge":
        allowed = ("demo-customer-001", "demo-customer-002")
        customers = {cid: customers[cid] for cid in allowed if cid in customers}
    customer_options = list(customers.keys())
    if not customer_options:
        st.error("No demo customers are configured.")
        st.stop()
    if st.session_state.active_customer not in customer_options:
        st.session_state.active_customer = customer_options[0]

    current_index = (
        customer_options.index(st.session_state.active_customer)
        if st.session_state.active_customer in customer_options
        else 0
    )

    selected = st.selectbox(
        "Select Customer",
        customer_options,
        index=current_index,
        format_func=lambda cid: f"{customers[cid]['name']} ({cid})"
    )

    customer_id = selected

    if not validate_customer_id(customer_id):
        st.error("Invalid customer ID.")
        st.stop()

    st.session_state.active_customer = customer_id

    st.divider()
    st.markdown("### System health")

    groq_ready = bool(os.getenv("GROQ_API_KEY"))
    hindsight_ready = bool(os.getenv("HINDSIGHT_API_KEY"))

    st.markdown(
        f'<span class="status-dot"></span>Groq AI {"Online" if groq_ready else "Not configured"}',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<span class="status-dot"></span>Hindsight {"Connected" if hindsight_ready else "Not configured"}',
        unsafe_allow_html=True
    )

    st.caption(
        "Memory system: " +
        os.getenv("HINDSIGHT_BANK_ID", "recalldesk-customers")
    )

    st.divider()
    st.markdown("### Navigation")
    st.caption("Use the dashboard tabs to explore customer support and intelligence.")

    if st.button("Clear visible chat", use_container_width=True):
        st.session_state.conversations[customer_id] = []
        st.rerun()

    st.caption("Prototype environment ? Human review recommended")


# -------------------- CUSTOMER DATA --------------------

conversation = st.session_state.conversations.setdefault(
    customer_id, []
)

# Restore this customer's saved conversations once per Streamlit session.
if customer_id not in st.session_state.history_loaded_customers:
    saved_rows = get_customer_history(customer_id, limit=200)
    restored_conversation = []

    for customer_message, assistant_response, risk_level, created_at in reversed(saved_rows):
        restored_conversation.append({
            "role": "user",
            "content": customer_message,
            "created_at": created_at
        })
        restored_conversation.append({
            "role": "assistant",
            "content": assistant_response,
            "risk": {
                "severity": risk_level,
                "escalate": risk_level in ("medium", "high", "critical"),
                "reason": "Restored from permanent interaction history."
            },
            "memory": "This interaction was restored from SQLite history.",
            "created_at": created_at
        })

    if restored_conversation:
        conversation.extend(restored_conversation)

    st.session_state.history_loaded_customers.add(customer_id)

total_messages = len(conversation)

escalations = sum(
    1 for item in conversation
    if item.get("risk", {}).get("escalate", False)
)

risk_counts = {
    "low": 0,
    "medium": 0,
    "high": 0,
    "critical": 0
}

for item in conversation:
    if item.get("risk"):
        severity = item["risk"].get("severity", "low").lower()
        if severity in risk_counts:
            risk_counts[severity] += 1

assistant_responses = sum(
    1 for item in conversation
    if item["role"] == "assistant"
)


# -------------------- MAIN HEADER --------------------

st.markdown("""
<div class="hero">
    <div class="eyebrow">AI CUSTOMER INTELLIGENCE</div>
    <h1>RecallDesk AI 🧠</h1>
    <p>
        Your intelligent customer support and retention platform.
        Every interaction becomes an opportunity to understand your customers.
    </p>
    <span style="color:#bfdbfe;font-size:12px;">
        PERSISTENT MEMORY &nbsp; • &nbsp;
        MULTI-AGENT AI &nbsp; • &nbsp;
        RISK DETECTION &nbsp; • &nbsp;
        CUSTOMER RETENTION
    </span>
</div>
""", unsafe_allow_html=True)


# -------------------- KPI CARDS --------------------

st.markdown("### 📊 Workspace overview")

k1, k2, k3, k4 = st.columns(4)

metrics = [
    (k1, "💬", "Conversation messages", total_messages, "Current session"),
    (k2, "⚠️", "Escalations detected", escalations, "Current session"),
    (k3, "🧠", "Customer memory", "ACTIVE", "Hindsight integration"),
    (k4, "🤖", "AI responses", assistant_responses, "Generated by Groq")
]

for col, icon, label, value, note in metrics:
    with col:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">{icon} {label}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-note">{note}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.write("")


# -------------------- MAIN NAVIGATION --------------------

chat_tab, intelligence_tab, architecture_tab = st.tabs([
    "💬  Support Workspace",
    "📊  Customer Intelligence",
    "🤖  AI Agent Workflow"
])


# -------------------- SUPPORT CHAT --------------------

with chat_tab:

    left, right = st.columns([2.2, 1])

    with left:

        st.markdown("### Customer conversation")

        st.caption(f"Active customer: `{customer_id}`")

        if not conversation:
            st.info(
                "Welcome! Start a conversation. RecallDesk AI will "
                "retrieve this customer's previous memories."
            )

        for item in conversation:

            with st.chat_message(item["role"]):

                st.markdown(item["content"])

                if item["role"] == "assistant" and item.get("risk"):

                    risk = item["risk"]
                    severity = risk["severity"].upper()

                    st.markdown(
                        f"**Risk assessment:** {severity}"
                    )

                    with st.expander(
                        "🧠 View retrieved memory and risk analysis"
                    ):

                        st.write("**Risk reason**")
                        st.write(risk["reason"])

                        st.write("**Retrieved customer memory**")
                        st.text(
                            item.get(
                                "memory",
                                "No previous memory retrieved."
                            )
                        )

        prompt = st.chat_input(
            "Ask RecallDesk AI about an issue, order or customer request..."
        )

        if prompt:

            conversation.append({
                "role": "user",
                "content": prompt
            })

            with st.spinner(
                "🧠 Researching customer memory and coordinating AI agents..."
            ):

                try:
                    result = handle_customer_message(
                        customer_id,
                        prompt
                    )

                    save_interaction(
                        customer_id,
                        prompt,
                        result["response"],
                        result["risk"]["severity"]
                    )

                    conversation.append({
                        "role": "assistant",
                        "content": result["response"],
                        "risk": result["risk"],
                        "retention": result["retention"],
                        "memory": result["memory"]
                    })

                    st.rerun()

                except Exception as error:
                    conversation.pop()
                    st.error(
                        f"Unable to process the message: {error}"
                    )

    with right:

        st.markdown("### 👤 Customer profile")

        if customer_id in customers:

            profile = customers[customer_id]

            st.markdown(
                f"""
                <div class="panel">
                    <div style="font-size:25px;">👤</div>
                    <div class="panel-title">{profile['name']}</div>
                    <p class="muted">{profile['segment']}</p>
                    <hr>
                    <p class="muted">CUSTOMER ID</p>
                    <b>{customer_id}</b>
                </div>
                """,
                unsafe_allow_html=True
            )

        else:

            st.markdown(
                f"""
                <div class="panel">
                    <div style="font-size:25px;">👤</div>
                    <div class="panel-title">New customer</div>
                    <p class="muted">Profile will grow with interactions.</p>
                    <hr>
                    <p class="muted">CUSTOMER ID</p>
                    <b>{customer_id}</b>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("### ⚡ Current session")

        st.metric("Messages", total_messages)
        st.metric("Escalations", escalations)

        st.markdown("### 🔄 Processing workflow")

        st.markdown("""
        <div class="panel">
            <p>🔍 <b>Memory Researcher</b></p>
            <p class="muted">Retrieves customer history</p>
            <hr>
            <p>💬 <b>Support Specialist</b></p>
            <p class="muted">Generates support responses</p>
            <hr>
            <p>🛡️ <b>Risk Agent</b></p>
            <p class="muted">Checks escalation signals</p>
            <hr>
            <p>🧠 <b>Learning Agent</b></p>
            <p class="muted">Stores new interaction memories</p>
        </div>
        """, unsafe_allow_html=True)


# -------------------- CUSTOMER INTELLIGENCE --------------------

with intelligence_tab:

    st.markdown("### Customer intelligence center")

    st.caption(
        "Conversation history is restored from SQLite and retained across app restarts. "
        "Hindsight separately stores long-term customer memories."
    )

    p1, p2, p3 = st.columns(3)

    p1.metric("Total messages", total_messages)
    p2.metric("AI responses", assistant_responses)
    p3.metric("Risk escalations", escalations)

    st.divider()

    profile_col, risk_col = st.columns(2)

    with profile_col:

        st.markdown("#### 👤 Customer profile")

        st.markdown(
            f"""
            <div class="panel">
                <div class="panel-title">{customers.get(customer_id, {}).get('name', 'New customer')}</div>
                <p class="muted">Customer identifier</p>
                <b>{customer_id}</b>
            </div>
            """,
            unsafe_allow_html=True
        )

        if customer_id in customers:
            st.write(
                "**Segment:**",
                customers[customer_id]["segment"]
            )

        st.markdown("#### 🧠 Memory activity")

        if conversation:

            memory_items = [
                item for item in conversation
                if item.get("role") == "assistant"
            ]

            if memory_items:

                for item in reversed(memory_items[-5:]):

                    with st.expander("Retrieved memory from interaction"):

                        st.text(
                            item.get(
                                "memory",
                                "No memory available."
                            )
                        )

            else:
                st.info("No memory activity yet.")

        else:
            st.info("Start a conversation to see memory activity.")

    with risk_col:

        st.markdown("#### 🛡️ Risk analytics")

        st.metric(
            "Escalation rate",
            f"{(escalations / assistant_responses * 100):.1f}%"
            if assistant_responses else "0%"
        )

        risk_data = {
            "Risk level": ["Low", "Medium", "High", "Critical"],
            "Interactions": [
                risk_counts["low"],
                risk_counts["medium"],
                risk_counts["high"],
                risk_counts["critical"]
            ]
        }

        st.bar_chart(
            risk_data,
            x="Risk level",
            y="Interactions"
        )

        if escalations:
            st.warning(
                f"{escalations} interaction(s) were flagged for escalation."
            )
        else:
            st.success("No escalations detected in this session.")

    st.divider()

    # ---------------- RETENTION INTELLIGENCE ----------------

    st.markdown("### 📊 Customer Retention Intelligence")

    retention_items = [
        item for item in conversation
        if item.get("role") == "assistant"
        and item.get("retention")
    ]

    if retention_items:
        latest_retention = retention_items[-1].get("retention", {})

        retention_score = latest_retention.get("score", 0)
        retention_level = latest_retention.get("level", "LOW")
        retention_reasons = latest_retention.get("reasons", [])
        retention_recommendation = latest_retention.get(
            "recommendation",
            "Continue normal customer support."
        )

        score_col, level_col = st.columns(2)

        score_col.metric(
            "Customer churn risk score",
            f"{retention_score}/100"
        )

        level_col.metric(
            "Retention risk level",
            retention_level
        )

        st.progress(
            min(max(retention_score, 0), 100) / 100
        )

        st.markdown("**Detected reasons**")

        if retention_reasons:
            for reason in retention_reasons:
                st.write(f"• {reason}")
        else:
            st.write("No major retention warning signs detected.")

        st.info(
            f"**Recommended action:** {retention_recommendation}"
        )

        st.caption(
            "Prototype estimate based on rule-based analysis of available interaction history; "
            "not a trained churn prediction model."
        )

    else:
        st.info(
            "Send a customer message to generate retention intelligence."
        )


    st.markdown("#### 🕒 Recent interaction timeline")

    if conversation:

        for item in reversed(conversation[-10:]):

            with st.container(border=True):

                st.markdown(
                    f"**{'👤 Customer' if item['role'] == 'user' else '🤖 RecallDesk AI'}**"
                )

                st.write(item["content"][:500])

                if item.get("risk"):

                    st.caption(
                        f"Risk: {item['risk']['severity'].upper()} | "
                        f"Escalation: {'Required' if item['risk']['escalate'] else 'Not flagged'}"
                    )

    else:

        st.info("No interaction history in this session yet.")

    st.caption(
        "Interaction history is stored in the local SQLite database. "
        "Retrieved long-term memories are stored separately in Hindsight."
    )


# -------------------- AGENT ARCHITECTURE --------------------

with architecture_tab:

    st.markdown("### 🤖 Multi-agent intelligence system")

    st.write(
        "RecallDesk coordinates specialized AI components to understand "
        "customer history, respond to requests and learn from interactions."
    )

    
    agent_details = [
    (
        "01",
        "🔍 Memory Researcher",
        "Retrieves relevant information from the customer's dedicated Hindsight memory bank."
    ),
    (
        "02",
        "💬 Support Specialist",
        "Uses Groq to generate contextual customer support responses."
    ),
    (
        "03",
        "🛡️ Risk & Escalation Agent",
        "Detects potential security, fraud, legal and dissatisfaction signals."
    ),
    (
        "04",
        "📊 Retention Intelligence Agent",
        "Analyses historical customer interactions and estimates churn risk using rule-based scoring."
    ),
    (
        "05",
        "🧠 Learning Agent",
        "Stores customer-reported information for future conversations."
    )
    ]

    for number, name, description in agent_details:

        st.markdown(
            f"""
            <div class="panel">
                <div class="eyebrow">AGENT {number}</div>
                <div class="panel-title">{name}</div>
                <p class="muted">{description}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.info(
        "The workflow above describes the implemented agent architecture. "
        "Individual execution traces are not yet recorded."
    )


# -------------------- FOOTER --------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#8192ac;font-size:12px;">
        RecallDesk AI · Customer Intelligence & Retention Platform<br>
        Prototype build · AI-generated support responses require human review.
    </div>
    """,
    unsafe_allow_html=True
)
