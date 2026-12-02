from datetime import date
from django.utils import timezone
from rest_framework import serializers

from departments.models import Department
from .models import Student


def _calculate_age(dob: date, today: date) -> int:
    return today.year - dob.year - (
        (today.month, today.day) < (dob.month, dob.day)
    )


class StudentSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(
        source="department.department_name",
        read_only=True,
    )
    department_code = serializers.CharField(
        source="department.department_code",
        read_only=True,
    )
    department_is_active = serializers.BooleanField(
        source="department.is_active",
        read_only=True,
    )

    class Meta:
        model = Student
        fields = [
            "id",
            "roll_number",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "date_of_birth",
            "gender",
            "address",
            "admission_date",
            "course_name",
            "percentage",
            "status",
            "department",
            "department_name",
            "department_code",
            "department_is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "department_name",
            "department_code",
            "department_is_active",
            "created_at",
            "updated_at",
        ]

    def validate_roll_number(self, value):
        cleaned = value.strip().upper()
        if not cleaned:
            raise serializers.ValidationError("Roll number is required.")
        qs = Student.objects.filter(roll_number__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A student with this roll number already exists.")
        return cleaned

    def validate_first_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("First name is required.")
        return cleaned

    def validate_last_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Last name is required.")
        return cleaned

    def validate_email(self, value):
        cleaned = value.strip().lower()
        qs = Student.objects.filter(email__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A student with this email already exists.")
        return cleaned

    def validate_phone_number(self, value):
        cleaned = value.strip()
        if not cleaned.isdigit() or len(cleaned) != 10:
            raise serializers.ValidationError("Phone number must be exactly 10 digits.")
        return cleaned

    def validate_date_of_birth(self, value):
        today = timezone.localdate()
        if value > today:
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        if _calculate_age(value, today) < 16:
            raise serializers.ValidationError("Student must be at least 16 years old.")
        return value

    def validate_admission_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Admission date cannot be in the future.")
        return value

    def validate_course_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Course name is required.")
        return cleaned

    def validate_address(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Address is required.")
        return cleaned

    def validate_percentage(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError("Percentage must be between 0 and 100 inclusive.")
        return value

    def validate_department(self, department: Department):
        if self.instance is None:
            if not department.is_active:
                raise serializers.ValidationError(
                    "Cannot assign a new student to an inactive department."
                )
        elif department.pk != self.instance.department_id:
            if not department.is_active:
                raise serializers.ValidationError(
                    "Students can only be transferred to an active department."
                )
        return department
