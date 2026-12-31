from typing import Protocol


class CodeAlreadyExistsError(Exception):
    pass


class LinkRepository(Protocol):
    """Storage for links. The service depends on this, not on a database."""

    def add(self, code: str, url: str) -> None:
        """Store a new link. Raise CodeAlreadyExistsError if the code is taken."""
        ...

    def record_click(self, code: str) -> str | None:
        """Count a click and return the link's URL, or None if there is no link."""
        ...

    def get_stats(self, code: str) -> tuple[str, int] | None:
        """Return the link's URL and click count, or None if there is no link."""
        ...
