import streamlit as st
from utils.helpers import reset_state
from utils.chat_display import display_chat
from stages import phone, greet, retry, upload, confirm, verify, missing, refund, edit, end

st.set_page_config(page_title="PT Refund Assistant", page_icon="🤖", layout="centered")
st.markdown("<h1 style='text-align:center;'>PT Refund Assistant</h1>", unsafe_allow_html=True)

if "stage" not in st.session_state:
    reset_state()

display_chat()

stage = st.session_state.stage

if stage == "greet":
    greet.run_greet_stage()
elif stage == "phone":
    phone.run_phone_stage()
elif stage == "upload":
    upload.run_upload_stage()
elif stage == "confirm":
    confirm.run_confirm_stage()
elif stage == "verify":
    verify.run_verify_stage()
elif stage == "missing":
    missing.run_missing_stage()
elif stage == "refund":
    refund.run_refund_stage()
elif stage == "edit":
    edit.run_edit_stage()
elif stage == "end":
    end.run_end_stage()
elif stage == "retry":
    retry.run_retry_stage()

if "stage_history" not in st.session_state:
    st.session_state.stage_history = []

# if "conversation_paused" not in st.session_state:
#     st.session_state.conversation_paused = False
