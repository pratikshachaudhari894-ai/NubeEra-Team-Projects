
"""Parse raw LLM JSON output into validated Pydantic TOC models."""

from __future__ import annotations

import json
import re
from typing import Any

from pydantic import BaseModel, Field


class TopicItem(BaseModel):
    """Single topic and optional subtopics."""

    title: str
    subtopics: list[str] = Field(default_factory=list)


class UseCase(BaseModel):
    """Real-world application of a training module."""

    title: str
    description: str
    implementation: str
    expected_outcome: str


class ModulePlan(BaseModel):
    """Single instructional module."""

    module_code: str = ""
    title: str

    duration_minutes: int = Field(default=60, gt=0)

    theory_minutes: int = Field(default=0, ge=0)

    practical_minutes: int = Field(default=0, ge=0)

    delivery_format: str = "Hands-on Workshop"

    summary: str = ""

    topics: list[TopicItem] = Field(
        default_factory=list
    )

    theory_topics: list[str] = Field(
        default_factory=list
    )

    practical_activities: list[str] = Field(
        default_factory=list
    )

    use_cases: list[UseCase] = Field(
        default_factory=list
    )

    tools: list[str] = Field(
        default_factory=list
    )

    learning_outcomes: list[str] = Field(
        default_factory=list
    )


class DayPlan(BaseModel):
    """Day-level training plan."""

    day_number: int = Field(default=1, ge=1)

    day_title: str

    date: str = ""

    modules: list[ModulePlan] = Field(
        default_factory=list
    )


class CourseMetadata(BaseModel):
    """High-level training metadata."""

    duration: str = ""
    date: str = ""
    target_audience: str = ""
    standard: str = ""
    level: str = ""
    delivery_mode: str = ""
    prerequisites: str = ""


class CourseTOC(BaseModel):
    """Complete training curriculum."""

    course_title: str

    subtitle: str = ""

    metadata: CourseMetadata = Field(
        default_factory=CourseMetadata
    )

    executive_summary: str = ""

    learning_objectives: list[str] = Field(
        default_factory=list
    )

    days: list[DayPlan] = Field(
        default_factory=list
    )

    # Retained for backward compatibility
    assessment_and_certification: str = ""

    trainer_notes: list[str] = Field(
        default_factory=list
    )

    @property
    def total_theory_minutes(self) -> int:

        return sum(
            module.theory_minutes
            for day in self.days
            for module in day.modules
        )

    @property
    def total_practical_minutes(self) -> int:

        return sum(
            module.practical_minutes
            for day in self.days
            for module in day.modules
        )

    @property
    def total_instruction_minutes(self) -> int:

        return sum(
            module.duration_minutes
            for day in self.days
            for module in day.modules
        )

    @property
    def total_use_cases(self) -> int:

        return sum(
            len(module.use_cases)
            for day in self.days
            for module in day.modules
        )


FENCE_PATTERN = re.compile(
    r"```(?:json)?\s*([\s\S]*?)```",
    re.IGNORECASE
)


def extract_json_object(
    raw_response: str
) -> dict[str, Any]:

    """Extract and decode a JSON object."""

    text = raw_response.strip()

    if not text:
        raise ValueError(
            "LLM returned an empty response."
        )

    fence_match = FENCE_PATTERN.search(text)

    if fence_match:
        text = fence_match.group(1).strip()

    try:

        parsed = json.loads(text)

        if isinstance(parsed, dict):
            return parsed

    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")

    if start != -1 and end > start:

        candidate = text[start:end + 1]

        try:

            parsed = json.loads(candidate)

            if isinstance(parsed, dict):
                return parsed

        except json.JSONDecodeError as exc:

            raise ValueError(
                f"Failed to parse JSON: {exc}"
            ) from exc

    raise ValueError(
        "LLM response did not contain a valid JSON object."
    )


def parse_toc_response(
    raw_response: str
) -> CourseTOC:

    """Convert raw LLM output into CourseTOC."""

    payload = extract_json_object(raw_response)

    return CourseTOC.model_validate(payload)
