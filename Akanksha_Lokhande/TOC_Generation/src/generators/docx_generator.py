
"""Generate editable professional Word training syllabuses."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from src.ai.response_parser import CourseTOC
from src.processing.schedule_generator import CourseSchedule


def generate_docx_file(
    toc: CourseTOC,
    schedule: CourseSchedule,
    output_path: Path
) -> Path:

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    document = Document()

    NAVY = RGBColor.from_string("142B49")
    TEAL = RGBColor.from_string("0D9488")

    # ==========================================
    # 1. DOCUMENT CONFIGURATION
    # ==========================================

    section = document.sections[0]

    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)

    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.65)
    section.right_margin = Inches(0.65)

    section.header_distance = Inches(0.25)
    section.footer_distance = Inches(0.25)

    normal = document.styles["Normal"]

    normal.font.name = "Calibri"
    normal.font.size = Pt(10)

    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.05

    for level in range(1, 4):

        style = document.styles[
            f"Heading {level}"
        ]

        style.font.name = "Calibri"

        style.font.size = Pt(
            15 if level == 1 else 12
        )

        style.font.color.rgb = (
            NAVY if level < 3 else TEAL
        )

        style.paragraph_format.space_before = Pt(8)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.keep_with_next = True

    modules = [
        module
        for item in schedule.days
        for module in item.day.modules
    ]

    # ==========================================
    # 2. HELPER FUNCTIONS
    # ==========================================

    def add_bullets(values):

        for value in values:

            paragraph = document.add_paragraph(
                str(value),
                style="List Bullet"
            )

            paragraph.paragraph_format.space_after = Pt(2)

    def add_labelled_text(label, value):

        paragraph = document.add_paragraph()

        paragraph.add_run(
            f"{label}: "
        ).bold = True

        paragraph.add_run(str(value))

        return paragraph

    def shade_cell(cell, fill):

        properties = cell._tc.get_or_add_tcPr()

        shading = OxmlElement("w:shd")

        shading.set(qn("w:fill"), fill)

        properties.append(shading)

    def style_table_header(table):

        row = table.rows[0]

        repeat = OxmlElement("w:tblHeader")

        row._tr.get_or_add_trPr().append(repeat)

        for cell in row.cells:

            shade_cell(cell, "142B49")

            for paragraph in cell.paragraphs:

                for run in paragraph.runs:

                    run.bold = True

                    run.font.color.rgb = (
                        RGBColor.from_string("FFFFFF")
                    )

    def format_minutes(minutes):

        hours, remaining = divmod(minutes, 60)

        if hours and remaining:
            return f"{hours}h {remaining}m"

        if hours:
            return f"{hours}h"

        return f"{remaining}m"

    # ==========================================
    # 3. DOCUMENT HEADER
    # ==========================================

    header = section.header.paragraphs[0]

    run = header.add_run(
        "PROFESSIONAL TRAINING SYLLABUS"
    )

    run.bold = True
    run.font.size = Pt(8)
    run.font.color.rgb = NAVY

    # ==========================================
    # 4. COURSE TITLE
    # ==========================================

    title = document.add_paragraph()

    title.paragraph_format.keep_with_next = True

    title_run = title.add_run(
        toc.course_title
    )

    title_run.bold = True
    title_run.font.size = Pt(25)
    title_run.font.color.rgb = NAVY

    document.add_paragraph(
        "Professional Training Curriculum"
    )

    # ==========================================
    # 5. COMPACT COURSE OVERVIEW
    # ==========================================

    document.add_heading(
        "01 / Course Overview",
        level=1
    )

    overview = document.add_table(
        rows=2,
        cols=3
    )

    overview.style = "Table Grid"

    headers = [
        "Duration",
        "Modules",
        "Total Instruction"
    ]

    values = [
        toc.metadata.duration,
        str(len(modules)),
        schedule.total_instruction_formatted
    ]

    for index in range(3):

        overview.cell(0, index).text = headers[index]

        overview.cell(1, index).text = values[index]

    style_table_header(overview)

    theory = toc.total_theory_minutes
    practical = toc.total_practical_minutes
    total = theory + practical

    practical_ratio = practical / total if total else 0
    theory_ratio = theory / total if total else 0

    methodology = document.add_paragraph()

    run = methodology.add_run(
        f"Practical: {practical_ratio:.0%} | "
        f"Theory: {theory_ratio:.0%}"
    )

    run.bold = True
    run.font.color.rgb = TEAL

    document.add_paragraph(
        f"Practical duration: {format_minutes(practical)} | "
        f"Theory duration: {format_minutes(theory)} | "
        f"Use cases: {toc.total_use_cases}"
    )

    # ==========================================
    # 6. EXECUTIVE SUMMARY
    # ==========================================

    if toc.executive_summary:

        document.add_heading(
            "02 / Executive Summary",
            level=1
        )

        document.add_paragraph(
            toc.executive_summary
        )

    # ==========================================
    # 7. LEARNING OBJECTIVES
    # ==========================================

    if toc.learning_objectives:

        document.add_heading(
            "03 / Learning Objectives",
            level=1
        )

        add_bullets(
            toc.learning_objectives
        )

    # ==========================================
    # 8. TABLE OF CONTENTS
    # ==========================================

    document.add_heading(
        "04 / Table of Contents",
        level=1
    )

    table = document.add_table(
        rows=1,
        cols=3
    )

    table.style = "Table Grid"

    table.rows[0].cells[0].text = "Module"
    table.rows[0].cells[1].text = "Module Title"
    table.rows[0].cells[2].text = "Duration"

    style_table_header(table)

    for module in modules:

        cells = table.add_row().cells

        cells[0].text = module.module_code

        cells[1].text = module.title

        cells[2].text = format_minutes(
            module.duration_minutes
        )

    # ==========================================
    # 9. DETAILED MODULE SYLLABUS
    # ==========================================

    document.add_heading(
        "05 / Detailed Course Content",
        level=1
    )

    for module in modules:

        document.add_heading(
            f"{module.module_code} | {module.title}",
            level=2
        )

        duration = document.add_paragraph()

        duration.add_run(
            f"Duration: {module.duration_minutes} min | "
            f"Theory: {module.theory_minutes} min | "
            f"Practical: {module.practical_minutes} min"
        ).bold = True

        if module.summary:

            document.add_paragraph(
                module.summary
            )

        # Topics and subtopics.

        if module.topics:

            document.add_heading(
                "Topics Covered",
                level=3
            )

            for topic in module.topics:

                paragraph = document.add_paragraph(
                    style="List Bullet"
                )

                paragraph.add_run(
                    topic.title
                ).bold = True

                for subtopic in topic.subtopics:

                    document.add_paragraph(
                        subtopic,
                        style="List Bullet 2"
                    )

        # Theory topics.

        if module.theory_topics:

            document.add_heading(
                "Theory Topics - 20%",
                level=3
            )

            add_bullets(
                module.theory_topics
            )

        # Practical activities.

        if module.practical_activities:

            document.add_heading(
                "Hands-on Practical Activities - 80%",
                level=3
            )

            add_bullets(
                module.practical_activities
            )

        # Real-world use cases.

        if module.use_cases:

            document.add_heading(
                "Real-World Use Cases",
                level=3
            )

            for index, use_case in enumerate(
                module.use_cases,
                start=1
            ):

                paragraph = document.add_paragraph()

                paragraph.paragraph_format.keep_with_next = True

                paragraph.add_run(
                    f"Use Case {index}: {use_case.title}"
                ).bold = True

                add_labelled_text(
                    "Problem",
                    use_case.description
                )

                add_labelled_text(
                    "Implementation",
                    use_case.implementation
                )

                add_labelled_text(
                    "Expected Outcome",
                    use_case.expected_outcome
                )

        if module.tools:

            add_labelled_text(
                "Tools and Technologies",
                ", ".join(module.tools)
            )

        if module.learning_outcomes:

            document.add_heading(
                "Learning Outcomes",
                level=3
            )

            add_bullets(
                module.learning_outcomes
            )

    # ==========================================
    # 10. FOOTER WITH PAGE NUMBER
    # ==========================================

    footer = section.footer.paragraphs[0]

    footer.add_run(
        "Training Curriculum | Page "
    )

    page_field = OxmlElement("w:fldSimple")

    page_field.set(
        qn("w:instr"),
        "PAGE"
    )

    footer._p.append(page_field)

    # ==========================================
    # 11. SAVE WORD DOCUMENT
    # ==========================================

    document.core_properties.title = toc.course_title

    document.core_properties.subject = (
        "Professional Training Syllabus"
    )

    document.save(str(output_path))

    return output_path
