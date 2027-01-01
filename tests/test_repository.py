import pytest

from app.repository import CodeAlreadyExistsError, LinkRepository

# These tests only use the LinkRepository interface, so every implementation
# must pass them. The `repository` fixture runs each test once per backend.


def test_add_stores_link(repository: LinkRepository) -> None:
    repository.add("abc1234", "https://example.com")

    assert repository.get_stats("abc1234") == ("https://example.com", 0)


def test_add_rejects_duplicate_code(repository: LinkRepository) -> None:
    repository.add("abc1234", "https://example.com")

    with pytest.raises(CodeAlreadyExistsError):
        repository.add("abc1234", "https://other.example.com")


def test_add_works_after_duplicate_code(repository: LinkRepository) -> None:
    # The service retries with a new code after a collision.
    repository.add("abc1234", "https://example.com")
    with pytest.raises(CodeAlreadyExistsError):
        repository.add("abc1234", "https://other.example.com")

    repository.add("def5678", "https://other.example.com")

    assert repository.get_stats("def5678") == ("https://other.example.com", 0)


def test_record_click_returns_url_and_counts_click(repository: LinkRepository) -> None:
    repository.add("abc1234", "https://example.com")

    assert repository.record_click("abc1234") == "https://example.com"
    assert repository.get_stats("abc1234") == ("https://example.com", 1)


def test_record_click_returns_none_for_unknown_code(
    repository: LinkRepository,
) -> None:
    assert repository.record_click("missing") is None


def test_get_stats_starts_at_zero_clicks(repository: LinkRepository) -> None:
    repository.add("abc1234", "https://example.com")

    assert repository.get_stats("abc1234") == ("https://example.com", 0)


def test_get_stats_returns_none_for_unknown_code(repository: LinkRepository) -> None:
    assert repository.get_stats("missing") is None
