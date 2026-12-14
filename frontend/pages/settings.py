"""Profile and settings page for Talking Tomatoes."""

from collections import defaultdict
from datetime import datetime

import streamlit as st

from src.database.operations import (
    get_user,
    get_library,
    get_viewing_history,
    get_genre_preferences,
    get_preferences,
)


def _format_date(value):
    if not value:
        return "Unknown"

    try:
        date = datetime.fromisoformat(str(value))
        return date.strftime("%B %Y")
    except (ValueError, TypeError):
        return str(value)


def _get_profile_data(user_id):
    user = get_user(user_id)

    if not user:
        return None

    library = get_library(user_id)
    history = get_viewing_history(user_id, limit=None)
    genres = get_genre_preferences(user_id)
    preferences = get_preferences(user_id) or {
        "language": "English",
        "min_rating": 0,
    }

    # Count unique watched titles rather than history entries.
    watched_titles = {}

    for entry in history:
        key = (entry["tmdb_id"], entry["media_type"])

        if key not in watched_titles:
            watched_titles[key] = {
                "media_type": entry["media_type"],
                "rating": None,
            }

        if (
            watched_titles[key]["rating"] is None
            and entry["rating"] is not None
        ):
            watched_titles[key]["rating"] = entry["rating"]

    movies_watched = sum(
        1 for item in watched_titles.values()
        if item["media_type"] == "movie"
    )

    shows_watched = sum(
        1 for item in watched_titles.values()
        if item["media_type"] == "tv"
    )

    ratings = [
        item["rating"]
        for item in watched_titles.values()
        if item["rating"] is not None
    ]

    average_rating = (
        sum(ratings) / len(ratings)
        if ratings else None
    )

    status_counts = defaultdict(int)

    for item in library:
        status_counts[item["status"]] += 1

    return {
        "user": user,
        "library": library,
        "genres": genres,
        "preferences": preferences,
        "movies_watched": movies_watched,
        "shows_watched": shows_watched,
        "total_watched": len(watched_titles),
        "rated_count": len(ratings),
        "average_rating": average_rating,
        "watchlist": status_counts["watchlist"],
        "watching": status_counts["watching"],
        "completed": status_counts["completed"],
        "dropped": status_counts["dropped"],
        "favourites": sum(
            1 for item in library if item["is_favourite"]
        ),
    }


