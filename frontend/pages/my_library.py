
"""Personal library dashboard."""

from collections import Counter

import streamlit as st

from src.database.operations import get_library, get_viewing_history
from ui.components import get_cached_media_details


def get_title(details, media_type):
    """Return the appropriate title for a movie or TV show."""

    if not details:
        return "Unknown title"

    return (
        details.get("title")
        if media_type == "movie"
        else details.get("name")
    ) or "Unknown title"


def get_unique_history(history):
    """Keep one entry per title, retaining its latest available rating."""

    unique = {}

    for entry in history:
        key = (entry["tmdb_id"], entry["media_type"])

        if key not in unique:
            unique[key] = entry.copy()
        elif (
            unique[key].get("rating") is None
            and entry.get("rating") is not None
        ):
            unique[key]["rating"] = entry["rating"]

    return list(unique.values())


def render_collection_overview(library):
    """Display collection totals and status breakdown."""

    total = len(library)
    movies = sum(
        entry["media_type"] == "movie"
        for entry in library
    )
    tv_shows = sum(
        entry["media_type"] == "tv"
        for entry in library
    )
    completed = sum(
        entry["status"] == "completed"
        for entry in library
    )
    watching = sum(
        entry["status"] == "watching"
        for entry in library
    )
    favourites = sum(
        bool(entry["is_favourite"])
        for entry in library
    )

    st.subheader("Your Collection")

    columns = st.columns(3)

    columns[0].metric("Total titles", total)
    columns[1].metric("Movies", movies)
    columns[2].metric("TV shows", tv_shows)

    columns = st.columns(3)

    columns[0].metric("Completed", completed)
    columns[1].metric("Currently watching", watching)
    columns[2].metric("Favourites", favourites)


def render_recently_watched(history):
    """Display recent viewing events without removing rewatches."""

    st.subheader("Recently Watched")

    if not history:
        st.info("Your viewing history will appear here.")
        return

    for entry in history[:8]:
        details = get_cached_media_details(
            entry["media_type"],
            entry["tmdb_id"],
        )

        title = get_title(details, entry["media_type"])
        media_label = (
            "Movie"
            if entry["media_type"] == "movie"
            else "TV Show"
        )

        watched_at = entry.get("watched_at") or "Date unavailable"
        rating = entry.get("rating")

        with st.container(border=True):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown(f"**{title}**")
                st.caption(f"{media_label} · Watched {watched_at}")

            with col2:
                if rating is not None:
                    st.metric("Your rating", f"{rating}/10")
                else:
                    st.caption("Not rated")


def render_taste_analysis(unique_history):
    """Analyse the user's viewing genres and personal ratings."""

    st.subheader("Your Taste")

    if not unique_history:
        st.info("Watch and rate some titles to discover your taste.")
        return

    genre_counts = Counter()
    ratings = []
    movie_count = 0
    tv_count = 0

    for entry in unique_history[:50]:
        media_type = entry["media_type"]

        if media_type == "movie":
            movie_count += 1
        else:
            tv_count += 1

        rating = entry.get("rating")

        if rating is not None:
            ratings.append(float(rating))

        details = get_cached_media_details(
            media_type,
            entry["tmdb_id"],
        )

        if not details:
            continue

        for genre in details.get("genres", []):
            if isinstance(genre, dict) and genre.get("name"):
                genre_counts[genre["name"]] += 1

    average_rating = (
        sum(ratings) / len(ratings)
        if ratings
        else None
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Movies watched", movie_count)
    col2.metric("TV shows watched", tv_count)

    col3.metric(
        "Average personal rating",
        f"{average_rating:.1f}/10"
        if average_rating is not None
        else "Not enough ratings",
    )

    if genre_counts:
        st.markdown("**Your most-watched genres**")

        for genre, count in genre_counts.most_common(5):
            st.write(f"{genre} · {count} titles")
    else:
        st.caption("Genre information is not available yet.")


def render_recently_added(library):
    """Display the newest additions to the user's collection."""

    st.subheader("Recently Added")

    if not library:
        st.info("Your library is empty. Add titles from Discover.")
        return

    for entry in library[:6]:
        details = get_cached_media_details(
            entry["media_type"],
            entry["tmdb_id"],
        )

        title = get_title(details, entry["media_type"])

        media_label = (
            "Movie"
            if entry["media_type"] == "movie"
            else "TV Show"
        )

        added_at = entry.get("added_at") or "Date unavailable"

        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(
                f"{media_label} · Added {added_at} · "
                f"Status: {entry['status'].replace('_', ' ').title()}"
            )


def render_my_library_page(user_id):
    """Render the complete personal library dashboard."""

    st.title("My Library")
    st.caption(
        "A look at everything you've watched, saved, and enjoyed."
    )

    library = get_library(user_id=user_id)
    history = get_viewing_history(
        user_id=user_id,
        limit=20,
    )

    unique_history = get_unique_history(
        get_viewing_history(
            user_id=user_id,
            limit=None,
        )
    )

    render_collection_overview(library)

    st.divider()

    render_recently_watched(history)

    st.divider()

    render_taste_analysis(unique_history)

    st.divider()

    render_recently_added(library)
