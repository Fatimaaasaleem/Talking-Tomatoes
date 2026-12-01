from src.tools.movie_discovery import (
    discover_movies,
    discover_tv,
    get_similar_movies,
    get_similar_tv
)

from src.tools.database_tools import (
    get_user_preferences,
    get_user_library,
    get_user_recommendation_feedback,
    get_user_viewing_history
)


def get_personalized_recommendations(
    user_id: int,
    media_type: str = "movie",
    limit: int = 5
) -> list[dict]:
    """Generate recommendations based on a user's preferences."""

    if media_type not in ("movie", "tv"):
        raise ValueError("Media type must be 'movie' or 'tv'.")

    if (
        not isinstance(limit, int)
        or isinstance(limit, bool)
        or not 1 <= limit <= 20
    ):
        raise ValueError("Limit must be between 1 and 20.")

    user_preferences = get_user_preferences(user_id)

    preferences = user_preferences.get("preferences") or {}
    genres = user_preferences.get("genres") or {}

    liked_genres = genres.get("liked", [])
    disliked_genres = genres.get("disliked", [])

    min_rating = preferences.get("min_rating", 0)

    if min_rating is None:
        min_rating = 0

    if (
        not isinstance(min_rating, (int, float))
        or isinstance(min_rating, bool)
        or not 0 <= min_rating <= 10
    ):
        raise ValueError("Stored minimum rating must be between 0 and 10.")

    # Retrieve titles already saved by the user.
    library = get_user_library(
        user_id=user_id,
        media_type=media_type
    )

    excluded_ids = {
        entry["tmdb_id"]
        for entry in library
    }

    # Retrieve previously watched titles.
    viewing_history = get_user_viewing_history(
    user_id=user_id,
    media_type=media_type,
    limit=None
)

    excluded_ids.update(
        entry["tmdb_id"]
        for entry in viewing_history
    )

    # Retrieve recommendation feedback.
    feedback = get_user_recommendation_feedback(user_id)

    positive_feedback = []

    for entry in feedback:
        if entry["media_type"] != media_type:
            continue

        if entry["feedback"] in ("disliked", "not_interested"):
            excluded_ids.add(entry["tmdb_id"])

        elif entry["feedback"] == "liked":
            positive_feedback.append(entry)

    # Select discovery functions.
    discover_function = (
        discover_movies if media_type == "movie"
        else discover_tv
    )

    similar_function = (
        get_similar_movies if media_type == "movie"
        else get_similar_tv
    )

    candidates = {}

    # Discover popular titles.
    results = discover_function(
        min_rating=min_rating,
        limit=20
    )

    for item in results:
        candidates[item["id"]] = item

    # Discover titles from liked genres.
    for genre in liked_genres:
        try:
            results = discover_function(
                genre=genre,
                min_rating=min_rating,
                limit=20
            )

            for item in results:
                candidates[item["id"]] = item

        except ValueError:
            continue

    # Discover titles similar to recently liked titles.
    positive_feedback.sort(
        key=lambda entry: entry.get("created_at") or "",
        reverse=True
    )

    positive_feedback_ids = set()

    for entry in positive_feedback[:5]:
        results = similar_function(
            entry["tmdb_id"],
            limit=20
        )

        for item in results:
            candidates[item["id"]] = item
            positive_feedback_ids.add(item["id"])

    # Derive satisfaction signals from viewing-history ratings.
    # History is ordered newest first, so the first rated entry
    # seen for a title is its most recent rating. Unrated entries
    # carry no signal and never replace an earlier rating.
    latest_ratings = {}

    for entry in viewing_history:
        if entry["rating"] is None:
            continue

        if entry["tmdb_id"] not in latest_ratings:
            latest_ratings[entry["tmdb_id"]] = entry["rating"]

    # Ratings of 8-10 are positive, 0-4.x are negative.
    # Everything in between is neutral and produces no signal.
    # At most 5 titles per direction, most recent first.
    high_rated_ids = [
        tmdb_id
        for tmdb_id, rating in latest_ratings.items()
        if rating >= 8
    ][:5]

    low_rated_ids = [
        tmdb_id
        for tmdb_id, rating in latest_ratings.items()
        if rating < 5
    ][:5]

    history_positive_ids = set()
    history_negative_ids = set()

    # Titles similar to highly rated titles become candidates and are boosted.
    for tmdb_id in high_rated_ids:
        results = similar_function(
            tmdb_id,
            limit=20
        )

        for item in results:
            candidates[item["id"]] = item
            history_positive_ids.add(item["id"])

    # Titles similar to poorly rated titles are only penalised.
    # They are not added as candidates and are never excluded.
    for tmdb_id in low_rated_ids:
        results = similar_function(
            tmdb_id,
            limit=20
        )

        for item in results:
            history_negative_ids.add(item["id"])

    # TMDB genre IDs by media type.
    genre_ids = {
        "action": {"movie": 28, "tv": 10759},
        "comedy": {"movie": 35, "tv": 35},
        "drama": {"movie": 18, "tv": 18},
        "horror": {"movie": 27},
        "romance": {"movie": 10749},
        "sci-fi": {"movie": 878, "tv": 10765},
        "thriller": {"movie": 53}
    }

    # Maps each liked genre's TMDB ID to its name, so a genre match
    # can be explained by name.
    liked_genre_names = {
        genre_ids[genre.lower()][media_type]: genre
        for genre in liked_genres
        if genre.lower() in genre_ids
        and media_type in genre_ids[genre.lower()]
    }

    liked_ids = set(liked_genre_names)

    disliked_ids = {
        genre_ids[genre.lower()][media_type]
        for genre in disliked_genres
        if genre.lower() in genre_ids
        and media_type in genre_ids[genre.lower()]
    }

    recommendations = []

    for item in candidates.values():

        # Exclude saved, watched, and negatively rated titles.
        if item["id"] in excluded_ids:
            continue

        item_genres = set(item.get("genre_ids", []))

        if item_genres.intersection(disliked_ids):
            continue

        liked_matches = item_genres.intersection(liked_ids)

        # Each reason is added only when its signal actually applies.
        reasons = []

        # Genre matches are the primary ranking signal.
        genre_score = len(liked_matches) * 10

        for genre_name in sorted(
            liked_genre_names[genre_id]
            for genre_id in liked_matches
        ):
            reasons.append(f"Matches your liked genre: {genre_name}")

        # Positive feedback provides an additional ranking boost.
        feedback_score = (
            5 if item["id"] in positive_feedback_ids else 0
        )

        if item["id"] in positive_feedback_ids:
            reasons.append("Similar to a title you liked")

        # Viewing-history ratings boost or modestly penalise.
        history_score = 0

        if item["id"] in history_positive_ids:
            history_score += 5
            reasons.append("Similar to a title you rated highly")

        if item["id"] in history_negative_ids:
            history_score -= 3
            reasons.append(
                "Ranked lower: similar to a title you rated low"
            )

        # TMDB rating provides a secondary ranking signal.
        rating_score = item.get("rating") or 0

        if min_rating > 0 and rating_score >= min_rating:
            reasons.append(f"Meets your minimum rating of {min_rating}")

        item["recommendation_score"] = (
            genre_score + feedback_score + history_score + rating_score
        )

        item["reasons"] = reasons

        recommendations.append(item)

    recommendations.sort(
        key=lambda item: item["recommendation_score"],
        reverse=True
    )

    return recommendations[:limit]