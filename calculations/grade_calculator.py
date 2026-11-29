
# calculations/grade_calculator.py
from config import GRADE_SCALE

def calculate_grade(score):

    # Validate examination score
    if not isinstance(score, (int, float)) or isinstance(score, bool):
        raise ValueError("Score must be a number.")

    if not 0 <= score <= 100:
        raise ValueError("Score must be between 0 and 100.")

    # Determine grade
    for grade, details in GRADE_SCALE.items():

        if score >= details["min_score"]:

            return {
                "grade": grade,
                "grade_point": details["grade_point"]
            }
