from urllib.parse import urlparse

from django import forms


def validate_github_url(value):
    """Проверяет, что URL ведёт на GitHub."""
    value = (value or "").strip()
    if not value:
        return ""
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise forms.ValidationError("Введите корректную ссылку")
    host = parsed.netloc.lower()
    if host != "github.com" and not host.endswith(".github.com"):
        raise forms.ValidationError("Ссылка должна вести на GitHub")
    return value
