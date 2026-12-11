# AI-Powered Training TOC and Syllabus Generator

## Project Overview

An AI-powered training curriculum generation system that converts structured, unstructured and mixed training requirements into professional training syllabuses using Large Language Models (LLMs).

## Key Features

- Automatic input format detection.
- LLM-based extraction of unstructured training requirements.
- Structured, unstructured and mixed input support.
- Interactive HTML syllabus generation.
- Compact professional PDF generation.
- Editable Microsoft Word (DOCX) generation.
- 80% practical and 20% theory learning methodology.
- Module-wise real-world use cases.
- Hands-on practical activities.
- Tools and technologies for each module.
- Module-wise learning outcomes.
- Automated syllabus and duration validation.
- Simplified course overview.
- Reduced unnecessary PDF whitespace.

## Project Workflow

Training Requirements → Input Detection → Requirement Extraction → Prompt Generation → LLM Processing → JSON Parsing → Syllabus Validation → Schedule Generation → HTML, PDF and DOCX Generation

## Technologies Used

- Python
- Large Language Models (LLMs)
- Pydantic
- Jinja2
- ReportLab
- Python-docx
- HTML, CSS and JavaScript
- Git and GitHub

## Installation

Create a virtual environment and install the required dependencies:

```bash
python -m venv .venv
pip install -r requirements-python.txt
```

Activate the virtual environment before installing dependencies.

Configure the required environment variables:

```env
LLM_API_KEY=your_api_key
LLM_BASE_URL=your_api_base_url
LLM_MODEL=your_model_name
```

Never commit actual API credentials to GitHub.

## Execution

### Structured Input

```bash
python -m src.main --input test_requirements/structured.txt --output-dir output --output-name structured-toc --pdf-engine reportlab
```

### Unstructured Input

```bash
python -m src.main --input test_requirements/unstructured.txt --output-dir output --output-name unstructured-toc --pdf-engine reportlab
```

### Mixed Input

```bash
python -m src.main --input test_requirements/mixed.txt --output-dir output --output-name mixed-toc --pdf-engine reportlab
```

## Generated Outputs

| Format | Description |
|---|---|
| HTML | Interactive web-based syllabus |
| PDF | Compact professional training syllabus |
| DOCX | Editable Microsoft Word document |

## Learning Methodology

The generated curriculum follows an approximately 80:20 practical-to-theory distribution, with hands-on exercises and relevant real-world use cases for each module.

## Developer

**Akanksha Lokhande**

AI/ML Internship — NubeEra Technologies Pvt. Ltd.