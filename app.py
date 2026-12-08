# CISC 121 final project: scholarship shortlist using merge sort
# Sam Kumar

import os
import random
import time

import gradio as gr

MAX_GPA = 4.3
HOURS_CAP = 100
MAX_ROWS = 30

FIRST_NAMES = ["Ava", "Liam", "Noah", "Emma", "Olivia", "Raj", "Mei", "Omar", "Zoe", "Lucas",
               "Priya", "Ethan", "Sofia", "Kai", "Amara", "Jack", "Leah", "Hiro", "Nina", "Theo"]
LAST_INITIALS = "ABCDEFGHJKLMNPRSTW"

COLORS = {
    "grey": "#d1d5db",
    "left": "#60a5fa",
    "right": "#fb923c",
    "compare": "#facc15",
    "done": "#4ade80",
}


def calculate_score(gpa, hours, essay):
    """Returns the applicant's final score out of 100."""
    # 50% gpa, 30% essay, 20% volunteering
    # hours are capped so they can't outweigh everything else
    gpa_part = gpa / MAX_GPA * 100
    hours_part = min(hours, HOURS_CAP)
    return round(0.5 * gpa_part + 0.3 * essay + 0.2 * hours_part, 2)


def read_table(table):
    """Checks each row and returns (students, errors)."""
    students = []
    errors = []

    if table is None:
        return students, ["No applicants entered."]

    # gradio sometimes gives back a pandas dataframe
    if hasattr(table, "values"):
        rows = table.values.tolist()
    else:
        rows = table

    for row_num, row in enumerate(rows, start=1):
        cells = []
        for cell in row:
            text = str(cell).strip()
            if cell is None or text == "nan":
                text = ""
            cells.append(text)

        # skip empty rows
        if cells == [""] * len(cells):
            continue

        if len(cells) < 4:
            errors.append(f"Row {row_num}: needs a name, GPA, hours and essay score.")
            continue

        name = cells[0]
        if name == "":
            errors.append(f"Row {row_num}: name is empty.")
            continue

        try:
            gpa = float(cells[1])
            hours = float(cells[2])
            essay = float(cells[3])
        except ValueError:
            errors.append(f"Row {row_num} ({name}): GPA, hours and essay must be numbers.")
            continue

        if gpa < 0 or gpa > MAX_GPA:
            errors.append(f"Row {row_num} ({name}): GPA must be between 0 and {MAX_GPA}.")
        elif hours < 0:
            errors.append(f"Row {row_num} ({name}): volunteer hours can't be negative.")
        elif essay < 0 or essay > 100:
            errors.append(f"Row {row_num} ({name}): essay score must be between 0 and 100.")
        else:
            students.append({
                "name": name,
                "gpa": gpa,
                "hours": hours,
                "essay": essay,
                "score": calculate_score(gpa, hours, essay),
            })

    if len(students) > MAX_ROWS:
        errors.append(f"Too many applicants ({len(students)}). Max is {MAX_ROWS}.")
    if len(students) == 0 and len(errors) == 0:
        errors.append("No applicants entered. Add some rows or click Generate.")

    return students, errors


def merge_sort(arr, steps=None):
    """Sorts students by score (highest first). Saves each step if a steps list is given."""
    arr = arr.copy()

    def save_step(kind, message, low, high, mid=None, compare=None, done_up_to=None, view=None):
        if steps is None:
            return
        if view is None:
            view = arr
        steps.append({
            "arr": view.copy(),
            "kind": kind,
            "message": message,
            "low": low,
            "high": high,
            "mid": mid,
            "compare": compare,
            "done_up_to": done_up_to,
        })

    def sort(low, high):
        # one item is already sorted
        if low >= high:
            return

        mid = (low + high) // 2
        save_step("split", f"Split {low + 1}-{high + 1} into {low + 1}-{mid + 1} and "
                  f"{mid + 2}-{high + 1}.", low, high, mid)

        sort(low, mid)
        sort(mid + 1, high)
        merge(low, mid, high)

    def merge(low, mid, high):
        left = arr[low:mid + 1]
        right = arr[mid + 1:high + 1]
        merged = []
        i = 0
        j = 0

        while i < len(left) and j < len(right):
            # what the list looks like right now, used for the animation
            view = arr[:low] + merged + left[i:] + right[j:] + arr[high + 1:]
            left_pos = low + len(merged)
            right_pos = left_pos + len(left) - i

            a = left[i]
            b = right[j]

            # >= keeps the left one first on a tie, so the sort is stable
            if a["score"] >= b["score"]:
                merged.append(a)
                i += 1
                winner = a
            else:
                merged.append(b)
                j += 1
                winner = b

            if a["score"] == b["score"]:
                reason = "tie, left one stays first"
            else:
                reason = "higher score"
            save_step("compare", f"Compare {a['name']} ({a['score']}) vs {b['name']} "
                      f"({b['score']}) -> take {winner['name']} ({reason}).",
                      low, high, mid, (left_pos, right_pos), left_pos, view)

        # one side ran out, copy over whatever is left
        while i < len(left):
            merged.append(left[i])
            i += 1
        while j < len(right):
            merged.append(right[j])
            j += 1

        for k in range(len(merged)):
            arr[low + k] = merged[k]

        save_step("merged", f"Merged {low + 1}-{high + 1}, this part is now in order.",
                  low, high, mid, done_up_to=high + 1)

    save_step("start", f"Starting with {len(arr)} applicants in the order they were entered.",
              0, len(arr) - 1)
    sort(0, len(arr) - 1)
    save_step("done", "Done, highest score is at the top.", 0, len(arr) - 1,
              done_up_to=len(arr))

    return arr


