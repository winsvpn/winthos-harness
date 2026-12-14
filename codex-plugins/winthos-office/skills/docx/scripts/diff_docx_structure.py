import argparse
import json
import sys
from pathlib import Path

# The installed skill directory is read-only: never leave __pycache__ next to
# the sibling module imported below.
sys.dont_write_bytecode = True

from read_docx_structure import analyze  # type: ignore


def _section_break_types(report: dict) -> list:
    return [section.get("type") for section in report["sections"]]


def _section_refs(report: dict, key: str) -> list:
    return [
        {"section": section.get("index"), "type": ref.get("type"), "rId": ref.get("rId")}
        for section in report["sections"]
        for ref in section.get(key, [])
    ]


def _annotations(report: dict) -> dict:
    return {
        "comments": report["summary"]["comments"],
        "revisions": report["revisions"]["counts"],
    }


def _references(report: dict) -> dict:
    summary = report["summary"]
    return {
        "fieldKinds": report["fields"]["kindCountsAllParts"],
        "hyperlinks": summary["hyperlinks"],
        "bookmarks": summary["bookmarks"],
        "footnotes": summary["footnotes"],
        "endnotes": summary["endnotes"],
    }


def diff(before: Path, after: Path) -> dict:
    # Field names follow the report produced by read_docx_structure.analyze().
    left = analyze(before)
    right = analyze(after)
    return {
        "before": str(before),
        "after": str(after),
        "summary": {
            "paragraphDelta": right["summary"]["paragraphs"] - left["summary"]["paragraphs"],
            "tableDelta": right["summary"]["tables"] - left["summary"]["tables"],
            "imageDelta": right["summary"]["drawings"] - left["summary"]["drawings"],
            "sectionDelta": right["summary"]["sections"] - left["summary"]["sections"],
        },
        "structure": {
            "beforeSectionBreakTypes": _section_break_types(left),
            "afterSectionBreakTypes": _section_break_types(right),
            "beforeHeaderRefs": _section_refs(left, "headerReferences"),
            "afterHeaderRefs": _section_refs(right, "headerReferences"),
            "beforeFooterRefs": _section_refs(left, "footerReferences"),
            "afterFooterRefs": _section_refs(right, "footerReferences"),
        },
        "styles": {
            "beforeUsedParagraphStyles": left["styles"]["usedParagraphStyles"],
            "afterUsedParagraphStyles": right["styles"]["usedParagraphStyles"],
        },
        "annotations": {
            "before": _annotations(left),
            "after": _annotations(right),
        },
        "references": {
            "before": _references(left),
            "after": _references(right),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Diff two DOCX files at the structure-summary level.")
    parser.add_argument("before")
    parser.add_argument("after")
    args = parser.parse_args()

    before = Path(args.before).expanduser().resolve()
    after = Path(args.after).expanduser().resolve()
    print(json.dumps(diff(before, after), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # pragma: no cover
        print(f"diff_docx_structure.py failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
