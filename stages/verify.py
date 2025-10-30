import streamlit as st
from utils.backend_utils import call_backend_verify_invoice
from utils.helpers import reset_state
from utils.openai_utils import call_openai_message_generator

def run_verify_stage():
    data = st.session_state.extracted_data

    # --- Always call backend fresh ---
    backend_result = call_backend_verify_invoice(
        data["order_no"], data["store_id"], data["date"]
    )

    parsed = backend_result.get("parsed", {})

    # Case 1: Success
    if isinstance(parsed, dict) and parsed.get("Items"):
        st.session_state.backend_parsed = parsed
        st.session_state.order_items = [item["Description"] for item in parsed["Items"]]

        # Add these lines to store required metadata globally for use downstream
        st.session_state.invoice_order_no = data.get("order_no", "")
        st.session_state.invoice_store_id = data.get("store_id", "")
        st.session_state.invoice_date = data.get("date", "")
        st.session_state.parsed_selected_items = parsed.get("Items", [])

        st.session_state.stage = "missing"
        # Reset the error message flag for next flow
        st.session_state["verify_failed_message_appended"] = False
        st.rerun()
        return

    #  Case 2: Failure (friendly message)
    # Reset the message each time new verify happens
    st.session_state["verify_failed_message_appended"] = False  

    friendly_msg = call_openai_message_generator(
        user_input=f"The backend returned this message: {backend_result}. "
                   "Please write a short, friendly message for the user without greetings or suggestions.",
        context="backend_error"
    )

    st.session_state.messages.append({
        "role": "assistant",
        "content": friendly_msg
    })
    st.session_state["verify_failed_message_appended"] = True
    st.session_state.stage = "retry"
    st.rerun()

    # --- Display last assistant message ---
    if st.session_state.messages:
        last_msg = st.session_state.messages[-1]
        if last_msg["role"] == "assistant":
            st.markdown(last_msg["content"], unsafe_allow_html=True)

    # --- Buttons ---
    col1, _, col2 = st.columns([1, 6, 1])
    with col1:
        if st.button("Clear"):
            reset_state()
            st.session_state.messages.clear()
            st.rerun()

    with col2:
        if st.button("Edit"):
            st.session_state["previous_stage"] = "verify"
            # Important: reset the failure flag before editing
            st.session_state["verify_failed_message_appended"] = False
            st.session_state.stage = "edit"
            st.rerun()
