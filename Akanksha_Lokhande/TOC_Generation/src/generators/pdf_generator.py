
"""Generate compact and practical-oriented professional training PDFs."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from src.ai.response_parser import CourseTOC
from src.processing.schedule_generator import CourseSchedule


# ==================================================
# 1. MAIN PDF GENERATION FUNCTION
# ==================================================

def generate_pdf_file(
    html_content: str,
    toc: CourseTOC,
    schedule: CourseSchedule,
    templates_dir: Path,
    output_path: Path,
    engine: str = "auto",
) -> tuple[Path, str]:

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if engine == "weasyprint":

        from weasyprint import HTML

        HTML(
            string=html_content,
            base_url=str(templates_dir)
        ).write_pdf(str(output_path))

        return output_path, "weasyprint"

    # Use ReportLab for the compact PDF design.

    _render_with_reportlab(
        toc=toc,
        schedule=schedule,
        output_path=output_path
    )

    return output_path, "reportlab"


# ==================================================
# 2. REPORTLAB PDF GENERATOR
# ==================================================

def _render_with_reportlab(
    toc: CourseTOC,
    schedule: CourseSchedule,
    output_path: Path,
) -> None:

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm

    from reportlab.lib.styles import (
        getSampleStyleSheet,
        ParagraphStyle
    )

    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        HRFlowable
    )

    # ==============================================
    # 3. COLOR CONFIGURATION
    # ==============================================

    NAVY = colors.HexColor("#142B49")
    TEAL = colors.HexColor("#0D9488")
    DARK = colors.HexColor("#243447")
    MUTED = colors.HexColor("#64748B")
    LIGHT = colors.HexColor("#F1F5F9")
    BORDER = colors.HexColor("#CBD5E1")
    WHITE = colors.white

    PAGE_WIDTH, PAGE_HEIGHT = A4

    LEFT_MARGIN = 16 * mm
    RIGHT_MARGIN = 16 * mm

    CONTENT_WIDTH = (
        PAGE_WIDTH
        - LEFT_MARGIN
        - RIGHT_MARGIN
        - 12
    )

    # ==============================================
    # 4. DOCUMENT CONFIGURATION
    # ==============================================

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=RIGHT_MARGIN,
        leftMargin=LEFT_MARGIN,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=toc.course_title,
        subject="Professional Training Syllabus",
        author="Training Curriculum"
    )

    story = []

    styles = getSampleStyleSheet()

    # ==============================================
    # 5. CUSTOM TEXT STYLES
    # ==============================================

    styles.add(
        ParagraphStyle(
            name="CourseTitle",
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=29,
            textColor=NAVY,
            spaceAfter=5,
            keepWithNext=True
        )
    )

    styles.add(
        ParagraphStyle(
            name="CourseSubtitle",
            fontName="Helvetica",
            fontSize=10,
            leading=13,
            textColor=MUTED,
            spaceAfter=8
        )
    )

    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=NAVY,
            spaceBefore=10,
            spaceAfter=5,
            keepWithNext=True
        )
    )

    styles.add(
        ParagraphStyle(
            name="ModuleHeading",
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=16,
            textColor=NAVY,
            spaceBefore=10,
            spaceAfter=4,
            keepWithNext=True
        )
    )

    styles.add(
        ParagraphStyle(
            name="SubHeading",
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=13,
            textColor=TEAL,
            spaceBefore=5,
            spaceAfter=3,
            keepWithNext=True
        )
    )

    styles.add(
        ParagraphStyle(
            name="BodyCompact",
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=DARK,
            spaceAfter=4
        )
    )

    styles.add(
        ParagraphStyle(
            name="BulletCompact",
            fontName="Helvetica",
            fontSize=9.5,
            leading=12.5,
            textColor=DARK,
            leftIndent=12,
            firstLineIndent=-8,
            spaceAfter=2
        )
    )

    styles.add(
        ParagraphStyle(
            name="SubtopicCompact",
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=DARK,
            leftIndent=22,
            firstLineIndent=-8,
            spaceAfter=2
        )
    )

    styles.add(
        ParagraphStyle(
            name="SmallText",
            fontName="Helvetica",
            fontSize=8.5,
            leading=11,
            textColor=MUTED,
            spaceAfter=3
        )
    )

    styles.add(
        ParagraphStyle(
            name="TableHeader",
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            textColor=WHITE
        )
    )

    styles.add(
        ParagraphStyle(
            name="TableBody",
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=DARK
        )
    )

    styles.add(
        ParagraphStyle(
            name="StatLabel",
            fontName="Helvetica",
            fontSize=8,
            leading=11,
            textColor=MUTED,
            alignment=1
        )
    )

    styles.add(
        ParagraphStyle(
            name="StatValue",
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=NAVY,
            alignment=1
        )
    )

    styles.add(
        ParagraphStyle(
            name="RatioText",
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            textColor=WHITE,
            alignment=1
        )
    )

    styles.add(
        ParagraphStyle(
            name="UseCaseHeading",
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=13,
            textColor=NAVY,
            spaceBefore=4,
            spaceAfter=3,
            keepWithNext=True
        )
    )

    # ==============================================
    # 6. HELPER FUNCTIONS
    # ==============================================

    def safe(value):

        if value is None:
            return ""

        return escape(str(value))

    def format_minutes(minutes):

        hours, remaining = divmod(
            int(minutes),
            60
        )

        if hours and remaining:
            return f"{hours}h {remaining}m"

        if hours:
            return f"{hours}h"

        return f"{remaining}m"

    def add_paragraph(
        value,
        style="BodyCompact"
    ):

        if value:

            story.append(
                Paragraph(
                    safe(value),
                    styles[style]
                )
            )

    def add_heading(value):

        story.append(
            Paragraph(
                safe(value),
                styles["SectionHeading"]
            )
        )

    def add_subheading(value):

        story.append(
            Paragraph(
                safe(value),
                styles["SubHeading"]
            )
        )

    def add_bullets(values):

        for value in values:

            story.append(
                Paragraph(
                    f"&bull; {safe(value)}",
                    styles["BulletCompact"]
                )
            )

    def add_labelled_text(label, value):

        if value:

            story.append(
                Paragraph(
                    f"<b>{safe(label)}:</b> "
                    f"{safe(value)}",
                    styles["BodyCompact"]
                )
            )

    def add_separator():

        story.append(
            HRFlowable(
                width="100%",
                thickness=0.5,
                color=BORDER,
                spaceBefore=4,
                spaceAfter=4
            )
        )

    # ==============================================
    # 7. FLATTEN ALL MODULES
    # ==============================================

    modules = [
        module
        for item in schedule.days
        for module in item.day.modules
    ]

    total_theory = toc.total_theory_minutes

    total_practical = toc.total_practical_minutes

    total_instruction = (
        total_theory + total_practical
    )

    practical_ratio = (
        total_practical / total_instruction
        if total_instruction
        else 0
    )

    theory_ratio = (
        total_theory / total_instruction
        if total_instruction
        else 0
    )

    # ==============================================
    # 8. COURSE TITLE
    # ==============================================

    story.append(
        Paragraph(
            safe(toc.course_title),
            styles["CourseTitle"]
        )
    )

    story.append(
        Paragraph(
            "Professional Training Curriculum",
            styles["CourseSubtitle"]
        )
    )

    add_separator()

    # ==============================================
    # 9. COMPACT COURSE OVERVIEW
    # ==============================================

    add_heading("01 / Course Overview")

    overview_data = [

        [
            Paragraph(
                "DURATION",
                styles["StatLabel"]
            ),

            Paragraph(
                "MODULES",
                styles["StatLabel"]
            ),

            Paragraph(
                "TOTAL INSTRUCTION",
                styles["StatLabel"]
            )
        ],

        [
            Paragraph(
                safe(toc.metadata.duration),
                styles["StatValue"]
            ),

            Paragraph(
                str(len(modules)),
                styles["StatValue"]
            ),

            Paragraph(
                safe(
                    schedule.total_instruction_formatted
                ),
                styles["StatValue"]
            )
        ]
    ]

    overview_table = Table(
        overview_data,
        colWidths=[
            CONTENT_WIDTH / 3,
            CONTENT_WIDTH / 3,
            CONTENT_WIDTH / 3
        ]
    )

    overview_table.setStyle(
        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, -1),
                LIGHT
            ),

            (
                "BOX",
                (0, 0),
                (-1, -1),
                0.5,
                BORDER
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                5
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                5
            )
        ])
    )

    story.append(overview_table)

    story.append(Spacer(1, 7))

    # ==============================================
    # 10. PRACTICAL AND THEORY DISTRIBUTION
    # ==============================================

    add_subheading("Learning Methodology")

    if total_practical > 0 and total_theory > 0:

        ratio_data = [[

            Paragraph(
                f"Practical {practical_ratio:.0%}",
                styles["RatioText"]
            ),

            Paragraph(
                f"Theory {theory_ratio:.0%}",
                styles["RatioText"]
            )
        ]]

        practical_width = max(
            75,
            CONTENT_WIDTH * practical_ratio
        )

        practical_width = min(
            practical_width,
            CONTENT_WIDTH - 75
        )

        theory_width = (
            CONTENT_WIDTH - practical_width
        )

        ratio_table = Table(
            ratio_data,
            colWidths=[
                practical_width,
                theory_width
            ]
        )

        ratio_table.setStyle(
            TableStyle([

                (
                    "BACKGROUND",
                    (0, 0),
                    (0, 0),
                    TEAL
                ),

                (
                    "BACKGROUND",
                    (1, 0),
                    (1, 0),
                    NAVY
                ),

                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                )
            ])
        )

        story.append(ratio_table)

    else:

        add_paragraph(
            f"Practical: {practical_ratio:.0%} | "
            f"Theory: {theory_ratio:.0%}"
        )

    story.append(Spacer(1, 4))

    add_paragraph(
        f"Practical: {format_minutes(total_practical)}"
        f" | Theory: {format_minutes(total_theory)}"
        f" | Real-world use cases: {toc.total_use_cases}",
        "SmallText"
    )

    # ==============================================
    # 11. EXECUTIVE SUMMARY
    # ==============================================

    if toc.executive_summary:

        add_heading("02 / Executive Summary")

        add_paragraph(
            toc.executive_summary
        )

    # ==============================================
    # 12. LEARNING OBJECTIVES
    # ==============================================

    if toc.learning_objectives:

        add_heading("03 / Learning Objectives")

        add_bullets(
            toc.learning_objectives
        )

    # ==============================================
    # 13. CLICKABLE TABLE OF CONTENTS
    # ==============================================

    add_heading("04 / Table of Contents")

    toc_data = [[

        Paragraph(
            "Module",
            styles["TableHeader"]
        ),

        Paragraph(
            "Module Title",
            styles["TableHeader"]
        ),

        Paragraph(
            "Duration",
            styles["TableHeader"]
        )
    ]]

    for index, module in enumerate(
        modules,
        start=1
    ):

        module_link = (
            f'<link href="#module-{index}" '
            f'color="#142B49">'
            f'{safe(module.title)}'
            f'</link>'
        )

        toc_data.append([

            Paragraph(
                safe(module.module_code),
                styles["TableBody"]
            ),

            Paragraph(
                module_link,
                styles["TableBody"]
            ),

            Paragraph(
                format_minutes(
                    module.duration_minutes
                ),
                styles["TableBody"]
            )
        ])

    toc_table = Table(
        toc_data,
        colWidths=[
            CONTENT_WIDTH * 0.15,
            CONTENT_WIDTH * 0.65,
            CONTENT_WIDTH * 0.20
        ],
        repeatRows=1
    )

    toc_table.setStyle(
        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                NAVY
            ),

            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [WHITE, LIGHT]
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                BORDER
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                5
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                5
            )
        ])
    )

    story.append(toc_table)

    # No forced page break after the table of contents.

    # ==============================================
    # 14. DETAILED COURSE CONTENT
    # ==============================================

    add_heading("05 / Detailed Course Content")

    for index, module in enumerate(
        modules,
        start=1
    ):

        # Clickable module destination.

        story.append(
            Paragraph(
                f'<a name="module-{index}"/>'
                f'{safe(module.module_code)} | '
                f'{safe(module.title)}',
                styles["ModuleHeading"]
            )
        )

        # Module duration and learning distribution.

        story.append(
            Paragraph(
                f"<b>Duration:</b> "
                f"{format_minutes(module.duration_minutes)}"
                f" | <b>Theory:</b> "
                f"{format_minutes(module.theory_minutes)}"
                f" | <b>Practical:</b> "
                f"{format_minutes(module.practical_minutes)}",
                styles["SmallText"]
            )
        )

        if module.delivery_format:

            add_labelled_text(
                "Delivery Format",
                module.delivery_format
            )

        # Module summary.

        if module.summary:

            add_paragraph(
                module.summary
            )

        # ==========================================
        # 15. TOPICS AND SUBTOPICS
        # ==========================================

        if module.topics:

            add_subheading("Topics Covered")

            for topic in module.topics:

                story.append(
                    Paragraph(
                        f"&bull; <b>"
                        f"{safe(topic.title)}"
                        f"</b>",
                        styles["BulletCompact"]
                    )
                )

                for subtopic in topic.subtopics:

                    story.append(
                        Paragraph(
                            f"- {safe(subtopic)}",
                            styles["SubtopicCompact"]
                        )
                    )

        # ==========================================
        # 16. THEORY TOPICS
        # ==========================================

        if module.theory_topics:

            add_subheading(
                "Theory Topics - 20%"
            )

            add_bullets(
                module.theory_topics
            )

        # ==========================================
        # 17. PRACTICAL ACTIVITIES
        # ==========================================

        if module.practical_activities:

            add_subheading(
                "Hands-on Practical Activities - 80%"
            )

            add_bullets(
                module.practical_activities
            )

        # ==========================================
        # 18. REAL-WORLD USE CASES
        # ==========================================

        if module.use_cases:

            add_subheading(
                "Real-World Use Cases"
            )

            for case_index, use_case in enumerate(
                module.use_cases,
                start=1
            ):

                story.append(
                    Paragraph(
                        f"Use Case {case_index}: "
                        f"{safe(use_case.title)}",
                        styles["UseCaseHeading"]
                    )
                )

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

        # ==========================================
        # 19. TOOLS AND TECHNOLOGIES
        # ==========================================

        if module.tools:

            add_labelled_text(
                "Tools and Technologies",
                ", ".join(module.tools)
            )

        # ==========================================
        # 20. LEARNING OUTCOMES
        # ==========================================

        if module.learning_outcomes:

            add_subheading(
                "Learning Outcomes"
            )

            add_bullets(
                module.learning_outcomes
            )

        if index < len(modules):

            add_separator()

    # ==============================================
    # 21. PAGE HEADER AND FOOTER
    # ==============================================

    def draw_header_footer(canvas, doc):

        canvas.saveState()

        # Header.

        canvas.setFont(
            "Helvetica-Bold",
            8
        )

        canvas.setFillColor(NAVY)

        canvas.drawString(
            LEFT_MARGIN,
            PAGE_HEIGHT - 10 * mm,
            "PROFESSIONAL TRAINING SYLLABUS"
        )

        canvas.setStrokeColor(BORDER)

        canvas.setLineWidth(0.5)

        canvas.line(
            LEFT_MARGIN,
            PAGE_HEIGHT - 12 * mm,
            PAGE_WIDTH - RIGHT_MARGIN,
            PAGE_HEIGHT - 12 * mm
        )

        # Footer.

        canvas.line(
            LEFT_MARGIN,
            13 * mm,
            PAGE_WIDTH - RIGHT_MARGIN,
            13 * mm
        )

        canvas.setFont(
            "Helvetica",
            8
        )

        canvas.setFillColor(MUTED)

        canvas.drawString(
            LEFT_MARGIN,
            9 * mm,
            "Professional Training Curriculum"
        )

        canvas.drawRightString(
            PAGE_WIDTH - RIGHT_MARGIN,
            9 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    # ==============================================
    # 22. BUILD AND SAVE PDF
    # ==============================================

    document.build(
        story,
        onFirstPage=draw_header_footer,
        onLaterPages=draw_header_footer
    )
