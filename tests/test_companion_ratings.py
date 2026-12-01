import pytest

from frontend.companion.local_service import LocalCompanionService
from frontend.companion.service import CompanionError

from src.database.operations import (
    create_user,
    add_viewing_history,
    get_viewing_history,
)


@pytest.fixture
def service(test_db, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    user_id = create_user("service_user")

    return LocalCompanionService(user_id=user_id)


def test_update_rating_changes_the_users_history(service):
    add_viewing_history(service.user_id, 550, "movie", 9)

    assert service.update_rating(550, "movie", 3) is True

    assert get_viewing_history(service.user_id)[0]["rating"] == 3


def test_clear_rating_removes_the_rating_and_keeps_the_entry(service):
    add_viewing_history(service.user_id, 550, "movie", 9)

    assert service.clear_rating(550, "movie") is True

    history = get_viewing_history(service.user_id)

    assert len(history) == 1
    assert history[0]["rating"] is None


def test_rating_methods_return_false_for_a_title_not_in_history(service):
    assert service.update_rating(550, "movie", 8) is False
    assert service.clear_rating(550, "movie") is False

    assert get_viewing_history(service.user_id) == []


@pytest.mark.parametrize("bad_rating", [-1, 11, None, True, "9"])
def test_update_rating_rejects_invalid_rating(service, bad_rating):
    add_viewing_history(service.user_id, 550, "movie", 9)

    with pytest.raises(CompanionError):
        service.update_rating(550, "movie", bad_rating)

    assert get_viewing_history(service.user_id)[0]["rating"] == 9


def test_rating_methods_only_touch_the_services_own_user(service):
    other_user = create_user("other_service_user")

    add_viewing_history(service.user_id, 550, "movie", 9)
    add_viewing_history(other_user, 550, "movie", 9)

    service.update_rating(550, "movie", 2)

    assert get_viewing_history(service.user_id)[0]["rating"] == 2
    assert get_viewing_history(other_user)[0]["rating"] == 9

    service.clear_rating(550, "movie")

    assert get_viewing_history(service.user_id)[0]["rating"] is None
    assert get_viewing_history(other_user)[0]["rating"] == 9