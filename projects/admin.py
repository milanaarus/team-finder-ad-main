from django.contrib import admin

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "status", "get_participants", "created_at")
    list_filter = ("status", "skills", "created_at")
    search_fields = ("name", "description", "owner__email", "owner__name", "owner__surname")
    filter_horizontal = ("participants", "skills")

    @admin.display(description="Участники")
    def get_participants(self, obj):
        participants = obj.participants.all()
        if not participants:
            return "—"
        return ", ".join(p.full_name for p in participants)

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("participants")
