import streamlit as st
import base64, io, json, re
from PIL import Image

def reset_state():
    """Reset session state to initial."""
    st.session_state.clear()
    st.session_state.stage = "greet"
    st.session_state.messages = []
    st.session_state.extracted_data = {}
    st.session_state.refund_result = {}

# def encode_image(uploaded_file):
#     image = Image.open(uploaded_file)
#     buffered = io.BytesIO()
#     image.save(buffered, format="JPEG")
#     return base64.b64encode(buffered.getvalue()).decode("utf-8"), image

def extract_json_from_text(text):
    try:
        match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
        if not match:
            match = re.search(r"\{.*\}", text, re.DOTALL)
        return json.loads(match.group(1) if match.lastindex else match.group(0))
    except Exception:
        return {"order_no": None, "store_id": None, "date": None}
