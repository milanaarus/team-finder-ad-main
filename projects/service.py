import json

from django.shortcuts import get_object_or_404

from users.models import Skill, normalize_skill_name


def can_manage_project(user, project):
    """Может ли пользователь управлять проектом (владелец или staff)."""
    return user.is_authenticated and (project.owner_id == user.id or user.is_staff)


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
