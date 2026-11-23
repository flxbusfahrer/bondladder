from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


class Institution(models.Model):
    """A financial institution that advertises its fixed-income offers."""

    name = models.CharField(max_length=200, unique=True)
    country = models.CharField(max_length=2, default="DE", help_text="ISO country code")
    deposit_insurance = models.CharField(
        max_length=200, blank=True, help_text="e.g. 'Entschädigungseinrichtung deutscher Banken, €100k'"
    )

    def __str__(self):
        return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        CONSUMER = "consumer", "Consumer"
        ADVERTISER = "advertiser", "Advertiser"
        STAFF = "staff", "Platform staff"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CONSUMER)
    institution = models.ForeignKey(
        Institution, null=True, blank=True, on_delete=models.PROTECT, related_name="users"
    )
    # Keys of the guided tours this user has finished or skipped (core/tour.py). db_default keeps the column
    # additive: the already deployed code can keep inserting users after the migration ran on the hosted database.
    tours_seen = models.JSONField(default=list, db_default=[], blank=True)

    def clean(self):
        super().clean()
        if self.role == self.Role.ADVERTISER and not self.institution_id:
            raise ValidationError({"institution": "Advertisers must belong to an institution."})

    @property
    def is_advertiser(self):
        return self.role == self.Role.ADVERTISER and self.institution_id is not None
