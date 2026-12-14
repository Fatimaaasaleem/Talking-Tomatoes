
"""Talking Tomatoes: Streamlit entry point.

Run from the project root:
    python -m streamlit run frontend/app.py
"""

import streamlit as st

from config import DEV_USER_ID
from companion.local_service import LocalCompanionService

from ui.styles import inject_global_styles
from ui.chat import render_history, submit_message
from pages.ratings import render_ratings

from pages.home import render_home_page
from pages.discover import render_discover_page
from pages.watchlist import render_watchlist_page
from pages.my_library import render_my_library_page
from pages.settings import render_settings_page

from src.database.connection import get_connection
from src.database.schema import create_tables
from src.database.operations import get_user


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Talking Tomatoes",
    page_icon="🍅",
    layout="wide",
)


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

def initialize_database():
    """Create database tables and ensure the demo user exists."""

    create_tables()

    if get_user(DEV_USER_ID) is None:
        connection = get_connection()

        try:
            connection.execute(
                "INSERT INTO users (id, username) VALUES (?, ?)",
                (DEV_USER_ID, "Movie Lover")
            )
            connection.commit()

        finally:
            connection.close()


initialize_database()


# ==========================================
# INITIALIZATION
# ==========================================

@st.cache_resource
def get_service():
    return LocalCompanionService(user_id=DEV_USER_ID)


service = get_service()
user_id = DEV_USER_ID

inject_global_styles()


def initialize_session_state():
    """Initialize application session state."""

    defaults = {
        "messages": service.new_conversation(),
        "media_results_by_message": {},
        "home_messages": service.new_conversation(),
        "home_media_results_by_message": {},
        "selected_page": "Home",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


initialize_session_state()


# ==========================================
# SIDEBAR
# ==========================================

PAGES = [
    "Home",
    "Discover",
    "My Watchlist",
    "My Library",
    "Chat with AI",
    "Profile & Settings",
    "My Ratings",
]


def render_sidebar():
    """Render application navigation."""

    with st.sidebar:
        st.markdown(
            """
            <div class="brand-container">
                <div class="brand-icon">🍅</div>
                <div class="brand-name">Talking Tomatoes</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")

        selected_page = st.radio(
            "Navigation",
            PAGES,
            key="selected_page",
            label_visibility="collapsed",
        )

        if selected_page == "Chat with AI":
            st.markdown("---")

            if st.button(
                "New conversation",
                use_container_width=True,
            ):
                st.session_state.messages = service.new_conversation()
                st.session_state.media_results_by_message = {}
                st.rerun()

        st.markdown("---")

        st.markdown(
            """
            <div class="sidebar-profile">
                <div class="sidebar-avatar">TT</div>
                <div>
                    <div class="sidebar-profile-name">Movie Lover</div>
                    <div class="sidebar-profile-caption">Your entertainment space</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return selected_page


# ==========================================
# TOP BAR
# ==========================================

def render_topbar(page):
    """Render the current page heading."""

    st.markdown(
        f"""
        <div class="topbar">
            <div class="topbar-breadcrumb">
                Talking Tomatoes
                <span class="breadcrumb-divider">/</span>
                <span>{page}</span>
            </div>
            <div class="topbar-avatar">TT</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==========================================
# CHAT PAGE
# ==========================================

def render_chat_page():
    """Render the full AI companion chat page."""

    st.title("Chat with AI")
    st.caption(
        "Talk movies, explore shows, and get recommendations "
        "from your personal entertainment companion."
    )

    render_history()

    prompt = st.chat_input(
        "Ask me about movies or TV shows..."
    )

    if prompt:
        submit_message(service, prompt)


# ==========================================
# PAGE DISPATCH
# ==========================================

def render_page(page):
    """Display the selected application page."""

    if page == "Home":
        render_home_page(service, user_id)

    elif page == "Discover":
        render_discover_page(user_id)

    elif page == "My Watchlist":
        render_watchlist_page(user_id)

    elif page == "My Library":
        render_my_library_page(user_id)

    elif page == "Chat with AI":
        render_chat_page()

    elif page == "Profile & Settings":
        render_settings_page(user_id, service)

    elif page == "My Ratings":
        st.title("My Ratings")
        st.caption(
            "Your personal ratings and viewing history."
        )
        render_ratings(service)


# ==========================================
# APPLICATION ENTRY
# ==========================================

selected_page = render_sidebar()

render_topbar(selected_page)

render_page(selected_page)
