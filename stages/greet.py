import streamlit as st
from utils.openai_utils import call_openai_message_generator

def run_greet_stage():
    # Only greet once
    if not any(m["role"] == "assistant" for m in st.session_state.messages):
        msg = call_openai_message_generator("", "greeting")
        st.session_state.messages.append({"role": "assistant", "content": msg})
        # st.session_state.messages.append({
        #     "role": "assistant",
        #     "content": "Please tell me what issue you're facing with your recent purchase. "
        # })
        st.session_state.stage = "phone"   # Move next to phone stage
        st.session_state["conversation_stage"] = "ask_issue"  # start with issue collection
        st.rerun()
