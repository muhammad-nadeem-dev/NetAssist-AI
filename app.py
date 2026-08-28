import json

import pandas as pd
import streamlit as st

from src.agents.chat_agent import NetworkChatAgent
from src.agents.config_analyzer_agent import ConfigAnalyzerAgent
from src.agents.orchestrator import NetworkOrchestrator
from src.agents.report_agent import ReportAgent
from src.agents.ticket_agent import TicketAgent
from src.agents.troubleshooter_agent import TroubleshooterAgent
from src.auth import authenticate_user, register_user
from src.config import settings
from src.database import init_db
from src.services.config_service import (
    list_config_analyses,
    save_config_analysis,
)
from src.services.document_service import (
    delete_document,
    list_documents,
    save_and_index_pdf,
)
from src.services.incident_service import (
    create_incident,
    get_incident_stats,
    list_incidents,
    update_incident_status,
)
from src.services.report_service import (
    list_reports,
    save_report,
)
from src.services.network_tool_service import (
    analyze_ip,
    calculate_subnet,
    dns_lookup,
    ping_host,
)
from src.services.ticket_service import (
    create_ticket,
    get_ticket_stats,
    list_tickets,
    update_ticket_status,
)
from src.ui.components import (
    api_key_warning,
    confidence_bar,
    hero,
    severity_badge,
)
from src.ui.styles import APP_CSS


st.set_page_config(
    page_title="NetAssist AI",
    page_icon="🌐",
    layout="wide",
)

st.markdown(
    APP_CSS,
    unsafe_allow_html=True
)

init_db()


if "user" not in st.session_state:
    st.session_state.user = None

if "diagnosis_result" not in st.session_state:
    st.session_state.diagnosis_result = None

if "config_result" not in st.session_state:
    st.session_state.config_result = None

if "network_chat_history" not in st.session_state:
    st.session_state.network_chat_history = []


def require_api() -> bool:
    if not settings.api_ready:
        api_key_warning()
        return False

    return True


