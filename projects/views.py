from http import HTTPStatus
from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from team_finder.constants import PROJECTS_PER_PAGE, SKILLS_SEARCH_LIMIT
from users.models import Skill

from .forms import ProjectForm
from .models import Project
from .service import can_manage_project, get_or_create_skill, json_payload


def _project_list_qs():
    return Project.objects.select_related("owner").prefetch_related("participants")


def _paginate(queryset, request):
    return Paginator(queryset, PROJECTS_PER_PAGE).get_page(request.GET.get("page"))


def project_list(request):
    projects = _project_list_qs()
    page_obj = _paginate(projects, request)
    query = request.GET.copy()
    query.pop("page", None)
    query_prefix = f"{urlencode(query, doseq=True)}&" if query else ""

    return render(
        request,
        "projects/project_list.html",
        {"projects": projects, "page_obj": page_obj, "query_prefix": query_prefix},
    )


@login_required
def favorite_projects(request):
    projects = request.user.favorites.select_related("owner").prefetch_related("participants")
    page_obj = _paginate(projects, request)
    return render(
        request,
        "projects/favorite_projects.html",
        {"projects": projects, "page_obj": page_obj, "query_prefix": ""},
    )


def project_detail(request, pk):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related("participants", "skills"),
        pk=pk,
    )
    return render(request, "projects/project-details.html", {"project": project})


@login_required
def create_project(request):
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect("projects:detail", pk=project.pk)
    return render(request, "projects/create-project.html", {"form": form, "is_edit": False})


@login_required
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not can_manage_project(request.user, project):
        return JsonResponse(
            {"status": "error", "error": "forbidden"},
            status=HTTPStatus.FORBIDDEN,
        )

    form = ProjectForm(request.POST or None, instance=project)
    if form.is_valid():
        form.save()
        return redirect("projects:detail", pk=project.pk)
    return render(request, "projects/create-project.html", {"form": form, "is_edit": True})


@login_required
@require_POST
def complete_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not can_manage_project(request.user, project):
        return JsonResponse(
            {"status": "error", "error": "forbidden"},
            status=HTTPStatus.FORBIDDEN,
        )
    if project.status == Project.STATUS_OPEN:
        project.status = Project.STATUS_CLOSED
        project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": project.status})


@login_required
@require_POST
def toggle_participate(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id == request.user.id:
        return JsonResponse(
            {"status": "error", "error": "owner_cannot_leave"},
            status=HTTPStatus.BAD_REQUEST,
        )

    is_participant = project.participants.filter(pk=request.user.pk).exists()
    if is_participant:
        project.participants.remove(request.user)
    else:
        if project.status != Project.STATUS_OPEN:
            return JsonResponse(
                {"status": "error", "error": "project_closed"},
                status=HTTPStatus.BAD_REQUEST,
            )
        project.participants.add(request.user)

    return JsonResponse({"status": "ok", "participant": not is_participant})


@login_required
@require_POST
def toggle_favorite(request, pk):
    project = get_object_or_404(Project, pk=pk)
    is_favorited = request.user.favorites.filter(pk=project.pk).exists()
    if is_favorited:
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
    return JsonResponse({"status": "ok", "favorited": not is_favorited})


@require_GET
def skills_search(request):
    if query := request.GET.get("q", "").strip():
        skills = Skill.objects.filter(name__istartswith=query).order_by("name")
    else:
        skills = Skill.objects.order_by("name")
    return JsonResponse(list(skills.values("id", "name")[:SKILLS_SEARCH_LIMIT]), safe=False)


@login_required
@require_POST
def add_skill(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not can_manage_project(request.user, project):
        return JsonResponse(
            {"status": "error", "error": "forbidden"},
            status=HTTPStatus.FORBIDDEN,
        )

    payload = json_payload(request)
    skill, created = get_or_create_skill(payload)
    if skill is None:
        return JsonResponse(
            {"status": "error", "error": "skill_required"},
            status=HTTPStatus.BAD_REQUEST,
        )

    before_count = project.skills.count()
    project.skills.add(skill)
    added = project.skills.count() > before_count

    return JsonResponse(
        {
            "status": "ok",
            "id": skill.id,
            "name": skill.name,
            "skill_id": skill.id,
            "created": created,
            "added": added,
        }
    )


@login_required
@require_POST
def remove_skill(request, pk, skill_pk):
    project = get_object_or_404(Project, pk=pk)
    if not can_manage_project(request.user, project):
        return JsonResponse(
            {"status": "error", "error": "forbidden"},
            status=HTTPStatus.FORBIDDEN,
        )

    skill = get_object_or_404(Skill, pk=skill_pk)
    project.skills.remove(skill)
    return JsonResponse({"status": "ok", "removed": True})
