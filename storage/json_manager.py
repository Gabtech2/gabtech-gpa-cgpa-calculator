
# storage/json_manager.py

import json # Handles JSON database operations.
import shutil # Handles backup copying.
from pathlib import Path # Handles filesystem paths.
from datetime import datetime # Used to create timestamped backups.
import re  # Validates workspace identifiers.

from calculations.grade_calculator import calculate_grade
from calculations.cgpa_calculator import calculate_cgpa


# ---------------------------------------------------------
# WORKSPACE STORAGE CONFIGURATION
# ---------------------------------------------------------

# Root storage directory.
STORAGE_DIR = Path(__file__).parent

# Every student's JSON file will be stored here.
WORKSPACE_DIR = STORAGE_DIR / "workspaces"

# Each student's backups will be stored separately.
BACKUP_ROOT = WORKSPACE_DIR / "backups"

# Maximum number of backups retained per workspace.
MAX_BACKUPS = 20

def default_data():
    """Return a new empty student database."""
    return {
        "student_profile": {
            "full_name": "",
            "department": "",
            "institution": ""
        },
        "academic_records": []
    }


def save_data(data, workspace_id):
    """
    Save data to the JSON file belonging to one browser workspace.

    The workspace identifier is mandatory: this prevents the application
    from accidentally falling back to one shared student database.
    A backup of the previous valid file is created before replacement.
    """

    # Validate the workspace ID and resolve its private file locations.
    data_file, backup_dir = get_workspace_paths(workspace_id)

    # Refuse to write malformed data into the student's database.
    validate_data_structure(data)

    # Preserve the previous valid version before overwriting it.
    create_backup(workspace_id)

    # Ensure the workspace directory exists before writing.
    data_file.parent.mkdir(parents=True, exist_ok=True)

    # Write to a temporary file first to reduce the risk of partial writes.
    temporary_file = data_file.with_suffix(".save.tmp")

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    # Atomically replace the previous JSON file with the new version.
    temporary_file.replace(data_file)

    return data

def get_workspace_paths(workspace_id):
    """
    Generate safe storage paths for an individual workspace.

    Only valid UUID-style hexadecimal identifiers are accepted.
    This prevents arbitrary filesystem paths from being supplied.
    """

    # Ensure the workspace identifier is a valid string.
    if not isinstance(workspace_id, str):
        raise ValueError("Invalid workspace identifier.")

    # UUID4 hexadecimal identifiers contain exactly 32 characters.
    if not re.fullmatch(r"[a-f0-9]{32}", workspace_id):
        raise ValueError("Invalid workspace identifier.")

    # Generate the student's individual database path.
    data_file = WORKSPACE_DIR / f"workspace_{workspace_id}.json"

    # Generate the student's individual backup directory.
    backup_dir = BACKUP_ROOT / workspace_id

    return data_file, backup_dir


# Load data from JSON

