# 🎓 EduNexus — College Student Portal

A full-stack College Student Portal with Python/Flask backend, SQLite database,
session-based authentication, and Binary Search for efficient student retrieval.

---

## 🚀 Quick Start

### 1. Install Python (3.9+)

Make sure Python is installed:
```bash
python --version
```

### 2. Install Dependencies

```bash
cd college_portal
pip install -r requirements.txt
```

### 3. Run the App

```bash
python app.py
```

The app will:
- Initialize the SQLite database (`college_portal.db`)
- Seed the admin account and 8 demo students (including Rahul Sharma)
- Start the server at http://localhost:5000

### 4. Open in Browser

Visit: **http://localhost:5000**

---

## 🔐 Login Credentials

| Field    | Value     |
|----------|-----------|
| Username | admin     |
| Password | admin123  |

---

## 📁 Project Structure

```
college_portal/
├── app.py               ← Flask backend (routes, DB models, Binary Search)
├── requirements.txt     ← Python dependencies
├── README.md
├── college_portal.db    ← SQLite database (auto-created on first run)
└── templates/
    ├── index.html       ← Login page
    └── dashboard.html   ← Main portal (Dashboard, Students, Add, Search)
```

---

## 🧠 Binary Search Implementation

Located in `app.py`, two functions:

### `binary_search_by_name(students, target)`
1. Sort student list alphabetically by name
2. Use binary search to find `first_pos` where `name.startswith(target)`
3. Expand left/right to collect all matching students
- **Complexity**: O(n log n) sort + O(log n) search

### `binary_search_by_sgpa(students, target_sgpa, tolerance=0.5)`
1. Sort student list by SGPA
2. Binary search for the left boundary (target - tolerance)
3. Linearly collect all students in `[target - 0.5, target + 0.5]`
- **Complexity**: O(n log n) sort + O(log n) search

---

## 🔌 API Endpoints

| Method | Endpoint                         | Description                  |
|--------|----------------------------------|------------------------------|
| POST   | /api/login                       | Authenticate admin           |
| POST   | /api/logout                      | End session                  |
| GET    | /api/me                          | Get current admin info       |
| GET    | /api/students                    | Fetch all students           |
| POST   | /api/students                    | Add a new student            |
| DELETE | /api/students/<id>               | Remove a student             |
| GET    | /api/students/search?name=xyz    | Binary search by name        |
| GET    | /api/students/search?sgpa=8.5   | Binary search by SGPA        |
| GET    | /api/dashboard/stats             | Summary statistics           |

---

## 🎨 UI Features

- **Login Page**: Animated dark theme with stats panel
- **Dashboard**: Welcome message, stat cards (total students, avg SGPA, courses, top student)
- **Student Directory**: Table with pagination, inline filter, SGPA progress bars
- **Add Student**: Validated form with course dropdown
- **Binary Search**: Visual explainer + search by name or SGPA

---

## 🛡 Security

- Passwords hashed with `werkzeug.security` (PBKDF2-SHA256)
- Session-based auth with Flask sessions
- All student API routes protected with `@login_required` decorator
- Input validation on both frontend and backend

---

## 👨‍🎓 Pre-loaded Demo Students

| Name          | Course     | Adm  | Pass | SGPA |
|---------------|------------|------|------|------|
| Rahul Sharma  | B.Tech CSE | 2022 | 2026 | 8.5  |
| Priya Patel   | B.Tech ECE | 2021 | 2025 | 9.1  |
| Arjun Mehta   | B.Tech ME  | 2023 | 2027 | 7.8  |
| Sneha Verma   | BCA        | 2022 | 2025 | 8.2  |
| Kiran Rao     | MBA        | 2023 | 2025 | 7.5  |
| Amit Singh    | B.Tech CSE | 2021 | 2025 | 9.4  |
| Divya Nair    | B.Sc Math  | 2022 | 2025 | 8.7  |
| Rohan Gupta   | B.Tech IT  | 2023 | 2027 | 6.9  |
