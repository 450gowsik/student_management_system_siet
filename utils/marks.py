"""
Marks calculation utilities following Anna University evaluation scheme.

Internal marks breakdown (max 40):
  - CAT average (best of CAT1 & CAT2 avg, scaled to 15)
  - CAT3/Model exam (scaled to 10)
  - Assignment (scaled to 5)
  - Attendance (scaled to 5)

External marks (max 60):
  - University exam (scaled to 60)
"""

from datetime import datetime


def calculate_internal_marks(cat1, cat2, cat3, assignment, attendance):
    """
    Calculate internal marks (out of 40) per Anna University scheme.

    Returns a tuple of (cat_scaled, cat3_scaled, assign_scaled, attend_scaled, internal_total).
    """
    cat_avg = (cat1 + cat2) / 2
    cat_scaled = (cat_avg / 50) * 15
    cat3_scaled = (cat3 / 100) * 10
    assign_scaled = (assignment / 20) * 5
    attend_scaled = (attendance / 100) * 5
    internal_total = min(40, cat_scaled + cat3_scaled + assign_scaled + attend_scaled)
    return cat_scaled, cat3_scaled, assign_scaled, attend_scaled, internal_total


def calculate_external_marks(university):
    """Calculate external marks (out of 60) from university exam score."""
    return (university / 100) * 60


def calculate_semester_result(cat1, cat2, cat3, assignment, attendance, university):
    """
    Calculate full semester result for a subject.

    Returns:
        tuple: (internal_total, external_scaled, total, grade, grade_point, result_status)
    """
    from database_v2 import get_grade

    _, _, _, _, internal_total = calculate_internal_marks(
        cat1, cat2, cat3, assignment, attendance
    )
    external_scaled = calculate_external_marks(university)
    total = round(internal_total + external_scaled)
    grade, grade_point = get_grade(total)
    result_status = 'Pass' if total >= 50 else 'Fail'
    return internal_total, external_scaled, total, grade, grade_point, result_status


def get_academic_year(reference_date=None):
    """
    Determine the current academic year string (e.g. '2025-2026').

    Academic year starts in June: months 6-12 belong to year-year+1,
    months 1-5 belong to (year-1)-year.
    """
    if reference_date is None:
        reference_date = datetime.now()
    month = reference_date.month
    year = reference_date.year
    if month >= 6:
        return f"{year}-{year + 1}"
    return f"{year - 1}-{year}"


def academic_year_for_semester(admission_year, semester):
    """
    Calculate the academic year for a given semester of a student batch.

    Semesters 1-2 → admission_year, semesters 3-4 → admission_year+1, etc.
    """
    start_year = admission_year + ((semester - 1) // 2)
    return f"{start_year}-{start_year + 1}"


def parse_marks_from_form(form, subject_id):
    """
    Extract marks for a subject from a Flask request form.

    Returns a dict with keys: cat1, cat2, cat3, assignment, attendance, university
    (all as floats, defaulting to 0).
    """
    def _to_float(value):
        try:
            return float(value) if value else 0
        except (ValueError, TypeError):
            return 0

    return {
        'cat1': _to_float(form.get(f'cat1_{subject_id}', '')),
        'cat2': _to_float(form.get(f'cat2_{subject_id}', '')),
        'cat3': _to_float(form.get(f'cat3_{subject_id}', '')),
        'assignment': _to_float(form.get(f'assignment_{subject_id}', '')),
        'attendance': _to_float(form.get(f'attendance_{subject_id}', '')),
        'university': _to_float(form.get(f'university_{subject_id}', '')),
    }


def has_any_marks(marks_dict):
    """Check whether any marks were entered (all-zero means no entry)."""
    return any(v != 0 for v in marks_dict.values())
