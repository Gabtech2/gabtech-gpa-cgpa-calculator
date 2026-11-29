
# app.py
import os
# Used to generate unpredictable workspace identifiers.
import uuid
from datetime import timedelta

# Flask session stores the signed workspace identifier.
from flask import session, g

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_wtf.csrf import CSRFProtect, CSRFError

from storage.json_manager import (
    load_data,
    create_profile,
    update_profile,
    add_semester,
    add_course,
    update_course,
    delete_course,
    get_cgpa,
    get_workspace_paths
)

from calculations.analytics_calculator import generate_analytics

# ---------------------------------------------------------
# APPLICATION INITIALIZATION
# ---------------------------------------------------------

# Create the Flask application.
app = Flask(__name__)

# Retrieve the secret key from the environment.
# Never store the production secret directly in this file.
secret_key = os.environ.get("SECRET_KEY")

# Stop the application if the secret key is missing.
if not secret_key:
    raise RuntimeError(
        "SECRET_KEY is missing. Configure it before starting Flask."
    )

# Configure Flask security settings.
app.config.update(
    SECRET_KEY=secret_key,

    # Prevent JavaScript from accessing the session cookie.
    SESSION_COOKIE_HTTPONLY=True,

    # Restrict cross-site cookie transmission.
    SESSION_COOKIE_SAMESITE="Lax",

    # Enable secure cookies when HTTPS deployment is configured.
    SESSION_COOKIE_SECURE=(
        os.environ.get("COOKIE_SECURE", "False").lower() == "true"
    ),

    # Limit the maximum size of incoming requests to 1 MB.
    MAX_CONTENT_LENGTH=1 * 1024 * 1024,

    # Keep the browser workspace session for one year.
    # Flask expects a timedelta object here, not a plain integer.
    PERMANENT_SESSION_LIFETIME=timedelta(days=365)
)

# Enable CSRF protection for submitted forms.
csrf = CSRFProtect(app)


# ---------------------------------------------------------
# INDIVIDUAL STUDENT WORKSPACE MANAGEMENT
# ---------------------------------------------------------

@app.before_request
def initialize_student_workspace():
    """
    Give each browser its own workspace.

    The workspace identifier is stored in Flask's signed
    session cookie, so visitors cannot simply change the
    identifier to access another workspace.

    This does not replace account authentication.
    """

    # Read the workspace ID from this browser's signed session cookie.
    workspace_id = session.get("workspace_id")

    # Validate an existing ID before using it to build filesystem paths.
    try:
        get_workspace_paths(workspace_id)
    except ValueError:
        # Generate a fresh, unpredictable ID if none exists or it is invalid.
        workspace_id = uuid.uuid4().hex
        session["workspace_id"] = workspace_id

    # Make the validated workspace ID available to every route.
    g.workspace_id = workspace_id

    # Keep the browser workspace persistent.
    session.permanent = True


# -----------------------------
# HOME PAGE
# -----------------------------

@app.route("/")
def home():

    return render_template("index.html")

# -----------------------------
# STUDENT DASHBOARD
# -----------------------------

@app.route("/dashboard")
def dashboard():
    data = load_data(g.workspace_id)

    cgpa_result = get_cgpa(data)

    analytics = generate_analytics(
        data["academic_records"]
    )

    return render_template(
        "dashboard.html",
        student=data["student_profile"],
        records=data["academic_records"],
        cgpa=cgpa_result,
        analytics=analytics
    )
# -----------------------------
# CREATE STUDENT PROFILE
# -----------------------------

@app.route("/profile/create", methods=["POST"])
def profile_create():

    data = load_data(g.workspace_id)

    try:

        profile = {
            "full_name": request.form.get("full_name", ""),
            "department": request.form.get("department", ""),
            "institution": request.form.get("institution", "")
        }

        create_profile(data, profile, g.workspace_id)

        flash("Student profile created successfully!", "success")

    except ValueError as error:

        flash(str(error), "error")

    return redirect(url_for("dashboard"))

# -----------------------------
# UPDATE STUDENT PROFILE
# -----------------------------

