import streamlit as st

from companion.service import CompanionError

from src.database.operations import get_library
from src.tools.recommendations import get_personalized_recommendations

from ui.cards import MediaCard, render_cards
from ui.chat import render_media
from ui.components import (
    MOVIE_GENRES,
    TV_GENRES,
    get_cached_media_details,
    render_html,
)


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


def render_recommendations(user_id: int) -> None:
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
            recommendations = get_home_recommendations(user_id)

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


def render_continue_watching(user_id: int) -> None:
    """Display TV shows currently being watched by the user."""

    render_html(
        """
        <div class="section-heading">
            Continue <span>Watching</span>
        </div>

        <div class="section-subtitle">
            Pick up where the story left off.
        </div>
        """
    )

    try:
        watching_shows = get_library(
            user_id=user_id,
            status="watching",
            media_type="tv",
        )

    except Exception:
        st.warning("We couldn't load your viewing progress right now.")
        return

    if not watching_shows:
        st.info(
            "No shows in progress yet. Add a TV show to your library "
            "and mark it as currently watching to see it here."
        )
        return

    watching_shows = watching_shows[:4]

    columns = st.columns(2)

    for index, show in enumerate(watching_shows):

        with columns[index % 2]:

            try:
                details = get_cached_media_details(
                    "tv",
                    show["tmdb_id"],
                )

            except Exception:
                st.warning(
                    f"Couldn't load details for TV show "
                    f"#{show['tmdb_id']}."
                )
                continue

            with st.container(border=True):

                poster_path = details.get("poster_path")

                poster_column, details_column = st.columns([1, 2])

                with poster_column:

                    if poster_path:
                        st.image(
                            f"https://image.tmdb.org/t/p/w342{poster_path}",
                            use_container_width=True,
                        )
                    else:
                        st.markdown("**No poster available**")

                with details_column:

                    title = details.get("name") or "Untitled Show"

                    st.markdown(f"### {title}")

                    first_air_date = details.get("first_air_date")

                    if first_air_date:
                        st.caption(first_air_date[:4])

                    season = show.get("current_season")
                    episode = show.get("current_episode")

                    if season is not None and episode is not None:
                        st.markdown(
                            f"**Season {season} · Episode {episode}**"
                        )
                        st.caption("Last watched episode")

                    else:
                        st.caption("Progress not set yet")


def submit_home_message(
    service,
    prompt: str,
) -> None:
    """Send a message through the homepage AI companion."""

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
    """Display the homepage companion conversation."""

    messages = st.session_state.home_messages

    media_by_message = (
        st.session_state.home_media_results_by_message
    )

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


def render_welcome_banner() -> None:
    """Display the homepage welcome banner."""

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


def render_companion_card() -> None:
    """Display the homepage AI companion introduction."""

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


def render_mood_discovery(service) -> None:
    """Render mood-based discovery options."""

    render_html(
        """
        <div class="section-heading">
            Explore by <span>Mood</span>
        </div>

        <div class="section-subtitle">
            Pick a feeling. Find your next favourite story.
        </div>
        """
    )

    moods = [
        {
            "name": "Mind-bending",
            "description": "Stories that challenge your perception.",
            "prompt": (
                "Recommend mind-bending movies or TV shows with "
                "unexpected twists, complex plots, and thought-provoking stories."
            ),
        },
        {
            "name": "Comfort Watch",
            "description": "Something warm, familiar, and relaxing.",
            "prompt": (
                "Recommend comforting movies or TV shows that are "
                "warm, relaxing, and enjoyable to watch."
            ),
        },
        {
            "name": "Dark & Atmospheric",
            "description": "Moody stories with an unsettling atmosphere.",
            "prompt": (
                "Recommend dark and atmospheric movies or TV shows "
                "with immersive settings and compelling storytelling."
            ),
        },
        {
            "name": "Mystery",
            "description": "Secrets, clues, and unanswered questions.",
            "prompt": (
                "Recommend intriguing mystery movies or TV shows "
                "with engaging investigations and clever reveals."
            ),
        },
        {
            "name": "Psychological Thriller",
            "description": "Suspense, mind games, and complex characters.",
            "prompt": (
                "Recommend psychological thriller movies or TV shows "
                "with suspense, mind games, and complex characters."
            ),
        },
        {
            "name": "Feel-Good",
            "description": "Stories that leave you smiling.",
            "prompt": (
                "Recommend feel-good movies or TV shows that are "
                "uplifting, enjoyable, and leave me in a good mood."
            ),
        },
    ]

    for row in range(2):

        columns = st.columns(3)

        for column_index, column in enumerate(columns):

            mood_index = row * 3 + column_index
            mood = moods[mood_index]

            with column:

                with st.container(
                    border=True,
                    key=f"mood_card_{mood_index}",
                ):

                    st.markdown(f"### {mood['name']}")
                    st.caption(mood["description"])

                    if st.button(
                        "Explore",
                        key=f"mood_{mood_index}",
                        use_container_width=True,
                    ):
                        submit_home_message(
                            service,
                            mood["prompt"],
                        )
                        st.rerun()


def render_home_page(
    service,
    user_id: int,
) -> None:
    """Render the complete Talking Tomatoes homepage."""

    if "home_messages" not in st.session_state:
        st.session_state.home_messages = service.new_conversation()

    if "home_media_results_by_message" not in st.session_state:
        st.session_state.home_media_results_by_message = {}

    render_welcome_banner()

    render_companion_card()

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
            submit_home_message(service, home_prompt.strip())

        else:
            st.warning("Write something first!")

    if len(st.session_state.home_messages) > 1:
        st.markdown("### Your conversation")
        render_home_conversation()

    render_mood_discovery(service)

    render_continue_watching(user_id)

    render_recommendations(user_id)