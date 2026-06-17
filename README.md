# Cyber Security MOOC Project 1

This repository contains my first project for the **Cyber Security MOOC** by the University of Helsinki.

The purpose of this project is to demonstrate common web application security flaws in a small Django application. The vulnerable code is intentionally left in place, while the safer solution is shown directly next to it as commented-out code.

This makes the project useful for learning because each flaw can be seen together with its possible fix.

## Project idea

The application is a simple private notes app.

Users can:

* Log in
* View a list of notes
* Open individual notes
* Add new notes
* Store notes connected to a user account

The main goal is not to build a production-ready notes app. Instead, the goal is to show how typical security mistakes can appear in real code and how they can be fixed.

## Technologies used

* Python
* Django
* SQLite
* Django authentication system
* Django templates
* HTML
* CSS
* OWASP Top 10 security concepts

## Application structure

```text
Cyber-Security-MOOC-Project-1-/
├── app/
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   └── templates/
├── config/
│   ├── settings.py
│   └── urls.py
├── manage.py
└── README.md
```

## Main features

### Login page

The application starts with a custom login page.

The login view intentionally demonstrates an insecure SQL query that can be abused with SQL injection.

The safer Django authentication-based solution is included as commented-out code next to the insecure implementation.

### Secret notes page

After logging in, the user can access a page that lists notes.

The notes are stored in the database and connected to Django users.

### Single note view

Each note can be opened on its own page.

This view intentionally demonstrates:

* Missing access control
* Unsafe rendering of note content
* Cross-site scripting risk

The safer versions are shown as commented-out fixes next to the insecure code.

### Add note page

Logged-in users can create new notes.

Each created note is saved with the currently logged-in user as the owner.

## Security flaws demonstrated

This project demonstrates five security flaws based on the OWASP Top 10 categories.

## Flaw 1: Injection

Category:

```text
A1:2017 Injection
```

The login view builds an SQL query by directly inserting user input into the query string.

Example of the vulnerable idea:

```python
query = f"SELECT * FROM auth_user WHERE username='{username}' AND password='{password}'"
```

Why this is insecure:

* User input is trusted directly.
* An attacker can manipulate the SQL query.
* Inputs such as `' OR 1=1 --` can bypass authentication logic.
* Passwords should not be checked through manually built raw SQL.

Fix shown in the code:

```python
user = authenticate(request, username=username, password=password)
```

The secure approach uses Django's built-in authentication system instead of manually building SQL queries.

## Flaw 2: Broken Access Control

Category:

```text
A5:2017 Broken Access Control
```

The single note view intentionally allows access to any note by ID.

Vulnerable behavior:

```python
access = True
```

Why this is insecure:

* A logged-in user can access notes that belong to another user.
* Changing the note ID in the URL may expose private information.
* The application does not verify ownership before showing the note.

Fix shown in the code:

```python
access = note.owner == request.user
```

The secure version checks whether the currently logged-in user is the owner of the note. If not, the request should be rejected with a `403 Forbidden` response.

## Flaw 3: Cross-Site Scripting

Category:

```text
A7:2017 Cross-Site Scripting
```

The note content is rendered with `mark_safe`.

Vulnerable behavior:

```python
mark_safe(note.content)
```

Why this is insecure:

* User-provided note content can contain HTML or JavaScript.
* Malicious scripts may be executed in another user's browser.
* This can lead to stolen sessions, unwanted actions, or content manipulation.

Fix shown in the code:

```python
escape(note.content)
```

The secure version escapes user input before rendering it into the HTML response.

## Flaw 4: Security Misconfiguration

Category:

```text
A6:2017 Security Misconfiguration
```

The Django settings intentionally use insecure development settings.

Vulnerable configuration:

```python
DEBUG = True
ALLOWED_HOSTS = []
```

Why this is insecure:

* Debug mode can expose internal error pages and sensitive information.
* Empty or incorrect host configuration is not suitable for production.
* Production settings should be stricter than development settings.

Fix shown in the code:

```python
DEBUG = False
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']
```

In a real deployment, the allowed hosts should include the actual production domain.

## Flaw 5: Broken Authentication

Category:

```text
A2:2017 Broken Authentication
```

The login view tracks failed login attempts but does not actively block the user after too many failed attempts.

Vulnerable behavior:

```python
request.session["login_attempts"] = login_attempts + 1
```

Why this is insecure:

* Attackers can keep trying passwords.
* The application does not properly limit repeated login attempts.
* This makes brute-force attacks easier.

Fix shown in the code:

```python
if login_attempts >= 3:
    return HttpResponse("Account blocked. Too many wrong login tries!", status=403)
```

The secure version blocks login attempts after too many failures.

## Database model

The application contains a simple `Note` model.

A note contains:

* `owner`
* `content`
* `is_private`

The owner is connected to Django's built-in `User` model.

Example structure:

```python
class Note(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    is_private = models.BooleanField(default=True)
```

## Routes

The application contains the following main routes:

```text
/                  login page
/secret/           list of notes
/note/<note_id>/   single note view
/add/              add new note
/admin/            Django admin
```

## Running the project locally

### 1. Clone the repository

```bash
git clone https://github.com/FeFe488/Cyber-Security-MOOC-Project-1-.git
cd Cyber-Security-MOOC-Project-1-
```

### 2. Create and activate a virtual environment

On Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

On macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Django

```bash
pip install django
```

If the project later includes a `requirements.txt`, install dependencies with:

```bash
pip install -r requirements.txt
```

### 4. Run migrations

```bash
python manage.py migrate
```

### 5. Create a superuser

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

The app should then be available at:

```text
http://127.0.0.1:8000/
```

## How to test the security flaws

This project is intentionally vulnerable. Test it only locally.

### SQL Injection

Try logging in with manipulated input such as:

```text
' OR 1=1 --
```

The purpose is to show why raw SQL with direct user input is dangerous.

### Broken Access Control

Log in as one user and try to access a note belonging to another user by changing the note ID in the URL:

```text
/note/1/
/note/2/
/note/3/
```

The vulnerable version allows access because ownership is not checked.

### Cross-Site Scripting

Create a note containing HTML or JavaScript-like content and open the note page.

The vulnerable version uses unsafe rendering, while the fixed version escapes the content.

### Security Misconfiguration

The settings file intentionally contains development settings such as:

```python
DEBUG = True
```

The fixed version shows how this should be changed for safer configuration.

### Broken Authentication

Try multiple failed logins.

The vulnerable version counts failed attempts but does not properly block the user. The fixed version shows how to stop repeated attempts after a limit.

## Important warning

This project intentionally contains insecure code.

Do not deploy this application as-is.

The insecure parts are included only for educational purposes. The goal is to understand the vulnerabilities and compare them with the safer commented-out solutions.

## Educational purpose

This project demonstrates how security flaws can appear in everyday web application code.

It focuses on:

* Understanding the vulnerability
* Seeing the insecure implementation
* Comparing it with a safer fix
* Learning why frameworks like Django provide built-in security tools

## Course

Cyber Security MOOC
University of Helsinki

Course website:

https://cybersecuritybase.mooc.fi/

## Repository

https://github.com/FeFe488/Cyber-Security-MOOC-Project-1

## Author

Helge Schulz
