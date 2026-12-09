
"""Profile and settings page."""

import streamlit as st


def render_settings_page(user_id, service):
    """Render profile information and application settings."""

    st.title("Profile & Settings")
    st.caption("Your Talking Tomatoes space.")

    st.subheader("Your Profile")

    with st.container(border=True):
        st.markdown("### Movie Lover")
        st.caption("Talking Tomatoes member")

        col1, col2 = st.columns(2)

        col1.metric("User ID", user_id)
        col2.metric("Account type", "Development")

    st.divider()

    st.subheader("Conversation Settings")

    st.write(
        "Manage your conversations with your AI entertainment companion."
    )

    with st.container(border=True):
        st.markdown("**Reset AI conversations**")

        st.caption(
            "This clears the current session's chat history "
            "for both the Home companion and Chat with AI."
        )

        confirm_reset = st.checkbox(
            "I understand that this will clear my current conversations.",
            key="confirm_conversation_reset",
        )

        if st.button(
            "Reset conversations",
            disabled=not confirm_reset,
            use_container_width=True,
        ):
            st.session_state.messages = service.new_conversation()
            st.session_state.media_results_by_message = {}

            st.session_state.home_messages = service.new_conversation()
            st.session_state.home_media_results_by_message = {}

            st.session_state.pop(
                "confirm_conversation_reset",
                None,
            )

            st.success("Your conversations have been reset.")
            st.rerun()

    st.divider()

    st.subheader("About Talking Tomatoes")

    with st.container(border=True):
        st.markdown("### Talking Tomatoes")

        st.write(
            "Your personal AI-powered entertainment companion."
        )

        st.write(
            "Discover movies and TV shows, manage your watchlist, "
            "track your viewing history, rate titles, and get "
            "personalised recommendations through an AI companion."
        )

        st.caption(
            "Powered by Gemini, TMDB, Python, Streamlit, and SQLite."
        )
