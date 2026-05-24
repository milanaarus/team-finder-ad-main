import json
import shutil
import tempfile

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Skill, User


TEMP_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class UserViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="anna@example.com",
            password="password123",
            name="Анна",
            surname="Смирнова",
            phone="+79000000001",
        )
        self.other_user = User.objects.create_user(
            email="ivan@example.com",
            password="password123",
            name="Иван",
            surname="Петров",
            phone="+79000000002",
        )
        self.skill = Skill.objects.create(name="Python")
        self.user.skills.add(self.skill)

    def test_register_redirects_to_login(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "name": "Мария",
                "surname": "Иванова",
                "email": "maria@example.com",
                "password": "password123",
            },
        )

        self.assertRedirects(response, reverse("users:login"))
        self.assertTrue(User.objects.filter(email="maria@example.com").exists())

    def test_login_with_email(self):
        response = self.client.post(
            reverse("users:login"),
            {"email": "anna@example.com", "password": "password123"},
        )

        self.assertRedirects(response, reverse("projects:list"))

    def test_user_list_can_be_filtered_by_skill(self):
        response = self.client.get(reverse("users:list"), {"skill": "Python"})

        self.assertContains(response, "Анна")
        self.assertNotContains(response, "Иван")

    def test_owner_can_add_and_remove_skill_without_reload(self):
        self.client.login(email="anna@example.com", password="password123")

        add_response = self.client.post(
            reverse("users:add_skill", kwargs={"pk": self.user.pk}),
            data=json.dumps({"name": "Django"}),
            content_type="application/json",
        )
        data = add_response.json()

        self.assertEqual(add_response.status_code, 200)
        self.assertEqual(data["name"], "Django")
        self.assertTrue(self.user.skills.filter(name="Django").exists())

        remove_response = self.client.post(
            reverse(
                "users:remove_skill",
                kwargs={"pk": self.user.pk, "skill_pk": data["id"]},
            ),
        )

        self.assertEqual(remove_response.status_code, 200)
        self.assertFalse(self.user.skills.filter(name="Django").exists())

    def test_another_user_cannot_edit_profile_skills(self):
        self.client.login(email="ivan@example.com", password="password123")

        response = self.client.post(
            reverse("users:add_skill", kwargs={"pk": self.user.pk}),
            data=json.dumps({"name": "Django"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 403)


def tearDownModule():
    shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
