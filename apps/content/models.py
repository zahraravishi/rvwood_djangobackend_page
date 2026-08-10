from django.db import models

from apps.core.enums import PublicationStatus
from apps.core.models import TimeStampedModel


class BlogPost(TimeStampedModel):
    title = models.CharField(max_length=220)
    slug = models.CharField(max_length=240, unique=True)
    excerpt = models.TextField(null=True, blank=True)
    content = models.TextField()
    featured_image = models.CharField(max_length=255, null=True, blank=True)
    status = models.CharField(max_length=20, choices=PublicationStatus.choices, default=PublicationStatus.DRAFT)
    published_at = models.DateTimeField(null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    seo_title = models.CharField(max_length=70, null=True, blank=True)
    seo_description = models.CharField(max_length=170, null=True, blank=True)

    class Meta(TimeStampedModel.Meta):
        db_table = "blog_posts"

    def __str__(self) -> str:
        return self.title
