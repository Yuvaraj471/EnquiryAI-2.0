import sys
from pathlib import Path

# Add EnquiryAI project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from backend.automation_draft_manager import (
    get_all_automation_drafts,
    update_draft_status
)

from backend.email_service import send_email


st.set_page_config(
    page_title="EnquiryAI - Email Approval",
    page_icon="📧",
    layout="wide"
)

st.title("AI Email Approval Center")
st.caption("Review AI-generated customer follow-up emails before sending.")

drafts = get_all_automation_drafts()

pending_drafts = [
    dict(draft)
    for draft in drafts
    if draft["status"] == "Pending"
]

col1, col2, col3 = st.columns(3)

col1.metric("Total Drafts", len(drafts))
col2.metric("Pending Approval", len(pending_drafts))
col3.metric(
    "Sent Emails",
    sum(1 for draft in drafts if draft["status"] == "Sent")
)

st.divider()

if not pending_drafts:
    st.success("No pending email drafts. You're all caught up!")

else:
    st.subheader("Pending Email Drafts")

    options = {
        f"Draft #{draft['id']} - {draft['customer_name']}": draft
        for draft in pending_drafts
    }

    selected_label = st.selectbox(
        "Select an email draft",
        list(options.keys())
    )

    selected_draft = options[selected_label]

    st.divider()

    st.subheader("Customer Information")

    col1, col2 = st.columns(2)

    col1.text_input(
        "Customer",
        value=selected_draft["customer_name"] or "",
        disabled=True
    )

    recipient = col2.text_input(
        "Recipient Email",
        value=selected_draft["recipient"]
    )

    subject = st.text_input(
        "Email Subject",
        value=selected_draft["subject"]
    )

    body = st.text_area(
        "Email Message",
        value=selected_draft["body"],
        height=300
    )

    st.divider()

    st.subheader("Review and Approval")

    st.info(
        "Review the recipient, subject and message carefully before sending."
    )

    confirm = st.checkbox(
        "I have reviewed this email and approve sending it."
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Send Approved Email",
            type="primary",
            use_container_width=True
        ):

            if not confirm:
                st.warning("Please confirm approval before sending.")

            elif not recipient or "@" not in recipient:
                st.error("Enter a valid recipient email address.")

            elif not subject.strip() or not body.strip():
                st.error("Subject and message cannot be empty.")

            else:
                with st.spinner("Sending email through Gmail..."):

                    result = send_email(
                        to_email=recipient,
                        subject=subject,
                        body=body,
                        enquiry_id=selected_draft["enquiry_id"]
                    )

                if result["success"]:

                    update_draft_status(
                        selected_draft["id"],
                        "Sent"
                    )

                    st.success("Email sent successfully!")

                    st.write(
                        "Gmail Message ID:",
                        result.get("message_id")
                    )

                    st.rerun()

                else:
                    st.error(
                        f"Email sending failed: {result['message']}"
                    )

    with col2:
        if st.button(
            "Reject Draft",
            use_container_width=True
        ):

            update_draft_status(
                selected_draft["id"],
                "Rejected"
            )

            st.warning("Draft rejected.")

            st.rerun()


st.divider()

st.subheader("Email Draft History")

if drafts:

    history_data = [
        {
            "Draft ID": draft["id"],
            "Customer": draft["customer_name"],
            "Recipient": draft["recipient"],
            "Urgency": draft["urgency"],
            "Status": draft["status"],
            "Created": draft["created_at"]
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