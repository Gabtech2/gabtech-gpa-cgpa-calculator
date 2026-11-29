
# calculations/gpa_calculator.py

def calculate_gpa(courses):

    total_credit_units = 0
    total_quality_points = 0

    for course in courses:

        credit_unit = course["credit_unit"]
        grade_point = course["grade_point"]

        if (
            isinstance(credit_unit, bool)
            or not isinstance(credit_unit, (int, float))
            or credit_unit <= 0
        ):
            raise ValueError("Credit unit must be positive.")

        if (
            isinstance(grade_point, bool)
            or not isinstance(grade_point, (int, float))
            or not 0 <= grade_point <= 5
        ):
            raise ValueError("Invalid grade point.")

        quality_point = credit_unit * grade_point

        total_quality_points += quality_point
        total_credit_units += credit_unit

    if total_credit_units == 0:
        raise ValueError("No valid courses provided.")

    gpa = total_quality_points / total_credit_units

    return {
        "total_credit_units": total_credit_units,
        "total_quality_points": total_quality_points,
        "gpa": round(gpa, 2)
    }
