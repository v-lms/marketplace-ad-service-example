class AdAlreadyArchivedError(Exception):
    """Попытка изменить уже архивированное объявление."""


class AdNotEditableError(AdAlreadyArchivedError):
    """Попытка изменить объявление, которое не активно."""


class InvalidAdError(ValueError):
    """Нарушение инварианта объявления (невалидные поля)."""
