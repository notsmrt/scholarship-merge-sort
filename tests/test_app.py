# Tests for the merge sort and input checking
# sorted() is only used here to check my answers
# run with: python -m pytest -v

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import calculate_score, merge_sort, read_table, run_sort


def student(name, score, id=0):
    return {"name": name, "gpa": 0, "hours": 0, "essay": 0, "score": score, "id": id}


def names(students):
    return [s["name"] for s in students]


def python_sort(students):
    return sorted(students, key=lambda s: -s["score"])


def test_empty():
    assert merge_sort([]) == []


def test_one_student():
    data = [student("A", 50)]
    assert merge_sort(data) == data


def test_two_students():
    data = [student("A", 10), student("B", 90)]
    assert names(merge_sort(data)) == ["B", "A"]


def test_already_sorted():
    data = [student(str(i), 100 - i) for i in range(10)]
    assert merge_sort(data) == data


def test_reversed():
    data = [student(str(i), i) for i in range(10)]
    assert merge_sort(data) == python_sort(data)


def test_all_same_score():
    data = [student(c, 75) for c in "ABCDEF"]
    assert names(merge_sort(data)) == list("ABCDEF")


def test_ties_keep_order():
    data = [student("A", 80), student("B", 90), student("C", 80), student("D", 90)]
    assert names(merge_sort(data)) == ["B", "D", "A", "C"]


def test_random_lists():
    rng = random.Random(121)
    for size in range(31):
        for _ in range(20):
            data = [student(f"s{i}", rng.randint(0, 20)) for i in range(size)]
            assert merge_sort(data) == python_sort(data)


def test_original_list_unchanged():
    data = [student("A", 1), student("B", 2)]
    before = data.copy()
    merge_sort(data)
    assert data == before


def test_first_and_last_step():
    data = [student(str(i), random.randint(0, 100)) for i in range(12)]
    steps = []
    result = merge_sort(data, steps)
    assert steps[0]["kind"] == "start"
    assert steps[0]["arr"] == data
    assert steps[-1]["kind"] == "done"
    assert steps[-1]["arr"] == result


def test_no_student_lost_in_any_step():
    data = [student(str(i), random.randint(0, 100), i) for i in range(15)]
    steps = []
    merge_sort(data, steps)
    ids = list(range(15))
    for step in steps:
        assert sorted(s["id"] for s in step["arr"]) == ids


def test_score_limits():
    assert calculate_score(4.3, 100, 100) == 100
    assert calculate_score(0, 0, 0) == 0
    # hours over 100 are capped
    assert calculate_score(4.3, 500, 100) == 100


def test_good_rows():
    students, errors = read_table([["Ava", 3.9, 40, 88], ["Liam", "4.1", "10", "70"]])
    assert errors == []
    assert len(students) == 2


def test_blank_row_skipped():
    students, errors = read_table([["Ava", 3.9, 40, 88], ["", None, None, None]])
    assert errors == []
    assert len(students) == 1


def test_bad_rows():
    bad = [
        ["", 3.0, 10, 80],
        ["Ava", "abc", 10, 80],
        ["Ava", 5.0, 10, 80],
        ["Ava", 3.0, -5, 80],
        ["Ava", 3.0, 10, 120],
    ]
    for row in bad:
        students, errors = read_table([row])
        assert len(errors) == 1, row


def test_too_many_rows():
    rows = [[f"s{i}", 3.0, 10, 80] for i in range(31)]
    students, errors = read_table(rows)
    assert len(errors) == 1


def test_no_rows():
    students, errors = read_table([])
    assert len(errors) == 1


def test_exact_limits_are_allowed():
    rows = [["Low", 0, 0, 0], ["High", 4.3, 0, 100]]
    students, errors = read_table(rows)
    assert errors == []
    assert len(students) == 2


def test_just_past_limits():
    for row in [["A", -0.1, 0, 50], ["A", 4.31, 0, 50], ["A", 3.0, 0, -1], ["A", 3.0, 0, 100.5]]:
        students, errors = read_table([row])
        assert len(errors) == 1, row


def test_exactly_30_rows_ok():
    rows = [[f"s{i}", 3.0, 10, 80] for i in range(30)]
    students, errors = read_table(rows)
    assert errors == []
    assert len(students) == 30


def test_name_with_only_spaces():
    students, errors = read_table([["   ", 3.0, 10, 80]])
    assert len(errors) == 1


def test_every_bad_row_reported():
    rows = [["A", 9, 10, 80], ["", 3, 10, 80], ["C", "x", 10, 80], ["D", 3.0, 10, 80]]
    students, errors = read_table(rows)
    assert len(errors) == 3
    assert len(students) == 1


def test_top_n_bigger_than_list():
    result = run_sort([["Ava", 3.9, 10, 80]], 50)
    shortlist = result[4]
    assert len(shortlist) == 1


def test_top_n_zero_or_negative():
    rows = [["A", 3.0, 10, 80], ["B", 4.0, 10, 80]]
    assert len(run_sort(rows, 0)[4]) == 1
    assert len(run_sort(rows, -5)[4]) == 1


def test_top_n_not_a_number():
    rows = [[f"s{i}", 3.0, i, 80] for i in range(5)]
    assert len(run_sort(rows, None)[4]) == 3


def test_shortlist_is_top_of_ranking():
    rows = [["A", 2.0, 0, 50], ["B", 4.3, 100, 100], ["C", 3.0, 50, 70]]
    result = run_sort(rows, 2)
    shortlist = result[4]
    full = result[5]
    assert [r[1] for r in shortlist] == ["B", "C"]
    assert shortlist == full[:2]


def test_bad_input_gives_no_results():
    result = run_sort([["A", 9, 10, 80]], 3)
    assert result[0] == []
    assert result[4] == []
    assert "Row 1" in result[3]