@app.route("/profile/update", methods=["POST"])
def profile_update():

    data = load_data(g.workspace_id)

    try:

        profile = {
            "full_name": request.form.get("full_name", ""),
            "department": request.form.get("department", ""),
            "institution": request.form.get("institution", "")
        }

        update_profile(data, profile, g.workspace_id)

        flash("Profile updated successfully!", "success")

    except ValueError as error:

        flash(str(error), "error")

    return redirect(url_for("dashboard"))

# -----------------------------
# ADD SEMESTER
# -----------------------------

@app.route("/semester/add", methods=["POST"])
def semester_add():

    data = load_data(g.workspace_id)

    try:

        academic_session = request.form.get("session", "")
        semester = request.form.get("semester", "")

        add_semester(data, academic_session, semester, g.workspace_id)

        flash("Semester added successfully!", "success")

    except ValueError as error:

        flash(str(error), "error")

    return redirect(url_for("dashboard"))

# -----------------------------
# ADD COURSE
# -----------------------------

@app.route("/course/add", methods=["POST"])
def course_add():

    data = load_data(g.workspace_id)

    try:

        add_course(
            data,
            request.form.get("session", ""),
            request.form.get("semester", ""),
            request.form.get("course_code", ""),
            request.form.get("course_title", ""),
            int(request.form.get("credit_unit", "")),
            float(request.form.get("score", "")),
            g.workspace_id
        )

        flash("Course added successfully!", "success")

    except (ValueError, TypeError) as error:

        flash(str(error), "error")

    return redirect(url_for("dashboard"))

# ---------------------------------------------------------
# UPDATE EXISTING COURSE
# ---------------------------------------------------------

@app.route("/course/update", methods=["POST"])
def course_update():
    """
    Update an existing course in a student's academic records.

    The original course code identifies the course.
    Updated information is validated and saved.
    Semester GPA and cumulative GPA are recalculated
    using the updated course information.
    """

    # Load the current academic records.
    data = load_data(g.workspace_id)

    try:
        # Update the selected course using the submitted form data.
        update_course(
            data,

            # Identify the semester containing the course.
            request.form.get("session", ""),
            request.form.get("semester", ""),

            # Identify the original course before editing.
            request.form.get("original_course_code", ""),

            # Supply the updated course information.
            request.form.get("course_code", ""),
            request.form.get("course_title", ""),
            int(request.form.get("credit_unit", "")),
            float(request.form.get("score", "")),
            g.workspace_id
        )

        # Inform the student that the update was successful.
        flash("Course updated successfully!", "success")

    except (ValueError, TypeError) as error:

        # Display validation errors without crashing the application.
        flash(str(error), "error")

    # Return to the dashboard after processing.
    return redirect(url_for("dashboard"))

# -----------------------------
# DELETE COURSE
# -----------------------------

@app.route("/course/delete", methods=["POST"])
def course_delete():

    data = load_data(g.workspace_id)

    try:

        delete_course(
            data,
            request.form.get("session", ""),
            request.form.get("semester", ""),
            request.form.get("course_code", ""),
            g.workspace_id
        )

        flash("Course deleted successfully!", "success")

    except ValueError as error:

        flash(str(error), "error")

    return redirect(url_for("dashboard"))


# ---------------------------------------------------------
# SECURITY ERROR HANDLING
# ---------------------------------------------------------

@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    """
    Handle invalid or expired CSRF tokens.

    Return a safe message without exposing internal
    application details or a Python traceback.
    """

    return (
        "Your form security token is invalid or has expired. "
        "Please refresh the page and try again.",
        400
    )

@app.errorhandler(413)
def handle_large_request(error):
    """
    Reject requests that exceed the configured size limit.
    """

    return "The submitted request is too large.", 413

@app.errorhandler(500)
def handle_server_error(error):
    """
    Display a generic message for unexpected server errors.

    Detailed errors should be written to server logs,
    not exposed to application visitors.
    """

    app.logger.exception("An unexpected application error occurred.")

    return (
        "Something went wrong while processing your request. "
        "Please try again later.",
        500
    )

# -----------------------------
# APPLICATION ENTRY POINT
# -----------------------------

if __name__ == "__main__":

    app.run(
       host="127.0.0.1",
        port=5000,
        debug=False
    )