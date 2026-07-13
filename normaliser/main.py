import os
import re
from typing import Any, Dict, List, Optional

from fastapi import FastAPI

app = FastAPI(title="Course Seed JSON Normalizer and Validator")


def clean_text(value: Any) -> str:
    if value is None:
        return ""

    # Remove extra spaces and line breaks.
    return " ".join(str(value).split()).strip()


def clean_page(value: Any) -> Optional[int]:
    if value in [None, ""]:
        return None

    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def get_book_title(data: Dict[str, Any]) -> str:
    title = (
        data.get("book_title")
        or data.get("title")
        or data.get("book")
        or ""
    )

    title = clean_text(title)

    # Convert "uploads/book6.pdf" into "book6".
    if title:
        title = os.path.basename(title)
        title = os.path.splitext(title)[0]

    return title


def get_chapters(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    chapters = (
        data.get("chapters")
        or data.get("chapter_summaries")
        or data.get("chapter_data")
        or []
    )

    if not isinstance(chapters, list):
        return []

    return chapters


@app.post("/normalize-course-seed")
def normalize_course_seed(data: Dict[str, Any]):
    errors = []
    warnings = []
    recommendations = []

    book_title = get_book_title(data)
    raw_chapters = get_chapters(data)

    if not book_title:
        errors.append("missing_book_title")
        recommendations.append("Add a valid book title.")

    if not raw_chapters:
        errors.append("missing_chapters")
        recommendations.append("Add at least one chapter.")

    normalized_chapters = []
    seen_chapter_titles = set()
    previous_end_page = None

    for chapter_index, chapter in enumerate(raw_chapters, start=1):
        if not isinstance(chapter, dict):
            warnings.append(f"invalid_chapter_{chapter_index}")
            recommendations.append(
                f"Chapter {chapter_index} must be a JSON object."
            )
            continue

        chapter_number = (
            chapter.get("chapter_number")
            or chapter_index
        )

        chapter_title = clean_text(
            chapter.get("chapter_title")
            or chapter.get("title")
            or chapter.get("name")
        )

        chapter_summary = clean_text(
            chapter.get("chapter_summary")
            or chapter.get("summary")
            or chapter.get("description")
        )

        start_page = clean_page(
            chapter.get("start_page")
            or chapter.get("page_start")
        )

        end_page = clean_page(
            chapter.get("end_page")
            or chapter.get("page_end")
        )

        if not chapter_title:
            errors.append(
                f"missing_chapter_title_{chapter_number}"
            )
            recommendations.append(
                f"Add a title for chapter {chapter_number}."
            )

        duplicate_title = chapter_title.lower()

        if chapter_title and duplicate_title in seen_chapter_titles:
            errors.append("duplicate_chapter_title")
            recommendations.append(
                f"Remove or rename the duplicate chapter "
                f"'{chapter_title}'."
            )
        elif chapter_title:
            seen_chapter_titles.add(duplicate_title)

        if not chapter_summary:
            warnings.append(
                f"missing_chapter_summary_{chapter_number}"
            )
            recommendations.append(
                f"Add a summary for chapter {chapter_number}."
            )
        elif len(chapter_summary) < 50:
            warnings.append(
                f"weak_chapter_summary_{chapter_number}"
            )
            recommendations.append(
                f"Expand the summary for chapter {chapter_number}."
            )

        if start_page is None or end_page is None:
            warnings.append(
                f"missing_page_range_chapter_{chapter_number}"
            )
            recommendations.append(
                f"Add start_page and end_page for chapter "
                f"{chapter_number}."
            )

        if (
            start_page is not None
            and end_page is not None
            and end_page < start_page
        ):
            errors.append(
                f"invalid_page_range_chapter_{chapter_number}"
            )
            recommendations.append(
                f"Chapter {chapter_number} end_page must be "
                f"greater than or equal to start_page."
            )

        if (
            previous_end_page is not None
            and start_page is not None
            and start_page <= previous_end_page
        ):
            warnings.append(
                f"overlapping_page_range_chapter_{chapter_number}"
            )
            recommendations.append(
                f"Check the page range for chapter {chapter_number}."
            )

        if end_page is not None:
            previous_end_page = end_page

        raw_sections = chapter.get("sections") or []

        if not isinstance(raw_sections, list):
            raw_sections = []
            warnings.append(
                f"invalid_sections_chapter_{chapter_number}"
            )

        normalized_sections = []

        for section_index, section in enumerate(
            raw_sections,
            start=1
        ):
            if not isinstance(section, dict):
                continue

            section_number = (
                section.get("section_number")
                or f"{chapter_number}.{section_index}"
            )

            section_title = clean_text(
                section.get("section_title")
                or section.get("title")
                or section.get("name")
            )

            section_summary = clean_text(
                section.get("section_summary")
                or section.get("summary")
                or section.get("description")
            )

            source_locator = clean_text(
                section.get("source_locator")
                or section.get("pages")
                or section.get("page_reference")
            )

            candidate_topic_type = clean_text(
                section.get("candidate_topic_type")
                or section.get("topic_type")
                or "concept"
            )

            if not section_title:
                warnings.append(
                    f"missing_section_title_{section_number}"
                )

            if not section_summary:
                warnings.append(
                    f"missing_section_summary_{section_number}"
                )

            normalized_sections.append({
                "section_number": str(section_number),
                "section_title": section_title,
                "section_summary": section_summary,
                "source_locator": source_locator,
                "candidate_topic_type": candidate_topic_type
            })

        if not normalized_sections:
            warnings.append(
                f"missing_sections_chapter_{chapter_number}"
            )
            recommendations.append(
                f"Add sections to chapter {chapter_number} "
                "when section data is available."
            )

        normalized_chapters.append({
            "chapter_number": chapter_number,
            "chapter_title": chapter_title,
            "chapter_summary": chapter_summary,
            "start_page": start_page,
            "end_page": end_page,
            "sections": normalized_sections
        })

    flags = list(dict.fromkeys(errors + warnings))
    recommendations = list(dict.fromkeys(recommendations))

    if errors:
        severity = "error"
    elif warnings:
        severity = "warning"
    else:
        severity = "pass"

    return {
        "normalized": True,
        "course_seed": {
            "source_type": "pdf_book",
            "book_title": book_title,
            "chapters": normalized_chapters
        },
        "validation": {
            "valid": len(errors) == 0,
            "severity": severity,
            "flags": flags,
            "recommendations": recommendations
        }
    }