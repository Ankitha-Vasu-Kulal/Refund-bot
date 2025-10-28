import streamlit as st
from utils.helpers import reset_state

def run_retry_stage():
    # st.markdown("It looks like there was an issue verifying your details. Please choose what you’d like to do next:")

    col1, col_space, col2 = st.columns([2, 6, 1])
    with col1:
        if st.button("📝 Edit Details", key="retry_edit"):
            st.session_state["previous_stage"] = "retry"
            st.session_state.stage = "edit"
            st.rerun()

    with col2:
        if st.button("Clear", key="run_end_stage"):
            st.session_state["previous_stage"] = "retry"
            reset_state()
            st.rerun()
