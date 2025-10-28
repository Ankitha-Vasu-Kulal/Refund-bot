import streamlit as st

def go_back():
    if st.session_state.stage_history:
        st.session_state.stage = st.session_state.stage_history.pop()  # pop previous stage
        st.rerun()
