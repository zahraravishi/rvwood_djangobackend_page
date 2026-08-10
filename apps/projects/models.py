from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.catalog.models import Product
from apps.core.enums import PublicationStatus
from apps.core.models import TimeStampedModel


class Project(TimeStampedModel):
    title = models.CharField(max_length=200)
    slug = models.CharField(max_length=220, unique=True)
    short_description = models.TextField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    project_type = models.CharField(max_length=120, null=True, blank=True)
    execution_location = models.CharField(max_length=160, null=True, blank=True)
    execution_date = models.DateField(null=True, blank=True)
    area_square_meters = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dimensions = models.CharField(max_length=255, null=True, blank=True)
    materials = models.JSONField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=PublicationStatus.choices, default=PublicationStatus.DRAFT)
    published_at = models.DateTimeField(null=True, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    seo_title = models.CharField(max_length=70, null=True, blank=True)
    seo_description = models.CharField(max_length=170, null=True, blank=True)
    products = models.ManyToManyField(Product, through="ProductProject", related_name="projects")  # type: ignore[var-annotated]

    class Meta(TimeStampedModel.Meta):
        db_table = "projects"

    def __str__(self) -> str:
        return self.title


class ProjectImage(TimeStampedModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    path = models.CharField(max_length=255)
    alt_text = models.CharField(max_length=255, null=True, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_primary = models.BooleanField(default=False)

    class Meta(TimeStampedModel.Meta):
        db_table = "project_images"
        ordering = ("sort_order", "id")
        constraints = [
            models.UniqueConstraint(
                fields=("project", "path"),
                name="project_images_project_id_path_unique",
            ),
            models.UniqueConstraint(
                fields=("project",),
                condition=Q(is_primary=True),
                name="project_images_one_primary",
            ),
        ]

    def __str__(self) -> str:
        return self.path


class ProductProject(models.Model):
    pk = models.CompositePrimaryKey("product_id", "project_id")
    product = models.ForeignKey(Product, db_column="product_id", on_delete=models.CASCADE)
    project = models.ForeignKey(Project, db_column="project_id", on_delete=models.CASCADE)

    class Meta:
        managed = settings.LEGACY_SCHEMA_MANAGED
        db_table = "product_project"
