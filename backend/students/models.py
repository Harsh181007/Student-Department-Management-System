from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.db.models import Q

from departments.models import Department


ten_digit_phone_validator = RegexValidator(
    regex=r"^\d{10}$",
    message="Phone number must be exactly 10 digits.",
)


class Student(models.Model):
    class Gender(models.TextChoices):
        MALE = "Male", "Male"
        FEMALE = "Female", "Female"
        OTHER = "Other", "Other"

    class Status(models.TextChoices):
        ACTIVE = "Active", "Active"
        INACTIVE = "Inactive", "Inactive"
        GRADUATED = "Graduated", "Graduated"

    roll_number = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(
        max_length=10,
        validators=[ten_digit_phone_validator],
    )
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=Gender.choices)
    address = models.TextField()
    admission_date = models.DateField()
    course_name = models.CharField(max_length=100)
    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
    )
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="students",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["roll_number"]
        constraints = [
            models.CheckConstraint(
                condition=Q(phone_number__regex=r"^[0-9]{10}$"),
                name="student_phone_10_digits",
            ),
            models.CheckConstraint(
                condition=Q(percentage__gte=0) & Q(percentage__lte=100),
                name="student_percentage_0_to_100",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.roll_number is not None:
            self.roll_number = self.roll_number.strip().upper()
        if self.first_name is not None:
            self.first_name = self.first_name.strip()
        if self.last_name is not None:
            self.last_name = self.last_name.strip()
        if self.email is not None:
            self.email = self.email.strip().lower()
        if self.phone_number is not None:
            self.phone_number = self.phone_number.strip()
        if self.address is not None:
            self.address = self.address.strip()
        if self.course_name is not None:
            self.course_name = self.course_name.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.roll_number} - {self.first_name} {self.last_name}"
