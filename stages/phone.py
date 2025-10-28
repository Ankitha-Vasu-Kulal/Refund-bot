import streamlit as st
import requests
from requests.auth import HTTPBasicAuth
import re
from config.settings import ACCOUNT_QUERY_URL, ACCOUNT_QUERY_USERNAME, ACCOUNT_QUERY_PASSWORD

def run_phone_stage():
    user_message = st.chat_input("Type your message...")
    if not user_message:
        return

    st.session_state.messages.append({"role": "user", "content": user_message})

    # Stage 1: Ask for issue
    if st.session_state.get("conversation_stage") == "ask_issue":
        issue_text = user_message.lower()
        valid_keywords = ["item", "order", "missing", "refund", "wrong", "received", "delivery", "purchase"]

        if any(word in issue_text for word in valid_keywords):
            st.session_state["issue_description"] = user_message
            st.session_state.messages.append({
                "role": "assistant",
                "content": (
                    # "Thank you for sharing that.<br>"
                    # "Before we proceed, could you please share your registered phone number so I can verify your account?"
                    "Thank you for bringing this to our attention.<br>"
                    "To initiate a refund request for your missing items, please provide your registered phone number for verification."
                )
            })
            st.session_state["conversation_stage"] = "ask_phone"
            st.rerun()
            return
        else:
            st.session_state.messages.append({
                "role": "assistant",
                "content": (
                    "I’m sorry, I can only assist with issues related to orders, missing items, or refunds. "
                    "Could you please provide a relevant query?"
                )
            })
            st.rerun()
            return

    # Stage 2: Verify phone number
    if st.session_state.get("conversation_stage") == "ask_phone":
        phone = re.sub(r"\D", "", user_message.strip())
        if not re.fullmatch(r"\d{10}", phone):
            st.session_state.messages.append({
                "role": "assistant",
                "content": "That doesn’t look like a valid 10-digit phone number. Please re-enter it."
            })
            st.rerun()
            return

        st.session_state["phone_number"] = phone

        payload = {
            "headerInfo": {
                "merchantId": 1010,
                "storeCode": "corp",
                "operatorId": "0",
                "terminalId": "0",
                "senderId": "PARTNER",
                "programId": "SV"
            },
            "pageSize": 5,
            "accountQueries": [{"name": "phonenum", "value": phone}]
        }

        with st.spinner("🔍 Verifying your account..."):
            response = requests.post(
                ACCOUNT_QUERY_URL, 
                json=payload, 
                auth=HTTPBasicAuth(ACCOUNT_QUERY_USERNAME, ACCOUNT_QUERY_PASSWORD)
            )

        if response.status_code == 200:
            data = response.json()
            if data.get("result") == "authorizedSuccess" and data.get("rows"):
                fields = data["rows"][0]["fields"]
                first_name, last_name = fields[0], fields[1]
                loyalty_number = fields[-1]

                st.session_state["user_name"] = f"{first_name} {last_name}".strip()
                st.session_state["loyalty_number"] = loyalty_number

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": (
                        f"Thank you for sharing your mobile number! We’ve successfully located your Polo Loyalty Account ({loyalty_number}). "
                        "To proceed, please upload your purchase receipt."
                    )
                })
                st.session_state.stage = "upload"
                st.rerun()
                return
            else:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": (
                        "We couldn’t find a Polo Loyalty Account associated with this mobile number. "
                        "Please double-check or sign up for a new account."
                    )
                })
                st.rerun()
                return
        else:
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Server error ({response.status_code}). Please try again later."
            })
            st.rerun()
            return
