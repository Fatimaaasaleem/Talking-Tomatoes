"""Watchlist and library management page."""

import streamlit as st

from src.database.operations import (
    get_library,
    update_library_status,
    set_library_favourite,
    remove_from_library,
    add_viewing_history,
)

from ui.components import (
    get_cached_media_details,
    build_library_card,
)

from ui.cards import render_cards


def handle_library_action(action, entry, title, user_id):
    """Apply a management action to a library entry."""

    tmdb_id = entry["tmdb_id"]
    media_type = entry["media_type"]

    if action == "Watching":
        update_library_status(
            user_id, tmdb_id, media_type, "watching"
        )
        message = f"{title} moved to Currently Watching."

    elif action == "Completed":
        update_library_status(
            user_id, tmdb_id, media_type, "completed"
        )

        add_viewing_history(
            user_id,
            tmdb_id,
            media_type,
        )

        message = f"{title} marked as completed."

    elif action == "Dropped":
        update_library_status(
            user_id, tmdb_id, media_type, "dropped"
        )
        message = f"{title} marked as dropped."

    elif action == "Watchlist":
        update_library_status(
            user_id, tmdb_id, media_type, "watchlist"
        )
        message = f"{title} moved to your watchlist."

    elif action == "Toggle favourite":
        set_library_favourite(
            user_id,
            tmdb_id,
            media_type,
            not entry["is_favourite"],
        )
        message = f"Favourite status updated for {title}."

    elif action == "Remove":
        remove_from_library(user_id, tmdb_id, media_type)
        message = f"{title} removed from your library."

    else:
        return

    st.session_state.library_notice = message
    st.rerun()


def render_library_section(
    user_id,
    status=None,
    favourites_only=False,
    media_filter="All",
):
    """Render a filtered section of the user's library."""

    entries = get_library(user_id=user_id)

    if status:
        entries = [
            entry for entry in entries
            if entry["status"] == status
        ]

    if favourites_only:
        entries = [
            entry for entry in entries
            if entry["is_favourite"]
        ]

    if media_filter != "All":
        selected_type = (
            "movie" if media_filter == "Movies" else "tv"
        )

        entries = [
            entry for entry in entries
            if entry["media_type"] == selected_type
        ]

    if not entries:
        st.info("Nothing here yet. Add some titles to get started.")
        return

    cards = []
    valid_entries = []

    for entry in entries:
        details = get_cached_media_details(
            entry["media_type"],
            entry["tmdb_id"],
        )

        if not details:
            continue

        cards.append(build_library_card(entry, details))
        valid_entries.append((entry, details))

    if not cards:
        st.info("Could not load details for these titles.")
        return

    render_cards(cards, per_row=3)

    st.divider()
    st.subheader("Manage titles")

    for entry, details in valid_entries:
        title = (
            details.get("title")
            or details.get("name")
            or "Unknown title"
        )

        with st.container():
            st.markdown(f"**{title}**")

            col1, col2, col3 = st.columns(
                3,
                vertical_alignment="bottom",
            )

            with col1:
                statuses = [
                    "watchlist",
                    "watching",
                    "completed",
                    "dropped",
                ]

                new_status = st.selectbox(
                    "Status",
                    statuses,
                    index=statuses.index(entry["status"]),
                    key=(
                        f"status_{status}_{entry['tmdb_id']}_"
                        f"{entry['media_type']}"
                    ),
                )

                if new_status != entry["status"]:
                    handle_library_action(
                        new_status.capitalize(),
                        entry,
                        title,
                        user_id,
                    )

            with col2:
                favourite_label = (
                    "Remove favourite"
                    if entry["is_favourite"]
                    else "Add favourite"
                )

                if st.button(
                    favourite_label,
                    key=(
                        f"fav_{status}_{entry['tmdb_id']}_"
                        f"{entry['media_type']}"
                    ),
                    width="stretch",
                ):
                    handle_library_action(
                        "Toggle favourite",
                        entry,
                        title,
                        user_id,
                    )

            with col3:
                if st.button(
                    "Remove",
                    key=(
                        f"remove_{status}_{entry['tmdb_id']}_"
                        f"{entry['media_type']}"
                    ),
                    width="stretch",
                ):
                    handle_library_action(
                        "Remove",
                        entry,
                        title,
                        user_id,
                    )


def render_watchlist_page(user_id):
    """Render the user's watchlist and saved titles."""

    st.title("My Watchlist")
    st.caption("Keep track of everything you want to watch.")

    if "library_notice" in st.session_state:
        st.success(st.session_state.pop("library_notice"))

    media_filter = st.selectbox(
        "Show",
        ["All", "Movies", "TV Shows"],
        key="watchlist_media_filter",
    )

    tabs = st.tabs([
        "Watchlist",
        "Currently Watching",
        "Completed",
        "Dropped",
        "Favourites",
    ])

    with tabs[0]:
        st.subheader("Your Watchlist")
        render_library_section(
            user_id=user_id,
            status="watchlist",
            media_filter=media_filter,
        )

    with tabs[1]:
        st.subheader("Currently Watching")
        render_library_section(
            user_id=user_id,
            status="watching",
            media_filter=media_filter,
        )

    with tabs[2]:
        st.subheader("Completed")
        render_library_section(
            user_id=user_id,
            status="completed",
            media_filter=media_filter,
        )

    with tabs[3]:
        st.subheader("Dropped")
        render_library_section(
            user_id=user_id,
            status="dropped",
            media_filter=media_filter,
        )

    with tabs[4]:
        st.subheader("Your Favourites")
        render_library_section(
            user_id=user_id,
            favourites_only=True,
            media_filter=media_filter,
        )