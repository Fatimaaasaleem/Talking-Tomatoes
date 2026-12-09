
"""Discover movies and TV shows."""

from datetime import date

import streamlit as st

from src.database.operations import get_library, add_to_library
from src.tools.movie_discovery import (
    search_movie,
    search_tv,
    discover_movies,
    discover_tv,
)

from ui.cards import MediaCard, render_cards


MOVIE_DISCOVER_GENRES = [
    "Action", "Comedy", "Drama", "Horror",
    "Romance", "Sci-Fi", "Thriller",
]

TV_DISCOVER_GENRES = [
    "Action", "Comedy", "Drama", "Sci-Fi",
]

MOVIE_GENRE_IDS = {
    "Action": 28,
    "Comedy": 35,
    "Drama": 18,
    "Horror": 27,
    "Romance": 10749,
    "Sci-Fi": 878,
    "Thriller": 53,
}

TV_GENRE_IDS = {
    "Action": 10759,
    "Comedy": 35,
    "Drama": 18,
    "Sci-Fi": 10765,
}


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_discover_results(
    media_type,
    query,
    genre,
    year,
    min_rating,
):
    """Fetch and filter movie or TV discovery results."""

    genre_map = (
        MOVIE_GENRE_IDS
        if media_type == "movie"
        else TV_GENRE_IDS
    )

    genre_id = genre_map.get(genre)
    selected_year = None if year == "Any year" else year

    if query:
        results = (
            search_movie(query)
            if media_type == "movie"
            else search_tv(query)
        )
    else:
        results = (
            discover_movies(
                genre=genre_id,
                year=selected_year,
                min_rating=min_rating,
            )
            if media_type == "movie"
            else discover_tv(
                genre=genre_id,
                year=selected_year,
                min_rating=min_rating,
            )
        )

    filtered = []

    for item in results or []:

        if genre_id is not None and query:
            if genre_id not in item.get("genre_ids", []):
                continue

        if selected_year:
            release_date = (
                item.get("release_date")
                if media_type == "movie"
                else item.get("first_air_date")
            )

            if not release_date or not release_date.startswith(
                str(selected_year)
            ):
                continue

        if item.get("vote_average", 0) < min_rating:
            continue

        filtered.append(item)

    return filtered


def build_discover_cards(results, media_type):
    """Convert TMDB results into MediaCard objects."""

    genre_map = (
        MOVIE_GENRE_IDS
        if media_type == "movie"
        else TV_GENRE_IDS
    )

    reverse_genres = {
        value: key for key, value in genre_map.items()
    }

    cards = []

    for item in results:
        genres = [
            reverse_genres[genre_id]
            for genre_id in item.get("genre_ids", [])
            if genre_id in reverse_genres
        ]

        cards.append(
            MediaCard(
                tmdb_id=item["id"],
                media_type=media_type,
                title=(
                    item.get("title")
                    if media_type == "movie"
                    else item.get("name")
                ) or "Unknown title",
                overview=item.get("overview", ""),
                poster_path=item.get("poster_path"),
                release_date=(
                    item.get("release_date")
                    if media_type == "movie"
                    else item.get("first_air_date")
                ) or "",
                vote_average=item.get("vote_average", 0),
                genres=genres,
            )
        )

    return cards


def add_discover_result_to_watchlist(card, user_id):
    """Add a discovered title to the user's watchlist."""

    existing_entries = get_library(user_id=user_id)

    exists = any(
        entry["tmdb_id"] == card.tmdb_id
        and entry["media_type"] == card.media_type
        for entry in existing_entries
    )

    if exists:
        st.session_state.discover_notice = (
            f"{card.title} is already in your library."
        )
    else:
        add_to_library(
            user_id=user_id,
            tmdb_id=card.tmdb_id,
            media_type=card.media_type,
        )

        st.session_state.discover_notice = (
            f"{card.title} added to your watchlist."
        )

    st.rerun()


def render_discover_page(user_id):
    """Render the Discover page."""

    st.title("Discover")
    st.caption("Find your next favourite movie or TV show.")

    if "discover_notice" in st.session_state:
        st.success(st.session_state.pop("discover_notice"))

    with st.form("discover_form"):

        media_choice = st.radio(
            "What are you looking for?",
            ["Movies", "TV Shows"],
            horizontal=True,
        )

        media_type = (
            "movie" if media_choice == "Movies" else "tv"
        )

        query = st.text_input(
            "Search by title",
            placeholder="Enter a movie or TV show name...",
        )

        genres = (
            MOVIE_DISCOVER_GENRES
            if media_type == "movie"
            else TV_DISCOVER_GENRES
        )

        genre = st.selectbox(
            "Genre",
            ["All genres"] + genres,
        )

        year = st.selectbox(
            "Release year",
            ["Any year"] + list(
                range(date.today().year, 1899, -1)
            ),
        )

        min_rating = st.slider(
            "Minimum rating",
            min_value=0.0,
            max_value=10.0,
            value=0.0,
            step=0.5,
        )

        submitted = st.form_submit_button(
            "Find titles",
            use_container_width=True,
        )

    if submitted:
        with st.spinner("Finding titles..."):
            results = fetch_discover_results(
                media_type,
                query.strip(),
                genre,
                year,
                min_rating,
            )

        st.session_state.discover_results = results
        st.session_state.discover_media_type = media_type

    results = st.session_state.get("discover_results", [])
    result_type = st.session_state.get(
        "discover_media_type",
        "movie",
    )

    if not results:
        if submitted:
            st.info(
                "No titles found. Try changing your search or filters."
            )
        else:
            st.info(
                "Search for a title or choose your filters to get started."
            )
        return

    cards = build_discover_cards(results, result_type)

    st.subheader(f"Results ({len(cards)})")

    # Render cards using the existing card component interface.
    render_cards(cards, per_row=3)

    # Watchlist actions are kept separate from card rendering.
    st.divider()
    st.subheader("Add titles to your Watchlist")

    for card in cards:
        col1, col2 = st.columns([3, 1])

        with col1:
            st.write(card.title)

        with col2:
            if st.button(
                "Add",
                key=f"discover_add_{card.media_type}_{card.tmdb_id}",
                use_container_width=True,
            ):
                add_discover_result_to_watchlist(card, user_id)
