"""
Pytest tests for Course Seed JSON Normalizer and Validator.
"""

import pytest
from main import normalize_course_seed


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def valid_course_seed():
    """Create a valid course seed for testing."""
    return {
        "book_title": "Introduction to Machine Learning",
        "chapters": [
            {
                "chapter_title": "Fundamentals",
                "chapter_summary": "This chapter covers the fundamental concepts of machine learning including supervised and unsupervised learning paradigms. Students will understand the basic terminology and applications.",
                "start_page": 1,
                "end_page": 25,
                "sections": [
                    {
                        "section_title": "What is ML?",
                        "section_summary": "An overview of machine learning and its applications in modern technology."
                    }
                ]
            }
        ]
    }


# ============================================================================
# VALID INPUT TESTS
# ============================================================================

def test_valid_input():
    """Test with completely valid course seed data."""
    data = valid_course_seed()
    result = normalize_course_seed(data)

    assert result["normalized"] is True
    assert result["validation"]["valid"] is True
    assert result["validation"]["severity"] == "pass"
    assert result["validation"]["flags"] == []
    assert len(result["course_seed"]["chapters"]) == 1


def test_valid_output_structure():
    """Test that output has the correct structure."""
    data = valid_course_seed()
    result = normalize_course_seed(data)

    # Check top-level structure
    assert "normalized" in result
    assert "course_seed" in result
    assert "validation" in result

    # Check course_seed structure
    course_seed = result["course_seed"]
    assert course_seed["source_type"] == "pdf_book"
    assert "book_title" in course_seed
    assert "chapters" in course_seed

    # Check validation structure
    validation = result["validation"]
    assert "valid" in validation
    assert "severity" in validation
    assert "flags" in validation
    assert "recommendations" in validation


# ============================================================================
# ERROR TESTS (should be invalid)
# ============================================================================

def test_missing_book_title():
    """Test that missing book title returns error."""
    data = valid_course_seed()
    data.pop("book_title")

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is False
    assert result["validation"]["severity"] == "error"
    assert "missing_book_title" in result["validation"]["flags"]


def test_missing_chapters():
    """Test that missing chapters returns error."""
    data = valid_course_seed()
    data.pop("chapters")

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is False
    assert result["validation"]["severity"] == "error"
    assert "missing_chapters" in result["validation"]["flags"]


def test_empty_chapters_list():
    """Test that empty chapters list returns error."""
    data = valid_course_seed()
    data["chapters"] = []

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is False
    assert result["validation"]["severity"] == "error"
    assert "missing_chapters" in result["validation"]["flags"]


def test_missing_chapter_title():
    """Test that missing chapter title returns error."""
    data = valid_course_seed()
    data["chapters"][0].pop("chapter_title")

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is False
    assert result["validation"]["severity"] == "error"
    assert "missing_chapter_title_1" in result["validation"]["flags"]


def test_duplicate_chapter_titles():
    """Test that duplicate chapter titles return error."""
    data = valid_course_seed()
    data["chapters"].append({
        "chapter_title": "Fundamentals",
        "chapter_summary": "Another chapter with same title",
        "start_page": 26,
        "end_page": 50
    })

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is False
    assert result["validation"]["severity"] == "error"
    assert "duplicate_chapter_title" in result["validation"]["flags"]


def test_invalid_page_range():
    """Test that end_page < start_page returns error."""
    data = valid_course_seed()
    data["chapters"][0]["start_page"] = 50
    data["chapters"][0]["end_page"] = 25

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is False
    assert result["validation"]["severity"] == "error"
    assert "invalid_page_range_chapter_1" in result["validation"]["flags"]


# ============================================================================
# WARNING TESTS (should be valid but with warnings)
# ============================================================================

def test_missing_page_range():
    """Test that missing page range triggers warning."""
    data = valid_course_seed()
    data["chapters"][0].pop("start_page")
    data["chapters"][0].pop("end_page")

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is True
    assert result["validation"]["severity"] == "warning"
    assert "missing_page_range_chapter_1" in result["validation"]["flags"]


def test_weak_chapter_summary():
    """Test that summary < 50 chars triggers warning."""
    data = valid_course_seed()
    data["chapters"][0]["chapter_summary"] = "Too short"

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is True
    assert result["validation"]["severity"] == "warning"
    assert "weak_chapter_summary_1" in result["validation"]["flags"]


def test_missing_chapter_summary():
    """Test that missing chapter summary triggers warning."""
    data = valid_course_seed()
    data["chapters"][0].pop("chapter_summary")

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is True
    assert result["validation"]["severity"] == "warning"
    assert "missing_chapter_summary_1" in result["validation"]["flags"]


