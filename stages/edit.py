import streamlit as st
import datetime

def run_edit_stage():
    if st.session_state.stage == "edit":
        st.info("Please correct the details below:")
        data = st.session_state.extracted_data

        # --- Robust date parsing (fix) ---
        date_str = data.get("date", "")
        parsed_date = None
        for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d", "%Y/%m/%d", "%d-%m-%y", "%d/%m/%y"):
            try:
                parsed_date = datetime.datetime.strptime(date_str, fmt).date()
                break
            except Exception:
                continue

        if not parsed_date:
            parsed_date = datetime.date.today()

        # --- Input fields ---
        order_no = st.text_input("Order No", value=data.get("order_no") or "", key="edit_order_no")
        store_id = st.text_input("Store ID", value=data.get("store_id") or "", key="edit_store_id")
        selected_date = st.date_input("Date", value=parsed_date, key="edit_date")

        # --- Detect if changes were made ---
        formatted_original_date = parsed_date.strftime("%d-%m-%Y")
        formatted_current_date = selected_date.strftime("%d-%m-%Y")
        changes_made = (
            order_no != (data.get("order_no") or "") or
            store_id != (data.get("store_id") or "") or
            formatted_current_date != formatted_original_date
        )

        # --- Buttons: Submit (left) and Cancel (right) ---
        col1, col_space, col2 = st.columns([1, 6, 1])
        with col1:
            submit_button = st.button("Submit", key="submit_edit", disabled=not changes_made)
        with col2:
            cancel_button = st.button("Cancel", key="cancel_edit")

        # --- Handle Submit ---
        if submit_button:
            formatted_date = selected_date.strftime("%d-%m-%Y")
            st.session_state.extracted_data = {
                "order_no": order_no,
                "store_id": store_id,
                "date": formatted_date
            }
            st.session_state.stage = "verify"
            
            text_summary = f"""
            <div style="text-align:left; margin:0; padding:0; line-height:0.5;">
                <b>Here are the updated details:</b>
                <ul style="padding-left:20px; margin:0; list-style-type:disc; line-height:1;">
                    <li style="margin:0; padding:0;"><b>Order No:</b> {order_no}</li>
                    <li style="margin:0; padding:0;"><b>Store ID:</b> {store_id}</li>
                    <li style="margin:0; padding:0;"><b>Date:</b> {formatted_date}</li>
                </ul>
            </div>
            """
            st.session_state.messages.append({
                "role": "user",
                "content": text_summary
            })
            
            st.success("Updated details saved.")
            st.rerun()

        # --- Handle Cancel ---
        if cancel_button:
            previous_stage = st.session_state.get("previous_stage")

            if previous_stage == "retry":
                st.session_state.stage = "retry"
                st.info("Edit canceled. Returning to retry options.")
            else:
                st.session_state.stage = "confirm"
                st.info("Edit canceled. Returning to confirmation stage.")
            
            st.rerun()
