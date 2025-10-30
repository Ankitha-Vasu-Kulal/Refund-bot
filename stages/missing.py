import streamlit as st
from utils.backend_utils import call_backend_verify_invoice, call_backend_missing_items

def run_missing_stage():
    # --- CASE 1: Show message first ---
    if not st.session_state.get("missing_prompt_shown", False):
        st.session_state.messages.append({
            "role": "assistant",
            "content": "🛒 Please select the missing items from your order."
        })
        st.session_state["missing_prompt_shown"] = True
        st.rerun()  #  Rerun immediately so message appears before multiselect
        return

    # --- CASE 2: Load backend items (only once) ---
    if "backend_parsed" not in st.session_state:
        data = st.session_state.extracted_data
        response = call_backend_verify_invoice(
            data["order_no"], data["store_id"], data["date"]
        )
        st.session_state.backend_parsed = response.get("parsed", {"Items": []})

    parsed = st.session_state.backend_parsed
    items = parsed.get("Items") or parsed.get("items") or []

    # --- CASE 3: Show multiselect after message ---
    if items:
        item_options = [item["Description"] for item in items]
        item_refund_map = {item["Description"]: item.get("RefundItemAmt", 50) for item in items}

        selected_missing = st.multiselect(
            "Select missing items:",
            options=item_options,
            key="missing_multiselect"
        )

        if st.button("Submit", use_container_width=True):
            if selected_missing:
                st.session_state.selected_item_names = selected_missing
                # Append user message for selections
                st.session_state.messages.append({
                    "role": "user",
                    "content": (
                        "<div style='text-align:left;'>"
                        "<b>Selected missing items:</b>"
                        "<ul style='line-height:1.6;'>"
                        + "".join([f"<li>{item}</li>" for item in selected_missing]) +
                        "</ul></div>"
                    )
                })

                total_refund = sum(item_refund_map[i] for i in selected_missing)
                st.session_state.refund_result = {
                    "eligible_items": selected_missing,
                    "refund_amount": total_refund,
                    "currency": "INR"
                }

                st.session_state.stage = "refund"
                st.rerun()
            else:
                st.warning("Please select at least one missing item to continue.")

    # --- CASE 4: Fallback if no items found ---
    else:
        st.warning("Couldn’t retrieve the item list. Please type missing items manually.")
        missing_input = st.chat_input("Enter missing items (comma-separated)...")
        if missing_input:
            missing_list = [i.strip() for i in missing_input.split(",") if i.strip()]
            st.session_state.messages.append({
                "role": "user",
                "content": (
                    "Entered missing items:<br>"
                    + "<br>".join([f"• {item}" for item in missing_list])
                )
            })
            refund_result = call_backend_missing_items(
                st.session_state.extracted_data["order_no"], missing_list
            )
            st.session_state.refund_result = refund_result
            st.session_state.stage = "refund"
            st.rerun()
