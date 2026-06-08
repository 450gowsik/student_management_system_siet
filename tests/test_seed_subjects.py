"""Tests for seed_subjects – data-integrity checks on the subject catalogue."""

import pytest

from seed_subjects import COMMON_SUBJECTS_SEM1, COMMON_SUBJECTS_SEM2, DEPT_SUBJECTS


class TestCommonSubjects:
    """Verify the constant data structures used for seeding."""

    def test_sem1_has_entries(self):
        assert len(COMMON_SUBJECTS_SEM1) > 0

    def test_sem2_has_entries(self):
        assert len(COMMON_SUBJECTS_SEM2) > 0

    def test_sem1_tuple_shape(self):
        for entry in COMMON_SUBJECTS_SEM1:
            assert len(entry) == 4, f"Expected (code, name, credits, type), got {entry}"
            code, name, credits, stype = entry
            assert isinstance(code, str)
            assert isinstance(name, str)
            assert isinstance(credits, int) and credits > 0
            assert stype in ("Theory", "Lab", "Project")

    def test_sem2_tuple_shape(self):
        for entry in COMMON_SUBJECTS_SEM2:
            assert len(entry) == 4
            _, _, credits, stype = entry
            assert credits > 0
            assert stype in ("Theory", "Lab", "Project")

    def test_no_duplicate_codes_sem1(self):
        codes = [e[0] for e in COMMON_SUBJECTS_SEM1]
        assert len(codes) == len(set(codes))

    def test_no_duplicate_codes_sem2(self):
        codes = [e[0] for e in COMMON_SUBJECTS_SEM2]
        assert len(codes) == len(set(codes))


class TestDeptSubjects:
    """Validate the per-department subject catalogue constants."""

    def test_all_departments_present(self):
        # At minimum the two main departments should have entries
        assert "ADS" in DEPT_SUBJECTS
        assert "CSE" in DEPT_SUBJECTS

    def test_semester_range(self):
        """Department-specific subjects should cover semesters 3-8."""
        for dept_code, semesters in DEPT_SUBJECTS.items():
            for sem in semesters:
                assert 3 <= sem <= 8, f"{dept_code} has out-of-range semester {sem}"

    def test_subject_tuple_shape(self):
        for dept_code, semesters in DEPT_SUBJECTS.items():
            for sem, subjects in semesters.items():
                for entry in subjects:
                    assert len(entry) == 4, f"{dept_code} sem {sem}: bad tuple {entry}"
                    code, name, credits, stype = entry
                    assert isinstance(code, str) and len(code) > 0
                    assert isinstance(name, str) and len(name) > 0
                    assert isinstance(credits, int) and credits > 0
                    assert stype in ("Theory", "Lab", "Project")

    def test_no_duplicate_codes_within_department(self):
        for dept_code, semesters in DEPT_SUBJECTS.items():
            all_codes = []
            for sem, subjects in semesters.items():
                all_codes.extend(s[0] for s in subjects)
            duplicates = [c for c in all_codes if all_codes.count(c) > 1]
            assert len(duplicates) == 0, f"{dept_code} has duplicate codes: {set(duplicates)}"

    def test_credits_reasonable(self):
        """Credits should be between 1 and 12 (project work can be 10)."""
        for dept_code, semesters in DEPT_SUBJECTS.items():
            for sem, subjects in semesters.items():
                for code, name, credits, _ in subjects:
                    assert 1 <= credits <= 12, f"{dept_code}/{code}: credits={credits}"