def test_overlapping_page_ranges():
    """Test that overlapping page ranges trigger warning."""
    data = valid_course_seed()
    data["chapters"].append({
        "chapter_title": "Advanced Topics",
        "chapter_summary": "This chapter covers advanced machine learning topics and techniques used in production systems.",
        "start_page": 20,  # Overlaps with previous chapter (1-25)
        "end_page": 50
    })

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is True
    assert result["validation"]["severity"] == "warning"
    assert "overlapping_page_range_chapter_2" in result["validation"]["flags"]


def test_missing_sections():
    """Test that missing sections triggers warning."""
    data = valid_course_seed()
    data["chapters"][0].pop("sections")

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is True
    assert result["validation"]["severity"] == "warning"
    assert "missing_sections_chapter_1" in result["validation"]["flags"]


# ============================================================================
# NORMALIZATION TESTS (field name standardization)
# ============================================================================

def test_normalize_title_field():
    """Test that 'title' field is normalized to 'chapter_title'."""
    data = {
        "book_title": "Test Book",
        "chapters": [
            {
                "title": "Chapter 1",  # Use 'title' instead of 'chapter_title'
                "chapter_summary": "This is a detailed chapter summary that meets the minimum length requirement.",
                "start_page": 1,
                "end_page": 10
            }
        ]
    }

    result = normalize_course_seed(data)
    chapter = result["course_seed"]["chapters"][0]

    assert chapter["chapter_title"] == "Chapter 1"


def test_normalize_summary_field():
    """Test that 'summary' field is normalized to 'chapter_summary'."""
    data = {
        "book_title": "Test Book",
        "chapters": [
            {
                "chapter_title": "Chapter 1",
                "summary": "This is a detailed chapter summary that meets the minimum length requirement.",
                "start_page": 1,
                "end_page": 10
            }
        ]
    }

    result = normalize_course_seed(data)
    chapter = result["course_seed"]["chapters"][0]

    assert chapter["chapter_summary"] == "This is a detailed chapter summary that meets the minimum length requirement."


def test_normalize_page_start_end():
    """Test that 'page_start' and 'page_end' are normalized to 'start_page' and 'end_page'."""
    data = {
        "book_title": "Test Book",
        "chapters": [
            {
                "chapter_title": "Chapter 1",
                "chapter_summary": "This is a detailed chapter summary that meets the minimum length requirement.",
                "page_start": 1,
                "page_end": 10
            }
        ]
    }

    result = normalize_course_seed(data)
    chapter = result["course_seed"]["chapters"][0]

    assert chapter["start_page"] == 1
    assert chapter["end_page"] == 10


def test_clean_text_removes_extra_spaces():
    """Test that extra spaces and line breaks are cleaned."""
    data = {
        "book_title": "Test   Book   With   Spaces",
        "chapters": [
            {
                "chapter_title": "Chapter  1  Title",
                "chapter_summary": "This is a detailed chapter summary\n\nwith line breaks and multiple spaces   everywhere.",
                "start_page": 1,
                "end_page": 10
            }
        ]
    }

    result = normalize_course_seed(data)

    assert result["course_seed"]["book_title"] == "Test Book With Spaces"
    assert result["course_seed"]["chapters"][0]["chapter_title"] == "Chapter 1 Title"


def test_clean_book_path():
    """Test that PDF paths are converted to book titles."""
    data = {
        "book_title": "uploads/book6.pdf",
        "chapters": [
            {
                "chapter_title": "Chapter 1",
                "chapter_summary": "This is a detailed chapter summary that meets the minimum length requirement.",
                "start_page": 1,
                "end_page": 10
            }
        ]
    }

    result = normalize_course_seed(data)

    assert result["course_seed"]["book_title"] == "book6"


# ============================================================================
# AUTO-GENERATION TESTS
# ============================================================================

def test_auto_generate_chapter_number():
    """Test that chapter_number is auto-generated if missing."""
    data = valid_course_seed()
    # Don't include chapter_number in data

    result = normalize_course_seed(data)
    chapter = result["course_seed"]["chapters"][0]

    assert chapter["chapter_number"] == 1


def test_auto_generate_section_number():
    """Test that section_number is auto-generated if missing."""
    data = valid_course_seed()
    data["chapters"][0]["sections"][0].pop("section_number", None)

    result = normalize_course_seed(data)
    section = result["course_seed"]["chapters"][0]["sections"][0]

    assert section["section_number"] == "1.1"