def login_page():

    st.markdown(
        '<div style="text-align:center;margin:20px 0 30px 0;">'
        '<span style="display:inline-block;padding:9px 18px;border-radius:30px;'
        'border:1px solid rgba(32,217,255,.30);background:rgba(32,217,255,.06);'
        'color:#20d9ff;font-size:13px;font-weight:800;letter-spacing:1px;">'
        '&#9679;&nbsp;&nbsp; NETASSIST AI SYSTEM ONLINE'
        '</span></div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(
        [1.12, 0.88],
        gap="large"
    )

    with left:

        st.markdown(
            '<div style="padding:48px 42px;border-radius:24px;'
            'border:1px solid rgba(32,217,255,.18);'
            'background:linear-gradient(145deg,#0d2940,#071726);'
            'box-shadow:0 25px 70px rgba(0,0,0,.30);min-height:540px;">'

            '<div style="width:64px;height:64px;border-radius:18px;'
            'background:linear-gradient(135deg,#20d9ff,#3b82f6);'
            'display:flex;align-items:center;justify-content:center;'
            'font-size:30px;font-weight:900;color:#06111f;'
            'margin-bottom:28px;">N</div>'

            '<div style="color:#20d9ff;font-size:12px;font-weight:800;'
            'letter-spacing:2px;margin-bottom:12px;">'
            'AI-POWERED NETWORK OPERATIONS'
            '</div>'

            '<div style="color:white;font-size:46px;line-height:1.05;'
            'font-weight:900;letter-spacing:-2px;margin-bottom:18px;">'
            'NetAssist AI'
            '</div>'

            '<div style="color:#9db6ca;font-size:17px;line-height:1.65;'
            'margin-bottom:34px;max-width:550px;">'
            'Intelligent network troubleshooting, configuration analysis, '
            'knowledge retrieval and IT helpdesk automation in one workspace.'
            '</div>'

            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;">'

            '<div style="padding:18px;border-radius:14px;'
            'background:#0b2236;border:1px solid rgba(32,217,255,.13);">'
            '<div style="color:#20d9ff;font-size:13px;font-weight:800;">01</div>'
            '<div style="color:white;font-weight:800;margin-top:8px;">'
            'AI Troubleshooting</div>'
            '<div style="color:#829db5;font-size:13px;margin-top:5px;">'
            'Diagnose network failures intelligently.</div>'
            '</div>'

            '<div style="padding:18px;border-radius:14px;'
            'background:#0b2236;border:1px solid rgba(32,217,255,.13);">'
            '<div style="color:#20d9ff;font-size:13px;font-weight:800;">02</div>'
            '<div style="color:white;font-weight:800;margin-top:8px;">'
            'Config Analyzer</div>'
            '<div style="color:#829db5;font-size:13px;margin-top:5px;">'
            'Review Cisco router and switch configs.</div>'
            '</div>'

            '<div style="padding:18px;border-radius:14px;'
            'background:#0b2236;border:1px solid rgba(32,217,255,.13);">'
            '<div style="color:#20d9ff;font-size:13px;font-weight:800;">03</div>'
            '<div style="color:white;font-weight:800;margin-top:8px;">'
            'Knowledge Engine</div>'
            '<div style="color:#829db5;font-size:13px;margin-top:5px;">'
            'Use your own networking PDFs with RAG.</div>'
            '</div>'

            '<div style="padding:18px;border-radius:14px;'
            'background:#0b2236;border:1px solid rgba(32,217,255,.13);">'
            '<div style="color:#20d9ff;font-size:13px;font-weight:800;">04</div>'
            '<div style="color:white;font-weight:800;margin-top:8px;">'
            'Network Utilities</div>'
            '<div style="color:#829db5;font-size:13px;margin-top:5px;">'
            'Ping, DNS, IP and subnet tools.</div>'
            '</div>'

            '</div>'

            '<div style="margin-top:32px;color:#56738c;font-size:11px;'
            'font-weight:700;letter-spacing:1.3px;">'
            'SECURE ACCESS &nbsp; | &nbsp; AI AGENTS &nbsp; | &nbsp; NETWORK INTELLIGENCE'
            '</div>'

            '</div>',
            unsafe_allow_html=True
        )

    with right:

        st.markdown(
            '<div style="padding-top:28px;margin-bottom:20px;">'
            '<div style="color:white;font-size:32px;font-weight:900;'
            'letter-spacing:-1px;">Welcome to NetAssist</div>'
            '<div style="color:#829db5;font-size:14px;margin-top:8px;">'
            'Access your intelligent network operations workspace.'
            '</div></div>',
            unsafe_allow_html=True
        )

        login_tab, register_tab = st.tabs(
            [
                "Sign In",
                "Create Account"
            ]
        )

        with login_tab:

            st.write("")

            with st.form(
                "login_form",
                clear_on_submit=False
            ):

                email = st.text_input(
                    "Email Address",
                    placeholder="you@example.com"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password"
                )

                st.caption(
                    "Secure authentication for your NetAssist workspace."
                )

                login_button = st.form_submit_button(
                    "Sign In to NetAssist",
                    use_container_width=True
                )

            if login_button:

                user = authenticate_user(
                    email,
                    password
                )

                if user:
                    st.session_state.user = user
                    st.rerun()

                else:
                    st.error(
                        "Invalid email or password."
                    )

        with register_tab:

            st.write("")

            with st.form(
                "register_form",
                clear_on_submit=False
            ):

                name = st.text_input(
                    "Full Name",
                    placeholder="Your full name"
                )

                register_email = st.text_input(
                    "Email Address",
                    placeholder="you@example.com",
                    key="register_email"
                )

                register_password = st.text_input(
                    "Create Password",
                    type="password",
                    placeholder="Create a secure password",
                    key="register_password"
                )

                st.caption(
                    "Create your private NetAssist AI account."
                )

                register_button = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

            if register_button:

                success, message = register_user(
                    name,
                    register_email,
                    register_password
                )

                if success:
                    st.success(message)
                    st.info(
                        "Account created. You can now sign in."
                    )

                else:
                    st.error(message)

        st.markdown(
            '<div style="margin-top:35px;padding-top:20px;'
            'border-top:1px solid rgba(115,160,194,.12);'
            'text-align:center;color:#56738c;font-size:11px;'
            'letter-spacing:1px;">'
            'NETASSIST AI &nbsp; ? &nbsp; NETWORK OPERATIONS PLATFORM'
            '</div>',
            unsafe_allow_html=True
        )

