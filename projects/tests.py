import shutil
import tempfile
from io import StringIO

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from users.models import User

from .models import Project


TEMP_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class ProjectViewsTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email="owner@example.com",
            password="password123",
            name="Ольга",
            surname="Авторова",
            phone="+79000000011",
        )
        self.member = User.objects.create_user(
            email="member@example.com",
            password="password123",
            name="Павел",
            surname="Участников",
            phone="+79000000012",
        )
        self.project = Project.objects.create(
            owner=self.owner,
            name="Тестовый проект",
            description="Описание проекта",
            github_url="https://github.com/example/project",
        )
        self.project.participants.add(self.owner)

    def test_project_list_renders_cards(self):
        response = self.client.get(reverse("projects:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Тестовый проект")
        self.assertContains(response, "Ольга Авторова")

    def test_logged_in_user_can_create_project(self):
        self.client.login(email="member@example.com", password="password123")

        response = self.client.post(
            reverse("projects:create"),
            {
                "name": "Новый проект",
                "description": "Нужна команда",
                "github_url": "https://github.com/example/new",
                "status": Project.STATUS_OPEN,
            },
        )
        project = Project.objects.get(name="Новый проект")

        self.assertRedirects(response, reverse("projects:detail", kwargs={"pk": project.pk}))
        self.assertEqual(project.owner, self.member)
        self.assertTrue(project.participants.filter(pk=self.member.pk).exists())

    def test_user_can_toggle_participation_in_foreign_project(self):
        self.client.login(email="member@example.com", password="password123")

        join_response = self.client.post(
            reverse("projects:toggle_participate", kwargs={"pk": self.project.pk}),
        )
        self.assertEqual(join_response.json(), {"status": "ok", "participant": True})
        self.assertTrue(self.project.participants.filter(pk=self.member.pk).exists())

        leave_response = self.client.post(
            reverse("projects:toggle_participate", kwargs={"pk": self.project.pk}),
        )
        self.assertEqual(leave_response.json(), {"status": "ok", "participant": False})
        self.assertFalse(self.project.participants.filter(pk=self.member.pk).exists())

    def test_owner_can_complete_project(self):
        self.client.login(email="owner@example.com", password="password123")

        response = self.client.post(
            reverse("projects:complete", kwargs={"pk": self.project.pk}),
        )
        self.project.refresh_from_db()

        self.assertEqual(response.json()["project_status"], Project.STATUS_CLOSED)
        self.assertEqual(self.project.status, Project.STATUS_CLOSED)

    def test_guest_is_redirected_from_project_create(self):
        response = self.client.get(reverse("projects:create"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("users:login"), response["Location"])

    def test_seed_demo_data_creates_review_dataset(self):
        call_command("seed_demo_data", stdout=StringIO())

        demo_users = User.objects.filter(
            email__in=["anna@example.com", "ivan@example.com", "maria@example.com"]
        )
        self.assertEqual(demo_users.count(), 3)
        self.assertGreaterEqual(Project.objects.filter(owner__in=demo_users).count(), 3)


def tearDownModule():
    shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
