from django.conf import settings
from django.shortcuts import render


def _context(active_page, page_title, extra=None):
    data = {
        "active_page": active_page,
        "page_title": page_title,
        "api_base_url": settings.API_BASE_URL,
    }
    if extra:
        data.update(extra)
    return data


def dashboard_view(request):
    return render(
        request,
        "portal/dashboard.html",
        _context("dashboard", "Dashboard"),
    )


def department_list_view(request):
    return render(
        request,
        "portal/departments_list.html",
        _context("departments", "Departments"),
    )


def department_form_view(request, dept_id=None):
    is_edit = dept_id is not None
    return render(
        request,
        "portal/department_form.html",
        _context(
            "departments",
            "Edit Department" if is_edit else "Add Department",
            {"dept_id": dept_id, "is_edit": is_edit},
        ),
    )


def student_list_view(request):
    return render(
        request,
        "portal/students_list.html",
        _context("students", "Students"),
    )


def student_register_view(request):
    return render(
        request,
        "portal/student_register.html",
        _context("students", "Register Student"),
    )


def student_profile_view(request, student_id):
    return render(
        request,
        "portal/student_profile.html",
        _context("students", "Student Profile & Edit", {"student_id": student_id}),
    )