def dashboard_page(
    user_id: int,
    name: str
):
    hero(
        "Network Operations Center",
        f"Welcome back, {name}. Monitor your AI-powered network support environment."
    )

    ticket_stats = get_ticket_stats(user_id)
    incident_stats = get_incident_stats(user_id)
    documents = list_documents(user_id)
    analyses = list_config_analyses(user_id)

    # Top system status
    st.markdown(
        """
        <div class="status-card">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap;">
                <div>
                    <div style="font-size:13px;color:#8fa9c1;">NETASSIST CONTROL CENTER</div>
                    <div style="font-size:22px;font-weight:800;color:#ffffff;margin-top:4px;">
                        AI Network Operations Environment
                    </div>
                </div>
                <div style="
                    padding:8px 14px;
                    border-radius:20px;
                    border:1px solid rgba(46,230,166,.30);
                    background:rgba(46,230,166,.08);
                    color:#2ee6a6;
                    font-weight:700;
                ">
                    ? SYSTEM ONLINE
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    # Main metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Open Tickets",
        ticket_stats["open"],
        help="Tickets currently requiring attention"
    )

    col2.metric(
        "Network Incidents",
        incident_stats["total"],
        help="Total incidents analyzed by NetAssist AI"
    )

    col3.metric(
        "Knowledge Sources",
        len(documents),
        help="Indexed networking PDFs available to RAG"
    )

    col4.metric(
        "AI Confidence",
        f"{incident_stats['average_confidence']}%",
        help="Average confidence across saved incident diagnoses"
    )

    st.write("")

    left, right = st.columns([1.5, 1])

    with left:
        st.subheader("Recent Network Incidents")

        incidents = list_incidents(user_id)

        if incidents:
            dataframe = pd.DataFrame(incidents[:8])

            visible_columns = [
                "title",
                "confidence",
                "status",
                "created_at",
            ]

            st.dataframe(
                dataframe[visible_columns],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info(
                "No incidents yet. Use Network Troubleshooter to run your first AI diagnosis."
            )

        st.write("")
        st.subheader("Helpdesk Overview")

        t1, t2, t3 = st.columns(3)

        t1.metric(
            "Total",
            ticket_stats["total"]
        )

        t2.metric(
            "Resolved",
            ticket_stats["resolved"]
        )

        t3.metric(
            "Critical",
            ticket_stats["critical"]
        )

    with right:
        st.subheader("AI Infrastructure")

        api_status = "CONNECTED" if settings.api_ready else "NOT CONFIGURED"
        api_color = "#2ee6a6" if settings.api_ready else "#ffb347"

        st.markdown(
            f"""
            <div class="status-card">
                <div style="font-size:12px;color:#8fa9c1;">AI ENGINE</div>
                <div style="font-size:18px;font-weight:800;margin-top:5px;">
                    Groq Intelligence
                </div>
                <div style="margin-top:10px;color:{api_color};font-weight:700;">
                    ? {api_status}
                </div>
                <div style="margin-top:8px;color:#8fa9c1;font-size:13px;">
                    {settings.groq_model}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div class="status-card">
                <div style="font-size:12px;color:#8fa9c1;">RAG KNOWLEDGE ENGINE</div>
                <div style="font-size:18px;font-weight:800;margin-top:5px;">
                    Network Knowledge Base
                </div>
                <div style="margin-top:10px;color:#20d9ff;font-weight:700;">
                    {len(documents)} Indexed Documents
                </div>
                <div style="margin-top:8px;color:#8fa9c1;font-size:13px;">
                    Local semantic embeddings enabled
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div class="status-card">
                <div style="font-size:12px;color:#8fa9c1;">CONFIG INTELLIGENCE</div>
                <div style="font-size:18px;font-weight:800;margin-top:5px;">
                    Device Analyzer
                </div>
                <div style="margin-top:10px;color:#3b82f6;font-weight:700;">
                    {len(analyses)} Configurations Analyzed
                </div>
                <div style="margin-top:8px;color:#8fa9c1;font-size:13px;">
                    Cisco IOS and network configuration review
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    st.subheader("NetAssist Agent Stack")

    a1, a2, a3, a4 = st.columns(4)

    with a1:
        st.markdown(
            """
            <div class="status-card">
                <div style="font-size:28px;">??</div>
                <b>Troubleshooter</b>
                <div class="small-muted">Diagnoses network failures and recommends commands.</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with a2:
        st.markdown(
            """
            <div class="status-card">
                <div style="font-size:28px;">??</div>
                <b>Config Analyzer</b>
                <div class="small-muted">Reviews router and switch configurations.</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with a3:
        st.markdown(
            """
            <div class="status-card">
                <div style="font-size:28px;">??</div>
                <b>Ticket Agent</b>
                <div class="small-muted">Classifies and prioritizes IT support requests.</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with a4:
        st.markdown(
            """
            <div class="status-card">
                <div style="font-size:28px;">??</div>
                <b>Report Agent</b>
                <div class="small-muted">Creates professional incident documentation.</div>
            </div>
            """,
            unsafe_allow_html=True
        )

def knowledge_base_page(
    user_id: int
):
    hero(
        "📚 Knowledge Base",
        "Upload networking manuals, CCNA notes and troubleshooting documentation for RAG."
    )

    uploaded_file = st.file_uploader(
        "Upload a text-based PDF",
        type=["pdf"]
    )

    if uploaded_file:
        if st.button(
            "Process & Index PDF",
            type="primary"
        ):
            with st.spinner(
                "Extracting text and creating local embeddings..."
            ):
                try:
                    result = save_and_index_pdf(
                        user_id,
                        uploaded_file,
                        document_type="knowledge"
                    )

                    st.success(
                        f"Indexed {result['file_name']} — "
                        f"{result['pages']} pages, "
                        f"{result['chunks']} chunks."
                    )

                    st.rerun()

                except Exception as error:
                    st.error(
                        str(error)
                    )

    st.divider()

    st.subheader(
        "Indexed Documents"
    )

    documents = list_documents(
        user_id
    )

    if not documents:
        st.info(
            "No knowledge-base documents uploaded yet."
        )

        return

    for document in documents:
        columns = st.columns(
            [5, 1]
        )

        columns[0].write(
            f"**{document['file_name']}**"
        )

        columns[0].caption(
            f"{document['page_count']} pages · "
            f"{document['document_type']}"
        )

        if columns[1].button(
            "Delete",
            key=f"delete_document_{document['id']}"
        ):
            delete_document(
                user_id,
                document["id"]
            )

            st.rerun()


def troubleshooter_page(
    user_id: int
):
    hero(
        "🛠️ Network Troubleshooter",
        "Describe network symptoms and let the AI identify likely causes and diagnostic steps."
    )

    if not require_api():
        return

    title = st.text_input(
        "Incident Title",
        placeholder="Example: Users cannot access the internet"
    )

    symptoms = st.text_area(
        "Symptoms / Diagnostic Output",
        placeholder=(
            "Example:\n"
            "PC IP: 192.168.10.25\n"
            "Gateway ping: Success\n"
            "Ping 8.8.8.8: Success\n"
            "nslookup google.com: Failed"
        ),
        height=230
    )

    if st.button(
        "Run AI Diagnosis",
        type="primary",
        disabled=not symptoms.strip()
    ):
        with st.spinner(
            "Troubleshooter Agent is analyzing the issue..."
        ):
            try:
                result = TroubleshooterAgent().diagnose(
                    user_id=user_id,
                    symptoms=symptoms
                )

                st.session_state.diagnosis_result = result

                actions_text = "\n".join(
                    result.get(
                        "recommended_actions",
                        []
                    )
                )

                create_incident(
                    user_id=user_id,
                    title=title or "Network Incident",
                    symptoms=symptoms,
                    diagnosis=result.get(
                        "diagnosis",
                        ""
                    ),
                    root_cause=result.get(
                        "root_cause",
                        ""
                    ),
                    recommended_actions=actions_text,
                    confidence=result.get(
                        "confidence",
                        0
                    )
                )

                st.success(
                    "Diagnosis completed and saved."
                )

            except Exception as error:
                st.error(
                    str(error)
                )

    result = st.session_state.diagnosis_result

    if not result:
        return

    st.divider()

    st.subheader(
        "Diagnosis"
    )

    st.markdown(
        f"### {result.get('diagnosis', 'Unknown')}"
    )

    severity_badge(
        result.get(
            "severity",
            "Unknown"
        )
    )

    confidence_bar(
        result.get(
            "confidence",
            0
        )
    )

    st.write(
        "**Likely Root Cause**"
    )

    st.write(
        result.get(
            "root_cause",
            ""
        )
    )

    st.write(
        "**Reasoning Summary**"
    )

    st.write(
        result.get(
            "reasoning_summary",
            ""
        )
    )

    st.subheader(
        "Recommended Checks"
    )

    for item in result.get(
        "recommended_checks",
        []
    ):
        st.write(
            f"- {item}"
        )

    st.subheader(
        "Diagnostic Commands"
    )

    for command in result.get(
        "recommended_commands",
        []
    ):
        st.code(
            command
        )

    st.subheader(
        "Recommended Actions"
    )

    for action in result.get(
        "recommended_actions",
        []
    ):
        st.write(
            f"- {action}"
        )

    sources = result.get(
        "sources",
        []
    )

    if sources:
        with st.expander(
            "Knowledge Base Sources"
        ):
            for source in sources:
                st.write(
                    f"{source['file_name']} — "
                    f"Page {source['page_number']} — "
                    f"Similarity {source['score']}"
                )


def config_analyzer_page(
    user_id: int
):
    hero(
        "⚙️ Configuration Analyzer",
        "Analyze Cisco router or switch configurations for mistakes, risks and verification steps."
    )

    if not require_api():
        return

    device_name = st.text_input(
        "Device Name",
        placeholder="Example: R1-Core"
    )

    config_text = st.text_area(
        "Paste Device Configuration",
        placeholder=(
            "Example:\n"
            "hostname R1\n"
            "interface GigabitEthernet0/0\n"
            " ip address 192.168.1.1 255.255.255.0\n"
            " no shutdown"
        ),
        height=350
    )

    if st.button(
        "Analyze Configuration",
        type="primary",
        disabled=not config_text.strip()
    ):
        with st.spinner(
            "Configuration Analyzer Agent is reviewing the device..."
        ):
            try:
                result = ConfigAnalyzerAgent().analyze(
                    config_text=config_text,
                    device_name=device_name or "Unknown Device"
                )

                st.session_state.config_result = result

                save_config_analysis(
                    user_id=user_id,
                    device_name=device_name or "Unknown Device",
                    config_text=config_text,
                    findings=json.dumps(
                        result,
                        indent=2
                    ),
                    risk_level=result.get(
                        "risk_level",
                        "Unknown"
                    )
                )

                st.success(
                    "Configuration analysis completed and saved."
                )

            except Exception as error:
                st.error(
                    str(error)
                )

    result = st.session_state.config_result

    if not result:
        return

    st.divider()

    st.subheader(
        "Analysis Result"
    )

    st.write(
        f"**Risk Level:** `{result.get('risk_level', 'Unknown')}`"
    )

    st.write(
        result.get(
            "summary",
            ""
        )
    )

    findings = result.get(
        "findings",
        []
    )

    if findings:
        st.subheader(
            "Findings"
        )

        for index, finding in enumerate(
            findings,
            start=1
        ):
            with st.expander(
                f"{index}. "
                f"{finding.get('category', 'General')} — "
                f"{finding.get('severity', 'Unknown')}"
            ):
                st.write(
                    f"**Issue:** {finding.get('issue', '')}"
                )

                st.write(
                    f"**Evidence:** {finding.get('evidence', '')}"
                )

                st.write(
                    f"**Recommendation:** {finding.get('recommendation', '')}"
                )

    commands = result.get(
        "recommended_verification_commands",
        []
    )

    if commands:
        st.subheader(
            "Verification Commands"
        )

        for command in commands:
            st.code(
                command
            )


def tickets_page(
    user_id: int
):
    hero(
        "🎫 IT Helpdesk Tickets",
        "Use AI to classify tickets by category and severity."
    )

    if not require_api():
        return

    title = st.text_input(
        "Ticket Title"
    )

    description = st.text_area(
        "Ticket Description",
        height=160
    )

    if st.button(
        "Classify & Create Ticket",
        type="primary",
        disabled=not title.strip() or not description.strip()
    ):
        with st.spinner(
            "Ticket Agent is triaging the request..."
        ):
            try:
                result = TicketAgent().classify_ticket(
                    title,
                    description
                )

                create_ticket(
                    user_id=user_id,
                    title=title,
                    description=description,
                    category=result.get(
                        "category",
                        "Other"
                    ),
                    severity=result.get(
                        "severity",
                        "Medium"
                    ),
                    ai_summary=result.get(
                        "summary",
                        ""
                    )
                )

                st.success(
                    "Ticket created successfully."
                )

                st.write(
                    f"**Category:** {result.get('category', 'Other')}"
                )

                st.write(
                    f"**Severity:** {result.get('severity', 'Medium')}"
                )

                st.write(
                    f"**Likely Issue:** {result.get('likely_issue', '')}"
                )

                st.write(
                    f"**Next Step:** {result.get('recommended_next_step', '')}"
                )

            except Exception as error:
                st.error(
                    str(error)
                )

    st.divider()

    st.subheader(
        "Ticket History"
    )

    tickets = list_tickets(
        user_id
    )

    if not tickets:
        st.info(
            "No tickets created yet."
        )

        return

    for ticket in tickets:
        with st.expander(
            f"#{ticket['id']} — {ticket['title']} "
            f"[{ticket['severity']}]"
        ):
            st.write(
                ticket["description"]
            )

            st.write(
                f"**Category:** {ticket['category']}"
            )

            st.write(
                f"**AI Summary:** {ticket['ai_summary'] or '-'}"
            )

            new_status = st.selectbox(
                "Status",
                [
                    "Open",
                    "In Progress",
                    "Resolved",
                    "Closed"
                ],
                index=[
                    "Open",
                    "In Progress",
                    "Resolved",
                    "Closed"
                ].index(
                    ticket["status"]
                ),
                key=f"ticket_status_{ticket['id']}"
            )

            if new_status != ticket["status"]:
                update_ticket_status(
                    user_id,
                    ticket["id"],
                    new_status
                )

                st.rerun()


def reports_page(
    user_id: int
):
    hero(
        "📄 Incident Reports",
        "Generate professional network incident documentation from analyzed incidents."
    )

    if not require_api():
        return

    incidents = list_incidents(
        user_id
    )

    if not incidents:
        st.info(
            "Run at least one network diagnosis first."
        )

    else:
        incident_options = {
            f"#{incident['id']} — {incident['title']}":
            incident
            for incident in incidents
        }

        selected_label = st.selectbox(
            "Select Incident",
            list(
                incident_options.keys()
            )
        )

        selected = incident_options[
            selected_label
        ]

        if st.button(
            "Generate Professional Report",
            type="primary"
        ):
            with st.spinner(
                "Report Agent is preparing documentation..."
            ):
                try:
                    report = ReportAgent().generate_incident_report(
                        title=selected["title"],
                        symptoms=selected["symptoms"],
                        diagnosis=selected["diagnosis"] or "",
                        root_cause=selected["root_cause"] or "",
                        recommended_actions=selected["recommended_actions"] or "",
                        confidence=selected["confidence"]
                    )

                    save_report(
                        user_id=user_id,
                        report_type="Incident Report",
                        title=selected["title"],
                        content=report
                    )

                    st.markdown(
                        report
                    )

                    st.download_button(
                        "Download Report",
                        data=report,
                        file_name=(
                            f"netassist_incident_"
                            f"{selected['id']}.md"
                        ),
                        mime="text/markdown"
                    )

                except Exception as error:
                    st.error(
                        str(error)
                    )

    st.divider()

    st.subheader(
        "Saved Reports"
    )

    reports = list_reports(
        user_id
    )

    for report in reports[:10]:
        with st.expander(
            f"{report['title']} — {report['created_at']}"
        ):
            st.markdown(
                report["content"]
            )




def ai_network_chat_page(
    user_id: int
):
    hero(
        "?? AI Network Assistant",
        "Ask networking, Cisco, CCNA and IT troubleshooting questions using NetAssist AI."
    )

    if not require_api():
        return

    documents = list_documents(
        user_id
    )

    document_options = {
        "All Knowledge Sources": None
    }

    for document in documents:
        document_options[
            document["file_name"]
        ] = document["id"]

    top_left, top_right = st.columns(
        [4, 1]
    )

    with top_left:
        selected_document = st.selectbox(
            "Knowledge Source",
            list(
                document_options.keys()
            ),
            help=(
                "Choose a specific uploaded PDF or search "
                "across all indexed knowledge."
            )
        )

    with top_right:
        st.write("")
        st.write("")

        if st.button(
            "Clear Chat",
            use_container_width=True
        ):
            st.session_state.network_chat_history = []
            st.rerun()

    selected_document_id = document_options[
        selected_document
    ]

    st.caption(
        "NetAssist can explain concepts, troubleshoot issues, "
        "suggest Cisco commands and reference your uploaded documentation."
    )

    st.divider()

    history = st.session_state.network_chat_history

    if not history:
        st.markdown(
            """
            <div class="status-card">
                <div style="font-size:24px;margin-bottom:8px;">??</div>
                <div style="font-size:18px;font-weight:800;">
                    Ask NetAssist anything about networking
                </div>
                <div class="small-muted" style="margin-top:8px;">
                    Example questions:
                    <br>? Why can I ping 8.8.8.8 but not google.com?
                    <br>? Explain VLAN trunking in simple terms.
                    <br>? Which Cisco commands should I use to troubleshoot OSPF?
                    <br>? Analyze why a DHCP client is not receiving an IP.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    for message in history:
        role = message.get(
            "role",
            "assistant"
        )

        with st.chat_message(
            role
        ):
            st.markdown(
                message.get(
                    "content",
                    ""
                )
            )

            sources = message.get(
                "sources",
                []
            )

            if sources:
                with st.expander(
                    "?? Knowledge Sources"
                ):
                    for source in sources:
                        st.write(
                            f"**{source['file_name']}** ? "
                            f"Page {source['page_number']} ? "
                            f"Similarity: {source['score']}"
                        )

    user_message = st.chat_input(
        "Ask NetAssist about networking, Cisco, troubleshooting..."
    )

    if user_message:
        st.session_state.network_chat_history.append(
            {
                "role": "user",
                "content": user_message
            }
        )

        with st.chat_message(
            "user"
        ):
            st.markdown(
                user_message
            )

        with st.chat_message(
            "assistant"
        ):
            with st.spinner(
                "NetAssist is analyzing..."
            ):
                try:
                    agent = NetworkChatAgent()

                    result = agent.answer(
                        user_id=user_id,
                        message=user_message,
                        history=st.session_state.network_chat_history,
                        document_id=selected_document_id
                    )

                    answer = result.get(
                        "answer",
                        ""
                    )

                    sources = result.get(
                        "sources",
                        []
                    )

                    st.markdown(
                        answer
                    )

                    if sources:
                        with st.expander(
                            "?? Knowledge Sources"
                        ):
                            for source in sources:
                                st.write(
                                    f"**{source['file_name']}** ? "
                                    f"Page {source['page_number']} ? "
                                    f"Similarity: {source['score']}"
                                )

                    st.session_state.network_chat_history.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        }
                    )

                except Exception as error:
                    st.error(
                        str(error)
                    )

def network_tools_page():
    hero(
        "??? Network Utility Center",
        "Run essential network diagnostics, DNS checks, IP analysis and subnet calculations."
    )

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "?? Ping Test",
            "?? DNS Lookup",
            "?? IP Analyzer",
            "?? Subnet Calculator",
        ]
    )

    with tab1:
        st.subheader("Ping Connectivity Test")
        st.caption(
            "Test whether a host or IP address is reachable from the NetAssist system."
        )

        ping_target = st.text_input(
            "Host or IP",
            placeholder="8.8.8.8 or google.com",
            key="ping_target"
        )

        ping_count = st.slider(
            "Ping Count",
            min_value=1,
            max_value=6,
            value=4
        )

        if st.button(
            "Run Ping Test",
            type="primary",
            key="run_ping"
        ):
            try:
                with st.spinner("Running connectivity test..."):
                    result = ping_host(
                        ping_target,
                        ping_count
                    )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Target",
                    result["host"]
                )

                col2.metric(
                    "Status",
                    "Reachable"
                    if result["reachable"]
                    else "Unreachable"
                )

                if result["reachable"]:
                    st.success("Host responded successfully.")
                else:
                    st.warning(
                        "Host did not respond successfully."
                    )

                st.code(
                    result["output"],
                    language="text"
                )

            except Exception as error:
                st.error(str(error))

    with tab2:
        st.subheader("DNS Resolution")
        st.caption(
            "Resolve a hostname and inspect returned IP addresses."
        )

        dns_target = st.text_input(
            "Domain / Hostname",
            placeholder="cisco.com",
            key="dns_target"
        )

        if st.button(
            "Resolve DNS",
            type="primary",
            key="run_dns"
        ):
            try:
                with st.spinner("Resolving hostname..."):
                    result = dns_lookup(
                        dns_target
                    )

                st.success(
                    f"Found {result['count']} address(es)."
                )

                for address in result["addresses"]:
                    st.code(address)

            except Exception as error:
                st.error(str(error))

    with tab3:
        st.subheader("IP Address Analyzer")
        st.caption(
            "Inspect IP version, scope and address characteristics."
        )

        ip_target = st.text_input(
            "IP Address",
            placeholder="192.168.1.10",
            key="ip_target"
        )

        if st.button(
            "Analyze IP",
            type="primary",
            key="run_ip_analysis"
        ):
            try:
                result = analyze_ip(
                    ip_target
                )

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "IP Version",
                    result["version"]
                )

                c2.metric(
                    "Private",
                    "Yes" if result["private"] else "No"
                )

                c3.metric(
                    "Global",
                    "Yes" if result["global"] else "No"
                )

                details = pd.DataFrame(
                    [
                        ["Address", result["address"]],
                        ["Loopback", result["loopback"]],
                        ["Multicast", result["multicast"]],
                        ["Reserved", result["reserved"]],
                        ["Link Local", result["link_local"]],
                    ],
                    columns=["Property", "Value"]
                )

                st.dataframe(
                    details,
                    use_container_width=True,
                    hide_index=True
                )

            except Exception as error:
                st.error(str(error))

    with tab4:
        st.subheader("Subnet Calculator")
        st.caption(
            "Calculate network address, mask, wildcard, broadcast and usable host range."
        )

        subnet_value = st.text_input(
            "Network / CIDR",
            placeholder="192.168.10.0/24",
            key="subnet_value"
        )

        if st.button(
            "Calculate Subnet",
            type="primary",
            key="run_subnet"
        ):
            try:
                result = calculate_subnet(
                    subnet_value
                )

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Network",
                    result["network"]
                )

                c2.metric(
                    "Prefix",
                    f"/{result['prefix']}"
                )

                c3.metric(
                    "Usable Hosts",
                    f"{result['usable_hosts']:,}"
                )

                c4.metric(
                    "IP Version",
                    result["ip_version"]
                )

                subnet_table = pd.DataFrame(
                    [
                        ["Subnet Mask", result["subnet_mask"]],
                        ["Wildcard Mask", result["wildcard_mask"]],
                        ["Broadcast", result["broadcast"]],
                        ["First Host", result["first_host"]],
                        ["Last Host", result["last_host"]],
                        ["Total Addresses", f"{result['total_addresses']:,}"],
                    ],
                    columns=["Property", "Value"]
                )

                st.dataframe(
                    subnet_table,
                    use_container_width=True,
                    hide_index=True
                )

            except Exception as error:
                st.error(str(error))

