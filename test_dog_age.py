from datetime import date

from dog_age import (
    age_in_years,
    calculate_age,
    convert_to_years_and_months,
    get_development_stage,
)


def test_age_in_years():
    assert age_in_years(date(2021, 1, 1), date(2022, 1, 1)) == 1.0
    assert round(age_in_years(date(2021, 1, 1), date(2021, 7, 2)), 2) == 0.5


def test_calculate_age():
    assert calculate_age(1) == 31  # ln(1) == 0
    assert round(calculate_age(2)) == 42  # NPR article: 2 years -> ~42


def test_convert_to_years_and_months():
    assert convert_to_years_and_months(42.5) == (42, 6)
    assert convert_to_years_and_months(31.0) == (31, 0)


def test_development_stage_boundaries():
    assert get_development_stage(0.5) == "Juvenile"
    assert get_development_stage(0.51) == "Adolescent"
    assert get_development_stage(2) == "Adolescent"
    assert get_development_stage(2.1) == "Mature"
    assert get_development_stage(7) == "Mature"
    assert get_development_stage(7.1) == "Senior"