def load_data(workspace_id):
    """
    Load student information from the JSON database.

    If the main database is corrupted, attempt automatic recovery
    using the newest available valid backup.
    """

    # Resolve only this browser's workspace paths.
    data_file, backup_dir = get_workspace_paths(workspace_id)

    # Return an empty database when this is a first-time installation.
    if not data_file.exists():
        return default_data()

    try:
        # Open and read the main database.
        with open(data_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        # Validate the database structure.
        validate_data_structure(data)

        # Remove the old matriculation-number field if it exists.
        # This maintains the project's student-privacy requirement.
        data["student_profile"].pop("matric_number", None)

        return data

    except (json.JSONDecodeError, ValueError):
        # The primary database is damaged; attempt backup recovery.
        recovered_data = restore_latest_backup(workspace_id)

        # Ensure recovered profiles also follow the privacy requirement.
        recovered_data["student_profile"].pop("matric_number", None)

        return recovered_data

# Create student profile
def create_profile(data, profile, workspace_id):
    required_fields = ["full_name", "department"]

    for field in required_fields:
        if not profile.get(field, "").strip():
            raise ValueError(f"{field} is required.")

    data["student_profile"] = {
        "full_name": profile["full_name"].strip(),
        "department": profile["department"].strip(),
        "institution": profile.get("institution", "").strip()
    }

    save_data(data, workspace_id)
    return data


# Update student profile
def update_profile(data, profile, workspace_id):

    return create_profile(data, profile, workspace_id)

# Create a semester
def add_semester(data, session, semester, workspace_id):

    if not session.strip() or not semester.strip():
        raise ValueError("Session and semester are required.")

    for record in data["academic_records"]:

        if (
            record["session"] == session
            and record["semester"] == semester
        ):
            raise ValueError("Semester already exists.")

    new_semester = {
        "session": session,
        "semester": semester,
        "courses": [],
        "total_credit_units": 0,
        "total_quality_points": 0,
        "gpa": 0
    }

    data["academic_records"].append(new_semester)

    save_data(data, workspace_id)

    return new_semester

# Recalculate semester GPA
def update_semester_result(record):

    courses = record["courses"]

    total_units = sum(
        course["credit_unit"] for course in courses
    )

    total_points = sum(
        course["quality_point"] for course in courses
    )

    record["total_credit_units"] = total_units
    record["total_quality_points"] = total_points

    if total_units > 0:
        record["gpa"] = round(total_points / total_units, 2)

    else:
        record["gpa"] = 0

    return record

# Add a course to a semester
def add_course(
    data,
    session,
    semester,
    course_code,
    course_title,
    credit_unit,
    score,
    workspace_id
):

    if not isinstance(course_code, str) or not course_code.strip():
        raise ValueError("Course code is required.")

    if not isinstance(course_title, str) or not course_title.strip():
        raise ValueError("Course title is required.")

    if (
        isinstance(credit_unit, bool)
        or not isinstance(credit_unit, int)
        or credit_unit <= 0
    ):
        raise ValueError("Credit unit must be a positive integer.")

    # Automatically determine grade
    result = calculate_grade(score)

    # Find the correct semester
    for record in data["academic_records"]:

        if (
            record["session"] == session
            and record["semester"] == semester
        ):

            # Prevent duplicate course codes
            for existing_course in record["courses"]:

                if existing_course["course_code"].casefold() == course_code.strip().casefold():
                    raise ValueError("Course already exists.")

            new_course = {
                "course_code": course_code.strip().upper(),
                "course_title": course_title.strip(),
                "credit_unit": credit_unit,
                "score": score,
                "grade": result["grade"],
                "grade_point": result["grade_point"],
                "quality_point": credit_unit * result["grade_point"]
            }

            record["courses"].append(new_course)

            update_semester_result(record)

            save_data(data, workspace_id)

            return new_course

    raise ValueError("Semester not found.")

#update an existing course
def update_course(
    data,
    session,
    semester,
    original_course_code,
    course_code,
    course_title,
    credit_unit,
    score,
    workspace_id
):
    """
    Update an existing course in a student's academic records.

    Parameters:
        data: The student's complete academic data.
        session: The academic session containing the course.
        semester: The semester containing the course.
        original_course_code: The course's existing code.
        course_code: The updated course code.
        course_title: The updated course title.
        credit_unit: The updated course credit unit.
        score: The updated examination score.

    Returns:
        The updated course record.

    Raises:
        ValueError: If the supplied information is invalid
                    or the course cannot be found.
    """

    # Remove unnecessary spaces from text inputs.
    course_code = course_code.strip().upper()
    course_title = course_title.strip()
    original_course_code = original_course_code.strip().upper()

    # Validate the course code.
    if not course_code:
        raise ValueError("Course code cannot be empty.")

    # Validate the course title.
    if not course_title:
        raise ValueError("Course title cannot be empty.")

    # Validate the credit unit.
    if (
        isinstance(credit_unit, bool)
        or not isinstance(credit_unit, int)
        or credit_unit <= 0
    ):
        raise ValueError("Credit unit must be a positive whole number.")

    # Validate the examination score and determine its grade.
    grade_result = calculate_grade(score)

    # Find the academic record containing the selected semester.
    record = None

    for academic_record in data["academic_records"]:
        if (
            academic_record["session"] == session
            and academic_record["semester"] == semester
        ):
            record = academic_record
            break

    # Stop if the requested semester does not exist.
    if record is None:
        raise ValueError("The selected semester could not be found.")

    # Find the course that the student wants to update.
    course_to_update = None

    for course in record["courses"]:
        if course["course_code"] == original_course_code:
            course_to_update = course
            break

    # Stop if the original course does not exist.
    if course_to_update is None:
        raise ValueError("The course you want to update was not found.")

    # Prevent duplicate course codes in the same semester.
    for course in record["courses"]:
        if (
            course["course_code"] == course_code
            and course is not course_to_update
        ):
            raise ValueError(
                "A course with this course code already exists "
                "in the selected semester."
            )

    # Calculate the updated quality point.
    quality_point = credit_unit * grade_result["grade_point"]

    # Update the course information.
    course_to_update.update({
        "course_code": course_code,
        "course_title": course_title,
        "credit_unit": credit_unit,
        "score": score,
        "grade": grade_result["grade"],
        "grade_point": grade_result["grade_point"],
        "quality_point": quality_point
    })

    # Recalculate the semester GPA using the updated course.
    update_semester_result(record)

    # Save the updated academic data to the JSON file.
    save_data(data, workspace_id)

    # Return the updated course record.
    return course_to_update

# Delete a course
def delete_course(data, session, semester, course_code, workspace_id):

    for record in data["academic_records"]:

        if (
            record["session"] == session
            and record["semester"] == semester
        ):

            for course in record["courses"]:

                if course["course_code"] == course_code.upper():

                    record["courses"].remove(course)

                    update_semester_result(record)

                    save_data(data, workspace_id)

                    return True

    raise ValueError("Course not found.")

# Calculate overall CGPA
def get_cgpa(data):

    completed_semesters = [
        record for record in data["academic_records"]
        if record["total_credit_units"] > 0
    ]

    if not completed_semesters:
        return None

    return calculate_cgpa(completed_semesters)


def validate_data_structure(data):
    """
    Check the basic structure of the student database.

    A valid database must contain:
    - A student_profile dictionary.
    - An academic_records list.
    """

    # The entire database must be a dictionary.
    if not isinstance(data, dict):
        raise ValueError("Invalid database structure.")

    # Student profile must be stored as a dictionary.
    if not isinstance(data.get("student_profile"), dict):
        raise ValueError("Invalid student profile structure.")

    # Academic records must be stored as a list.
    if not isinstance(data.get("academic_records"), list):
        raise ValueError("Invalid academic records structure.")

    return True


def create_backup(workspace_id):
    """
    Create a timestamped backup of one workspace's existing JSON file.

    Each workspace writes backups only into its own backup directory.
    Invalid source files are never copied over valid backups.
    """

    # Resolve the exact data file and backup directory for this workspace.
    data_file, backup_dir = get_workspace_paths(workspace_id)

    # There is nothing to back up when this workspace has no saved file yet.
    if not data_file.exists():
        return None

    # Read and validate the current file before making a backup.
    try:
        with open(data_file, "r", encoding="utf-8") as file:
            existing_data = json.load(file)

        validate_data_structure(existing_data)

    except (json.JSONDecodeError, ValueError) as error:
        # Do not overwrite or back up a database that is already corrupted.
        raise ValueError(
            "The existing workspace database is invalid. "
            "The save was cancelled to protect your data."
        ) from error

    # Create this workspace's backup folder if it does not exist.
    backup_dir.mkdir(parents=True, exist_ok=True)

    # Use microseconds so rapid consecutive saves get unique filenames.
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup_file = backup_dir / f"backup_{timestamp}.json"

    # Copy the current valid database into its own workspace backup folder.
    shutil.copy2(data_file, backup_file)

    # Keep only the newest MAX_BACKUPS backups for this workspace.
    backup_files = sorted(
        backup_dir.glob("backup_*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True
    )

    # Remove older backups beyond the configured retention limit.
    for old_backup in backup_files[MAX_BACKUPS:]:
        old_backup.unlink()

    return backup_file


def restore_latest_backup(workspace_id):
    """
    Restore the newest valid backup for a specific workspace.

    Backups belonging to other workspaces are never considered.
    Invalid backups are skipped so an older valid backup can be tried.
    """

    # Resolve this workspace's own data file and backup directory.
    data_file, backup_dir = get_workspace_paths(workspace_id)

    # Stop safely when this workspace has no backup folder.
    if not backup_dir.exists():
        raise ValueError(
            "This workspace has no available backups for recovery."
        )

    # Examine backups from newest to oldest.
    backup_files = sorted(
        backup_dir.glob("backup_*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True
    )

    for backup_file in backup_files:
        try:
            # Read the candidate backup.
            with open(backup_file, "r", encoding="utf-8") as file:
                backup_data = json.load(file)

            # Confirm that the backup has the expected database structure.
            validate_data_structure(backup_data)

            # Remove any legacy matriculation-number field during recovery.
            backup_data["student_profile"].pop("matric_number", None)

            # Prepare the recovered content in a temporary file.
            data_file.parent.mkdir(parents=True, exist_ok=True)
            temporary_file = data_file.with_suffix(".restore.tmp")

            with open(temporary_file, "w", encoding="utf-8") as file:
                json.dump(
                    backup_data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            # Replace only this workspace's damaged database.
            temporary_file.replace(data_file)

            return backup_data

        except (json.JSONDecodeError, ValueError, OSError):
            # Ignore this invalid backup and try the next older one.
            continue

    # No valid backup could be found for this workspace.
    raise ValueError(
        "This workspace database is corrupted and no valid backup "
        "could be recovered. The original file has not been overwritten."
    )
