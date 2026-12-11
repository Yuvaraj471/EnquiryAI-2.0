import sys
import os
import subprocess

# --------------------------------------------------
# PROJECT ROOT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)


# --------------------------------------------------
# IMPORTS
# --------------------------------------------------

import streamlit as st
import pandas as pd
import re
from pathlib import Path
from datetime import date, datetime, timedelta

from database.db import (
    initialize_all_tables,
    get_all_enquiries,
    update_lead_status,
    schedule_follow_up,
    update_follow_up_status,
    get_all_follow_ups,
    get_overdue_follow_ups,
    get_all_email_logs,
    get_all_automation_failures,
    update_automation_failure_status
)

from backend.email_service import send_email

from backend.automation_draft_manager import (
    get_all_automation_drafts,
    update_draft_status
)

from backend.followup_intelligence import (
    analyze_followup
)

from backend.followup_message_generator import (
    generate_followup_message
)


from backend.lead_attention import (
    get_leads_requiring_attention
)

from backend.ai_lead_recommender import (
    generate_ai_lead_recommendation
)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

# Ensure all required SQLite tables exist before any dashboard page
# attempts to read or write database records.
initialize_all_tables()


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="EnquiryAI 2.0",
    page_icon="🤖",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>

    .main {
        background-color: #f8fafc;
    }

    /* Metric Cards */

    [data-testid="stMetric"] {
        background-color: #262730;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #444654;
    }

    [data-testid="stMetricLabel"] {
        color: #cbd5e1 !important;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff !important;
    }

    [data-testid="stMetricDelta"] {
        color: #60a5fa !important;
    }

    /* Headings */

    h1, h2, h3 {
        color: #60a5fa;
    }

    /* Buttons */

    .stButton button {
        border-radius: 8px;
        font-weight: 600;
    }

    /* Dataframes */

    [data-testid="stDataFrame"] {
        border-radius: 10px;
    }

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATA FUNCTIONS
# --------------------------------------------------

def load_enquiries():

    records = get_all_enquiries()

    return [
        dict(record)
        for record in records
    ]


def load_followups():

    records = get_all_follow_ups()

    return [
        dict(record)
        for record in records
    ]


def show_metrics(df):

    total = len(df)

    hot = len(
        df[df["priority"] == "Hot Lead"]
    )

    warm = len(
        df[df["priority"] == "Warm Lead"]
    )

    cold = len(
        df[df["priority"] == "Cold Lead"]
    )

    converted = len(
        df[df["status"] == "Converted"]
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Enquiries", total)
    col2.metric("Hot Leads", hot)
    col3.metric("Warm Leads", warm)
    col4.metric("Cold Leads", cold)
    col5.metric("Converted", converted)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("EnquiryAI 2.0")

st.sidebar.caption(
    "Intelligent Lead Management System"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Customer Enquiries",
        "Lead Attention Center",
        "AI Lead Recommendations",
        "Follow-ups",
        "Email Approval",
        "Email History",
        "Automation Control Center",
        "Automation Analytics",
        "About"
    ]
)


# ==================================================
# 1. DASHBOARD PAGE
# ==================================================

if page == "Dashboard":

    st.title("EnquiryAI Dashboard")

    st.write(
        "Monitor customer enquiries and lead performance."
    )

    enquiries = load_enquiries()

    if not enquiries:

        st.info("No enquiries available yet.")

    else:

        df = pd.DataFrame(enquiries)

        show_metrics(df)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.subheader(
                "Lead Priority Distribution"
            )

            priority_counts = df[
                "priority"
            ].value_counts()

            st.bar_chart(priority_counts)

        with col2:

            st.subheader(
                "Enquiry Intent Distribution"
            )

            intent_counts = df[
                "intent"
            ].value_counts()

            st.bar_chart(intent_counts)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Lead Status")

            status_counts = df[
                "status"
            ].value_counts()

            st.bar_chart(status_counts)

        with col2:

            st.subheader("Recent Enquiries")

            recent = df[
                [
                    "id",
                    "customer_name",
                    "company",
                    "priority",
                    "status"
                ]
            ].head(10)

            st.dataframe(
                recent,
                use_container_width=True,
                hide_index=True
            )


# ==================================================
# 2. CUSTOMER ENQUIRIES PAGE
# ==================================================

elif page == "Customer Enquiries":

    st.title("Customer Enquiries")

    enquiries = load_enquiries()

    if not enquiries:

        st.info("No customer enquiries found.")

    else:

        df = pd.DataFrame(enquiries)

        # SEARCH

        search = st.text_input(
            "Search Customer",
            placeholder="Name, email or company..."
        )

        if search:

            search_df = df.astype(str)

            mask = (
                search_df["customer_name"].str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                search_df["email"].str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                search_df["company"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            )

            df = df[mask]

        # FILTERS

        col1, col2, col3 = st.columns(3)

        with col1:

            priorities = ["All"] + sorted(
                df["priority"].dropna().unique().tolist()
            )

            selected_priority = st.selectbox(
                "Priority",
                priorities
            )

        with col2:

            intents = ["All"] + sorted(
                df["intent"].dropna().unique().tolist()
            )

            selected_intent = st.selectbox(
                "Intent",
                intents
            )

        with col3:

            statuses = ["All"] + sorted(
                df["status"].dropna().unique().tolist()
            )

            selected_status = st.selectbox(
                "Lead Status",
                statuses
            )

        if selected_priority != "All":

            df = df[
                df["priority"] == selected_priority
            ]

        if selected_intent != "All":

            df = df[
                df["intent"] == selected_intent
            ]

        if selected_status != "All":

            df = df[
                df["status"] == selected_status
            ]

        st.divider()

        # CUSTOMER TABLE

        st.subheader("Customer Records")

        display_columns = [
            "id",
            "customer_name",
            "email",
            "company",
            "intent",
            "lead_score",
            "priority",
            "status"
        ]

        st.dataframe(
            df[display_columns],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # CUSTOMER DETAILS

        st.subheader("Customer Details")

        if not df.empty:

            selected_id = st.selectbox(
                "Select Customer ID",
                df["id"].tolist()
            )

            customer = next(
                item for item in enquiries
                if item["id"] == selected_id
            )

            st.write("### Customer Information")

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    "**Name:**",
                    customer["customer_name"]
                )

                st.write(
                    "**Email:**",
                    customer["email"]
                )

                st.write(
                    "**Company:**",
                    customer["company"]
                )

            with col2:

                st.write(
                    "**Intent:**",
                    customer["intent"]
                )

                st.write(
                    "**Lead Score:**",
                    customer["lead_score"]
                )

                st.write(
                    "**Priority:**",
                    customer["priority"]
                )

            st.write("**Original Enquiry:**")

            st.info(customer["enquiry"])

            st.write("**Required Service:**")

            st.write(customer["required_service"])

            st.write("**AI Generated Response:**")

            st.success(customer["ai_response"])

            # UPDATE LEAD STATUS

            st.divider()

            st.subheader("Update Lead Status")

            allowed_statuses = [
                "New",
                "Contacted",
                "In Discussion",
                "Converted",
                "Lost"
            ]

            current_status = customer["status"]

            selected_new_status = st.selectbox(
                "Change Status",
                allowed_statuses,
                index=(
                    allowed_statuses.index(current_status)
                    if current_status in allowed_statuses
                    else 0
                )
            )

            if st.button("Update Lead Status"):

                result = update_lead_status(
                    selected_id,
                    selected_new_status
                )

                if result:

                    st.success(
                        "Lead status updated successfully!"
                    )

                    st.rerun()

                else:

                    st.error(
                        "Unable to update lead status."
                    )

        else:

            st.warning(
                "No customers match your filters."
            )

        # CSV EXPORT

        st.divider()

        st.subheader("Export Customer Data")

        csv = df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="enquiryai_customers.csv",
            mime="text/csv"
        )


