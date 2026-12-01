import pytest

from src.database.operations import (
    create_user,
    get_user,
    save_preferences,
    get_preferences,
    add_genre_preference,
    get_genre_preferences,
    remove_genre_preference,
    add_to_library,
    get_library,
    update_library_status,
    remove_from_library,
    update_viewing_progress,
    add_viewing_history,
    get_viewing_history,
    set_library_favourite,
    save_recommendation_feedback,
    get_recommendation_feedback,
    remove_recommendation_feedback,
    update_viewing_rating,
    clear_viewing_rating,
)


def test_create_and_get_user(test_db):
    user_id = create_user("test_user")

    user = get_user(user_id)

    assert user is not None
    assert user["username"] == "test_user"


def test_save_and_get_preferences(test_db):
    user_id = create_user("preference_user")

    save_preferences(user_id, "English", 7.5)

    preferences = get_preferences(user_id)

    assert preferences["language"] == "English"
    assert preferences["min_rating"] == 7.5


def test_genre_preferences(test_db):
    user_id = create_user("genre_user")

    assert add_genre_preference(user_id, "Drama", "liked")
    assert add_genre_preference(user_id, "Horror", "disliked")

    preferences = get_genre_preferences(user_id)

    assert "Drama" in preferences["liked"]
    assert "Horror" in preferences["disliked"]

    assert remove_genre_preference(user_id, "Drama", "liked")


def test_add_and_get_library(test_db):
    user_id = create_user("library_user")

    add_to_library(
        user_id,
        550,
        "movie",
        "watchlist"
    )

    library = get_library(user_id)

    assert len(library) == 1
    assert library[0]["tmdb_id"] == 550
    assert library[0]["status"] == "watchlist"


def test_update_library_status(test_db):
    user_id = create_user("status_user")

    add_to_library(user_id, 550, "movie", "watchlist")

    result = update_library_status(
        user_id,
        550,
        "movie",
        "completed"
    )

    assert result is True

    library = get_library(user_id)

    assert library[0]["status"] == "completed"


def test_remove_from_library(test_db):
    user_id = create_user("remove_user")

    add_to_library(user_id, 550, "movie", "watchlist")

    result = remove_from_library(user_id, 550, "movie")

    assert result is True
    assert get_library(user_id) == []


def test_update_viewing_progress(test_db):
    user_id = create_user("progress_user")

    add_to_library(
        user_id,
        1396,
        "tv",
        "watching",
        1,
        1
    )

    result = update_viewing_progress(
        user_id,
        1396,
        2,
        5
    )

    assert result is True

    library = get_library(user_id, media_type="tv")

    assert library[0]["current_season"] == 2
    assert library[0]["current_episode"] == 5


def test_add_and_get_viewing_history(test_db):
    user_id = create_user("history_user")

    add_viewing_history(
        user_id,
        157336,
        "movie",
        9.5
    )

    history = get_viewing_history(user_id)

    assert len(history) == 1
    assert history[0]["tmdb_id"] == 157336
    assert history[0]["rating"] == 9.5


def test_viewing_history_media_filter(test_db):
    user_id = create_user("filter_user")

    add_viewing_history(user_id, 157336, "movie", 9.5)
    add_viewing_history(user_id, 1396, "tv", 8.5)

    movie_history = get_viewing_history(
        user_id,
        media_type="movie"
    )

    assert len(movie_history) == 1
    assert movie_history[0]["media_type"] == "movie"


def test_viewing_history_limit_none_returns_complete_history(test_db):
    user_id = create_user("complete_history_user")

    for tmdb_id in range(1, 26):
        add_viewing_history(user_id, tmdb_id, "movie", 7)

    history = get_viewing_history(user_id, limit=None)

    assert len(history) == 25
    assert {entry["tmdb_id"] for entry in history} == set(range(1, 26))


def test_favourite_is_independent_of_status(test_db):
    user_id = create_user("favourite_user")

    add_to_library(user_id, 1396, "tv", "watching")

    assert set_library_favourite(
        user_id, 1396, "tv", True
    )

    library = get_library(user_id)

    assert library[0]["status"] == "watching"
    assert library[0]["is_favourite"] is True


def test_remove_favourite_preserves_status(test_db):
    user_id = create_user("unfavourite_user")

    add_to_library(user_id, 1396, "tv", "watching")
    set_library_favourite(user_id, 1396, "tv", True)

    assert set_library_favourite(
        user_id, 1396, "tv", False
    )

    library = get_library(user_id)

    assert library[0]["status"] == "watching"
    assert library[0]["is_favourite"] is False


