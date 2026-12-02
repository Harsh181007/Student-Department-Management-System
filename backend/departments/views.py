from django.db.models import Count, Q
from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from students.serializers import StudentSerializer
from .models import Department
from .serializers import DepartmentSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    serializer_class = DepartmentSerializer

    def get_queryset(self):
        queryset = Department.objects.annotate(student_count=Count("students"))

        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(department_name__icontains=search)
                | Q(department_code__icontains=search)
            )

        is_active = self.request.query_params.get("is_active")
        if is_active is not None:
            normalized = is_active.strip().lower()
            if normalized in ("true", "1", "yes"):
                queryset = queryset.filter(is_active=True)
            elif normalized in ("false", "0", "no"):
                queryset = queryset.filter(is_active=False)

        return queryset.order_by("department_name")

    def destroy(self, request, *args, **kwargs):
        department = self.get_object()
        try:
            self.perform_destroy(department)
        except ProtectedError:
            return Response(
                {
                    "detail": (
                        "Cannot delete this department because students are "
                        "currently assigned to it."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get"], url_path="students")
    def students(self, request, pk=None):
        department = self.get_object()
        students_qs = department.students.select_related("department").order_by(
            "roll_number"
        )
        serializer = StudentSerializer(students_qs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
