# GABTECH GPA & CGPA Calculator

A Python-powered academic performance tracking web application built
with Flask and JSON storage. It helps students organise semester
results, calculate GPA and CGPA using a five-point grading system, and
review performance through a dashboard.

> **Status:** Core application and local integration tests have been
> completed. GitHub setup and public deployment are still pending.

## Features

-   Student profile with full name and department; institution is
    optional.
-   Academic session and semester management.
-   Add, edit, and delete course records.
-   Automatic letter-grade, grade-point, and quality-point calculations.
-   Semester GPA and cumulative CGPA calculations.
-   Dashboard analytics and visual performance summaries.
-   JSON-based academic record storage.
-   Separate browser workspaces without student account registration.
-   Flask-WTF CSRF protection for submitted forms.
-   Input validation and controlled error handling.

## Five-Point Grading Scale

  Score     Grade     Grade point
  --------- ------- -------------
  70--100   A                   5
  60--69    B                   4
  50--59    C                   3
  45--49    D                   2
  40--44    E                   1
  0--39     F                   0

Maximum grade point: **5.0**.

## Calculation Method

`Quality Point = Course Credit Unit × Course Grade Point`

`GPA = Total Semester Quality Points ÷ Total Semester Credit Units`

`CGPA = Total Quality Points Across All Semesters ÷ Total Credit Units Across All Semesters`

CGPA is credit-unit weighted, not the simple average of semester GPAs.

## Technology

-   Python
-   Flask
-   Flask-WTF
-   HTML, CSS, JavaScript, and Jinja templates
-   JSON file storage
-   Python calculation and analytics modules

## Project Structure

``` text
gabtech-gpa-calculator/
├── calculations/
│   ├── __init__.py
│   ├── grade_calculator.py
│   ├── gpa_calculator.py
│   ├── cgpa_calculator.py
│   └── analytics_calculator.py
├── storage/
│   ├── __init__.py
│   ├── json_manager.py
│   └── workspaces/
│       └── backups/
├── templates/
│   ├── index.html
│   └── dashboard.html
├── static/
│   ├── css/style.css
│   └── js/main.js
├── config.py
├── app.py
├── requirements.txt
└── README.md
```

The exact tree may evolve during development.

## Requirements

-   Python 3.10 or later recommended
-   pip
-   A modern web browser

## Installation and Local Setup

### 1. Clone the repository

``` bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
```

Replace the placeholder with the repository URL after creating it.

### 2. Create and activate a virtual environment

**Windows PowerShell:**

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

``` bat
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**

``` bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

``` bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Set the Flask secret key

The application requires `SECRET_KEY` in the environment. Never commit a
real secret key to GitHub.

**PowerShell:**

``` powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:COOKIE_SECURE = "False"
```

**Command Prompt:**

``` bat
set SECRET_KEY=replace-with-a-long-random-secret
set COOKIE_SECURE=False
```

**macOS/Linux:**

``` bash
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export COOKIE_SECURE=False
```

For an HTTPS production deployment, set `COOKIE_SECURE=True`.

### 5. Prepare storage directories

Ensure the following directories exist:

``` text
storage/
└── workspaces/
    └── backups/
```

The hosting environment must preserve these files across application
restarts and redeployments.

### 6. Run the application

``` bash
python app.py
```

Open `http://127.0.0.1:5000/` in your browser. Stop the server with
`Ctrl + C`.

## Workspace and Data Notes

-   Each browser session receives a random workspace identifier stored
    in Flask's signed session cookie.
-   The identifier is used to keep browser workspaces separate.
-   This is **not** an authentication or student-account system.
-   Clearing browser cookies, losing the session cookie, or changing
    browsers/devices can make a workspace difficult to recover.
-   Anyone who obtains a valid session cookie may be able to access its
    workspace.
-   JSON records and backups are stored on the server. The hosting
    provider must offer persistent storage.
-   Server-side backups are not a substitute for independent exports or
    off-site backups.

## Security and Deployment

-   Keep `SECRET_KEY` private and configure it through environment
    variables.
-   Use HTTPS in production and enable `COOKIE_SECURE=True`.
-   Do not commit `.env` files, secret keys, student records, workspace
    JSON files, or backups.
-   Use a production WSGI server for deployment; Flask's built-in server
    is for local development.
-   Confirm persistent filesystem support before deploying this
    JSON-based version.

## Current Limitations

-   No student login or password-based account system.
-   Browser-based workspaces are not portable student accounts.
-   JSON files are used instead of a database server.
-   Free hosting plans may impose storage, CPU, usage, and expiry
    restrictions.

## Contributing

This is an academic project. Suggestions and improvements are welcome.
Do not submit real student records, credentials, or private workspace
files in issues or pull requests.

## License

A license has not yet been selected. All rights remain with the project
owner unless a license is added.