def _render_styles():
    st.markdown(
        """
        <style>
        .profile-hero {
            background:
                radial-gradient(
                    circle at 90% 20%,
                    rgba(230,107,82,0.20),
                    transparent 35%
                ),
                linear-gradient(120deg, #2B201C, #211916 75%);
            border: 1px solid rgba(230,107,82,0.25);
            border-radius: 20px;
            padding: 32px;
            margin-bottom: 25px;
        }

        .profile-avatar-large {
            width: 76px;
            height: 76px;
            border-radius: 22px;
            background: linear-gradient(145deg, #E98268, #A94C3A);
            color: white;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 29px;
            font-weight: 900;
            margin-bottom: 20px;
            box-shadow: 0 8px 25px rgba(230,107,82,0.18);
        }

        .profile-eyebrow {
            color: #E98268;
            font-size: 10px;
            letter-spacing: 3px;
            font-weight: 900;
            margin-bottom: 8px;
        }

        .profile-title {
            color: #F5F1ED;
            font-size: 32px;
            font-weight: 900;
            margin: 0;
            letter-spacing: -1px;
        }

        .profile-description {
            color: #B9AAA2;
            font-size: 13px;
            margin-top: 9px;
        }

        .profile-meta {
            color: #E3B6A8;
            font-size: 12px;
            margin-top: 19px;
        }

        .profile-section {
            color: #F5F1ED;
            font-size: 21px;
            font-weight: 900;
            margin-top: 28px;
            margin-bottom: 5px;
        }

        .profile-subtitle {
            color: #A9A19B;
            font-size: 12px;
            margin-bottom: 17px;
        }

        .profile-stat {
            background: #211C19;
            border: 1px solid rgba(255,255,255,0.07);
            border-radius: 15px;
            padding: 20px 17px;
            min-height: 112px;
        }

        .profile-stat-label {
            color: #A99B93;
            font-size: 11px;
            font-weight: 700;
            margin-bottom: 12px;
        }

        .profile-stat-value {
            color: #F5F1ED;
            font-size: 28px;
            font-weight: 900;
            line-height: 1;
        }

        .profile-stat-accent {
            color: #E98268;
        }

        .profile-panel {
            background: #211C19;
            border: 1px solid rgba(255,255,255,0.07);
            border-radius: 15px;
            padding: 21px;
            margin-bottom: 10px;
        }

        .profile-panel-title {
            color: #F5F1ED;
            font-size: 15px;
            font-weight: 800;
            margin-bottom: 15px;
        }

        .profile-tag {
            display: inline-block;
            padding: 7px 12px;
            border-radius: 30px;
            font-size: 11px;
            font-weight: 700;
            margin: 4px 4px 4px 0;
        }

        .profile-tag-liked {
            color: #F0B6A5;
            background: rgba(230,107,82,0.12);
            border: 1px solid rgba(230,107,82,0.25);
        }

        .profile-tag-disliked {
            color: #B9AAA2;
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.09);
        }

        .profile-detail {
            display: flex;
            justify-content: space-between;
            gap: 10px;
            padding: 12px 0;
            border-bottom: 1px solid rgba(255,255,255,0.06);
            color: #B9AAA2;
            font-size: 12px;
        }

        .profile-detail strong {
            color: #F5F1ED;
        }

        .profile-empty {
            color: #A99B93;
            font-size: 12px;
            padding: 10px 0;
        }

        .profile-danger {
            background: rgba(230,107,82,0.06);
            border: 1px solid rgba(230,107,82,0.20);
            border-radius: 15px;
            padding: 20px;
        }

        [data-testid="stMetric"] {
            background: #211C19;
            border: 1px solid rgba(255,255,255,0.07);
            border-radius: 13px;
            padding: 15px;
        }

        [data-testid="stMetricLabel"] {
            color: #A99B93;
        }

        [data-testid="stMetricValue"] {
            color: #F5F1ED;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_stat(label, value, accent=False):
    value_class = (
        "profile-stat-value profile-stat-accent"
        if accent else "profile-stat-value"
    )

    st.markdown(
        f"""
        <div class="profile-stat">
            <div class="profile-stat-label">{label}</div>
            <div class="{value_class}">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_genres(genres, preference_type):
    selected = genres.get(preference_type, [])

    if not selected:
        st.markdown(
            '<div class="profile-empty">No preferences added yet.</div>',
            unsafe_allow_html=True,
        )
        return

    tag_class = (
        "profile-tag-liked"
        if preference_type == "liked"
        else "profile-tag-disliked"
    )

    tags = "".join(
        f'<span class="profile-tag {tag_class}">{genre}</span>'
        for genre in selected
    )

    st.markdown(tags, unsafe_allow_html=True)


def render_settings_page(user_id, service):
    """Render the user's profile, activity and settings."""

    _render_styles()

    data = _get_profile_data(user_id)

    if not data:
        st.error("Could not find your profile.")
        return

    user = data["user"]
    username = user["username"]
    initials = "".join(
        part[0].upper()
        for part in username.split()
        if part
    )[:2] or "TT"

    st.title("Your Profile")
    st.caption("Your personal corner of Talking Tomatoes.")

    # Profile header
    st.markdown(
        f"""
        <div class="profile-hero">
            <div class="profile-avatar-large">{initials}</div>
            <div class="profile-eyebrow">YOUR TALKING TOMATOES ACCOUNT</div>
            <h1 class="profile-title">{username}</h1>
            <div class="profile-description">
                Every great story says something about its viewer.
            </div>
            <div class="profile-meta">
                MEMBER SINCE &nbsp;·&nbsp; {_format_date(user["created_at"])}
                &nbsp;&nbsp; | &nbsp;&nbsp; MEMBER #{user["id"]}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Activity
    st.markdown(
        '<div class="profile-section">Your activity</div>'
        '<div class="profile-subtitle">'
        'A little look at your viewing journey.'
        '</div>',
        unsafe_allow_html=True,
    )

    columns = st.columns(4)

    stats = [
        ("MOVIES WATCHED", data["movies_watched"]),
        ("TV SHOWS WATCHED", data["shows_watched"]),
        ("TITLES RATED", data["rated_count"]),
        (
            "AVERAGE RATING",
            f'{data["average_rating"]:.1f}/10'
            if data["average_rating"] is not None else "—",
        ),
    ]

    for column, (label, value) in zip(columns, stats):
        with column:
            _render_stat(label, value, accent=True)

    # Collection
    st.markdown(
        '<div class="profile-section">Your collection</div>'
        '<div class="profile-subtitle">'
        'Everything you are keeping track of.'
        '</div>',
        unsafe_allow_html=True,
    )

    columns = st.columns(4)

    collection_stats = [
        ("WATCHLIST", data["watchlist"]),
        ("CURRENTLY WATCHING", data["watching"]),
        ("COMPLETED", data["completed"]),
        ("FAVOURITES", data["favourites"]),
    ]

    for column, (label, value) in zip(columns, collection_stats):
        with column:
            _render_stat(label, value)

    # Taste profile
    st.markdown(
        '<div class="profile-section">Your movie taste</div>'
        '<div class="profile-subtitle">'
        'Your saved preferences help shape your recommendations.'
        '</div>',
        unsafe_allow_html=True,
    )

    liked_column, disliked_column = st.columns(2)

    with liked_column:
        with st.container(border=True):
            st.markdown("**Genres you enjoy**")
            _render_genres(data["genres"], "liked")

    with disliked_column:
        with st.container(border=True):
            st.markdown("**Genres you avoid**")
            _render_genres(data["genres"], "disliked")

    # Preferences
    preferences = data["preferences"]

    with st.container(border=True):
        st.markdown("**Recommendation preferences**")

        col1, col2 = st.columns(2)

        col1.metric(
            "Preferred language",
            preferences["language"],
        )

        col2.metric(
            "Minimum TMDB rating",
            f'{preferences["min_rating"]}/10',
        )

    # Account details
    st.markdown(
        '<div class="profile-section">Account settings</div>'
        '<div class="profile-subtitle">'
        'Manage your account and conversation preferences.'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown("**Account information**")

        details = [
            ("Username", username),
            ("User ID", user["id"]),
            ("Member since", _format_date(user["created_at"])),
            ("Account type", "Development account"),
        ]

        for label, value in details:
            st.markdown(
                f"""
                <div class="profile-detail">
                    <span>{label}</span>
                    <strong>{value}</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Conversation settings
    with st.container(border=True):
        st.markdown("**Reset AI conversations**")

        st.caption(
            "Clear the current session's conversation history "
            "for both Home and Chat with AI. Your library, ratings "
            "and saved preferences will remain untouched."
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

    # About
    st.markdown(
        '<div class="profile-section">About Talking Tomatoes</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown("### Talking Tomatoes")

        st.write(
            "Your personal AI-powered entertainment companion."
        )

        st.caption(
            "Discover stories, organise your collection, "
            "track your viewing journey and find your next favourite."
        )

        st.caption(
            "Powered by Token Harbor, Groq, TMDB, Python, "
            "Streamlit and SQLite."
        )