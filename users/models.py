from io import BytesIO

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.files.base import ContentFile
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from team_finder.constants import (
    AVATAR_DEFAULT_LETTER,
    AVATAR_FONT_SIZE,
    AVATAR_IMAGE_SIZE,
    AVATAR_PALETTE,
    AVATAR_TEXT_COLOR,
    SKILL_NAME_MAX_LENGTH,
    USER_ABOUT_MAX_LENGTH,
    USER_NAME_MAX_LENGTH,
    USER_PHONE_MAX_LENGTH,
    USER_SURNAME_MAX_LENGTH,
)
from .managers import UserManager


class Skill(models.Model):
    name = models.CharField(max_length=SKILL_NAME_MAX_LENGTH)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(Lower("name"), name="unique_skill_name_ci"),
        ]

    def __str__(self):
        return self.name


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=USER_NAME_MAX_LENGTH)
    surname = models.CharField(max_length=USER_SURNAME_MAX_LENGTH)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    phone = models.CharField(max_length=USER_PHONE_MAX_LENGTH, blank=True)
    github_url = models.URLField(blank=True)
    about = models.TextField(max_length=USER_ABOUT_MAX_LENGTH, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    skills = models.ManyToManyField(Skill, related_name="users", blank=True)
    favorites = models.ManyToManyField(
        "projects.Project",
        related_name="interested_users",
        blank=True,
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]

    class Meta:
        ordering = ["-date_joined", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["phone"],
                condition=~Q(phone=""),
                name="unique_non_blank_phone",
            ),
        ]

    def __str__(self):
        return f"{self.full_name} <{self.email}>"

    @property
    def full_name(self):
        return f"{self.name} {self.surname}".strip()

    def save(self, *args, **kwargs):
        if not self.avatar:
            self.avatar.save(self._avatar_filename(), self._build_avatar(), save=False)
        super().save(*args, **kwargs)

    def _avatar_filename(self):
        local_part = self.email.split("@", 1)[0] if self.email else "user"
        return f"{local_part}-avatar.png"

    def _build_avatar(self):
        seed = sum(ord(char) for char in (self.email or self.name))
        background = AVATAR_PALETTE[seed % len(AVATAR_PALETTE)]
        letter = (self.name[:1] or self.email[:1] or AVATAR_DEFAULT_LETTER).upper()

        image = Image.new("RGB", (AVATAR_IMAGE_SIZE, AVATAR_IMAGE_SIZE), background)
        draw = ImageDraw.Draw(image)
        try:
            font = ImageFont.truetype("Arial.ttf", AVATAR_FONT_SIZE)
        except OSError:
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), letter, font=font)
        x = (AVATAR_IMAGE_SIZE - (bbox[2] - bbox[0])) / 2 - bbox[0]
        y = (AVATAR_IMAGE_SIZE - (bbox[3] - bbox[1])) / 2 - bbox[1]
        draw.text((x, y), letter, fill=AVATAR_TEXT_COLOR, font=font)

        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return ContentFile(buffer.getvalue())
