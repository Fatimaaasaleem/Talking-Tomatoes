
"""Talking Tomatoes: Streamlit entry point.

Run from the project root:
    python -m streamlit run frontend/app.py
"""

import streamlit as st
from textwrap import dedent

from config import DEV_USER_ID
from companion.service import CompanionError
from companion.local_service import LocalCompanionService

from src.tools.recommendations import get_personalized_recommendations

from ui.chat import render_history, render_media, submit_message
from ui.ratings import render_ratings
from ui.cards import MediaCard, render_cards


st.set_page_config(
    page_title="Talking Tomatoes",
    page_icon="🍅",
    layout="wide",
)


# ---------------------------------------------------------------------------
# HTML helper
# ---------------------------------------------------------------------------

def render_html(content):
    st.html(dedent(content))


# ---------------------------------------------------------------------------
# Global styling
# ---------------------------------------------------------------------------

st.markdown(
    """
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;500;600;700;800;900&display=swap'
    );

    body,
    [data-testid="stApp"] {
        font-family: 'Nunito Sans', sans-serif;
    }

    h1, h2, h3, h4, h5, h6,
    p, label,
    [data-testid="stMarkdownContainer"],
    [data-testid="stCaptionContainer"],
    input, textarea, button {
        font-family: 'Nunito Sans', sans-serif;
    }

    [data-testid="stAppViewContainer"] {
        background-color: #151311;
        color: #F5F1ED;
    }

    [data-testid="stSidebar"] {
        background-color: #1E1A18;
        border-right: 1px solid rgba(255,255,255,0.07);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 2rem;
    }

    h1, h2, h3, h4 {
        color: #F5F1ED;
    }

    [data-testid="stCaptionContainer"] {
        color: #A9A19B;
    }

    .stButton > button {
        border-radius: 10px;
        border: 1px solid rgba(230,107,82,0.4);
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        border-color: #E66B52;
        color: #E66B52;
    }

    [data-testid="stChatInput"] {
        border-radius: 14px;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    /* Brand */

    .brand-container {
        display: flex;
        align-items: center;
        gap: 12px;
        padding-bottom: 28px;
    }

    .brand-icon {
        width: 44px;
        height: 44px;
        min-width: 44px;
        border-radius: 14px;
        background: #E66B52;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
    }

    .brand-name {
        font-size: 19px;
        font-weight: 900;
        line-height: 1.1;
        color: #F5F1ED;
    }

    .brand-name span {
        color: #E66B52;
    }

    .menu-label {
        color: #817771;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
        margin: 4px 0 12px 4px;
    }

    /* Sidebar navigation */

    [data-testid="stSidebar"] [data-testid="stRadio"] > div {
        gap: 7px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: transparent;
        border: 1px solid transparent;
        border-radius: 10px;
        padding: 10px 12px;
        transition: all 0.2s ease;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(230,107,82,0.08);
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(
        input:checked
    ) {
        background: rgba(230,107,82,0.13);
        border-color: rgba(230,107,82,0.3);
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(
        input:checked
    ) p {
        color: #E66B52;
        font-weight: 800;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] input {
        accent-color: #E66B52;
    }

    /* Sidebar profile */

    .sidebar-profile {
        border-top: 1px solid rgba(255,255,255,0.08);
        margin-top: 35px;
        padding: 22px 4px 8px;
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .profile-avatar {
        width: 42px;
        height: 42px;
        min-width: 42px;
        border-radius: 50%;
        background: #70463C;
        color: #F5D7CC;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 900;
        font-size: 14px;
    }

    .profile-name {
        color: #F5F1ED;
        font-size: 13px;
        font-weight: 800;
    }

    .profile-caption {
        color: #928780;
        font-size: 11px;
    }

    /* Top navigation */

    .topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 5px 0 22px;
        border-bottom: 1px solid rgba(255,255,255,0.07);
        margin-bottom: 28px;
    }

    .breadcrumb {
        color: #918982;
        font-size: 13px;
    }

    .breadcrumb span {
        color: #F5F1ED;
        font-weight: 700;
    }

    .top-avatar {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        background: #70463C;
        color: #F5D7CC;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 12px;
        font-weight: 900;
    }

    /* Welcome banner */

    .welcome-banner {
        position: relative;
        overflow: hidden;
        min-height: 300px;
        padding: 48px 52px;
        border-radius: 20px;
        border: 1px solid rgba(230,107,82,0.2);
        background:
            radial-gradient(
                circle at 88% 35%,
                rgba(157,74,49,0.36),
                transparent 30%
            ),
            radial-gradient(
                circle at 78% 110%,
                rgba(111,48,34,0.45),
                transparent 42%
            ),
            linear-gradient(
                110deg,
                #211916 0%,
                #2B1C18 48%,
                #382019 100%
            );
        margin-bottom: 32px;
    }

    .welcome-banner::before {
        content: "";
        position: absolute;
        width: 360px;
        height: 360px;
        right: 7%;
        top: -110px;
        border: 1px solid rgba(235,151,116,0.13);
        border-radius: 50%;
        box-shadow:
            0 0 0 35px rgba(235,151,116,0.025),
            0 0 0 75px rgba(235,151,116,0.02);
    }

    .welcome-banner::after {
        content: "";
        position: absolute;
        width: 210px;
        height: 210px;
        right: 13%;
        bottom: -145px;
        border-radius: 50%;
        background: rgba(196,94,60,0.12);
        filter: blur(30px);
    }

    .welcome-content {
        position: relative;
        z-index: 1;
        max-width: 680px;
    }

    .welcome-eyebrow {
        color: #E98268;
        font-size: 11px;
        font-weight: 900;
        letter-spacing: 3px;
        margin-bottom: 18px;
    }

    .welcome-heading {
        color: #F8F3EF !important;
        font-size: clamp(34px, 4vw, 52px);
        font-weight: 900;
        line-height: 1.12;
        letter-spacing: -1.5px;
        margin: 0 0 18px;
    }

    .welcome-heading span {
        color: #E66B52;
    }

    .welcome-description {
        color: #C1B3AB;
        font-size: 15px;
        line-height: 1.7;
        max-width: 510px;
        margin-bottom: 26px;
    }

    .welcome-tagline {
        display: inline-block;
        color: #F0C3B4;
        border: 1px solid rgba(230,107,82,0.42);
        border-radius: 30px;
        padding: 10px 18px;
        font-size: 12px;
        font-weight: 700;
        background: rgba(20,15,13,0.25);
    }

    /* AI companion card */

    .companion-card {
        position: relative;
        overflow: hidden;
        padding: 34px;
        border-radius: 20px;
        border: 1px solid rgba(230,107,82,0.25);
        background:
            radial-gradient(
                circle at 95% 0%,
                rgba(160,76,51,0.28),
                transparent 35%
            ),
            linear-gradient(
                125deg,
                #30201C,
                #251A17 65%,
                #321E19
            );
        margin-bottom: 16px;
    }

    .companion-icon {
        width: 48px;
        height: 48px;
        border-radius: 14px;
        background: #E66B52;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 23px;
        font-weight: 900;
        margin-bottom: 22px;
    }

    .companion-eyebrow {
        color: #E98268;
        font-size: 10px;
        font-weight: 900;
        letter-spacing: 2.5px;
        margin-bottom: 12px;
    }

    .companion-heading {
        color: #F8F3EF;
        font-size: clamp(27px, 3vw, 38px);
        line-height: 1.2;
        font-weight: 900;
        letter-spacing: -0.8px;
        margin-bottom: 12px;
    }

    .companion-description {
        color: #C1B3AB;
        font-size: 14px;
        line-height: 1.7;
        max-width: 650px;
        margin-bottom: 26px;
    }

    .companion-input-label {
        color: #F0C3B4;
        font-size: 12px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    [data-testid="stForm"] {
        background: #191513;
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 13px;
        padding: 16px;
    }

    [data-testid="stForm"] input {
        background: #211C19 !important;
        color: #F5F1ED !important;
        border: 1px solid rgba(255,255,255,0.09) !important;
    }

    [data-testid="stForm"] button {
        background: #E66B52 !important;
        color: white !important;
        border: none !important;
        font-weight: 800 !important;
    }

    [data-testid="stForm"] button:hover {
        background: #D95D45 !important;
        color: white !important;
    }

    /* Recommended section */

    .section-heading {
        color: #F5F1ED;
        font-size: 25px;
        font-weight: 900;
        margin-top: 42px;
        margin-bottom: 5px;
    }

    .section-heading span {
        color: #E66B52;
    }

    .section-subtitle {
        color: #A9A19B;
        font-size: 13px;
        margin-bottom: 22px;
    }

    /* Coming soon */

    .coming-soon {
        background: #1E1A18;
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 14px;
        padding: 30px;
        color: #A9A19B;
    }

    .coming-soon h3 {
        margin-top: 0;
        color: #F5F1ED;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------

@st.cache_resource
def get_service():
    return LocalCompanionService(user_id=DEV_USER_ID)


try:
    service = get_service()

except CompanionError as error:
    st.error(error.message)
    st.stop()


# ---------------------------------------------------------------------------
# Recommendation helpers
# ---------------------------------------------------------------------------

MOVIE_GENRES = {
    28: "Action",
    12: "Adventure",
    16: "Animation",
    35: "Comedy",
    80: "Crime",
    99: "Documentary",
    18: "Drama",
    10751: "Family",
    14: "Fantasy",
    36: "History",
    27: "Horror",
    10402: "Music",
    9648: "Mystery",
    10749: "Romance",
    878: "Sci-Fi",
    10770: "TV Movie",
    53: "Thriller",
    10752: "War",
    37: "Western",
}

TV_GENRES = {
    10759: "Action & Adventure",
    16: "Animation",
    35: "Comedy",
    80: "Crime",
    99: "Documentary",
    18: "Drama",
    10751: "Family",
    10762: "Kids",
    9648: "Mystery",
    10763: "News",
    10764: "Reality",
    10765: "Sci-Fi & Fantasy",
    10766: "Soap",
    10767: "Talk",
    10768: "War & Politics",
    37: "Western",
}


@st.cache_data(ttl=900, show_spinner=False)
def get_home_recommendations(user_id: int) -> list[dict]:
    """Fetch and rank movie and TV recommendations."""

    movies = get_personalized_recommendations(
        user_id=user_id,
        media_type="movie",
        limit=5,
    )

    tv_shows = get_personalized_recommendations(
        user_id=user_id,
        media_type="tv",
        limit=5,
    )

    combined = []

    for item in movies:
        combined.append({
            **item,
            "media_type": "movie",
        })

    for item in tv_shows:
        combined.append({
            **item,
            "media_type": "tv",
        })

    combined.sort(
        key=lambda item: item.get("recommendation_score", 0),
        reverse=True,
    )

    return combined[:5]


def build_home_recommendation_cards(
    recommendations: list[dict],
) -> list[MediaCard]:
    """Convert recommendation results into reusable media cards."""

    cards = []

    for item in recommendations:

        media_type = item.get("media_type")

        genre_mapping = (
            MOVIE_GENRES if media_type == "movie" else TV_GENRES
        )

        genre_ids = item.get("genre_ids") or []

        genres = [
            genre_mapping[genre_id]
            for genre_id in genre_ids
            if genre_id in genre_mapping
        ]

        cards.append(
            MediaCard(
                media_type=media_type,
                title=item.get("title") or item.get("name"),
                release_date=(
                    item.get("release_date")
                    or item.get("first_air_date")
                ),
                rating=item.get("rating"),
                poster=item.get("poster_path"),
                tmdb_id=item.get("id"),
                genres=genres,
                overview=item.get("overview"),
            )
        )

    return cards


def render_recommendations() -> None:
    """Render personalised recommendations on the homepage."""

    render_html(
        """
        <div class="section-heading">
            Recommended <span>for You</span>
        </div>

        <div class="section-subtitle">
            Stories selected around your taste and viewing preferences.
        </div>
        """
    )

    try:
        with st.spinner("Finding stories you'll love..."):
            recommendations = get_home_recommendations(DEV_USER_ID)

        cards = build_home_recommendation_cards(recommendations)

        if cards:
            render_cards(cards, per_row=5)

        else:
            st.info(
                "Your recommendations will appear here as we learn "
                "more about your viewing preferences."
            )

    except Exception:
        st.warning(
            "We couldn't load recommendations right now. "
            "Please try again in a little while."
        )


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = service.new_conversation()

if "media_results_by_message" not in st.session_state:
    st.session_state.media_results_by_message = {}

if "home_messages" not in st.session_state:
    st.session_state.home_messages = service.new_conversation()

if "home_media_results_by_message" not in st.session_state:
    st.session_state.home_media_results_by_message = {}

if "selected_page" not in st.session_state:
    st.session_state.selected_page = "Home"


# ---------------------------------------------------------------------------
# Homepage companion interaction
# ---------------------------------------------------------------------------

def submit_home_message(prompt: str) -> None:
    current_messages = st.session_state.home_messages

    updated_messages = current_messages + [
        {"role": "user", "content": prompt}
    ]

    try:
        with st.spinner("Talking Tomatoes is thinking..."):
            reply = service.send_message(updated_messages)

        st.session_state.home_messages = reply.messages

        assistant_index = len(reply.messages) - 1

        st.session_state.home_media_results_by_message[
            assistant_index
        ] = reply.media_results

    except CompanionError as error:
        st.error(error.message)


def render_home_conversation() -> None:
    messages = st.session_state.home_messages
    media_by_message = st.session_state.home_media_results_by_message

    for index, message in enumerate(messages):

        if message.get("role") not in ("user", "assistant"):
            continue

        if not message.get("content"):
            continue

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message["role"] == "assistant":
                results = media_by_message.get(index, [])

                if results:
                    render_media(results)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:

    render_html(
        """
        <div class="brand-container">
            <div class="brand-icon">🍅</div>
            <div class="brand-name">
                Talking<br><span>Tomatoes.</span>
            </div>
        </div>
        """
    )

    render_html(
        """
        <div class="menu-label">MENU</div>
        """
    )

    pages = [
        "Home",
        "Discover",
        "My Watchlist",
        "My Library",
        "Chat with AI",
        "Profile & Settings",
        "My Ratings",
    ]

    current_index = (
        pages.index(st.session_state.selected_page)
        if st.session_state.selected_page in pages
        else 0
    )

    page = st.radio(
        "Navigation",
        pages,
        index=current_index,
        label_visibility="collapsed",
        key="sidebar_navigation",
    )

    st.session_state.selected_page = page

    if page == "Chat with AI":
        if st.button("New conversation", use_container_width=True):
            st.session_state.messages = service.new_conversation()
            st.session_state.media_results_by_message = {}
            st.rerun()

    render_html(
        """
        <div class="sidebar-profile">
            <div class="profile-avatar">TT</div>
            <div>
                <div class="profile-name">Movie Lover</div>
                <div class="profile-caption">Your viewing space</div>
            </div>
        </div>
        """
    )


# ---------------------------------------------------------------------------
# Top navigation
# ---------------------------------------------------------------------------

render_html(
    f"""
    <div class="topbar">
        <div class="breadcrumb">
            Your space &nbsp; / &nbsp; <span>{page}</span>
        </div>
        <div class="top-avatar">TT</div>
    </div>
    """
)


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

if page == "Home":

    # Welcome banner

    render_html(
        """
        <div class="welcome-banner">
            <div class="welcome-content">

                <div class="welcome-eyebrow">
                    WELCOME TO TALKING TOMATOES
                </div>

                <h1 class="welcome-heading">
                    What are we <span>watching</span> today?
                </h1>

                <p class="welcome-description">
                    Find your next favourite story, explore new worlds,
                    and discover something worth staying up for.
                    Your next movie night starts here.
                </p>

                <div class="welcome-tagline">
                    Good stories start here.
                </div>

            </div>
        </div>
        """
    )

    # AI companion card

    render_html(
        """
        <div class="companion-card">

            <div class="companion-icon">T</div>

            <div class="companion-eyebrow">
                MEET YOUR AI MOVIE-NIGHT COMPANION
            </div>

            <div class="companion-heading">
                Your next favourite story starts here.
            </div>

            <div class="companion-description">
                Not sure what to watch? Tell me what you're in the mood for.
                I'll help you discover films and series worth your time.
            </div>

            <div class="companion-input-label">
                TALK TO TALKING TOMATOES
            </div>

        </div>
        """
    )

    # Companion input

    with st.form("home_companion_form", clear_on_submit=True):

        home_prompt = st.text_input(
            "Your message",
            placeholder=(
                "e.g. Recommend a mind-bending psychological thriller..."
            ),
            label_visibility="collapsed",
        )

        submitted = st.form_submit_button(
            "Ask Talking Tomatoes",
            use_container_width=True,
        )

    if submitted:

        if home_prompt.strip():
            submit_home_message(home_prompt.strip())

        else:
            st.warning("Write something first!")

    # Homepage conversation

    if len(st.session_state.home_messages) > 1:
        st.markdown("### Your conversation")
        render_home_conversation()

    # Inspiration suggestions

    render_html(
        """
        <div style="
            color: #A9A19B;
            font-size: 12px;
            margin-top: 18px;
            margin-bottom: 10px;
        ">
            NEED A LITTLE INSPIRATION?
        </div>
        """
    )

    inspiration_columns = st.columns(3)

    inspiration_prompts = [
        "A mind-bending twist",
        "A cozy comfort watch",
        "A dark mystery",
    ]

    for column, suggestion in zip(
        inspiration_columns,
        inspiration_prompts,
    ):
        with column:
            if st.button(suggestion, use_container_width=True):
                submit_home_message(
                    f"Recommend something for me: {suggestion}."
                )
                st.rerun()

    # Personalised recommendations

    render_recommendations()


elif page == "Chat with AI":

    st.title("Chat with Talking Tomatoes")

    st.caption(
        "Tell me what you're in the mood to watch."
    )

    render_history(st.session_state.messages)

    prompt = st.chat_input(
        "Describe what you want to watch..."
    )

    if prompt:
        submit_message(service, prompt)


elif page == "My Ratings":

    st.title("My Ratings")
    render_ratings(service)


else:

    render_html(
        f"""
        <div class="coming-soon">
            <h3>{page}</h3>
            <p>
                This section is part of the Talking Tomatoes experience.
                We're building it step by step.
            </p>
        </div>
        """
    )