def analytics_page(
    user_id: int
):
    hero(
        "📊 Analytics",
        "Review helpdesk and network incident performance."
    )

    ticket_stats = get_ticket_stats(
        user_id
    )

    incident_stats = get_incident_stats(
        user_id
    )

    col1, col2, col3, col4 = st.columns(
        4
    )

    col1.metric(
        "Total Tickets",
        ticket_stats["total"]
    )

    col2.metric(
        "Resolved Tickets",
        ticket_stats["resolved"]
    )

    col3.metric(
        "Critical Tickets",
        ticket_stats["critical"]
    )

    col4.metric(
        "Resolved Incidents",
        incident_stats["resolved"]
    )

    tickets = list_tickets(
        user_id
    )

    if tickets:
        dataframe = pd.DataFrame(
            tickets
        )

        st.subheader(
            "Tickets by Category"
        )

        category_counts = (
            dataframe["category"]
            .value_counts()
            .to_frame(
                "count"
            )
        )

        st.bar_chart(
            category_counts
        )

        st.subheader(
            "Tickets by Severity"
        )

        severity_counts = (
            dataframe["severity"]
            .value_counts()
            .to_frame(
                "count"
            )
        )

        st.bar_chart(
            severity_counts
        )

    incidents = list_incidents(
        user_id
    )

    if incidents:
        st.subheader(
            "Incident Confidence"
        )

        incident_dataframe = pd.DataFrame(
            incidents
        )

        chart_data = incident_dataframe[
            [
                "title",
                "confidence"
            ]
        ].set_index(
            "title"
        )

        st.bar_chart(
            chart_data
        )


