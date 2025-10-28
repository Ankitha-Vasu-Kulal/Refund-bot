import streamlit as st
from utils.helpers import reset_state

def run_end_stage():
    # st.info("Session ended. You can start a new conversation.")
    if st.button("Clear"):
        reset_state()
        st.rerun()
