
# calculations/cgpa_calculator.py

def calculate_cgpa(semesters):

    total_credit_units = 0
    total_quality_points = 0

    if not semesters:
        raise ValueError("No semester records found.")

    for semester in semesters:

        credit_units = semester["total_credit_units"]
        quality_points = semester["total_quality_points"]

        if (
            isinstance(credit_units, bool)
            or not isinstance(credit_units, (int, float))
            or credit_units <= 0
        ):
            raise ValueError("Invalid semester credit units.")

        if (
            isinstance(quality_points, bool)
            or not isinstance(quality_points, (int, float))
            or quality_points < 0
            or quality_points > credit_units * 5
        ):
            raise ValueError("Invalid quality points.")

        total_credit_units += credit_units
        total_quality_points += quality_points

    cgpa = total_quality_points / total_credit_units

    return {
        "total_credit_units": total_credit_units,
        "total_quality_points": total_quality_points,
        "cgpa": round(cgpa, 2)
    }