def test_section_numbers_increment():
    """Test that multiple sections get proper section numbers."""
    data = valid_course_seed()
    data["chapters"][0]["sections"].extend([
        {
            "section_title": "Section 2",
            "section_summary": "Second section summary that is detailed."
        },
        {
            "section_title": "Section 3",
            "section_summary": "Third section summary that is detailed."
        }
    ])

    result = normalize_course_seed(data)
    sections = result["course_seed"]["chapters"][0]["sections"]

    assert sections[0]["section_number"] == "1.1"
    assert sections[1]["section_number"] == "1.2"
    assert sections[2]["section_number"] == "1.3"


# ============================================================================
# EDGE CASES
# ============================================================================

def test_multiple_chapters():
    """Test normalization of multiple chapters."""
    data = {
        "book_title": "Test Book",
        "chapters": [
            {
                "chapter_title": f"Chapter {i}",
                "chapter_summary": f"This is a detailed chapter summary for chapter {i} that meets requirements.",
                "start_page": i * 25 + 1,
                "end_page": (i + 1) * 25
            }
            for i in range(1, 4)
        ]
    }

    result = normalize_course_seed(data)

    assert result["validation"]["valid"] is True
    assert len(result["course_seed"]["chapters"]) == 3
    assert result["course_seed"]["chapters"][0]["chapter_number"] == 1
    assert result["course_seed"]["chapters"][1]["chapter_number"] == 2
    assert result["course_seed"]["chapters"][2]["chapter_number"] == 3


def test_invalid_chapter_skipped():
    """Test that invalid chapters (non-dict) are skipped."""
    data = {
        "book_title": "Test Book",
        "chapters": [
            {
                "chapter_title": "Valid Chapter",
                "chapter_summary": "This is a detailed chapter summary that meets minimum requirements.",
                "start_page": 1,
                "end_page": 10
            },
            "not a dict"  # Invalid chapter
        ]
    }

    result = normalize_course_seed(data)

    assert result["validation"]["severity"] == "warning"
    assert "invalid_chapter_2" in result["validation"]["flags"]
    # Only valid chapter should be in output
    assert len(result["course_seed"]["chapters"]) == 1


def test_source_locator_field_normalization():
    """Test that section source_locator is normalized from various fields."""
    data = valid_course_seed()
    data["chapters"][0]["sections"][0]["pages"] = "5-8"  # Use 'pages' instead of 'source_locator'

    result = normalize_course_seed(data)
    section = result["course_seed"]["chapters"][0]["sections"][0]

    assert section["source_locator"] == "5-8"


def test_candidate_topic_type_defaults():
    """Test that candidate_topic_type defaults to 'concept'."""
    data = valid_course_seed()
    # Don't include candidate_topic_type in section

    result = normalize_course_seed(data)
    section = result["course_seed"]["chapters"][0]["sections"][0]

    assert section["candidate_topic_type"] == "concept"


def test_page_conversion_to_int():
    """Test that page numbers are converted to integers."""
    data = {
        "book_title": "Test Book",
        "chapters": [
            {
                "chapter_title": "Chapter 1",
                "chapter_summary": "This is a detailed chapter summary that meets requirements.",
                "start_page": "5",  # String
                "end_page": "20"    # String
            }
        ]
    }

    result = normalize_course_seed(data)
    chapter = result["course_seed"]["chapters"][0]

    assert chapter["start_page"] == 5
    assert chapter["end_page"] == 20
    assert isinstance(chapter["start_page"], int)
    assert isinstance(chapter["end_page"], int)


def test_invalid_page_number_becomes_none():
    """Test that invalid page numbers are converted to None."""
    data = {
        "book_title": "Test Book",
        "chapters": [
            {
                "chapter_title": "Chapter 1",
                "chapter_summary": "This is a detailed chapter summary that meets requirements.",
                "start_page": "not a number",
                "end_page": "also not a number"
            }
        ]
    }

    result = normalize_course_seed(data)
    chapter = result["course_seed"]["chapters"][0]

    assert chapter["start_page"] is None
    assert chapter["end_page"] is None


# ============================================================================
# RECOMMENDATIONS TESTS
# ============================================================================

def test_recommendations_for_errors():
    """Test that errors produce recommendations."""
    data = valid_course_seed()
    data.pop("book_title")

    result = normalize_course_seed(data)

    assert len(result["validation"]["recommendations"]) > 0
    assert any("book title" in rec.lower() for rec in result["validation"]["recommendations"])


def test_recommendations_for_weak_summary():
    """Test that weak summaries produce recommendations."""
    data = valid_course_seed()
    data["chapters"][0]["chapter_summary"] = "Too short"

    result = normalize_course_seed(data)

    assert len(result["validation"]["recommendations"]) > 0
    assert any("expand" in rec.lower() or "summary" in rec.lower() for rec in result["validation"]["recommendations"])