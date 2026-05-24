from django.core.management.base import BaseCommand

from projects.models import Project
from users.models import Skill, User


DEMO_PASSWORD = "teamfinder123"


class Command(BaseCommand):
    help = "Create demo users, skills and projects for reviewers."

    def handle(self, *args, **options):
        skills = {
            name: Skill.objects.get_or_create(name=name)[0]
            for name in ["Python", "Django", "PostgreSQL", "React", "UX", "Docker"]
        }

        users = [
            {
                "email": "anna@example.com",
                "name": "Анна",
                "surname": "Смирнова",
                "phone": "+79000000001",
                "github_url": "https://github.com/anna-smirnova",
                "about": "Backend-разработчик, люблю Django и чистые API.",
                "skills": ["Python", "Django", "PostgreSQL"],
            },
            {
                "email": "ivan@example.com",
                "name": "Иван",
                "surname": "Петров",
                "phone": "+79000000002",
                "github_url": "https://github.com/ivan-petrov",
                "about": (
                    "Frontend-разработчик, "
                    "делаю удобные интерфейсы."
                ),
                "skills": ["React", "UX"],
            },
            {
                "email": "maria@example.com",
                "name": "Мария",
                "surname": "Иванова",
                "phone": "+79000000003",
                "github_url": "https://github.com/maria-ivanova",
                "about": (
                    "DevOps-инженер, "
                    "помогаю проектам стабильно запускаться."
                ),
                "skills": ["Docker", "PostgreSQL"],
            },
        ]

        created_users = {}
        for data in users:
            user, created = User.objects.get_or_create(
                email=data["email"],
                defaults={
                    "name": data["name"],
                    "surname": data["surname"],
                    "phone": data["phone"],
                    "github_url": data["github_url"],
                    "about": data["about"],
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            else:
                changed = False
                for field in ["name", "surname", "phone", "github_url", "about"]:
                    if getattr(user, field) != data[field]:
                        setattr(user, field, data[field])
                        changed = True
                if changed:
                    user.save()

            user.skills.set(skills[name] for name in data["skills"])
            created_users[data["email"]] = user

        project_specs = [
            {
                "owner": "anna@example.com",
                "name": "API для поиска команды",
                "description": (
                    "Сервис помогает студентам "
                    "находить команду "
                    "под учебные проекты."
                ),
                "github_url": "https://github.com/anna-smirnova/team-api",
                "skills": ["Python", "Django"],
                "participants": ["ivan@example.com"],
            },
            {
                "owner": "ivan@example.com",
                "name": "Дизайн-система TeamFinder",
                "description": (
                    "Набор компонентов и UI-паттернов "
                    "для быстрого прототипирования."
                ),
                "github_url": "https://github.com/ivan-petrov/teamfinder-ui",
                "skills": ["React", "UX"],
                "participants": ["anna@example.com"],
            },
            {
                "owner": "maria@example.com",
                "name": (
                    "Docker-инфраструктура для учебных проектов"
                ),
                "description": (
                    "Шаблон контейнеризации "
                    "Django-приложений с PostgreSQL."
                ),
                "github_url": "https://github.com/maria-ivanova/django-docker",
                "skills": ["Docker", "PostgreSQL"],
                "participants": ["anna@example.com", "ivan@example.com"],
            },
        ]

        for spec in project_specs:
            owner = created_users[spec["owner"]]
            project, _ = Project.objects.get_or_create(
                owner=owner,
                name=spec["name"],
                defaults={
                    "description": spec["description"],
                    "github_url": spec["github_url"],
                    "status": Project.STATUS_OPEN,
                },
            )
            project.description = spec["description"]
            project.github_url = spec["github_url"]
            project.status = Project.STATUS_OPEN
            project.save()

            project.participants.add(owner)
            for email in spec["participants"]:
                project.participants.add(created_users[email])
            project.skills.set(skills[name] for name in spec["skills"])

        admin, created = User.objects.get_or_create(
            email="admin@example.com",
            defaults={
                "name": "Admin",
                "surname": "TeamFinder",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password(DEMO_PASSWORD)
            admin.save()

        self.stdout.write(self.style.SUCCESS("Demo data is ready."))
        self.stdout.write(f"Demo password for all seeded accounts: {DEMO_PASSWORD}")