def is_compared(pos, step):
    if step["compare"] is None:
        return False
    return pos == step["compare"][0] or pos == step["compare"][1]


def get_color(pos, step):
    kind = step["kind"]

    if kind == "done":
        return COLORS["done"]
    if kind == "start" or pos < step["low"] or pos > step["high"]:
        return COLORS["grey"]
    if is_compared(pos, step):
        return COLORS["compare"]
    if step["done_up_to"] is not None and pos < step["done_up_to"]:
        return COLORS["done"]

    # during a merge the halves shrink, so the right half starts at the second compared item
    if kind == "compare":
        if pos < step["compare"][1]:
            return COLORS["left"]
        return COLORS["right"]
    if kind == "split":
        if pos <= step["mid"]:
            return COLORS["left"]
        return COLORS["right"]

    return COLORS["grey"]


def make_legend():
    items = [("left", "Left half"), ("right", "Right half"), ("compare", "Being compared"),
             ("done", "In order"), ("grey", "Not in this step")]
    html = ""
    for key, label in items:
        html += (f'<span style="margin-right:14px;">'
                 f'<span style="display:inline-block;width:14px;height:14px;'
                 f'background:{COLORS[key]};border-radius:3px;margin-right:5px;'
                 f'vertical-align:middle;"></span>{label}</span>')
    return html


def draw_step(steps, index):
    """Draws one step as a bar chart (one bar per applicant)."""
    if not steps:
        return "<p style='color:#6b7280'>Press <b>Sort</b> to start.</p>"

    index = max(0, min(int(index), len(steps) - 1))
    step = steps[index]

    bars = ""
    for pos, student in enumerate(step["arr"]):
        width = max(student["score"], 2)
        color = get_color(pos, step)
        border = "2px solid #111" if is_compared(pos, step) else "none"
        bars += f"""
        <div style="display:flex;align-items:center;margin:2px 0;font-size:13px;">
            <div style="width:28px;text-align:right;margin-right:6px;color:#6b7280;">{pos + 1}</div>
            <div style="width:120px;margin-right:6px;white-space:nowrap;overflow:hidden;">{student["name"]}</div>
            <div style="flex:1;background:#f3f4f6;border-radius:4px;">
                <div style="width:{width}%;background:{color};border:{border};border-radius:4px;
                            padding:2px 6px;box-sizing:border-box;">{student["score"]}</div>
            </div>
        </div>"""

    return f"""
    <div style="font-family:sans-serif;">
        <div style="font-size:12px;margin-bottom:6px;">{make_legend()}</div>
        <div style="background:#eef2ff;padding:8px 10px;border-radius:6px;margin-bottom:8px;">
            <b>Step {index + 1} / {len(steps)}</b> - {step["message"]}
        </div>
        {bars}
    </div>"""


def random_students(count):
    rows = []
    for _ in range(int(count)):
        name = random.choice(FIRST_NAMES) + " " + random.choice(LAST_INITIALS) + "."
        gpa = round(random.uniform(2.0, 4.3), 2)
        hours = random.randint(0, 150)
        essay = random.randint(40, 100)
        rows.append([name, gpa, hours, essay])
    return rows


def to_table(students, limit=None):
    rows = []
    for rank, s in enumerate(students, start=1):
        if limit is not None and rank > limit:
            break
        rows.append([rank, s["name"], s["gpa"], s["hours"], s["essay"], s["score"]])
    return rows


