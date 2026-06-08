"""Tests for import_student_db_json – pure helper functions."""

import random

import pytest

from import_student_db_json import clamp, build_subject_mark
from database_v2 import GRADE_SCALE


# ---------------------------------------------------------------------------
# clamp  (local copy inside import_student_db_json)
# ---------------------------------------------------------------------------

class TestClamp:
    def test_within_range(self):
        assert clamp(50.0, 0.0, 100.0) == 50.0

    def test_below_low(self):
        assert clamp(-5.0, 0.0, 100.0) == 0.0

    def test_above_high(self):
        assert clamp(120.0, 0.0, 100.0) == 100.0

    def test_boundary_low(self):
        assert clamp(0.0, 0.0, 100.0) == 0.0

    def test_boundary_high(self):
        assert clamp(100.0, 0.0, 100.0) == 100.0


# ---------------------------------------------------------------------------
# build_subject_mark
# ---------------------------------------------------------------------------

class TestBuildSubjectMark:
    """The function returns (internal, external, total, grade, grade_point)."""

    def _all_grades(self):
        return set(GRADE_SCALE.keys())

    @pytest.fixture(params=range(50))
    def mark_tuple(self, request):
        rng = random.Random(request.param)
        sgpa = rng.uniform(6.0, 9.5)
        return build_subject_mark(rng, sgpa)

    def test_tuple_length(self, mark_tuple):
        assert len(mark_tuple) == 5

    def test_internal_range(self, mark_tuple):
        internal = mark_tuple[0]
        assert 18.0 <= internal <= 40.0

    def test_external_range(self, mark_tuple):
        external = mark_tuple[1]
        assert 20.0 <= external <= 60.0

    def test_total_equals_sum(self, mark_tuple):
        internal, external, total, _, _ = mark_tuple
        assert abs(total - (internal + external)) < 0.01

    def test_grade_is_valid(self, mark_tuple):
        grade = mark_tuple[3]
        assert grade in self._all_grades()

    def test_grade_point_is_integer(self, mark_tuple):
        grade_point = mark_tuple[4]
        assert isinstance(grade_point, int)
        assert 0 <= grade_point <= 10

    def test_deterministic(self):
        r1 = build_subject_mark(random.Random(42), 8.0)
        r2 = build_subject_mark(random.Random(42), 8.0)
        assert r1 == r2

    def test_high_sgpa_tends_higher_total(self):
        """Higher SGPA input should produce higher average totals."""
        low_totals = [build_subject_mark(random.Random(s), 6.0)[2] for s in range(200)]
        high_totals = [build_subject_mark(random.Random(s), 9.5)[2] for s in range(200)]
        assert sum(high_totals) / len(high_totals) > sum(low_totals) / len(low_totals)
