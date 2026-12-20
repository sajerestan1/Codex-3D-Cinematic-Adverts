"""Build private acceptance criteria and enforce the editorial scorecard."""

WEIGHTS = {
    "image_quality": 15,
    "continuity": 15,
    "animation": 15,
    "storytelling": 15,
    "voice": 15,
    "sound": 10,
    "readability": 10,
    "technical_export": 5,
}
MINIMUM = 95


def narrated(target):
    return target["audio"] in ("clonevoice", "supplied")


def check_sheet(target):
    checks = {"screen_text": [{"text": "", "start": None, "end": None, "box": []}],
              "no_screen_text_reason": ""}
    if narrated(target):
        checks.update(script="", speech_language="en")
    return checks


def score_template(target):
    result = {}
    for key, maximum in WEIGHTS.items():
        if key == "voice" and not narrated(target):
            continue
        if key == "sound" and target["audio"] == "silent":
            continue
        result[key] = {"maximum": maximum, "points": None, "evidence": ""}
    result["technical_export"].update(points=5, evidence="Passed the automated export checks.")
    return result


def score_review(report, target):
    if report.get("unresolved_defects") != []:
        raise ValueError("Resolve critical defects and explicitly record an empty list after review.")
    actual = report["scorecard"]
    expected = score_template(target)
    if actual.keys() != expected.keys():
        raise ValueError("Use all applicable categories in the generated scorecard.")
    awarded = available = 0
    evidence = set()
    for key, spec in expected.items():
        row = actual[key]
        maximum = spec["maximum"]
        value, note = row["points"], row["evidence"]
        if row.get("maximum") != maximum or type(value) is not int or not 0 <= value <= maximum:
            raise ValueError(f"Score {key} with an integer from 0 to {maximum}.")
        if key == "technical_export" and row != spec:
            raise ValueError("Keep the computed technical result unchanged.")
        if not isinstance(note, str) or len(note.strip()) < 15 or note.strip().casefold() in evidence:
            raise ValueError(f"Give specific, distinct evidence for {key}.")
        evidence.add(note.strip().casefold())
        awarded += value
        available += maximum
    if awarded * 100 < MINIMUM * available:
        raise ValueError(f"Scored {awarded}/{available}, below {MINIMUM}%. Repair and inspect again.")
    return 100 * awarded / available
