import streamlit as st
import datetime
from utils.backend_utils import call_backend_verify_invoice

def run_confirm_stage():
    data = st.session_state.extracted_data

    # st.markdown("### Please confirm the extracted details:")
    # st.markdown(f"- **Order No:** {data['order_no']}")
    # st.markdown(f"- **Store ID:** {data['store_id']}")
    # st.markdown(f"- **Date:** {data['date']}")

    # col1, col2, col3 = st.columns(3)
    col1, col2, col3 = st.columns([4, 4, 4])

    with col1:
        if st.button("Looks Good"):
            st.session_state.messages.append({
                "role": "user",
                "content": "Yes, the details look good "
            })
        #     st.session_state.messages.append({
        #     "role": "assistant",
        #     "content": "Please select the missing items from your order"
        # })
            st.session_state.stage = "verify"  # move to missing items stage
            st.rerun()

    with col2:
        if st.button("Edit Details"):
            st.session_state.messages.append({
                "role": "user",
                "content": "I want to edit the details "
            })
            st.session_state["previous_stage"]="confirm"
            st.session_state.stage = "edit"
            st.rerun()

    # with col3:
    #     if st.button("Upload Again"):
    #         # st.session_state.messages.append({
    #         #     "role": "user",
    #         #     "content": "I want to upload the invoice again "
    #         # })
    #         st.session_state.stage = "upload"
    #         st.rerun()
    with col3:
        if st.button("Upload Again"):
            # Clear previous extracted data and upload states
            for key in [
                "upload_canceled", 
                "cancel_confirmation", 
                "upload_prompt_shown",
                "reset_uploader", 
                "uploader_version", 
                "uploaded_file",
                "extracted_data"
            ]:
                st.session_state.pop(key, None)

            # Optionally clear only the image message from chat
            # st.session_state.messages = [
            #     m for m in st.session_state.messages if "<img" not in m.get("content", "")
            # ]

            # Reset stage back to upload
            st.session_state.stage = "upload"
            st.rerun()


    # --- Edit stage ---
    # if st.session_state.stage == "edit":
    #     try:
    #         parsed_date = datetime.datetime.strptime(data.get("date", ""), "%Y-%m-%d").date()
    #     except Exception:
    #         parsed_date = datetime.date.today()

    #     order_no = st.text_input("Order No", value=data.get("order_no") or "")
    #     store_id = st.text_input("Store ID", value=data.get("store_id") or "")
    #     selected_date = st.date_input("Date", value=parsed_date)

    #     if st.button("Submit"):
    #         formatted_date = selected_date.strftime("%Y-%m-%d")
    #         st.session_state.extracted_data = {
    #             "order_no": order_no,
    #             "store_id": store_id,
    #             "date": formatted_date
    #         }
    #         st.session_state.messages.append({
    #             "role": "user",
    #             "content": f"Edited details submitted:\nOrder No: {order_no}\nStore ID: {store_id}\nDate: {formatted_date}"
    #         })
    #         st.session_state.stage = "missing"
    #         st.rerun()
