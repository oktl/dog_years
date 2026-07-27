"""Dog age math.

Based on the epigenetic-clock research reported at
https://www.npr.org/2019/12/07/785804873/a-new-way-to-calculate-your-dogs-age

    dog_age = 16 * ln(human_age) + 31
"""

from datetime import date
from math import log, modf

# The formula is a logarithm, so it has no meaning at or below zero. Puppies
# younger than this read as negative dog years; the graph starts here too.
MIN_YEARS = 0.1441  # ~7 weeks


def age_in_years(birth_date: date, today: date) -> float:
    """Age as a decimal number of years."""
    return (today - birth_date).days / 365


def calculate_age(years: float) -> float:
    """Convert an age in human years to the equivalent dog age."""
    return 16 * log(years) + 31


def convert_to_years_and_months(age: float) -> tuple[int, int]:
    """Split a decimal age into whole years and whole months."""
    months, years = modf(age)
    return int(years), int(months * 12)


def get_development_stage(years: float) -> str:
    """Life stage for a dog of the given age in human years."""
    if years <= 0.5:
        return "Juvenile"
    if years <= 2:
        return "Adolescent"
    if years <= 7:
        return "Mature"
    return "Senior"
