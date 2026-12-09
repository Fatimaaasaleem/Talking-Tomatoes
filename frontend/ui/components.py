from textwrap import dedent

import streamlit as st

from src.tools.movie_discovery import (
    get_movie_details,
    get_tv_details,
)

from ui.cards import MediaCard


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


def render_html(content: str) -> None:
    """Render an HTML fragment with consistent indentation."""

    st.html(dedent(content))


@st.cache_data(ttl=3600, show_spinner=False)
def get_cached_media_details(
    media_type: str,
    tmdb_id: int,
) -> dict:
    """Fetch and cache movie or TV details."""

    if media_type == "movie":
        return get_movie_details(tmdb_id)

    if media_type == "tv":
        return get_tv_details(tmdb_id)

    raise ValueError("Unsupported media type.")


def extract_detail_genres(details: dict) -> list[str]:
    """Extract genre names from a TMDB detail response."""

    genres = details.get("genres") or []
    names = []

    for genre in genres:

        if isinstance(genre, dict):
            name = genre.get("name")

        elif isinstance(genre, str):
            name = genre

        else:
            name = None

        if name:
            names.append(name)

    return names


def build_library_card(
    entry: dict,
    details: dict,
) -> MediaCard:
    """Build a reusable media card from a library entry."""

    media_type = entry["media_type"]

    if media_type == "movie":
        title = details.get("title")
        release_date = details.get("release_date")

    else:
        title = details.get("name")
        release_date = details.get("first_air_date")

    return MediaCard(
        media_type=media_type,
        title=title or "Untitled",
        release_date=release_date,
        rating=(
            details.get("rating")
            or details.get("vote_average")
        ),
        poster=details.get("poster_path"),
        tmdb_id=entry["tmdb_id"],
        genres=extract_detail_genres(details),
        overview=details.get("overview"),
    )