if st.session_state.user is None:
    login_page()
    st.stop()


user = st.session_state.user


with st.sidebar:
    st.title(
        "🌐 NetAssist AI"
    )

    st.caption(
        f"Signed in as {user['name']}"
    )

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Knowledge Base",
            "AI Network Assistant",
            "Network Troubleshooter",
            "Config Analyzer",
            "Network Tools",
            "IT Helpdesk",
            "Incident Reports",
            "Analytics",
        ],
        label_visibility="collapsed"
    )

    st.divider()

    if settings.api_ready:
        st.success(
            "Groq API Connected"
        )
    else:
        st.warning(
            "Groq API Key Missing"
        )

    st.caption(
        f"Model: {settings.groq_model}"
    )

    st.subheader(
        "Agent Router Demo"
    )

    router_input = st.text_input(
        "Describe a task",
        placeholder="Analyze router config"
    )

    if st.button(
        "Route",
        disabled=not router_input.strip()
    ):
        if require_api():
            result = NetworkOrchestrator().route(
                router_input
            )

            st.info(
                f"Agent: {result['route']}"
            )

            st.caption(
                result.get(
                    "reason",
                    ""
                )
            )

    st.divider()

    if st.button(
        "Sign Out",
        use_container_width=True
    ):
        st.session_state.user = None
        st.rerun()


if page == "Dashboard":
    dashboard_page(
        user["id"],
        user["name"]
    )

elif page == "Knowledge Base":
    knowledge_base_page(
        user["id"]
    )

elif page == "AI Network Assistant":
    ai_network_chat_page(
        user["id"]
    )

elif page == "Network Troubleshooter":
    troubleshooter_page(
        user["id"]
    )

elif page == "Config Analyzer":
    config_analyzer_page(
        user["id"]
    )

elif page == "Network Tools":
    network_tools_page()

elif page == "IT Helpdesk":
    tickets_page(
        user["id"]
    )

elif page == "Incident Reports":
    reports_page(
        user["id"]
    )

elif page == "Analytics":
    analytics_page(
        user["id"]
    )
