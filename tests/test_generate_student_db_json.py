"""Tests for generate_student_db_json – pure helper functions and dataset builder."""

import random
from datetime import date

import pytest

from generate_student_db_json import (
    DEPARTMENTS,
    YEAR_CONFIGS,
    clamp,
    academic_year_for_semester,
    build_student_dob,
    build_created_at,
    build_name,
    build_phone,
    build_performance_profile,
    build_dataset,
)


# ---------------------------------------------------------------------------
# clamp
# ---------------------------------------------------------------------------

class TestClamp:
    def test_within_range(self):
        assert clamp(5.0, 0.0, 10.0) == 5.0

    def test_below_low(self):
        assert clamp(-1.0, 0.0, 10.0) == 0.0

    def test_above_high(self):
        assert clamp(15.0, 0.0, 10.0) == 10.0

    def test_at_low_boundary(self):
        assert clamp(0.0, 0.0, 10.0) == 0.0

    def test_at_high_boundary(self):
        assert clamp(10.0, 0.0, 10.0) == 10.0

    def test_equal_low_high(self):
        assert clamp(5.0, 5.0, 5.0) == 5.0


# ---------------------------------------------------------------------------
# academic_year_for_semester
# ---------------------------------------------------------------------------

class TestAcademicYearForSemester:
    @pytest.mark.parametrize(
        "admission_year, semester, expected",
        [
            (2021, 1, "2021-2022"),
            (2021, 2, "2021-2022"),
            (2021, 3, "2022-2023"),
            (2021, 4, "2022-2023"),
            (2021, 7, "2024-2025"),
            (2021, 8, "2024-2025"),
            (2024, 1, "2024-2025"),
            (2024, 2, "2024-2025"),
        ],
    )
    def test_academic_year_mapping(self, admission_year, semester, expected):
        assert academic_year_for_semester(admission_year, semester) == expected


# ---------------------------------------------------------------------------
# build_student_dob
# ---------------------------------------------------------------------------

class TestBuildStudentDob:
    def test_returns_iso_format(self):
        rng = random.Random(42)
        dob = build_student_dob(rng, year_level=1)
        # Should be a valid ISO date string
        parsed = date.fromisoformat(dob)
        assert isinstance(parsed, date)

    def test_year_level_affects_range(self):
        rng1 = random.Random(42)
        rng2 = random.Random(42)
        dob1 = date.fromisoformat(build_student_dob(rng1, year_level=1))
        dob2 = date.fromisoformat(build_student_dob(rng2, year_level=4))
        # Year-4 students are older → their DOB year should be smaller
        assert dob2.year <= dob1.year


# ---------------------------------------------------------------------------
# build_created_at
# ---------------------------------------------------------------------------

class TestBuildCreatedAt:
    def test_returns_iso_datetime_string(self):
        rng = random.Random(42)
        ts = build_created_at(rng, 2024)
        from datetime import datetime
        parsed = datetime.fromisoformat(ts)
        assert parsed.year == 2024
        assert parsed.month == 6

    def test_day_within_range(self):
        rng = random.Random(0)
        ts = build_created_at(rng, 2023)
        from datetime import datetime
        parsed = datetime.fromisoformat(ts)
        assert 1 <= parsed.day <= 30


# ---------------------------------------------------------------------------
# build_name
# ---------------------------------------------------------------------------

class TestBuildName:
    def test_male_name(self):
        rng = random.Random(42)
        name = build_name(rng, "Male")
        assert " " in name  # first + last

    def test_female_name(self):
        rng = random.Random(42)
        name = build_name(rng, "Female")
        assert " " in name

    def test_deterministic(self):
        assert build_name(random.Random(1), "Male") == build_name(random.Random(1), "Male")


# ---------------------------------------------------------------------------
# build_phone
# ---------------------------------------------------------------------------

class TestBuildPhone:
    def test_length(self):
        phone = build_phone(random.Random(42))
        assert len(phone) == 10

    def test_starts_with_valid_digit(self):
        for seed in range(20):
            phone = build_phone(random.Random(seed))
            assert phone[0] in {"7", "8", "9"}

    def test_all_digits(self):
        phone = build_phone(random.Random(42))
        assert phone.isdigit()


# ---------------------------------------------------------------------------
# build_performance_profile
# ---------------------------------------------------------------------------

class TestBuildPerformanceProfile:
    def test_within_clamped_range(self):
        for seed in range(50):
            rng = random.Random(seed)
            val = build_performance_profile(rng, year_level=2, slot=3)
            assert 6.1 <= val <= 9.7

    def test_year4_bonus(self):
        """Year-4 students get +0.2 bump; on average should score higher."""
        scores_y1 = [build_performance_profile(random.Random(s), 1, 3) for s in range(200)]
        scores_y4 = [build_performance_profile(random.Random(s), 4, 3) for s in range(200)]
        avg_y1 = sum(scores_y1) / len(scores_y1)
        avg_y4 = sum(scores_y4) / len(scores_y4)
        assert avg_y4 > avg_y1


# ---------------------------------------------------------------------------
# build_dataset  (integration-level, but still pure – no DB needed)
# ---------------------------------------------------------------------------

class TestBuildDataset:
    @pytest.fixture(scope="class")
    def dataset(self):
        return build_dataset()

    def test_has_required_keys(self, dataset):
        assert set(dataset.keys()) == {"meta", "departments", "students", "academic_records"}

    def test_department_count(self, dataset):
        assert len(dataset["departments"]) == len(DEPARTMENTS)

    def test_student_count(self, dataset):
        # 4 years × 12 depts × 15 students = 720
        assert dataset["meta"]["total_students"] == 720
        assert len(dataset["students"]) == 720

    def test_academic_records_present(self, dataset):
        assert len(dataset["academic_records"]) > 0

    def test_student_fields(self, dataset):
        s = dataset["students"][0]
        required = {
            "id", "register_no", "name", "department_id", "department_code",
            "department_name", "degree", "year", "year_label", "semester",
            "dob", "gender", "email", "phone", "batch", "created_at",
        }
        assert required.issubset(set(s.keys()))

    def test_deterministic_output(self):
        """build_dataset uses a fixed seed → two calls must be identical."""
        d1 = build_dataset()
        d2 = build_dataset()
        assert d1["meta"] == d2["meta"]
        assert len(d1["students"]) == len(d2["students"])
        assert d1["students"][0] == d2["students"][0]
