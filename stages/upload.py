import streamlit as st
from utils.helpers import extract_json_from_text, reset_state
from utils.openai_utils import call_openai_invoice_extractor
from utils.s3_utils import upload_to_s3

def run_upload_stage():
    # --- Initialize session states ---
    st.session_state.setdefault("upload_canceled", False)
    st.session_state.setdefault("cancel_confirmation", False)
    st.session_state.setdefault("upload_prompt_shown", False)
    st.session_state.setdefault("reset_uploader", False)
    st.session_state.setdefault("uploader_version", 0)

    # --- CASE 1: Cancel confirmation flow ---
    if st.session_state["cancel_confirmation"]:
        col1, col_space, col2 = st.columns([2, 4, 1])
        with col1:
            if st.button("Upload Again"):
                st.session_state["upload_canceled"] = False
                st.session_state["cancel_confirmation"] = False
                st.session_state["reset_uploader"] = True
                st.session_state.pop("uploaded_file", None)
                st.rerun()

        with col2:
            if st.button("Quit"):
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "Alright, I’ll stop the process here. You can start again anytime!"
                })
                reset_state()
                st.session_state.messages.clear()
                st.rerun()
        return

    # --- CASE 2: Show upload instruction FIRST ---
    if not st.session_state["upload_prompt_shown"]:
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Please upload your purchase receipt to continue."
        })
        st.session_state["upload_prompt_shown"] = True
        st.rerun()
        return

    # --- CASE 3: Handle uploader key and reset logic ---
    if st.session_state.get("reset_uploader"):
        st.session_state["uploader_version"] += 1
        st.session_state["reset_uploader"] = False

    uploader_key = f"file_upload_{st.session_state['uploader_version']}"

    uploaded_file = st.file_uploader(
        label="",
        type=["png", "jpg", "jpeg"],
        label_visibility="collapsed",
        key=uploader_key
    )

    # --- Cancel Button ---
    if st.button("Cancel"):
        st.session_state["upload_canceled"] = True
        st.session_state["cancel_confirmation"] = True

        # Clear all upload-related data
        for k in ["uploaded_file", "extracted_data"]:
            st.session_state.pop(k, None)

        # Remove image message if any
        st.session_state.messages = [
            m for m in st.session_state.messages if "<img" not in m.get("content", "")
        ]

        # Force uploader reset
        st.session_state["reset_uploader"] = True
        st.rerun()
        return

    # --- CASE 4: Handle successful upload ---
    if (
        not st.session_state["upload_canceled"]
        and not st.session_state["cancel_confirmation"]
        and "uploaded_file" not in st.session_state
        and uploaded_file
    ):
        # Upload to S3
        image_url = upload_to_s3(uploaded_file)

        if not image_url:
            st.error("Failed to upload file to S3.")
            return
        print(f"The file uploaded successfully with the image url {image_url}")

        img_html = f'<img src="{image_url}" width="200" style="border-radius:8px; margin-top:10px;"/>'
        st.session_state.messages.append({
            "role": "user",
            "content": img_html
        })

        with st.spinner("🔍 Extracting details..."):
            response = call_openai_invoice_extractor(image_url)

        extracted = extract_json_from_text(response)
        st.session_state.extracted_data = extracted

        summary_html = (
            "<p>Here are the details I found from your receipt:</p>"
            f"<ul style='line-height:1.8'>"
            f"<li><b>Order No:</b> {extracted.get('order_no','Not found')}</li>"
            f"<li><b>Store ID:</b> {extracted.get('store_id','Not found')}</li>"
            f"<li><b>Date:</b> {extracted.get('date','Not found')}</li>"
            f"</ul>"
            "<p>Please confirm if these details look good.</p>"
        )

        st.session_state.messages.append({
            "role": "assistant",
            "content": summary_html
        })

        st.session_state.stage = "confirm"
        st.session_state["uploaded_file"] = True
        st.rerun()