def test_filter_favourites(test_db):
    user_id = create_user("filter_favourites_user")

    add_to_library(user_id, 550, "movie", "completed")
    add_to_library(user_id, 1396, "tv", "watching")

    set_library_favourite(user_id, 1396, "tv", True)

    favourites = get_library(user_id, is_favourite=True)

    assert len(favourites) == 1
    assert favourites[0]["tmdb_id"] == 1396


def test_adding_existing_tv_show_preserves_progress(test_db):
    user_id = create_user("progress_preservation_user")

    add_to_library(
        user_id, 1396, "tv", "watching", 2, 5
    )

    add_to_library(
        user_id, 1396, "tv", "watching"
    )

    library = get_library(user_id, media_type="tv")

    assert library[0]["current_season"] == 2
    assert library[0]["current_episode"] == 5


def test_save_and_get_recommendation_feedback(test_db):
    user_id = create_user("feedback_user")

    result = save_recommendation_feedback(
        user_id, 550, "movie", "liked"
    )

    assert result is True

    feedback = get_recommendation_feedback(user_id)

    assert len(feedback) == 1
    assert feedback[0]["tmdb_id"] == 550
    assert feedback[0]["feedback"] == "liked"


def test_update_recommendation_feedback(test_db):
    user_id = create_user("update_feedback_user")

    save_recommendation_feedback(
        user_id, 550, "movie", "liked"
    )

    save_recommendation_feedback(
        user_id, 550, "movie", "disliked"
    )

    feedback = get_recommendation_feedback(user_id)

    assert len(feedback) == 1
    assert feedback[0]["feedback"] == "disliked"


def test_filter_recommendation_feedback(test_db):
    user_id = create_user("filter_feedback_user")

    save_recommendation_feedback(
        user_id, 550, "movie", "liked"
    )

    save_recommendation_feedback(
        user_id, 1396, "tv", "disliked"
    )

    liked = get_recommendation_feedback(
        user_id, "liked"
    )

    assert len(liked) == 1
    assert liked[0]["tmdb_id"] == 550


def test_remove_recommendation_feedback(test_db):
    user_id = create_user("remove_feedback_user")

    save_recommendation_feedback(
        user_id, 550, "movie", "liked"
    )

    result = remove_recommendation_feedback(
        user_id, 550, "movie"
    )

    assert result is True
    assert get_recommendation_feedback(user_id) == []

    result = remove_recommendation_feedback(
        user_id, 550, "movie"
    )

    assert result is False


def test_recommendation_feedback_validation(test_db):
    user_id = create_user("validation_feedback_user")

    with pytest.raises(ValueError):
        save_recommendation_feedback(
            user_id, 550, "movie", "maybe"
        )

    with pytest.raises(ValueError):
        save_recommendation_feedback(
            -1, 550, "movie", "liked"
        )


def test_recommendation_feedback_is_user_specific(test_db):
    user_one = create_user("feedback_owner")
    user_two = create_user("other_user")

    save_recommendation_feedback(
        user_one, 550, "movie", "liked"
    )

    assert get_recommendation_feedback(user_two) == []


def test_update_viewing_rating(test_db):
    user_id = create_user("update_rating_user")

    add_viewing_history(user_id, 550, "movie", 9)

    result = update_viewing_rating(user_id, 550, "movie", 3)

    assert result is True

    history = get_viewing_history(user_id)

    assert len(history) == 1
    assert history[0]["rating"] == 3


def test_update_viewing_rating_sets_rating_on_unrated_entry(test_db):
    user_id = create_user("rate_unrated_user")

    add_viewing_history(user_id, 550, "movie")

    assert get_viewing_history(user_id)[0]["rating"] is None

    assert update_viewing_rating(user_id, 550, "movie", 7) is True

    assert get_viewing_history(user_id)[0]["rating"] == 7


def test_clear_viewing_rating(test_db):
    user_id = create_user("clear_rating_user")

    add_viewing_history(user_id, 550, "movie", 9)

    result = clear_viewing_rating(user_id, 550, "movie")

    assert result is True

    history = get_viewing_history(user_id)

    assert len(history) == 1
    assert history[0]["rating"] is None


def test_clear_viewing_rating_twice_still_returns_true(test_db):
    user_id = create_user("clear_twice_user")

    add_viewing_history(user_id, 550, "movie", 9)

    assert clear_viewing_rating(user_id, 550, "movie") is True
    assert clear_viewing_rating(user_id, 550, "movie") is True


def test_rating_functions_return_false_for_missing_title(test_db):
    user_id = create_user("missing_title_user")

    assert update_viewing_rating(user_id, 550, "movie", 8) is False
    assert clear_viewing_rating(user_id, 550, "movie") is False

    assert get_viewing_history(user_id) == []


