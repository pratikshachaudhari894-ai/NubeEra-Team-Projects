
"""Validate and normalize generated training curriculum."""

from __future__ import annotations

import re

from src.ai.response_parser import CourseTOC

from src.processing.requirement_parser import (
    TrainingRequirements
)


def clean_text_list(values: list[str]) -> list[str]:

    """Remove empty and duplicate text entries."""

    cleaned = []
    seen = set()

    for value in values:

        text = value.strip()

        if text and text.casefold() not in seen:

            cleaned.append(text)
            seen.add(text.casefold())

    return cleaned


def validate_requested_duration(
    toc: CourseTOC,
    requirements: TrainingRequirements
) -> None:

    """Validate supported day-based training durations."""

    duration = requirements.duration.lower()

    details = " ".join(
        requirements.additional_details
    ).lower()

    day_match = re.search(
        r"(\d+)\s*days?",
        duration
    )

    if not day_match:
        # Other duration formats require separate handling.
        return

    requested_days = int(day_match.group(1))

    if len(toc.days) != requested_days:

        raise ValueError(
            f"Expected {requested_days} training days, "
            f"but received {len(toc.days)}."
        )

    combined_text = duration + " " + details

    # Support common written hour values.
    number_words = {
        "one": "1",
        "two": "2",
        "three": "3",
        "four": "4",
        "five": "5",
        "six": "6",
        "seven": "7",
        "eight": "8",
        "nine": "9",
        "ten": "10"
    }

    for word, number in number_words.items():

        combined_text = re.sub(
            rf"\b{word}\b",
            number,
            combined_text
        )

    hours_match = re.search(
        r"(\d+(?:\.\d+)?)\s*hours?\s*"
        r"(?:/\s*day|per\s+day|each\s+day|daily)",
        combined_text
    )

    if not hours_match:

        hours_match = re.search(
            r"each\s+day[^.]{0,60}?"
            r"(\d+(?:\.\d+)?)\s*hours?",
            combined_text
        )

    if not hours_match:

        hours_match = re.search(
            r"(\d+(?:\.\d+)?)\s*hours?",
            duration
        )

    hours_per_day = (
        float(hours_match.group(1))
        if hours_match
        else 6.0
    )

    expected_daily_minutes = round(
        hours_per_day * 60
    )

    expected_total_minutes = (
        requested_days * expected_daily_minutes
    )

    for day in toc.days:

        actual_minutes = sum(
            module.duration_minutes
            for module in day.modules
        )

        if actual_minutes != expected_daily_minutes:

            raise ValueError(
                f"Day {day.day_number}: "
                f"expected {expected_daily_minutes} minutes, "
                f"but generated {actual_minutes} minutes."
            )

    if (
        toc.total_instruction_minutes
        != expected_total_minutes
    ):

        raise ValueError(
            f"Expected total duration "
            f"{expected_total_minutes} minutes, "
            f"but generated "
            f"{toc.total_instruction_minutes} minutes."
        )


def validate_and_normalize_toc(
    toc: CourseTOC,
    requirements: TrainingRequirements
) -> CourseTOC:

    """Validate and normalize the complete curriculum."""

    if not toc.course_title.strip():

        toc.course_title = requirements.title

    meta = toc.metadata

    if not meta.duration.strip():
        meta.duration = requirements.duration

    if not meta.date.strip():
        meta.date = requirements.date

    if not meta.target_audience.strip():
        meta.target_audience = requirements.for_whom

    if not meta.standard.strip():
        meta.standard = requirements.standard

    if not meta.level.strip():
        meta.level = requirements.level

    if not meta.delivery_mode.strip():
        meta.delivery_mode = requirements.delivery_mode

    if not meta.prerequisites.strip():
        meta.prerequisites = requirements.prerequisites

    if not toc.days:

        raise ValueError(
            "Generated TOC contains no training days."
        )

    for day_idx, day in enumerate(
        toc.days,
        start=1
    ):

        day.day_number = day_idx

        if not day.day_title.strip():

            day.day_title = f"Training Day {day_idx}"

        if not day.modules:

            raise ValueError(
                f"Day {day_idx} contains no modules."
            )

        for mod_idx, module in enumerate(
            day.modules,
            start=1
        ):

            if not module.module_code.strip():

                module.module_code = (
                    f"M{day_idx}.{mod_idx}"
                )

            if not module.title.strip():

                raise ValueError(
                    f"Module {module.module_code} "
                    "has an empty title."
                )

            if module.duration_minutes < 3:

                raise ValueError(
                    f"Module {module.module_code} "
                    "is too short for theory and practice."
                )

            if not module.delivery_format.strip():

                module.delivery_format = (
                    "Hands-on Workshop"
                )

            if not module.topics:

                raise ValueError(
                    f"Module {module.module_code} "
                    "must contain at least one topic."
                )

            # Enforce 20% theory and 80% practical.

            module.theory_minutes = round(
                module.duration_minutes * 0.20
            )

            module.practical_minutes = (
                module.duration_minutes
                - module.theory_minutes
            )

            # Normalize list fields.

            module.theory_topics = clean_text_list(
                module.theory_topics
            )

            module.practical_activities = clean_text_list(
                module.practical_activities
            )

            module.tools = clean_text_list(
                module.tools
            )

            module.learning_outcomes = clean_text_list(
                module.learning_outcomes
            )

            # Validate theoretical content.

            if not module.theory_topics:

                raise ValueError(
                    f"Module {module.module_code} "
                    "must contain theory topics."
                )

            # Validate practical content.

            if len(module.practical_activities) < 2:

                raise ValueError(
                    f"Module {module.module_code} "
                    "must contain at least two "
                    "distinct practical activities."
                )

            # Validate real-world use cases.

            if not module.use_cases:

                raise ValueError(
                    f"Module {module.module_code} "
                    "must contain at least one use case."
                )

            for use_case in module.use_cases:

                if not all([
                    use_case.title.strip(),
                    use_case.description.strip(),
                    use_case.implementation.strip(),
                    use_case.expected_outcome.strip()
                ]):

                    raise ValueError(
                        f"Module {module.module_code} "
                        "contains an incomplete use case."
                    )

            if not module.learning_outcomes:

                raise ValueError(
                    f"Module {module.module_code} "
                    "must contain learning outcomes."
                )

    # Preserve previous content exclusions.

    toc.assessment_and_certification = ""
    toc.trainer_notes = []

    if not toc.executive_summary.strip():

        toc.executive_summary = (
            f"Practical-oriented {meta.duration} "
            f"training program designed for "
            f"{meta.target_audience}, with an "
            "80% practical and 20% theory approach."
        )

    # Validate requested training duration.

    validate_requested_duration(
        toc,
        requirements
    )

    print("\nCURRICULUM VALIDATION SUMMARY")
    print("=" * 50)

    print(
        f"Total instruction : "
        f"{toc.total_instruction_minutes} minutes"
    )

    print(
        f"Theory duration   : "
        f"{toc.total_theory_minutes} minutes"
    )

    print(
        f"Practical duration: "
        f"{toc.total_practical_minutes} minutes"
    )

    print(
        f"Total use cases   : "
        f"{toc.total_use_cases}"
    )

    print("=" * 50)

    return toc
