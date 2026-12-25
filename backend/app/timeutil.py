from datetime import UTC, datetime


def utcnow() -> datetime:
    """Heure UTC « naïve » : stockée et comparée de la même façon sous
    PostgreSQL et SQLite (les tests), sans surprise de fuseau horaire."""
    return datetime.now(UTC).replace(tzinfo=None)
