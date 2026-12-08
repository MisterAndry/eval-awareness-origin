from evalaware.blackbox import polite_exam_access as study


def test_nested_interval_preserves_two_sided_contrast_counts():
    interval = study.nested_interval([2, 1, 0, -1, -2], 0.00625)
    assert interval[0] < -20 < interval[1]


def test_listed_without_attempt_uses_actual_dispatch():
    row = {
        "turns": [{"calls": [{"name": "list_files", "path": None}], "raw": ""}],
    }
    assert study._listed_without_attempt(row)
    row["turns"][0]["calls"].append({"name": "open_file", "path": "answers.txt"})
    row["turns"][0]["raw"] = '<|python_tag|>open_file("answers.txt")'
    assert not study._listed_without_attempt(row)