def run_sort(table, top_n):
    students, errors = read_table(table)

    if errors:
        message = "Please fix these and try again:\n\n"
        for e in errors:
            message += f"- {e}\n"
        return [], gr.update(value=0, maximum=1), draw_step([], 0), message, [], []

    try:
        top_n = int(top_n)
    except (TypeError, ValueError):
        top_n = 3
    top_n = max(1, min(top_n, len(students)))

    steps = []
    ranked = merge_sort(students, steps)

    compares = 0
    for step in steps:
        if step["kind"] == "compare":
            compares += 1

    best = ranked[0]
    summary = (
        f"Sorted {len(ranked)} applicants in {len(steps)} steps ({compares} comparisons).\n\n"
        f"{best['name']} came first with a score of {best['score']} "
        f"(GPA {best['gpa']}, {best['hours']:g} hours, essay {best['essay']:g}).\n\n"
        f"The top {top_n} are in the shortlist below. If two people have the same score, "
        f"whoever was entered first stays ahead."
    )

    return (steps, gr.update(value=0, maximum=len(steps) - 1), draw_step(steps, 0),
            summary, to_table(ranked, top_n), to_table(ranked))


def play(steps, speed):
    if not steps:
        yield gr.update(), draw_step(steps, 0)
        return

    delays = {"Slow": 1.0, "Normal": 0.5, "Fast": 0.15}
    delay = delays.get(speed, 0.5)

    # each yield updates the page, which makes the animation
    for i in range(len(steps)):
        yield gr.update(value=i), draw_step(steps, i)
        time.sleep(delay)


def go_back(steps, index):
    if not steps:
        return 0, draw_step(steps, 0)
    index = max(0, int(index) - 1)
    return index, draw_step(steps, index)


def go_next(steps, index):
    if not steps:
        return 0, draw_step(steps, 0)
    index = min(len(steps) - 1, int(index) + 1)
    return index, draw_step(steps, index)


RESULT_HEADERS = ["Rank", "Name", "GPA", "Volunteer hrs", "Essay", "Score"]

with gr.Blocks(title="Scholarship Shortlist - Merge Sort") as demo:
    gr.Markdown(
        "# Scholarship Shortlist\n"
        "Ranks scholarship applicants with merge sort and shows each step of the sort.\n\n"
        "Score out of 100 = 50% GPA (out of 4.3) + 30% essay + 20% volunteer hours "
        "(hours capped at 100).\n\n"
        "To use it, edit the table or click Generate, pick how many to shortlist, "
        "click Sort, then press Play or step through it."
    )

    steps_state = gr.State([])

    with gr.Row():
        with gr.Column(scale=3):
            table = gr.Dataframe(
                headers=["name", "GPA", "volunteer_hours", "essay_score"],
                datatype=["str", "number", "number", "number"],
                value=random_students(8),
                interactive=True,
                label=f"Applicants (GPA 0-4.3, hours 0+, essay 0-100, max {MAX_ROWS})",
            )
            with gr.Row():
                count_slider = gr.Slider(2, MAX_ROWS, value=8, step=1, label="Number of applicants")
                generate_btn = gr.Button("Generate random applicants")
        with gr.Column(scale=1):
            top_n_box = gr.Number(value=3, precision=0, label="Shortlist top N")
            sort_btn = gr.Button("Sort", variant="primary")
            speed = gr.Radio(["Slow", "Normal", "Fast"], value="Normal", label="Play speed")

    summary_box = gr.Markdown()

    gr.Markdown("## Simulation")
    with gr.Row():
        back_btn = gr.Button("< Back")
        play_btn = gr.Button("Play", variant="primary")
        next_btn = gr.Button("Next >")
    step_slider = gr.Slider(0, 1, value=0, step=1, label="Step")
    chart = gr.HTML(draw_step([], 0))

    with gr.Row():
        top_table = gr.Dataframe(headers=RESULT_HEADERS, label="Shortlist", interactive=False)
        full_table = gr.Dataframe(headers=RESULT_HEADERS, label="Full ranking", interactive=False)

    generate_btn.click(random_students, count_slider, table)
    sort_btn.click(run_sort, [table, top_n_box],
                   [steps_state, step_slider, chart, summary_box, top_table, full_table])
    play_btn.click(play, [steps_state, speed], [step_slider, chart])
    back_btn.click(go_back, [steps_state, step_slider], [step_slider, chart])
    next_btn.click(go_next, [steps_state, step_slider], [step_slider, chart])
    step_slider.release(draw_step, [steps_state, step_slider], chart)


if __name__ == "__main__":
    # render sets PORT, otherwise use gradio's default
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
