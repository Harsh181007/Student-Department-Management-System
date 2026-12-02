from django.db.models import Count, Q
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from departments.models import Department
from .models import Student
from .serializers import StudentSerializer


class StudentViewSet(viewsets.ModelViewSet):
    serializer_class = StudentSerializer

    def get_queryset(self):
        queryset = Student.objects.select_related("department").all()

        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(roll_number__icontains=search)
            )

        department_id = self.request.query_params.get("department", "").strip()
        if department_id:
            queryset = queryset.filter(department_id=department_id)

        student_status = self.request.query_params.get("status", "").strip()
        if student_status:
            queryset = queryset.filter(status__iexact=student_status)

        return queryset.order_by("roll_number")


class DashboardSummaryView(APIView):
    def get(self, request):
        departments_qs = Department.objects.annotate(
            student_count=Count("students")
        ).order_by("department_name")

        total_departments = departments_qs.count()
        active_departments = departments_qs.filter(is_active=True).count()
        inactive_departments = departments_qs.filter(is_active=False).count()

        students_qs = Student.objects.all()
        total_students = students_qs.count()
        active_students = students_qs.filter(status=Student.Status.ACTIVE).count()
        inactive_students = students_qs.filter(status=Student.Status.INACTIVE).count()
        graduated_students = students_qs.filter(status=Student.Status.GRADUATED).count()

        department_breakdown = [
            {
                "id": dept.id,
                "department_name": dept.department_name,
                "department_code": dept.department_code,
                "is_active": dept.is_active,
                "student_count": dept.student_count,
            }
            for dept in departments_qs
        ]

        return Response(
            {
                "total_departments": total_departments,
                "active_departments": active_departments,
                "inactive_departments": inactive_departments,
                "total_students": total_students,
                "active_students": active_students,
                "inactive_students": inactive_students,
                "graduated_students": graduated_students,
                "departments": department_breakdown,
            },
            status=status.HTTP_200_OK,
        )
