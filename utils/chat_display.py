import streamlit as st

def display_chat():
    """Display chat history with styled bubbles (images shown cleanly)."""

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        role = msg.get("role", "user")
        content = str(msg.get("content", "")).replace("\n", "<br>")

        #  If the message contains an image, show it cleanly without background bubble
        if "<img" in content:
            if role == "user":
                # Right-aligned image (no bubble)
                st.markdown(
                    f"""
                    <div style="text-align:right; margin:10px 0;">
                        {content}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                # Left-aligned image (no bubble)
                st.markdown(
                    f"""
                    <div style="text-align:left; margin:10px 0;">
                        {content}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            continue  # Skip the rest of the loop for this message

        #  User message (right-aligned blue bubble)
        if role == "user":
            st.markdown(
                f"""
                <div style="
                    background-color:#0b93f6;
                    color:white;
                    text-align:right;
                    padding:10px 14px;
                    margin:10px 0;
                    border-radius:12px;
                    max-width:80%;
                    float:right;">
                    {content}
                </div>
                <div style="clear:both;"></div>
                """,
                unsafe_allow_html=True
            )

        #  Assistant message (left-aligned grey bubble)
        elif role == "assistant":
            st.markdown(
                f"""
                <div style="
                    background-color:#f1f0f0;
                    color:#000;
                    text-align:left;
                    padding:10px 14px;
                    margin:10px 0;
                    border-radius:12px;
                    max-width:80%;
                    float:left;">
                    {content}
                </div>
                <div style="clear:both;"></div>
                """,
                unsafe_allow_html=True
            )

        #  Other roles (system, etc.)
        else:
            st.markdown(
                f"""
                <div style="
                    background-color:#e8e8e8;
                    color:#444;
                    text-align:center;
                    padding:8px 12px;
                    margin:8px 0;
                    border-radius:8px;
                    max-width:80%;
                    margin-left:auto;
                    margin-right:auto;
                    font-size:0.9rem;">
                    {content}
                </div>
                """,
                unsafe_allow_html=True
            )
