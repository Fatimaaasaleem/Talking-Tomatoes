from src.tools import recommendations
from src.database.operations import (
    create_user,
    add_viewing_history,
    update_viewing_rating,
    clear_viewing_rating,
)


# These tests use the REAL temporary database (the test_db fixture from
# conftest.py) for viewing history, so they prove that changing a rating
# changes what the recommender actually reads. Only TMDB is mocked.
#
# A brand-new user has no preferences, library or feedback, so the only
# signal in play is the viewing-history rating.


def _movie(tmdb_id):
    """Return a fresh dict each time: the recommender mutates its items."""
    catalogue = {
        1: {"id": 1, "title": "Popular Movie", "rating": 8.0, "genre_ids": []},
        2: {"id": 2, "title": "Similar Movie", "rating": 6.0, "genre_ids": []},
    }

    return dict(catalogue[tmdb_id])


def _mock_tmdb(monkeypatch, discovered_ids):
    """
    Mock TMDB. discover_movies returns the given ids, and
    get_similar_movies always returns movie 2 and records the
    title it was asked about.
    """
    similar_calls = []

    monkeypatch.setattr(
        recommendations,
        "discover_movies",
        lambda **kwargs: [_movie(i) for i in discovered_ids]
    )

    def mock_similar_movies(movie_id, limit):
        similar_calls.append(movie_id)
        return [_movie(2)]

    monkeypatch.setattr(
        recommendations,
        "get_similar_movies",
        mock_similar_movies
    )

    return similar_calls


def _recommend(user_id):
    return recommendations.get_personalized_recommendations(
        user_id, "movie", 5
    )


def test_clearing_a_rating_removes_its_recommendation_signal(
    test_db, monkeypatch
):
    user_id = create_user("clear_signal_user")
    add_viewing_history(user_id, 100, "movie", 9)

    similar_calls = _mock_tmdb(monkeypatch, discovered_ids=[1, 2])

    # BEFORE: the 9 rating boosts titles similar to title 100.
    results = _recommend(user_id)
    by_id = {item["id"]: item for item in results}

    assert results[0]["id"] == 2
    assert by_id[2]["recommendation_score"] == 11.0  # 6.0 + 5 boost
    assert "Similar to a title you rated highly" in by_id[2]["reasons"]
    assert similar_calls == [100]
    assert 100 not in by_id  # still watched

    # Clear the rating through the real database operation.
    assert clear_viewing_rating(user_id, 100, "movie") is True
    similar_calls.clear()

    # AFTER: no boost, no lookup, but the title stays watched.
    results = _recommend(user_id)
    by_id = {item["id"]: item for item in results}

    assert results[0]["id"] == 1
    assert by_id[2]["recommendation_score"] == 6.0
    assert by_id[2]["reasons"] == []
    assert similar_calls == []
    assert 100 not in by_id


def test_clearing_a_rating_removes_candidates_it_introduced(
    test_db, monkeypatch
):
    user_id = create_user("clear_candidate_user")
    add_viewing_history(user_id, 100, "movie", 9)

    # Movie 2 is NOT discovered; it only appears as similar to title 100.
    _mock_tmdb(monkeypatch, discovered_ids=[1])

    assert [item["id"] for item in _recommend(user_id)] == [2, 1]

    clear_viewing_rating(user_id, 100, "movie")

    assert [item["id"] for item in _recommend(user_id)] == [1]


def test_updating_a_rating_flips_the_recommendation_signal(
    test_db, monkeypatch
):
    user_id = create_user("update_signal_user")
    add_viewing_history(user_id, 100, "movie", 9)

    similar_calls = _mock_tmdb(monkeypatch, discovered_ids=[1, 2])

    # BEFORE: positive signal.
    by_id = {item["id"]: item for item in _recommend(user_id)}

    assert by_id[2]["recommendation_score"] == 11.0
    assert "Similar to a title you rated highly" in by_id[2]["reasons"]

    # Change 9 to 3 through the real database operation.
    assert update_viewing_rating(user_id, 100, "movie", 3) is True
    similar_calls.clear()

    # AFTER: the boost is replaced by a penalty.
    results = _recommend(user_id)
    by_id = {item["id"]: item for item in results}

    assert [item["id"] for item in results] == [1, 2]
    assert by_id[2]["recommendation_score"] == 3.0  # 6.0 - 3 penalty
    assert by_id[2]["reasons"] == [
        "Ranked lower: similar to a title you rated low"
    ]

    # A low rating still triggers a lookup (to find titles to penalise).
    assert similar_calls == [100]
    assert 100 not in by_id