# ==================================================
# 3. LEAD ATTENTION CENTER
# ==================================================

elif page == "Lead Attention Center":

    st.title("Lead Attention Center")
    st.write(
        "Identify enquiries that need action and prioritize "
        "customers based on follow-up urgency and missing information."
    )

    try:
        attention_leads = get_leads_requiring_attention()
        all_enquiries = load_enquiries()

        # Map complete database records by their unique enquiry ID.
        customer_map = {
            item.get("id"): item
            for item in all_enquiries
            if item.get("id") is not None
        }

        critical_count = sum(
            lead.get("attention_level") == "Critical"
            for lead in attention_leads
        )
        high_count = sum(
            lead.get("attention_level") == "High"
            for lead in attention_leads
        )
        medium_count = sum(
            lead.get("attention_level") == "Medium"
            for lead in attention_leads
        )

        metric1, metric2, metric3, metric4 = st.columns(4)
        metric1.metric("Needs Attention", len(attention_leads))
        metric2.metric("Critical", critical_count)
        metric3.metric("High", high_count)
        metric4.metric("Medium", medium_count)

        st.divider()

        if not attention_leads:
            st.success(
                "All leads are currently in good standing. "
                "No immediate attention is required."
            )
        else:
            filter_col, search_col = st.columns([1, 2])

            with filter_col:
                selected_level = st.selectbox(
                    "Filter by Attention Level",
                    ["All", "Critical", "High", "Medium"],
                    key="attention_level_filter"
                )

            with search_col:
                attention_search = st.text_input(
                    "Search Leads",
                    placeholder="Search by customer name, email or company...",
                    key="attention_lead_search"
                )

            filtered_attention = attention_leads

            if selected_level != "All":
                filtered_attention = [
                    lead for lead in filtered_attention
                    if lead.get("attention_level") == selected_level
                ]

            if attention_search.strip():
                query = attention_search.strip().lower()
                matching_leads = []

                for lead in filtered_attention:
                    customer = customer_map.get(lead.get("customer_id"), {})
                    searchable_text = " ".join([
                        str(lead.get("customer_name") or ""),
                        str(customer.get("email") or ""),
                        str(customer.get("company") or ""),
                    ]).lower()

                    if query in searchable_text:
                        matching_leads.append(lead)

                filtered_attention = matching_leads

            st.divider()
            st.subheader("Leads Requiring Attention")

            if not filtered_attention:
                st.info("No leads match the selected filter or search.")
            else:
                for lead in filtered_attention:
                    customer = customer_map.get(
                        lead.get("customer_id"), {}
                    )

                    level = lead.get("attention_level", "Medium")
                    customer_name = lead.get("customer_name", "Unknown")
                    customer_id = lead.get("customer_id")

                    with st.container(border=True):
                        title_col, level_col = st.columns([4, 1])

                        with title_col:
                            st.markdown(
                                f"### {customer_name}"
                            )
                            st.caption(
                                f"Enquiry ID: {customer_id if customer_id is not None else 'Unavailable'}"
                            )

                        with level_col:
                            if level == "Critical":
                                st.error(f"{level} Attention")
                            elif level == "High":
                                st.warning(f"{level} Attention")
                            else:
                                st.info(f"{level} Attention")

                        info_col1, info_col2, info_col3 = st.columns(3)

                        info_col1.write(
                            f"**Company:** {customer.get('company') or 'Not provided'}"
                        )
                        info_col2.write(
                            f"**Email:** {customer.get('email') or 'Not provided'}"
                        )
                        info_col3.write(
                            f"**Lead Priority:** {customer.get('priority') or 'Not available'}"
                        )

                        st.markdown("**Why this lead needs attention**")
                        for reason in lead.get("reasons", []):
                            st.write(f"- {reason}")

                        st.markdown("**Recommended Action**")
                        st.success(
                            lead.get(
                                "recommended_action",
                                "Review this enquiry and decide the next action."
                            )
                        )

                        with st.expander("View Enquiry Details"):
                            st.write(
                                "**Lead Status:**",
                                customer.get("status") or "Not available"
                            )
                            st.write(
                                "**Follow-up Date:**",
                                customer.get("follow_up_date") or "Not scheduled"
                            )
                            st.write(
                                "**Follow-up Status:**",
                                customer.get("follow_up_status") or "Not available"
                            )
                            st.write(
                                "**Required Service:**",
                                customer.get("required_service") or "Not provided"
                            )
                            st.write("**Original Enquiry:**")
                            st.write(
                                customer.get("enquiry") or "No enquiry text available."
                            )

        st.divider()
        if st.button(
            "Refresh Lead Attention",
            use_container_width=True,
            key="refresh_lead_attention"
        ):
            st.rerun()

    except Exception as error:
        st.error(
            f"Unable to load Lead Attention Center: {error}"
        )
        st.exception(error)


# ==================================================
# 4. AI LEAD RECOMMENDATIONS PAGE
# ==================================================

