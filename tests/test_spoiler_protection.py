
import pytest

from src.database.operations import (
    create_user,
    add_to_library,
)

from src.tools import database_tools


@pytest.fixture
def tv_user(test_db):
    user_id = create_user("spoiler_test_user")

    add_to_library(
        user_id,
        1396,
        "tv",
        "watching",
        2,
        5
    )

    return user_id


def test_episode_at_saved_progress_is_accessible(
    tv_user,
    monkeypatch
):
    expected = {
        "name": "Episode 5",
        "episode_number": 5
    }

    monkeypatch.setattr(
        database_tools,
        "get_tv_episode_details",
        lambda **kwargs: expected
    )

    result = database_tools.get_spoiler_safe_tv_episode_details(
        tv_user, 1396, 2, 5
    )

    assert result == expected


def test_future_episode_is_blocked(
    tv_user,
    monkeypatch
):
    def unexpected_call(**kwargs):
        pytest.fail("TMDB should not be called for an unwatched episode.")

    monkeypatch.setattr(
        database_tools,
        "get_tv_episode_details",
        unexpected_call
    )

    result = database_tools.get_spoiler_safe_tv_episode_details(
        tv_user, 1396, 2, 6
    )

    assert result["success"] is False
    assert "beyond" in result["message"]


def test_previous_season_episode_is_accessible(
    tv_user,
    monkeypatch
):
    expected = {
        "name": "Previous season episode",
        "season_number": 1,
        "episode_number": 8
    }

    monkeypatch.setattr(
        database_tools,
        "get_tv_episode_details",
        lambda **kwargs: expected
    )

    result = database_tools.get_spoiler_safe_tv_episode_details(
        tv_user, 1396, 1, 8
    )

    assert result == expected


def test_show_not_in_library_is_blocked(test_db, monkeypatch):
    user_id = create_user("no_show_user")

    def unexpected_call(**kwargs):
        pytest.fail("TMDB should not be called.")

    monkeypatch.setattr(
        database_tools,
        "get_tv_episode_details",
        unexpected_call
    )

    result = database_tools.get_spoiler_safe_tv_episode_details(
        user_id, 1396, 1, 1
    )

    assert result["success"] is False
    assert "not in the user's TV library" in result["message"]


def test_missing_progress_is_blocked(test_db, monkeypatch):
    user_id = create_user("no_progress_user")

    add_to_library(
        user_id,
        1396,
        "tv",
        "watching"
    )

    result = database_tools.get_spoiler_safe_tv_episode_details(
        user_id, 1396, 1, 1
    )

    assert result["success"] is False
    assert "progress has not been set" in result["message"]


def test_current_season_only_returns_watched_episodes(
    tv_user,
    monkeypatch
):
    season_data = {
        "name": "Season 2",
        "overview": "Potentially spoiler-heavy overview",
        "episodes": [
            {"episode_number": 1},
            {"episode_number": 2},
            {"episode_number": 3},
            {"episode_number": 4},
            {"episode_number": 5},
            {"episode_number": 6},
            {"episode_number": 7},
        ]
    }

    monkeypatch.setattr(
        database_tools,
        "get_tv_season_details",
        lambda **kwargs: season_data.copy()
    )

    result = database_tools.get_spoiler_safe_tv_season_details(
        tv_user, 1396, 2
    )

    assert result["overview"] is None
    assert [
        episode["episode_number"]
        for episode in result["episodes"]
    ] == [1, 2, 3, 4, 5]


def test_previous_season_is_returned_in_full(
    tv_user,
    monkeypatch
):
    season_data = {
        "name": "Season 1",
        "overview": "Season overview",
        "episodes": [
            {"episode_number": 1},
            {"episode_number": 2},
            {"episode_number": 3},
        ]
    }

    monkeypatch.setattr(
        database_tools,
        "get_tv_season_details",
        lambda **kwargs: season_data.copy()
    )

    result = database_tools.get_spoiler_safe_tv_season_details(
        tv_user, 1396, 1
    )

    assert result["overview"] == "Season overview"
    assert len(result["episodes"]) == 3


def test_future_season_is_blocked(
    tv_user,
    monkeypatch
):
    def unexpected_call(**kwargs):
        pytest.fail("TMDB should not be called for a future season.")

    monkeypatch.setattr(
        database_tools,
        "get_tv_season_details",
        unexpected_call
    )

    result = database_tools.get_spoiler_safe_tv_season_details(
        tv_user, 1396, 3
    )

    assert result["success"] is False
    assert "beyond" in result["message"]


def test_specials_are_blocked(
    tv_user,
    monkeypatch
):
    def unexpected_call(**kwargs):
        pytest.fail("TMDB should not be called for specials.")

    monkeypatch.setattr(
        database_tools,
        "get_tv_season_details",
        unexpected_call
    )

    result = database_tools.get_spoiler_safe_tv_season_details(
        tv_user, 1396, 0
    )

    assert result["success"] is False


def test_episode_from_another_users_library_is_blocked(
    test_db,
    monkeypatch
):
    owner_id = create_user("progress_owner")
    other_user_id = create_user("progress_other")

    add_to_library(
        owner_id,
        1396,
        "tv",
        "watching",
        2,
        5
    )

    result = database_tools.get_spoiler_safe_tv_episode_details(
        other_user_id, 1396, 2, 5
    )

    assert result["success"] is False
