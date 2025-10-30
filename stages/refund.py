import streamlit as st
from utils.helpers import reset_state
from utils.orchestrator_utils import process_and_enqueue

def run_refund_stage():
    refund_data = st.session_state.refund_result
    parsed = st.session_state.get("backend_parsed", {})

    # Map description → refund amount
    item_refund_map = {
        item["Description"]: item.get("RefundItemAmt", 0)
        for item in parsed.get("Items", [])
    }

    refund_lines = [
        f"- **{desc}** — ₹{item_refund_map.get(desc, 0):.2f}"
        for desc in refund_data["eligible_items"]
    ]
    total_refund = refund_data["refund_amount"]

    st.markdown(f"""
    We've received your refund request and are processing it as soon as possible. 
    You’ll be able to check for updates shortly.
    """)

    selected_item_names = st.session_state.get("selected_item_names", [])
    loyalty_number = st.session_state.get("loyalty_number", "")
    process_and_enqueue(refund_data, parsed, st.session_state.get("phone_number", ""), selected_item_names,loyalty_number)

    st.session_state.stage = "end"
    if st.button("Clear"):
        reset_state()
        st.session_state.messages.clear()
        st.rerun()

