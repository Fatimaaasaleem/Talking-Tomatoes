"""My Ratings page for Talking Tomatoes."""

import streamlit as st

from companion.service import CompanionError
from ui.cards import MediaCard, render_cards


def build_rating_cards(results: list[dict]) -> list[MediaCard]:
    """Convert rated-title results into reusable media cards."""

    cards = []

    for item in results:

        cards.append(
            MediaCard(
                media_type=item.get("media_type"),
                title=item.get("title"),
                release_date=item.get("release_date"),
                rating=item.get("rating"),
                overview=item.get("overview"),
                poster=item.get("poster_path"),
                tmdb_id=item.get("id"),
            )
        )

    return cards


def render_ratings(service) -> None:
    """Render the user's rated movies and TV shows."""

    st.title("My Ratings")

    st.caption(
        "Your personal ratings for movies and TV shows you've watched."
    )

    cache_key = f"rated_titles_{service.get_username()}"

    if st.button("Refresh ratings"):
        st.session_state.pop(cache_key, None)
        st.rerun()

    # Avoid repeatedly fetching TMDB metadata during UI interactions.
    if cache_key not in st.session_state:

        try:
            st.session_state[cache_key] = service.get_rated_titles()

        except CompanionError as error:
            st.error(error.message)
            return

    rated_titles = st.session_state[cache_key]

    if not rated_titles:
        st.info(
            "You haven't rated any movies or TV shows yet. "
            "Rate something you've watched through your chat "
            "with Talking Tomatoes."
        )
        return

    st.caption(f"{len(rated_titles)} rated titles")

    def render_rating_actions(card: MediaCard, index: int):

        title = rated_titles[index]

        tmdb_id = title["id"]
        media_type = title["media_type"]

        rating = float(title["personal_rating"])

        st.caption(
            f"Your rating: {rating:g}/10"
        )

        watched_at = title.get("watched_at")

        if watched_at:
            st.caption(f"Last watched: {watched_at}")

        slider_key = f"rating_{media_type}_{tmdb_id}"

        new_rating = st.slider(
            "Your rating",
            min_value=0.0,
            max_value=10.0,
            value=rating,
            step=0.5,
            key=slider_key,
        )

        if st.button(
            "Save rating",
            key=f"save_rating_{media_type}_{tmdb_id}",
            use_container_width=True,
        ):

            try:

                success = service.update_rating(
                    tmdb_id=tmdb_id,
                    media_type=media_type,
                    rating=new_rating,
                )

                if success:

                    title["personal_rating"] = new_rating

                    st.success("Rating updated.")
                    st.rerun()

                else:
                    st.warning(
                        "This title was not found in your viewing history."
                    )

            except CompanionError as error:
                st.error(error.message)

        if st.button(
            "Clear rating",
            key=f"clear_rating_{media_type}_{tmdb_id}",
            use_container_width=True,
        ):

            try:

                success = service.clear_rating(
                    tmdb_id=tmdb_id,
                    media_type=media_type,
                )

                if success:

                    st.session_state[cache_key] = [
                        item
                        for item in rated_titles
                        if not (
                            item["id"] == tmdb_id
                            and item["media_type"] == media_type
                        )
                    ]

                    st.success(
                        "Rating cleared. Your viewing history is unchanged."
                    )

                    st.rerun()

                else:
                    st.warning(
                        "This title was not found in your viewing history."
                    )

            except CompanionError as error:
                st.error(error.message)

    render_cards(
        build_rating_cards(rated_titles),
        per_row=3,
        actions=render_rating_actions,
    )