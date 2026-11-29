
def generate_analytics(academic_records):
    grades = ["A", "B", "C", "D", "E", "F"]

    grade_distribution = {
        grade: 0 for grade in grades
    }

    total_courses = 0
    passed_courses = 0
    failed_courses = 0
    total_score = 0

    highest_course = None

    semester_labels = []
    semester_gpas = []

    for semester in academic_records:

        courses = semester.get("courses", [])

        if courses:
            semester_labels.append(
                f"{semester['session']} - {semester['semester']}"
            )
            semester_gpas.append(semester["gpa"])

        for course in courses:
            total_courses += 1

            score = course["score"]
            grade = course["grade"]

            total_score += score

            if grade in grade_distribution:
                grade_distribution[grade] += 1

            if score >= 40:
                passed_courses += 1
            else:
                failed_courses += 1

            if (
                highest_course is None
                or score > highest_course["score"]
            ):
                highest_course = {
                    "course_code": course["course_code"],
                    "course_title": course["course_title"],
                    "score": score,
                    "grade": grade
                }

    average_score = (
        round(total_score / total_courses, 2)
        if total_courses > 0 else 0
    )

    return {
        "total_courses": total_courses,
        "passed_courses": passed_courses,
        "failed_courses": failed_courses,
        "average_score": average_score,
        "highest_course": highest_course,
        "grade_distribution": grade_distribution,
        "semester_labels": semester_labels,
        "semester_gpas": semester_gpas
    }
