"""Tests for database_v2 module – pure-logic functions that need no MySQL."""

import pytest

from database_v2 import GRADE_SCALE, get_grade, calculate_cgpa


# ---------------------------------------------------------------------------
# get_grade
# ---------------------------------------------------------------------------

class TestGetGrade:
    """Boundary + representative tests for the Anna University grading scale."""

    @pytest.mark.parametrize(
        "marks, expected_grade, expected_points",
        [
            # Outstanding
            (91, "O", 10),
            (95, "O", 10),
            (100, "O", 10),
            # Excellent
            (81, "A+", 9),
            (85, "A+", 9),
            (90, "A+", 9),
            # Very Good
            (71, "A", 8),
            (75, "A", 8),
            (80, "A", 8),
            # Good
            (61, "B+", 7),
            (65, "B+", 7),
            (70, "B+", 7),
            # Above Average
            (56, "B", 6),
            (58, "B", 6),
            (60, "B", 6),
            # Average
            (50, "C", 5),
            (52, "C", 5),
            (55, "C", 5),
            # Reappear
            (0, "RA", 0),
            (25, "RA", 0),
            (49, "RA", 0),
        ],
    )
    def test_grade_boundaries(self, marks, expected_grade, expected_points):
        grade, points = get_grade(marks)
        assert grade == expected_grade
        assert points == expected_points

    def test_out_of_range_negative(self):
        grade, points = get_grade(-1)
        assert grade == "RA"
        assert points == 0

    def test_out_of_range_above_100(self):
        grade, points = get_grade(101)
        assert grade == "RA"
        assert points == 0


# ---------------------------------------------------------------------------
# GRADE_SCALE constant
# ---------------------------------------------------------------------------

class TestGradeScale:
    def test_all_grades_present(self):
        expected = {"O", "A+", "A", "B+", "B", "C", "RA"}
        assert set(GRADE_SCALE.keys()) == expected

    def test_ranges_cover_0_to_100(self):
        """Every integer 0..100 must map to exactly one grade."""
        for m in range(101):
            matched = [g for g, info in GRADE_SCALE.items()
                       if info["min"] <= m <= info["max"]]
            assert len(matched) == 1, f"marks={m} matched {matched}"

    def test_grade_points_are_non_negative(self):
        for info in GRADE_SCALE.values():
            assert info["points"] >= 0


# ---------------------------------------------------------------------------
# calculate_cgpa
# ---------------------------------------------------------------------------

class TestCalculateCgpa:
    def test_single_subject(self):
        assert calculate_cgpa([(3, 10)]) == 10.0

    def test_multiple_subjects(self):
        # (3 * 10 + 4 * 8) / (3 + 4) = 62/7 = 8.857… → 8.86
        assert calculate_cgpa([(3, 10), (4, 8)]) == 8.86

    def test_empty_list(self):
        assert calculate_cgpa([]) == 0.0

    def test_zero_credits(self):
        """All credits zero → should return 0.0 (avoid ZeroDivisionError)."""
        assert calculate_cgpa([(0, 10), (0, 8)]) == 0.0

    def test_all_fail(self):
        assert calculate_cgpa([(3, 0), (4, 0)]) == 0.0

    def test_rounding(self):
        # (2*9 + 3*7) = 39 / 5 = 7.8
        assert calculate_cgpa([(2, 9), (3, 7)]) == 7.8

    def test_mixed_credits(self):
        # (4*10 + 2*5 + 3*8) = 40+10+24 = 74 / 9 = 8.222… → 8.22
        assert calculate_cgpa([(4, 10), (2, 5), (3, 8)]) == 8.22

    def test_uniform_grades(self):
        """When every subject has the same grade-point, CGPA == that value."""
        assert calculate_cgpa([(3, 7), (4, 7), (2, 7)]) == 7.0