def test_update_viewing_rating_changes_every_entry_of_a_title(test_db):
    user_id = create_user("rewatch_update_user")

    add_viewing_history(user_id, 550, "movie", 4)
    add_viewing_history(user_id, 550, "movie", 9)

    assert update_viewing_rating(user_id, 550, "movie", 6) is True

    history = get_viewing_history(user_id, limit=None)

    assert len(history) == 2
    assert [entry["rating"] for entry in history] == [6, 6]


def test_clear_viewing_rating_changes_every_entry_of_a_title(test_db):
    user_id = create_user("rewatch_clear_user")

    add_viewing_history(user_id, 550, "movie", 4)
    add_viewing_history(user_id, 550, "movie", 9)

    assert clear_viewing_rating(user_id, 550, "movie") is True

    history = get_viewing_history(user_id, limit=None)

    assert len(history) == 2
    assert [entry["rating"] for entry in history] == [None, None]


def test_update_viewing_rating_is_user_specific(test_db):
    user_one = create_user("rating_owner")
    user_two = create_user("rating_bystander")

    add_viewing_history(user_one, 550, "movie", 9)
    add_viewing_history(user_two, 550, "movie", 9)

    assert update_viewing_rating(user_one, 550, "movie", 2) is True

    assert get_viewing_history(user_one)[0]["rating"] == 2
    assert get_viewing_history(user_two)[0]["rating"] == 9


def test_clear_viewing_rating_is_user_specific(test_db):
    user_one = create_user("clear_owner")
    user_two = create_user("clear_bystander")

    add_viewing_history(user_one, 550, "movie", 9)
    add_viewing_history(user_two, 550, "movie", 9)

    assert clear_viewing_rating(user_one, 550, "movie") is True

    assert get_viewing_history(user_one)[0]["rating"] is None
    assert get_viewing_history(user_two)[0]["rating"] == 9


def test_rating_functions_are_media_type_specific(test_db):
    user_id = create_user("media_type_user")

    add_viewing_history(user_id, 100, "movie", 9)
    add_viewing_history(user_id, 100, "tv", 8)

    assert update_viewing_rating(user_id, 100, "movie", 2) is True

    movie = get_viewing_history(user_id, media_type="movie")
    tv = get_viewing_history(user_id, media_type="tv")

    assert movie[0]["rating"] == 2
    assert tv[0]["rating"] == 8

    assert clear_viewing_rating(user_id, 100, "movie") is True

    movie = get_viewing_history(user_id, media_type="movie")
    tv = get_viewing_history(user_id, media_type="tv")

    assert movie[0]["rating"] is None
    assert tv[0]["rating"] == 8


def test_update_viewing_rating_accepts_boundary_values(test_db):
    user_id = create_user("boundary_user")

    add_viewing_history(user_id, 550, "movie", 5)

    assert update_viewing_rating(user_id, 550, "movie", 0) is True
    assert get_viewing_history(user_id)[0]["rating"] == 0

    assert update_viewing_rating(user_id, 550, "movie", 10) is True
    assert get_viewing_history(user_id)[0]["rating"] == 10


@pytest.mark.parametrize(
    "bad_rating",
    [-1, 10.5, 11, None, True, "9"]
)
def test_update_viewing_rating_rejects_invalid_rating(test_db, bad_rating):
    user_id = create_user("invalid_rating_user")

    add_viewing_history(user_id, 550, "movie", 9)

    with pytest.raises(ValueError):
        update_viewing_rating(user_id, 550, "movie", bad_rating)

    assert get_viewing_history(user_id)[0]["rating"] == 9


@pytest.mark.parametrize(
    "bad_user_id",
    [0, -1, "1", None, True]
)
def test_rating_functions_reject_invalid_user_id(test_db, bad_user_id):
    with pytest.raises(ValueError):
        update_viewing_rating(bad_user_id, 550, "movie", 8)

    with pytest.raises(ValueError):
        clear_viewing_rating(bad_user_id, 550, "movie")


@pytest.mark.parametrize(
    "bad_tmdb_id",
    [0, -5, "550", None, True]
)
def test_rating_functions_reject_invalid_tmdb_id(test_db, bad_tmdb_id):
    user_id = create_user("invalid_tmdb_user")

    with pytest.raises(ValueError):
        update_viewing_rating(user_id, bad_tmdb_id, "movie", 8)

    with pytest.raises(ValueError):
        clear_viewing_rating(user_id, bad_tmdb_id, "movie")


@pytest.mark.parametrize(
    "bad_media_type",
    ["anime", "", "Movie", None]
)
def test_rating_functions_reject_invalid_media_type(test_db, bad_media_type):
    user_id = create_user("invalid_media_user")

    with pytest.raises(ValueError):
        update_viewing_rating(user_id, 550, bad_media_type, 8)

    with pytest.raises(ValueError):
        clear_viewing_rating(user_id, 550, bad_media_type)