elif page == "AI Lead Recommendations":

    st.title("AI Lead Recommendations")
    st.write(
        "Use Gemini to analyze customer enquiries and recommend "
        "which leads to contact, why they matter and what to do next."
    )

    try:
        enquiries = load_enquiries()
        attention_leads = get_leads_requiring_attention()

        if not enquiries:
            st.info("No customer enquiries are available yet.")
        else:
            # Match the rule-based attention analysis to the full enquiry.
            attention_map = {
                str(lead.get("customer_id")): lead
                for lead in attention_leads
                if lead.get("customer_id") is not None
            }

            enquiries_df = pd.DataFrame(enquiries)

            metric1, metric2, metric3 = st.columns(3)
            metric1.metric("Total Leads", len(enquiries))
            metric2.metric(
                "Hot Leads",
                sum(item.get("priority") == "Hot Lead" for item in enquiries)
            )
            metric3.metric(
                "Needs Attention",
                len(attention_leads)
            )

            st.divider()
            st.subheader("Select a Customer")

            search_text = st.text_input(
                "Search customers",
                placeholder="Search by name, email or company...",
                key="ai_recommendation_search"
            )

            filtered_enquiries = enquiries

            if search_text.strip():
                query = search_text.strip().lower()
                filtered_enquiries = [
                    item for item in enquiries
                    if query in " ".join([
                        str(item.get("customer_name") or ""),
                        str(item.get("email") or ""),
                        str(item.get("company") or "")
                    ]).lower()
                ]

            if not filtered_enquiries:
                st.warning("No customers match your search.")
            else:
                customer_options = {
                    (
                        f"#{item.get('id')} - "
                        f"{item.get('customer_name') or 'Unknown Customer'} "
                        f"({item.get('company') or 'No company'})"
                    ): item.get("id")
                    for item in filtered_enquiries
                }

                selected_label = st.selectbox(
                    "Choose a lead to analyze",
                    list(customer_options.keys()),
                    key="ai_recommendation_customer"
                )

                selected_id = customer_options[selected_label]
                customer = next(
                    (
                        item for item in enquiries
                        if item.get("id") == selected_id
                    ),
                    None
                )

                if customer is not None:
                    attention_result = attention_map.get(
                        str(selected_id),
                        {
                            "customer_id": selected_id,
                            "customer_name": customer.get("customer_name"),
                            "attention_level": "Low",
                            "needs_attention": False,
                            "reasons": [],
                            "recommended_action": (
                                "Continue normal follow-up and monitor "
                                "the customer's response."
                            )
                        }
                    )

                    customer_data = {
                        "customer_name": customer.get("customer_name"),
                        "email": customer.get("email"),
                        "company": customer.get("company"),
                        "required_service": customer.get("required_service"),
                        "budget": customer.get("budget"),
                        "timeline": customer.get("timeline"),
                        "requirements": customer.get("requirements")
                    }

                    lead_result = {
                        "lead_score": customer.get("lead_score"),
                        "priority": customer.get("priority")
                    }

                    st.divider()
                    st.subheader("Lead Overview")

                    info1, info2, info3, info4 = st.columns(4)
                    info1.metric(
                        "Lead Priority",
                        customer.get("priority") or "Not available"
                    )
                    info2.metric(
                        "Lead Score",
                        customer.get("lead_score")
                        if customer.get("lead_score") is not None
                        else "N/A"
                    )
                    info3.metric(
                        "Attention Level",
                        attention_result.get("attention_level", "Low")
                    )
                    info4.metric(
                        "Lead Status",
                        customer.get("status") or "Not available"
                    )

                    with st.expander("View Customer Enquiry Details"):
                        st.write(
                            "**Customer:**",
                            customer.get("customer_name") or "Not provided"
                        )
                        st.write(
                            "**Email:**",
                            customer.get("email") or "Not provided"
                        )
                        st.write(
                            "**Company:**",
                            customer.get("company") or "Not provided"
                        )
                        st.write(
                            "**Intent:**",
                            customer.get("intent") or "Not available"
                        )
                        st.write(
                            "**Required Service:**",
                            customer.get("required_service") or "Not provided"
                        )
                        st.write("**Original Enquiry:**")
                        st.write(
                            customer.get("enquiry")
                            or "No enquiry text available."
                        )

                    if attention_result.get("reasons"):
                        st.markdown("**Existing attention signals**")
                        for reason in attention_result.get("reasons", []):
                            st.write(f"- {reason}")
                    else:
                        st.info(
                            "The rule-based attention engine has not flagged "
                            "this lead for urgent attention."
                        )

                    st.divider()
                    st.subheader("Generate AI Recommendation")
                    st.caption(
                        "Gemini analyzes the selected enquiry when you click "
                        "the button. Results are shown for review and are not "
                        "automatically sent to the customer."
                    )

                    result_key = f"ai_lead_recommendation_{selected_id}"

                    if st.button(
                        "Generate AI Lead Recommendation",
                        type="primary",
                        use_container_width=True,
                        key=f"generate_ai_recommendation_{selected_id}"
                    ):
                        try:
                            with st.spinner(
                                "Gemini is analyzing the customer enquiry..."
                            ):
                                result = generate_ai_lead_recommendation(
                                    enquiry=customer.get("enquiry") or "",
                                    intent=customer.get("intent") or "Unknown",
                                    customer_data=customer_data,
                                    lead_result=lead_result,
                                    attention_result=attention_result
                                )

                            if result.get("success"):
                                st.session_state[result_key] = (
                                    result.get("recommendation")
                                )
                                st.success(
                                    "AI lead recommendation generated successfully."
                                )
                            else:
                                st.session_state.pop(result_key, None)
                                st.error(
                                    "Recommendation generation failed: "
                                    f"{result.get('error', 'Unknown error')}"
                                )
                        except Exception as error:
                            st.error(
                                f"Unable to generate recommendation: {error}"
                            )

                    recommendation = st.session_state.get(result_key)

                    if recommendation:
                        st.divider()
                        st.subheader("Gemini Recommendation")

                        priority = recommendation.get(
                            "contact_priority", "Not available"
                        )
                        if priority == "Immediate":
                            st.error(f"Contact Priority: {priority}")
                        elif priority == "High":
                            st.warning(f"Contact Priority: {priority}")
                        elif priority == "Medium":
                            st.info(f"Contact Priority: {priority}")
                        else:
                            st.success(f"Contact Priority: {priority}")

                        st.markdown("### AI Reasoning")
                        st.write(
                            recommendation.get(
                                "reasoning", "No reasoning was provided."
                            )
                        )

                        st.markdown("### Recommended Action")
                        st.success(
                            recommendation.get(
                                "recommended_action",
                                "Review the enquiry and decide the next step."
                            )
                        )

                        st.markdown("### Opportunity Signals")
                        opportunity_signals = recommendation.get(
                            "opportunity_signals", []
                        )
                        if opportunity_signals:
                            for signal in opportunity_signals:
                                st.write(f"- {signal}")
                        else:
                            st.write("No specific opportunity signals identified.")

                        st.markdown("### Missing Information")
                        missing_information = recommendation.get(
                            "missing_information", []
                        )
                        if missing_information:
                            for missing_item in missing_information:
                                st.write(f"- {missing_item}")
                        else:
                            st.write("No important missing information identified.")

                        st.markdown("### Suggested Customer Message")
                        suggested_message = recommendation.get(
                            "suggested_message", ""
                        )
                        edited_message = st.text_area(
                            "Review and edit this message",
                            value=suggested_message,
                            height=180,
                            key=f"ai_recommendation_message_{selected_id}"
                        )

                        st.download_button(
                            "Download Suggested Message",
                            data=edited_message,
                            file_name=(
                                f"ai_lead_message_{selected_id}.txt"
                            ),
                            mime="text/plain",
                            disabled=not edited_message.strip(),
                            key=f"download_ai_message_{selected_id}"
                        )

                        st.caption(
                            "This message is only a suggestion. It is not "
                            "sent automatically. Review all details before "
                            "using it."
                        )

                        # --------------------------------------------------
                        # SCHEDULE A FOLLOW-UP FROM THE AI RECOMMENDATION
                        # --------------------------------------------------

                        st.divider()
                        st.subheader("Schedule Follow-up from AI Recommendation")
                        st.write(
                            "Convert the recommended action into a follow-up "
                            "record. This only schedules the task; it does not "
                            "send an email."
                        )

                        default_followup_note = (
                            recommendation.get("recommended_action")
                            or "Contact the customer to discuss the enquiry."
                        )

                        with st.form(
                            key=f"ai_schedule_followup_form_{selected_id}"
                        ):
                            st.text_input(
                                "Customer",
                                value=customer.get("customer_name") or "",
                                disabled=True
                            )
                            st.text_input(
                                "Customer Email",
                                value=customer.get("email") or "",
                                disabled=True
                            )
                            ai_followup_date = st.date_input(
                                "Follow-up Date",
                                value=date.today() + timedelta(days=1),
                                min_value=date.today(),
                                key=f"ai_followup_date_{selected_id}"
                            )
                            ai_followup_note = st.text_area(
                                "Follow-up Notes",
                                value=default_followup_note,
                                height=130,
                                key=f"ai_followup_note_{selected_id}"
                            )

                            schedule_ai_followup = st.form_submit_button(
                                "Schedule AI-Recommended Follow-up",
                                type="primary",
                                use_container_width=True
                            )

                        if schedule_ai_followup:
                            if not ai_followup_note.strip():
                                st.error("Please enter a follow-up note.")
                            else:
                                try:
                                    saved = schedule_follow_up(
                                        selected_id,
                                        ai_followup_date.isoformat(),
                                        ai_followup_note.strip()
                                    )

                                    if saved:
                                        st.success(
                                            "AI-recommended follow-up scheduled "
                                            "successfully!"
                                        )
                                        st.info(
                                            "You can view it in the Follow-ups "
                                            "page. The scheduled automation "
                                            "will process it when it becomes due."
                                        )
                                        st.rerun()
                                    else:
                                        st.error(
                                            "Unable to schedule this follow-up. "
                                            "The selected customer record may "
                                            "no longer exist."
                                        )
                                except Exception as schedule_error:
                                    st.error(
                                        "Follow-up scheduling failed: "
                                        f"{schedule_error}"
                                    )

    except Exception as error:
        st.error(f"Unable to load AI Lead Recommendations: {error}")
        st.exception(error)


