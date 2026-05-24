import json

from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404

from team_finder.constants import PROJECTS_PER_PAGE
from users.models import Skill
from users.service import normalize_skill_name


def paginate(queryset, request):
    """Пагинация QuerySet по номеру страницы из GET-параметров."""
    return Paginator(queryset, PROJECTS_PER_PAGE).get_page(request.GET.get("page"))


def json_payload(request):
    """Извлекает данные из JSON-тела запроса, иначе из POST."""
    if not request.body:
        return request.POST
    try:
        return json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return request.POST


def get_or_create_skill(payload):
    """Находит или создаёт навык по ID или имени из payload."""
    if skill_id := payload.get("skill_id"):
        return get_object_or_404(Skill, pk=skill_id), False

    name = normalize_skill_name(payload.get("name", ""))
    if not name:
        return None, False
    skill, created = Skill.objects.get_or_create(name__iexact=name, defaults={"name": name})
    return skill, created
