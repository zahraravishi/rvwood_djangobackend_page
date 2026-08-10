from django.db import models


class PublicationStatus(models.TextChoices):
    DRAFT = "draft"
    PUBLISHED = "published"
