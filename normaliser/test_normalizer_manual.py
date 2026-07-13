"""
Manual test script to try the normalizer with sample JSON.
Run this to see the normalizer in action before running full tests.
"""

import json
from main import normalize_course_seed

# Load sample extracted JSON
with open("sample_extracted.json", "r") as f:
    sample_data = json.load(f)

print("=" * 80)
print("NORMALIZER TEST")
print("=" * 80)

print("\n📥 INPUT (Raw Extracted JSON):")
print(json.dumps(sample_data, indent=2))

print("\n" + "=" * 80)
print("Processing...\n")

# Run normalizer
result = normalize_course_seed(sample_data)

print("✅ NORMALIZER OUTPUT:\n")
print(json.dumps(result, indent=2))

print("\n" + "=" * 80)
print("VALIDATION REPORT")
print("=" * 80)

validation = result["validation"]
course_seed = result["course_seed"]

print(f"\n📋 Book Title: {course_seed['book_title']}")
print(f"📚 Chapters: {len(course_seed['chapters'])}")

print(f"\n✓ Valid: {validation['valid']}")
print(f"⚠️  Severity: {validation['severity'].upper()}")

if validation["flags"]:
    print(f"\n🚩 Issues Found ({len(validation['flags'])}):")
    for flag in validation["flags"]:
        print(f"   - {flag}")

if validation["recommendations"]:
    print(f"\n💡 Recommendations ({len(validation['recommendations'])}):")
    for rec in validation["recommendations"]:
        print(f"   - {rec}")

print("\n" + "=" * 80)
print("NORMALIZED CHAPTERS")
print("=" * 80)

for chapter in course_seed["chapters"]:
    print(f"\n📖 Chapter {chapter['chapter_number']}: {chapter['chapter_title']}")
    print(f"   Pages: {chapter['start_page']} - {chapter['end_page']}")
    print(f"   Summary: {chapter['chapter_summary'][:100]}...")
    print(f"   Sections: {len(chapter['sections'])}")
    
    for section in chapter["sections"]:
        print(f"      - {section['section_number']}: {section['section_title']}")

print("\n" + "=" * 80)