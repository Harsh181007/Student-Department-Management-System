# Student & Department Management System

## 1. Project Title & Overview

The **Student & Department Management System** is a web application for managing academic departments and their students. It uses a decoupled architecture with:

- A Django REST Framework (DRF) API backend at `http://127.0.0.1:8000`
- A MySQL database named `student_management_db`
- A separate Django Template web client at `http://127.0.0.1:8001`

The browser-based client makes HTTP requests to the backend API. Run both Django development servers to use the complete application.

## 2. Repository Structure

```text
.
├── backend/
│   ├── StudentManagementProject/  # Backend Django project and settings
│   ├── departments/               # Department API, model, and migrations
│   ├── students/                  # Student API, model, and migrations
│   └── manage.py
├── client/
│   ├── StudentManagementClient/   # Client Django project and settings
│   ├── portal/                    # Template-rendering views and routes
│   ├── static/                    # CSS and API client JavaScript
│   ├── templates/                 # Django HTML templates
│   └── manage.py
├── postman/                       # Postman-related screenshots
├── screenshots/                   # Application and API screenshots
├── .gitignore
└── README.md
```

## 3. Tech Stack

- **Python**
- **Django** — backend API and web client
- **Django REST Framework** — REST API and serialization
- **MySQL** — relational database
- **django-cors-headers** — cross-origin requests from the client
- **python-dotenv** — backend environment configuration
- **requests** — HTTP requests from Python tooling
- **HTML5 / CSS3** — client interface
- **Postman** — API testing

## 4. Key Features & Business Rules

- **Dashboard summary:** Shows live KPI counts for departments and students, including status breakdowns and a per-department student count.
- **Department management:** Create, view, update, and delete departments. Filter by active state with `?is_active=true` or `?is_active=false`.
- **Protected department deletion:** A department that still has assigned students cannot be deleted. The API responds with **HTTP 400 Bad Request** and a detail message; reassign or remove its students first.
- **Student management:** Create, view, update, and delete student records. Server-side validation only allows registration under an **Active** department. Transfers to inactive departments are also rejected.

## 5. Local Setup & Execution Guide

### Prerequisites

- Python installed and available on your `PATH`
- A running MySQL server and a database user with permission to create/use the application database

### Create and activate a virtual environment

Run these commands from the repository root.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents activation, you can invoke the environment's Python directly as `.\.venv\Scripts\python.exe`.

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the packages used by the projects:

```bash
python -m pip install Django djangorestframework mysqlclient django-cors-headers python-dotenv requests
```

`mysqlclient` supplies Django's MySQL database driver. Install any operating-system prerequisites required to build it for your platform.

### Create the MySQL database

Connect to MySQL with an account that can create databases, then run:

```sql
CREATE DATABASE student_management_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
```

### Configure the backend

Create `backend/.env` (this file is ignored by Git) and set the database connection values and allowed client origins:

```dotenv
DB_NAME=student_management_db
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_HOST=127.0.0.1
DB_PORT=3306
CORS_ALLOWED_ORIGINS=http://127.0.0.1:8001,http://localhost:8001
```

Replace the username and password with the credentials for your local MySQL account. Keep this file local; do not commit real credentials.

### Run the backend API

From the repository root, with the virtual environment activated:

```bash
python backend/manage.py migrate
python backend/manage.py runserver 127.0.0.1:8000
```

The API will be available at `http://127.0.0.1:8000/api/`.

### Run the web client

Open a second terminal, activate the same virtual environment, and run from the repository root:

```bash
python client/manage.py runserver 127.0.0.1:8001
```

Open the application at `http://127.0.0.1:8001`. The client defaults to the API base URL `http://127.0.0.1:8000/api`; set `API_BASE_URL` in the client process environment if your backend uses a different address.

## 6. REST API Endpoints Table

All endpoints are prefixed with `http://127.0.0.1:8000`.

| Endpoint | Methods | Description |
|---|---|---|
| `/api/dashboard/summary/` | `GET` | Returns dashboard department and student counts, status totals, and department breakdown. |
| `/api/departments/` | `GET`, `POST` | Lists departments or creates one. Supports `?is_active=true` and `?is_active=false` filtering. |
| `/api/departments/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieves, updates, or deletes one department. Deletion returns HTTP 400 if students are still assigned. |
| `/api/students/` | `GET`, `POST` | Lists students or creates one. New registrations must reference an active department. |
| `/api/students/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieves, updates, or deletes one student. |

Use JSON request bodies for create and update operations. For example, DRF accepts `department` as the related department's ID in a student request.

## 7. Git Branch Workflow

- **`development`** is the working branch for active implementation and testing. Build features and verify changes here before release.
- **`main`** is reserved for the final, verified release. Merge changes from `development` only after implementation and testing are complete.

Keep `main` in a releasable state and use `development` for ongoing work.