# ==================================================
# 5. FOLLOW-UPS PAGE
# ==================================================

elif page == "Follow-ups":

    st.title("Follow-up Management")

    st.write(
        "Schedule, monitor and manage customer follow-ups."
    )

    enquiries = load_enquiries()

    followups = load_followups()

    overdue = [
        dict(record)
        for record in get_overdue_follow_ups()
    ]

    pending = [
        item for item in followups
        if item["follow_up_status"] == "Pending"
    ]

    completed = [
        item for item in followups
        if item["follow_up_status"] == "Completed"
    ]

    # FOLLOW-UP ANALYTICS

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Scheduled", len(followups))
    col2.metric("Pending", len(pending))
    col3.metric("Completed", len(completed))
    col4.metric("Overdue", len(overdue))

    st.divider()

    # SCHEDULE FOLLOW-UP

    st.subheader("Schedule New Follow-up")

    if enquiries:

        customer_options = {
            f"#{item['id']} - {item['customer_name']} "
            f"({item['company'] or 'No company'})":
            item["id"]
            for item in enquiries
        }

        with st.form("schedule_followup_form"):

            selected_customer = st.selectbox(
                "Select Customer",
                list(customer_options.keys())
            )

            followup_date = st.date_input(
                "Follow-up Date",
                min_value=date.today()
            )

            followup_note = st.text_area(
                "Follow-up Notes",
                placeholder="Discuss project requirements and budget."
            )

            submitted = st.form_submit_button(
                "Schedule Follow-up"
            )

            if submitted:

                enquiry_id = customer_options[
                    selected_customer
                ]

                if not followup_note.strip():

                    st.error(
                        "Please enter a follow-up note."
                    )

                else:

                    result = schedule_follow_up(
                        enquiry_id,
                        followup_date.isoformat(),
                        followup_note
                    )

                    if result:

                        st.success(
                            "Follow-up scheduled successfully!"
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Customer record not found."
                        )

    else:

        st.info(
            "Add a customer enquiry before scheduling a follow-up."
        )

    st.divider()

    # OVERDUE FOLLOW-UPS

    st.subheader("Overdue Follow-ups")

    if overdue:

        for item in overdue:

            with st.container(border=True):

                st.error(
                    f"Overdue: {item['customer_name']} "
                    f"| Due: {item['follow_up_date']}"
                )

                st.write("Company:", item["company"])

                st.write("Notes:", item["follow_up_note"])

    else:

        st.success("No overdue follow-ups!")

    st.divider()

    # SCHEDULED FOLLOW-UPS

    st.subheader("Scheduled Follow-ups")

    if followups:

        followup_df = pd.DataFrame(followups)

        st.dataframe(
            followup_df[
                [
                    "id",
                    "customer_name",
                    "company",
                    "follow_up_date",
                    "follow_up_note",
                    "follow_up_status",
                    "priority"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No follow-ups scheduled yet.")

    # COMPLETE FOLLOW-UP

    st.divider()

    st.subheader("Update Follow-up Status")

    if pending:

        pending_options = {
            f"#{item['id']} - {item['customer_name']} "
            f"- {item['follow_up_date']}":
            item["id"]
            for item in pending
        }

        selected_followup = st.selectbox(
            "Select Pending Follow-up",
            list(pending_options.keys())
        )

        if st.button("Mark as Completed"):

            enquiry_id = pending_options[
                selected_followup
            ]

            result = update_follow_up_status(
                enquiry_id,
                "Completed"
            )

            if result:

                st.success(
                    "Follow-up marked as completed!"
                )

                st.rerun()

            else:

                st.error(
                    "Unable to update follow-up."
                )

    else:

        st.info("There are no pending follow-ups.")

    # ==================================================
    # GEMINI AI FOLLOW-UP MESSAGE GENERATOR
    # ==================================================

    st.divider()

    st.header("AI Follow-up Intelligence")

    st.write(
        "Analyze customer follow-ups and generate personalized "
        "messages using Google Gemini."
    )

    if pending:

        message_options = {
            f"#{item['id']} - {item['customer_name']} "
            f"- {item['follow_up_date']}":
            item
            for item in pending
        }

        selected_message_customer = st.selectbox(
            "Select Customer for AI Message",
            list(message_options.keys()),
            key="ai_followup_customer"
        )

        selected_followup = message_options[
            selected_message_customer
        ]

        customer_records = {
            item["id"]: item
            for item in enquiries
        }

        customer_data = customer_records[
            selected_followup["id"]
        ]

        # FOLLOW-UP INTELLIGENCE

        intelligence = analyze_followup(
            selected_followup
        )

        st.subheader("Follow-up Analysis")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Follow-up Urgency",
                intelligence["urgency"]
            )

        with col2:

            st.write("**Recommended Action**")

            st.info(
                intelligence["recommended_action"]
            )

        st.write(
            "**Reason:**",
            intelligence["reason"]
        )

        # GENERATE GEMINI MESSAGE

        st.divider()

        st.subheader("Generate Personalized Message")

        if st.button(
            "Generate AI Follow-up Message",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Gemini is generating your message..."
                ):

                    message = generate_followup_message(
                        customer_data,
                        {
                            **intelligence,
                            "follow_up_note": (
                                selected_followup["follow_up_note"]
                            )
                        }
                    )

                    editor_key = (
                        f"followup_message_editor_"
                        f"{selected_followup['id']}"
                    )

                    st.session_state[editor_key] = message

                    st.session_state[
                        f"followup_generated_{selected_followup['id']}"
                    ] = True

            except Exception as e:

                st.error(
                    f"Message generation failed: {e}"
                )

        # MESSAGE PREVIEW

        editor_key = (
            f"followup_message_editor_"
            f"{selected_followup['id']}"
        )

        generated_key = (
            f"followup_generated_{selected_followup['id']}"
        )

        if st.session_state.get(generated_key, False):

            st.success(
                "AI follow-up message generated successfully!"
            )

            st.subheader("Customer Message Preview")

            edited_message = st.text_area(
                "Review and edit the message before sending",
                key=editor_key,
                height=250
            )

            st.download_button(
                label="Download Follow-up Message",
                data=edited_message,
                file_name=(
                    f"followup_customer_"
                    f"{selected_followup['id']}.txt"
                ),
                mime="text/plain",
                disabled=not edited_message.strip()
            )

            st.divider()

            st.subheader("Send Follow-up Email")

            recipient = customer_data.get("email") or ""

            st.text_input(
                "Recipient Email",
                value=recipient,
                key=f"email_recipient_{selected_followup['id']}"
            )

            email_subject = st.text_input(
                "Email Subject",
                value=f"Follow-up regarding your enquiry",
                key=f"email_subject_{selected_followup['id']}"
            )

            confirm_send = st.checkbox(
                "I have reviewed the recipient, subject and message "
                "and approve sending this email.",
                key=f"confirm_email_{selected_followup['id']}"
            )

            if st.button(
                "Send Follow-up Email",
                type="primary",
                key=f"send_email_{selected_followup['id']}",
                disabled=(
                    not st.session_state.get(
                        f"email_recipient_{selected_followup['id']}", ""
                    ).strip()
                    or not email_subject.strip()
                    or not edited_message.strip()
                    or not confirm_send
                )
            ):
                try:
                    with st.spinner("Sending email through Gmail..."):
                        email_result = send_email(
                            to_email=st.session_state[
                                f"email_recipient_{selected_followup['id']}"
                            ].strip(),
                            subject=st.session_state[
                                f"email_subject_{selected_followup['id']}"
                            ].strip(),
                            body=edited_message,
                            enquiry_id=selected_followup["id"]
                        )

                    if email_result.get("success"):
                        st.success(
                            "Email sent successfully! "
                            f"Message ID: {email_result.get('message_id')}"
                        )
                        st.session_state[
                            f"email_sent_{selected_followup['id']}"
                        ] = True
                    else:
                        st.error(
                            "Email could not be sent: "
                            f"{email_result.get('message')}"
                        )

                except Exception as error:
                    st.error(f"Email sending failed: {error}")

            if st.session_state.get(
                f"email_sent_{selected_followup['id']}", False
            ):
                st.info(
                    "This follow-up email has been sent. "
                    "Check Email History for its record."
                )

    else:

        st.info(
            "Schedule a pending follow-up to use the AI message generator."
        )


# ==================================================
# 6. EMAIL APPROVAL PAGE
# ==================================================

elif page == "Email Approval":

    st.title("AI Email Approval Center")
    st.write(
        "Review AI-generated follow-up emails before sending them "
        "through your connected Gmail account."
    )

    drafts = [
        dict(draft)
        for draft in get_all_automation_drafts()
    ]

    pending_drafts = [
        draft for draft in drafts
        if draft.get("status") == "Pending"
    ]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Drafts", len(drafts))
    col2.metric("Pending Approval", len(pending_drafts))
    col3.metric(
        "Sent Emails",
        sum(1 for draft in drafts if draft.get("status") == "Sent")
    )

    st.divider()

    if not pending_drafts:
        st.success("No pending email drafts. You're all caught up!")

    else:
        st.subheader("Pending Email Drafts")

        draft_options = {
            f"Draft #{draft['id']} - {draft.get('customer_name') or 'Customer'}":
            draft
            for draft in pending_drafts
        }

        selected_draft_label = st.selectbox(
            "Select an email draft",
            list(draft_options.keys()),
            key="approval_selected_draft"
        )

        selected_draft = draft_options[selected_draft_label]
        draft_id = selected_draft["id"]

        st.divider()
        st.subheader("Customer Information")

        col1, col2 = st.columns(2)

        with col1:
            st.text_input(
                "Customer",
                value=selected_draft.get("customer_name") or "",
                disabled=True,
                key=f"approval_customer_{draft_id}"
            )

        with col2:
            recipient = st.text_input(
                "Recipient Email",
                value=selected_draft.get("recipient") or "",
                key=f"approval_recipient_{draft_id}"
            )

        subject = st.text_input(
            "Email Subject",
            value=selected_draft.get("subject") or "",
            key=f"approval_subject_{draft_id}"
        )

        body = st.text_area(
            "Email Message",
            value=selected_draft.get("body") or "",
            height=300,
            key=f"approval_body_{draft_id}"
        )

        st.caption(
            f"Urgency: {selected_draft.get('urgency') or 'Not specified'} "
            f"| Draft created: {selected_draft.get('created_at') or 'Unknown'}"
        )

        st.divider()
        st.subheader("Review and Approval")
        st.warning(
            "Sending an email is an external action. Check the recipient, "
            "subject and complete message before approving."
        )

        confirm = st.checkbox(
            "I have reviewed this email and approve sending it.",
            key=f"approval_confirm_{draft_id}"
        )

        col1, col2 = st.columns(2)

        with col1:
            send_clicked = st.button(
                "Send Approved Email",
                type="primary",
                use_container_width=True,
                key=f"approval_send_{draft_id}"
            )

        with col2:
            reject_clicked = st.button(
                "Reject Draft",
                use_container_width=True,
                key=f"approval_reject_{draft_id}"
            )

        if send_clicked:
            if not confirm:
                st.warning("Please confirm approval before sending.")
            elif not recipient.strip() or "@" not in recipient:
                st.error("Enter a valid recipient email address.")
            elif not subject.strip() or not body.strip():
                st.error("Subject and message cannot be empty.")
            else:
                with st.spinner("Sending email through Gmail..."):
                    result = send_email(
                        to_email=recipient.strip(),
                        subject=subject.strip(),
                        body=body.strip(),
                        enquiry_id=selected_draft["enquiry_id"]
                    )

                if result.get("success"):
                    status_updated = update_draft_status(draft_id, "Sent")

                    if status_updated:
                        st.success("Email sent successfully and draft marked as Sent.")
                    else:
                        st.warning(
                            "Gmail reported success, but the draft status "
                            "could not be updated. Check Email History before "
                            "attempting another send."
                        )

                    st.write("Gmail Message ID:", result.get("message_id"))
                    st.rerun()
                else:
                    st.error(
                        "Email sending failed: "
                        f"{result.get('message', 'Unknown error')}"
                    )

        if reject_clicked:
            if update_draft_status(draft_id, "Rejected"):
                st.warning("Draft rejected.")
                st.rerun()
            else:
                st.error("Unable to update this draft's status.")

    st.divider()
    st.subheader("Email Draft History")

    if drafts:
        history_data = [
            {
                "Draft ID": draft.get("id"),
                "Customer": draft.get("customer_name"),
                "Recipient": draft.get("recipient"),
                "Urgency": draft.get("urgency"),
                "Status": draft.get("status"),
                "Created": draft.get("created_at")
            }
            for draft in drafts
        ]

        st.dataframe(
            history_data,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No email drafts have been generated yet.")


# ==================================================
# 7. EMAIL HISTORY PAGE
# ==================================================

elif page == "Email History":

    st.title("Email History")

    st.write(
        "Track emails sent through EnquiryAI 2.0 using the Gmail API."
    )

    email_records = [
        dict(record)
        for record in get_all_email_logs()
    ]

    if not email_records:
        st.info("No email history is available yet.")

    else:
        email_df = pd.DataFrame(email_records)

        total_emails = len(email_df)
        sent_count = len(email_df[email_df["status"] == "Sent"])
        failed_count = len(email_df[email_df["status"] == "Failed"])

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Email Attempts", total_emails)
        col2.metric("Successfully Sent", sent_count)
        col3.metric("Failed Attempts", failed_count)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            status_options = ["All"] + sorted(
                email_df["status"].dropna().unique().tolist()
            )
            selected_email_status = st.selectbox(
                "Filter by Status",
                status_options
            )

        with col2:
            email_search = st.text_input(
                "Search Email History",
                placeholder="Customer, recipient or subject..."
            )

        filtered_emails = email_df.copy()

        if selected_email_status != "All":
            filtered_emails = filtered_emails[
                filtered_emails["status"] == selected_email_status
            ]

        if email_search.strip():
            searchable = filtered_emails.astype(str)
            mask = (
                searchable["customer_name"].str.contains(
                    email_search, case=False, na=False
                )
                | searchable["recipient"].str.contains(
                    email_search, case=False, na=False
                )
                | searchable["subject"].str.contains(
                    email_search, case=False, na=False
                )
            )
            filtered_emails = filtered_emails[mask]

        display_columns = [
            column for column in [
                "id",
                "enquiry_id",
                "customer_name",
                "recipient",
                "subject",
                "status",
                "sent_at",
                "message_id"
            ]
            if column in filtered_emails.columns
        ]

        st.dataframe(
            filtered_emails[display_columns],
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("Email Details")

        if not filtered_emails.empty:
            email_ids = filtered_emails["id"].tolist()

            selected_email_id = st.selectbox(
                "Select Email Record",
                email_ids,
                format_func=lambda email_id: (
                    f"Email #{email_id} - "
                    f"{filtered_emails.loc[filtered_emails['id'] == email_id, 'recipient'].iloc[0]}"
                )
            )

            selected_email = next(
                record for record in email_records
                if record["id"] == selected_email_id
            )

            st.write("**Customer:**", selected_email.get("customer_name"))
            st.write("**Recipient:**", selected_email.get("recipient"))
            st.write("**Subject:**", selected_email.get("subject"))
            st.write("**Status:**", selected_email.get("status"))
            st.write("**Sent At:**", selected_email.get("sent_at"))
            st.write("**Gmail Message ID:**", selected_email.get("message_id"))

            st.text_area(
                "Email Body",
                value=selected_email.get("body", ""),
                height=220,
                disabled=True,
                key=f"email_history_body_{selected_email_id}"
            )
        else:
            st.warning("No email records match your filters.")

        st.download_button(
            "Download Email History CSV",
            data=filtered_emails.to_csv(index=False).encode("utf-8"),
            file_name="enquiryai_email_history.csv",
            mime="text/csv"
        )


# ==================================================
# 8. AUTOMATION CONTROL CENTER
# ==================================================

elif page == "Automation Control Center":

    st.title("Automation Control Center")
    st.write(
        "Run, monitor and troubleshoot EnquiryAI scheduled follow-up automation."
    )

    LOG_FILE = Path(PROJECT_ROOT) / "logs" / "automation.log"
    LOCK_FILE = Path(PROJECT_ROOT) / "automation.lock"

    # --------------------------------------------------
    # WORKER STATUS AND MANUAL EXECUTION
    # --------------------------------------------------

    st.subheader("Worker Control")

    lock_is_active = False
    lock_is_stale = False

    if LOCK_FILE.exists():
        try:
            lock_age = datetime.now() - datetime.fromtimestamp(
                LOCK_FILE.stat().st_mtime
            )
            lock_is_active = lock_age <= timedelta(minutes=30)
            lock_is_stale = not lock_is_active
        except OSError:
            lock_is_active = True

    if lock_is_active:
        st.warning(
            "An automation execution appears to be running. "
            "The manual run button is temporarily disabled."
        )
    elif lock_is_stale:
        st.warning(
            "A stale automation lock was detected. The worker will attempt "
            "to clear it safely when the next execution starts."
        )
    else:
        st.success("Automation worker is idle.")

    st.info(
        "Running the worker creates follow-up email drafts only. "
        "It does not send emails. Sending remains subject to human approval "
        "in the Email Approval page."
    )

    run_clicked = st.button(
        "Run Automation Now",
        type="primary",
        use_container_width=True,
        disabled=lock_is_active
    )

    if run_clicked:
        try:
            with st.spinner("Running EnquiryAI scheduled automation..."):
                process_result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "backend.scheduled_worker"
                    ],
                    cwd=PROJECT_ROOT,
                    capture_output=True,
                    text=True,
                    timeout=240,
                    check=False
                )

            if process_result.returncode == 0:
                st.success("Automation process completed successfully.")
            else:
                st.error(
                    "Automation process reported a failure. "
                    "Review the execution log below for details."
                )

            if process_result.stdout.strip():
                with st.expander("Process output", expanded=True):
                    st.code(process_result.stdout, language="text")

            if process_result.stderr.strip():
                with st.expander("Process errors", expanded=True):
                    st.code(process_result.stderr, language="text")

        except subprocess.TimeoutExpired:
            st.error(
                "The automation process exceeded the 240-second timeout. "
                "Check the log and lock file before starting another run."
            )
        except Exception as error:
            st.error(f"Could not start automation: {error}")

    st.divider()

    # --------------------------------------------------
    # EXECUTION OVERVIEW
    # --------------------------------------------------

    st.subheader("Execution Overview")

    log_text = ""
    execution_blocks = []

    if LOG_FILE.exists():
        try:
            log_text = LOG_FILE.read_text(
                encoding="utf-8",
                errors="replace"
            )

            execution_blocks = re.split(
                r"(?=ENQUIRYAI SCHEDULED AUTOMATION)",
                log_text
            )

            execution_blocks = [
                block for block in execution_blocks
                if "ENQUIRYAI SCHEDULED AUTOMATION" in block
            ]

        except OSError as error:
            st.error(f"Unable to read automation log: {error}")

    else:
        st.info(
            "No automation log exists yet. Run the worker to create it."
        )

    run_rows = []

    for block in execution_blocks:

        timestamp_match = re.search(
            r"Execution Time:\s*(.+)",
            block
        )

        status_match = re.search(
            r"Execution Status:\s*(SUCCESS|FAILED)",
            block
        )

        drafts_match = re.search(
            r"New Drafts Generated:\s*(\d+)",
            block
        )

        error_match = re.search(
            r"^Error:\s*(.+)$",
            block,
            flags=re.MULTILINE
        )

        run_rows.append({
            "Execution Time": (
                timestamp_match.group(1).strip()
                if timestamp_match else "Unknown"
            ),
            "Status": (
                status_match.group(1)
                if status_match else "Incomplete"
            ),
            "Drafts Generated": (
                int(drafts_match.group(1))
                if drafts_match else 0
            ),
            "Error": (
                error_match.group(1).strip()
                if error_match else "-"
            )
        })

    run_rows.reverse()

    total_runs = len(run_rows)

    successful_runs = sum(
        row["Status"] == "SUCCESS"
        for row in run_rows
    )

    failed_runs = sum(
        row["Status"] == "FAILED"
        for row in run_rows
    )

    incomplete_runs = sum(
        row["Status"] == "Incomplete"
        for row in run_rows
    )

    total_drafts = sum(
        row["Drafts Generated"]
        for row in run_rows
    )

    latest_run = run_rows[0] if run_rows else None

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Executions", total_runs)
    col2.metric("Successful Runs", successful_runs)
    col3.metric("Failed Runs", failed_runs)
    col4.metric("Drafts Generated", total_drafts)

    if latest_run:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Latest Execution",
            latest_run["Execution Time"]
        )

        col2.metric(
            "Latest Status",
            latest_run["Status"]
        )

        col3.metric(
            "Incomplete Runs",
            incomplete_runs
        )

        if latest_run["Status"] == "SUCCESS":
            st.success(
                "The latest recorded automation run succeeded."
            )

        elif latest_run["Status"] == "FAILED":
            st.error(
                "The latest recorded automation run failed: "
                + latest_run["Error"]
            )

        else:
            st.warning(
                "The latest log entry has no final status. "
                "The process may have been interrupted."
            )

    st.divider()

    # --------------------------------------------------
    # EXECUTION HISTORY
    # --------------------------------------------------

    st.subheader("Execution History")

    if run_rows:

        history_df = pd.DataFrame(run_rows)

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Execution History",
            data=history_df.to_csv(index=False).encode("utf-8"),
            file_name="enquiryai_execution_history.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "Execution history will appear here after the worker runs."
        )

    st.divider()

    # --------------------------------------------------
    # DRAFT MONITORING
    # --------------------------------------------------

    st.subheader("Automation Draft Monitoring")

    try:

        automation_drafts = [
            dict(draft)
            for draft in get_all_automation_drafts()
        ]

        draft_pending = sum(
            draft.get("status") == "Pending"
            for draft in automation_drafts
        )

        draft_sent = sum(
            draft.get("status") == "Sent"
            for draft in automation_drafts
        )

        draft_rejected = sum(
            draft.get("status") == "Rejected"
            for draft in automation_drafts
        )

        draft_approved = sum(
            draft.get("status") == "Approved"
            for draft in automation_drafts
        )

        col1, col2, col3, col4, col5 = st.columns(5)

        col1.metric("Total Drafts", len(automation_drafts))
        col2.metric("Pending", draft_pending)
        col3.metric("Approved", draft_approved)
        col4.metric("Sent", draft_sent)
        col5.metric("Rejected", draft_rejected)

        if automation_drafts:

            draft_rows = []

            for draft in automation_drafts:

                draft_rows.append({
                    "Draft ID": draft.get("id"),
                    "Customer": draft.get("customer_name"),
                    "Recipient": draft.get("recipient"),
                    "Urgency": draft.get("urgency"),
                    "Follow-up Date": draft.get("follow_up_date", ""),
                    "Status": draft.get("status"),
                    "Created At": draft.get("created_at")
                })

            st.dataframe(
                pd.DataFrame(draft_rows),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No automation drafts have been created yet.")

    except Exception as error:
        st.error(f"Unable to load automation drafts: {error}")

    st.divider()

    # --------------------------------------------------
    # AUTOMATION FAILURE MONITORING
    # --------------------------------------------------

    st.subheader("Automation Failure Monitoring")

    try:

        failures = [
            dict(record)
            for record in get_all_automation_failures()
        ]

        if failures:

            failed_count = sum(
                item.get("status") == "Failed"
                for item in failures
            )

            retrying_count = sum(
                item.get("status") == "Retrying"
                for item in failures
            )

            recovered_count = sum(
                item.get("status") == "Recovered"
                for item in failures
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Failures", len(failures))
            col2.metric("Failed", failed_count)
            col3.metric("Retrying", retrying_count)
            col4.metric("Recovered", recovered_count)

            st.divider()

            failure_df = pd.DataFrame(failures)

            display_columns = [
                "id",
                "enquiry_id",
                "customer_name",
                "stage",
                "error_type",
                "retry_count",
                "status",
                "created_at"
            ]

            available_columns = [
                column for column in display_columns
                if column in failure_df.columns
            ]

            st.dataframe(
                failure_df[available_columns],
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Failure Details")

            failure_options = {
                (
                    f"Failure #{item['id']} - "
                    f"{item.get('customer_name') or 'Unknown'} "
                    f"({item.get('stage') or 'Unknown Stage'})"
                ): item
                for item in failures
            }

            selected_failure_label = st.selectbox(
                "Select a failure",
                list(failure_options.keys()),
                key="selected_automation_failure"
            )

            selected_failure = failure_options[
                selected_failure_label
            ]

            st.write(
                "**Error Type:**",
                selected_failure.get("error_type")
            )

            st.write("**Error Message:**")

            st.error(
                selected_failure.get("error_message")
                or "No error details."
            )

            st.write(
                "**Retry Count:**",
                selected_failure.get("retry_count", 0)
            )

            st.write(
                "**Current Status:**",
                selected_failure.get("status")
            )

            st.write(
                "**Created At:**",
                selected_failure.get("created_at")
            )

            st.write(
                "**Last Updated:**",
                selected_failure.get("updated_at")
            )

            if selected_failure.get("status") == "Failed":

                if st.button(
                    "Mark Failure as Pending",
                    key=f"mark_failure_pending_{selected_failure['id']}"
                ):

                    updated = update_automation_failure_status(
                        selected_failure["id"],
                        "Pending"
                    )

                    if updated:
                        st.success(
                            "Failure status updated to Pending."
                        )
                        st.rerun()

                    else:
                        st.error(
                            "Unable to update failure status."
                        )

                st.caption(
                    "This changes the failure record's status only. "
                    "It does not execute a retry."
                )

        else:

            st.success(
                "No automation failures recorded. "
                "Your failure tracking system is ready."
            )

    except Exception as error:

        st.error(
            f"Unable to load automation failures: {error}"
        )

    st.divider()

    # --------------------------------------------------
    # LOG VIEWER AND REFRESH
    # --------------------------------------------------

    st.subheader("Automation Logs")

    st.caption(f"Log file: {LOG_FILE}")

    if log_text:

        with st.expander(
            "View recent log output",
            expanded=False
        ):
            st.code(
                log_text[-15000:],
                language="text"
            )

    else:

        st.info("There is no log output to display yet.")

    if st.button(
        "Refresh Control Center",
        use_container_width=True
    ):
        st.rerun()


# ==================================================
# 9. AUTOMATION ANALYTICS PAGE
# ==================================================

elif page == "Automation Analytics":

    st.title("Automation Analytics")

    st.write(
        "Monitor scheduled worker executions, draft generation "
        "and automation failures."
    )

    LOG_FILE = Path(PROJECT_ROOT) / "logs" / "automation.log"

    if not LOG_FILE.exists():

        st.warning(
            "No automation log file was found yet. Run "
            "`python -m backend.scheduled_worker` or wait for "
            "Windows Task Scheduler to execute the worker."
        )

    else:

        try:

            log_text = LOG_FILE.read_text(
                encoding="utf-8",
                errors="replace"
            )

            execution_blocks = re.split(
                r"(?=ENQUIRYAI SCHEDULED AUTOMATION)",
                log_text
            )

            execution_blocks = [
                block for block in execution_blocks
                if "ENQUIRYAI SCHEDULED AUTOMATION" in block
            ]

            total_runs = len(execution_blocks)

            successful_runs = sum(
                "Execution Status: SUCCESS" in block
                for block in execution_blocks
            )

            failed_runs = sum(
                "Execution Status: FAILED" in block
                for block in execution_blocks
            )

            total_drafts = 0
            run_rows = []

            for block in execution_blocks:

                timestamp_match = re.search(
                    r"Execution Time:\s*(.+)",
                    block
                )

                status_match = re.search(
                    r"Execution Status:\s*(SUCCESS|FAILED)",
                    block
                )

                drafts_match = re.search(
                    r"New Drafts Generated:\s*(\d+)",
                    block
                )

                drafts_count = (
                    int(drafts_match.group(1))
                    if drafts_match else 0
                )

                total_drafts += drafts_count

                run_rows.append({
                    "Execution Time": (
                        timestamp_match.group(1).strip()
                        if timestamp_match else "Unknown"
                    ),
                    "Status": (
                        status_match.group(1)
                        if status_match else "Incomplete / Unknown"
                    ),
                    "Drafts Generated": drafts_count
                })

            run_rows.reverse()

            latest_execution = (
                run_rows[0]["Execution Time"]
                if run_rows else "Not available"
            )

            st.subheader("Automation Overview")

            col1, col2, col3, col4, col5 = st.columns(5)

            col1.metric("Total Executions", total_runs)
            col2.metric("Successful Runs", successful_runs)
            col3.metric("Failed Runs", failed_runs)
            col4.metric("Drafts Generated", total_drafts)
            col5.metric("Latest Execution", latest_execution)

            st.divider()

            st.subheader("Execution Status")

            if total_runs:

                status_data = pd.DataFrame({
                    "Status": ["Successful", "Failed"],
                    "Executions": [
                        successful_runs,
                        failed_runs
                    ]
                })

                st.bar_chart(
                    status_data.set_index("Status"),
                    use_container_width=True
                )

            else:

                st.info(
                    "No complete automation executions found in the log."
                )

            st.divider()

            st.subheader("Recent Execution History")

            if run_rows:

                history_df = pd.DataFrame(run_rows)

                st.dataframe(
                    history_df,
                    use_container_width=True,
                    hide_index=True
                )

                csv_data = history_df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "Download Automation History",
                    data=csv_data,
                    file_name="enquiryai_automation_history.csv",
                    mime="text/csv"
                )

            else:

                st.info(
                    "Execution history will appear here after the worker runs."
                )

            st.divider()

            st.subheader("Latest Log Output")

            st.caption(f"Log file: {LOG_FILE}")

            with st.expander(
                "View raw automation log",
                expanded=False
            ):

                st.text(
                    log_text[-12000:]
                    if log_text else "Log file is empty."
                )

        except OSError as error:

            st.error(
                f"Unable to read the automation log: {error}"
            )


# ==================================================
# 10. ABOUT PAGE
# ==================================================

elif page == "About":

    st.title("About EnquiryAI 2.0")

    st.write("""
    EnquiryAI 2.0 is an intelligent lead management and
    customer enquiry qualification system.

    ### Core Features

    - Machine Learning-based enquiry classification
    - Gemini-powered customer information extraction
    - Automated lead scoring
    - AI-generated customer responses
    - SQLite customer database
    - FastAPI backend integration
    - Streamlit CRM dashboard
    - Customer lead status management
    - Follow-up scheduling and tracking
    - Rule-based follow-up intelligence
    - Gemini-powered personalized follow-up messages
    - Gmail API email delivery with human approval
    - SQLite email history and delivery tracking
    - Scheduled follow-up automation with duplicate prevention
    - Automation execution logging and analytics dashboard
    - Automation Control Center with manual execution and monitoring
    - Automation failure tracking
    - Lead Attention Center with prioritized customer recommendations
    - Gemini-powered AI Lead Recommendations with contact priority,
      reasoning, recommended actions and suggested customer messages

    ### Technologies

    - Python
    - Scikit-learn
    - TF-IDF
    - Logistic Regression
    - Google Gemini API
    - FastAPI
    - SQLite
    - Gmail API
    - OAuth 2.0
    - Streamlit
    - Pandas

    ### Project

    EnquiryAI 2.0 - Intelligent Lead Management System
    """)



