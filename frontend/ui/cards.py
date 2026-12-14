"""Reusable movie / TV cards for Streamlit."""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from typing import Callable, Optional, Sequence, Union

import streamlit as st


TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w342"

OVERVIEW_LIMIT = 95


@dataclass(frozen=True)
class MediaCard:
    """Display data for one movie or TV show."""

    media_type: Optional[str] = None
    title: Optional[str] = None
    release_date: Union[str, int, None] = None
    rating: Union[float, int, str, None] = None
    overview: Optional[str] = None
    poster: Optional[str] = None
    tmdb_id: Optional[int] = None
    genres: Optional[Sequence[str]] = None


CardActions = Callable[[MediaCard, int], None]


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------

def clean_text(value) -> Optional[str]:
    """Collapse whitespace; return None for anything empty or non-text."""

    if not isinstance(value, str):
        return None

    text = " ".join(value.split())

    return text or None


def poster_url(poster) -> Optional[str]:
    """Return a safe image URL, or None if there is no usable poster."""

    text = clean_text(poster)

    if text is None:
        return None

    lowered = text.lower()

    if lowered.startswith(("https://", "http://")):
        return text

    if text.startswith("/"):
        return TMDB_IMAGE_BASE + text

    return None


def format_year(value) -> Optional[str]:
    """Extract a four-digit year from a date or year."""

    if isinstance(value, bool):
        return None

    if isinstance(value, int):
        return str(value) if 1000 <= value <= 9999 else None

    text = clean_text(value)

    if text is None:
        return None

    match = re.match(r"^(\d{4})(?:\D|$)", text)

    return match.group(1) if match else None


def format_rating(value) -> Optional[str]:
    """Return a one-decimal rating, or None."""

    if isinstance(value, bool) or value is None:
        return None

    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    if number != number or not 0 < number <= 10:
        return None

    return f"{number:.1f}"


def format_genres(value) -> Optional[str]:
    """Format a sequence of genre names for display."""

    if not isinstance(value, (list, tuple, set)):
        return None

    genres = [
        clean_text(genre)
        for genre in value
        if clean_text(genre)
    ]

    return " · ".join(genres) if genres else None


def truncate(text: str, limit: int = OVERVIEW_LIMIT) -> str:

    if len(text) <= limit:
        return text

    cut = text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:.-")

    return (cut or text[:limit]) + "…"


def normalise_media_type(value) -> Optional[str]:

    if isinstance(value, str) and value.strip().lower() in ("movie", "tv"):
        return value.strip().lower()

    return None


def _esc(text: str) -> str:
    """Escape HTML and prevent Streamlit from interpreting dollar signs as math."""

    return html.escape(text, quote=True).replace("$", "&#36;")


# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------

