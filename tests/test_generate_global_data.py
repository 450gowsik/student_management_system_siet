"""Tests for generate_global_data – pure helper functions."""

import pytest

from generate_global_data import (
    GRADE_SCALE,
    get_grade,
    FIRST_NAMES,
    LAST_NAMES,
    generate_random_name,
)


class TestGradeScaleGlobal:
    """The module has its own copy of GRADE_SCALE and get_grade."""

    def test_all_grades_present(self):
        expected = {"O", "A+", "A", "B+", "B", "C", "RA"}
        assert set(GRADE_SCALE.keys()) == expected

    @pytest.mark.parametrize(
        "marks, expected_grade, expected_points",
        [
            (100, "O", 10),
            (91, "O", 10),
            (90, "A+", 9),
            (81, "A+", 9),
            (80, "A", 8),
            (71, "A", 8),
            (70, "B+", 7),
            (61, "B+", 7),
            (60, "B", 6),
            (56, "B", 6),
            (55, "C", 5),
            (50, "C", 5),
            (49, "RA", 0),
            (0, "RA", 0),
        ],
    )
    def test_get_grade(self, marks, expected_grade, expected_points):
        grade, points = get_grade(marks)
        assert grade == expected_grade
        assert points == expected_points


class TestNameLists:
    def test_first_names_nonempty(self):
        assert len(FIRST_NAMES) > 0

    def test_last_names_nonempty(self):
        assert len(LAST_NAMES) > 0

    def test_no_duplicate_first_names(self):
        assert len(FIRST_NAMES) == len(set(FIRST_NAMES))

    def test_no_duplicate_last_names(self):
        assert len(LAST_NAMES) == len(set(LAST_NAMES))


class TestGenerateRandomName:
    def test_returns_two_parts(self):
        name = generate_random_name()
        parts = name.split(" ")
        assert len(parts) == 2

    def test_first_in_list(self):
        for _ in range(20):
            first, last = generate_random_name().split(" ")
            assert first in FIRST_NAMES
            assert last in LAST_NAMES
