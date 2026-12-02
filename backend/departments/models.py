from django.core.validators import RegexValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


ten_digit_phone_validator = RegexValidator(
    regex=r"^\d{10}$",
    message="Contact number must be exactly 10 digits.",
)


class Department(models.Model):
    department_name = models.CharField(max_length=100, unique=True)
    department_code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True, default="")
    hod_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    contact_number = models.CharField(
        max_length=10,
        validators=[ten_digit_phone_validator],
    )
    established_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["department_name"]
        constraints = [
            models.CheckConstraint(
                condition=Q(contact_number__regex=r"^[0-9]{10}$"),
                name="dept_contact_10_digits",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.department_name is not None:
            self.department_name = self.department_name.strip()
        if self.department_code is not None:
            self.department_code = self.department_code.strip().upper()
        if self.hod_name is not None:
            self.hod_name = self.hod_name.strip()
        if self.email is not None:
            self.email = self.email.strip().lower()
        if self.contact_number is not None:
            self.contact_number = self.contact_number.strip()
        if self.description is not None:
            self.description = self.description.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.department_code} - {self.department_name}"