STYLES = """<style>
.tt-card{
    width:100%;
    overflow:hidden;
}
.tt-poster{
    position:relative;
    aspect-ratio:2/2.55;
    max-height:205px;
    border-radius:11px;
    overflow:hidden;
    border:1px solid rgba(128,128,128,.35);
    background:linear-gradient(160deg,#2c2c31,#16161a);
}
.tt-ph{
    position:absolute;
    inset:0;
    display:grid;
    place-items:center;
    font-size:.65rem;
    font-weight:800;
    letter-spacing:2px;
    color:#A9A19B;
    opacity:.6;
}
.tt-poster img{
    position:absolute;
    inset:0;
    width:100%;
    height:100%;
    object-fit:cover;
}
.tt-badge{
    position:absolute;
    top:7px;
    left:7px;
    padding:.12rem .38rem;
    border-radius:5px;
    font-size:.58rem;
    font-weight:700;
    letter-spacing:.06em;
    color:#fff;
    background:rgba(20,20,22,.82);
}
.tt-badge.tv{
    background:rgba(230,107,82,.92);
}
.tt-rate{
    position:absolute;
    bottom:7px;
    left:7px;
    padding:.12rem .38rem;
    border-radius:5px;
    font-size:.68rem;
    font-weight:600;
    color:#fff;
    background:rgba(20,20,22,.85);
}
.tt-rate i{
    color:#f5b73b;
    font-style:normal;
}
.tt-rate.none{
    font-weight:500;
    color:#c9c5c2;
}
.tt-title{
    font-weight:700;
    font-size:.86rem;
    margin-top:.4rem;
    line-height:1.25;
    color:inherit;
    display:-webkit-box;
    -webkit-line-clamp:2;
    -webkit-box-orient:vertical;
    overflow:hidden;
    min-height:2.15em;
}
.tt-year{
    font-size:.7rem;
    opacity:.65;
    margin-top:.05rem;
}
.tt-genres{
    font-size:.67rem;
    opacity:.7;
    margin-top:.15rem;
    line-height:1.3;
    display:-webkit-box;
    -webkit-line-clamp:1;
    -webkit-box-orient:vertical;
    overflow:hidden;
}
.tt-over{
    font-size:.72rem;
    opacity:.8;
    margin-top:.25rem;
    line-height:1.35;
    display:-webkit-box;
    -webkit-line-clamp:2;
    -webkit-box-orient:vertical;
    overflow:hidden;
}
.tt-over.none{
    font-style:italic;
    opacity:.55;
}
</style>"""


def build_card_html(card: MediaCard) -> str:
    """Return the HTML for one media card."""

    title = clean_text(card.title) or "Untitled"
    media_type = normalise_media_type(card.media_type)
    year = format_year(card.release_date)
    rating = format_rating(card.rating)
    genres = format_genres(card.genres)
    overview = clean_text(card.overview)
    image = poster_url(card.poster)

    parts = [
        '<div class="tt-card">',
        f'<div class="tt-poster" role="img" aria-label="'
        f'{_esc("Poster for " + title if image else "No poster available for " + title)}">',
        '<div class="tt-ph">NO POSTER</div>',
    ]

    if image:
        parts.append(
            f'<img src="{_esc(image)}" alt="" loading="lazy">'
        )

    if media_type == "movie":
        parts.append(
            '<span class="tt-badge movie">MOVIE</span>'
        )

    elif media_type == "tv":
        parts.append(
            '<span class="tt-badge tv">SERIES</span>'
        )

    if rating:
        parts.append(
            f'<span class="tt-rate"><i>★</i> {rating}</span>'
        )

    else:
        parts.append(
            '<span class="tt-rate none">No rating</span>'
        )

    parts.append("</div>")

    parts.append(
        f'<div class="tt-title">{_esc(title)}</div>'
    )

    if year:
        parts.append(
            f'<div class="tt-year">{year}</div>'
        )

    if genres:
        parts.append(
            f'<div class="tt-genres">{_esc(genres)}</div>'
        )

    if overview:
        parts.append(
            f'<div class="tt-over" title="{_esc(overview)}">'
            f'{_esc(truncate(overview))}</div>'
        )

    else:
        parts.append(
            '<div class="tt-over none">No description available.</div>'
        )

    parts.append("</div>")

    return "".join(parts)


# ---------------------------------------------------------------------------
# Streamlit rendering
# ---------------------------------------------------------------------------

def render_card(card: MediaCard, inject_css: bool = True) -> None:
    """Render a single media card."""

    if inject_css:
        st.html(STYLES)

    st.html(build_card_html(card))


def render_cards(
    cards: Sequence[MediaCard],
    per_row: int = 3,
    actions: Optional[CardActions] = None,
) -> None:
    """Render media cards in a grid."""

    if not cards:
        return

    per_row = max(1, min(int(per_row), 6))

    st.html(STYLES)

    for start in range(0, len(cards), per_row):

        columns = st.columns(per_row, gap="medium")

        for offset, card in enumerate(cards[start:start + per_row]):

            index = start + offset

            with columns[offset]:

                render_card(
                    card,
                    inject_css=False,
                )

                if actions is not None:
                    actions(card, index)