# Scholarship Shortlist with Merge Sort

This is a Gradio app that ranks scholarship applicants by score using merge sort. It also shows the sort step by step, so you can watch the ranking get built.

## Chosen Problem

I went with the Scholarship Shortlist idea. Each applicant has a name, GPA, volunteer hours and an essay score. The app gives everyone a final score, sorts them from highest to lowest, and shows the top N as the shortlist.

The score is out of 100:

```
score = 0.5 * (GPA / 4.3 * 100) + 0.3 * essay + 0.2 * min(hours, 100)
```

GPA counts for half since grades are usually the main thing scholarships look at. Queen's uses a 4.3 scale, so I convert it to a score out of 100 first. The essay is 30% because it shows motivation and writing. Volunteer hours are the last 20%, and I capped them at 100 so someone with 500 hours doesn't automatically win.

## Chosen Algorithm

I used merge sort instead of quick sort for a few reasons.

First, merge sort is stable. If two applicants end up with the same score, whoever applied first stays ahead. That felt like a fair tie breaker for a scholarship, and quick sort doesn't guarantee it.

Second, it always runs in O(n log n). Quick sort can get as slow as O(n^2) if the pivots are bad, for example on a list that's already sorted.

Third, it's easy to show visually. You split the list in half, sort each half, then merge them back by taking the higher score each time.

Preconditions:

- The list doesn't need to be in any order beforehand.
- Every value has to be a valid number in range. The app checks this before sorting: the name can't be empty, GPA has to be 0 to 4.3, hours can't be negative, and the essay has to be 0 to 100. If something is wrong it tells you which row.
- There's a max of 30 applicants so the animation stays readable. Empty rows are ignored.

What you see during the simulation:

- Blue bars are the left half of the part being sorted
- Orange bars are the right half
- The two yellow bars with an outline are being compared
- Green bars are already merged in the right order
- Grey bars aren't part of the current step

Each step also has a short line explaining what happened, like "Compare Amara K. (80.36) vs Mei G. (59.39) -> take Amara K. (higher score)".

## Demo

In the middle of a merge, with the two yellow bars being compared:

![Mid merge](screenshots/2_mid_merge.png)

After it finishes:

![Done](screenshots/3_done.png)

The starting screen:

![Input](screenshots/1_input.png)

## Problem Breakdown & Computational Thinking

### Flowchart

```mermaid
flowchart TD
    A[Enter applicants or click Generate] --> B[Click Sort]
    B --> C{Is the input valid?}
    C -- No --> D[Show which rows are wrong]
    D --> A
    C -- Yes --> E[Calculate each score]
    E --> F[merge_sort]
    F --> G{1 item or less?}
    G -- Yes --> H[Already sorted]
    G -- No --> I[Split in half]
    I --> J[Sort left half]
    J --> K[Sort right half]
    K --> L[Merge by comparing the front of each half]
    L --> M[Copy over whatever is left]
    H --> N[Show result, shortlist and full ranking]
    M --> N
    N --> O[Play or step through the animation]
```

### Decomposition

- Read the table and check every row
- Work out each applicant's score
- Keep splitting the list in half until each piece has one person
- Merge the pieces back together in order
- Save a snapshot at every split, compare and merge
- Draw each snapshot as a bar chart and show the final tables

### Pattern Recognition

- The same pattern (split, sort left, sort right, merge) happens at every level of the recursion, about log2(n) levels deep.
- Every merge runs the same loop: look at the front of both halves, compare the scores, move the higher one over, and repeat until one half runs out.

### Abstraction

- Shown: names, scores as bar lengths, positions, which half each person is in, who is being compared, what's already sorted, and a short message for each step.
- Hidden: the recursion itself, the temporary lists, and the GPA, hours and essay breakdown during the animation (that's in the tables instead). I also left out steps for single items since nothing changes in them.

### Algorithm Design

- Input: an editable table (name as a string, GPA, hours and essay as numbers), or 2 to 30 random applicants, plus a number for how many to shortlist.
- Data: a list of dictionaries, one per applicant, with name, gpa, hours, essay and score.
- Process: `read_table()` checks the input, `calculate_score()` scores each person, and `merge_sort()` sorts the list and saves each step.
- Output: a short summary of who came first, the shortlist, the full ranking, and the animation (Play at 3 speeds, Back and Next buttons, and a step slider).

## Steps to Run

```bash
git clone <repo-url>
cd scholarship-merge-sort
pip install -r requirements.txt
python app.py
```

Then open http://localhost:7860 in your browser.

To run the tests:

```bash
pip install pytest
python -m pytest -v
```

To deploy on Render, make a new Web Service from this repo. The build command is `pip install -r requirements.txt` and the start command is `python app.py`. The app picks up Render's PORT on its own.

There aren't any data files. You either type the applicants in or click Generate.

## Render Link

[Render Link](https://scholarship-merge-sort.onrender.com)

## Testing

The tests are in `tests/test_app.py` and all 27 pass. Python's `sorted()` is only used in the tests, to check that my merge sort gives the same answer.

| What I tested | Input | Expected | Result |
|---|---|---|---|
| Empty list | [] | [] | Pass |
| One applicant | 1 person | Same person | Pass |
| Two in the wrong order | scores 10, 90 | 90, 10 | Pass |
| Already sorted | high to low | No change | Pass |
| Reversed | low to high | Flipped | Pass |
| All the same score | 6 people at 75 | Same order as entered | Pass |
| Ties | A80, B90, C80, D90 | B, D, A, C | Pass |
| Random lists | 620 lists, sizes 0 to 30 | Same as sorted() | Pass |
| Original list | any list | Unchanged | Pass |
| Animation steps | 15 people | Nobody lost or doubled in any step | Pass |
| Score limits | perfect, zero, 500 hours | 100, 0, 100 | Pass |
| Empty row | 1 real row and 1 blank | Blank skipped | Pass |
| No rows | nothing | Error message | Pass |
| Missing name | "", 3.0, 10, 80 | "name is empty" | Pass |
| Text for GPA | "abc" | "must be numbers" | Pass |
| GPA too high | 5.0 | "between 0 and 4.3" | Pass |
| Negative hours | -5 | "can't be negative" | Pass |
| Essay over 100 | 120 | "between 0 and 100" | Pass |
| Too many people | 31 rows | "Max is 30" | Pass |
| Exactly 30 people | 30 rows | Accepted | Pass |
| Exact limits | GPA 0 and 4.3, essay 0 and 100, hours 0 | Accepted | Pass |
| Just past the limits | GPA -0.1 and 4.31, essay -1 and 100.5 | Error for each | Pass |
| Name with only spaces | "   " | "name is empty" | Pass |
| Several bad rows at once | 3 bad rows, 1 good | 3 errors, nothing sorted | Pass |
| Top N bigger than list | N = 50, 1 person | Shortlist of 1 | Pass |
| Top N of 0 or negative | N = 0, N = -5 | Shortlist of 1 | Pass |
| Top N left blank | N empty | Defaults to 3 | Pass |
| Shortlist matches ranking | 3 people, N = 2 | Shortlist is the top 2 of the full ranking | Pass |
| Bad input | GPA of 9 | Error shown, no tables filled | Pass |

I also tried a few things by hand in the app:

- With 8 random applicants, the last animation step matches the full ranking table.
- Play at every speed, Back, Next and the slider all work and reach the last step.

## Author & AI Acknowledgment

Sam Kumar, CISC 121, Fall 2026

Sources: the CISC 121 lecture notes on merge sort, the Gradio docs (https://www.gradio.app/docs), and VisuAlgo (https://visualgo.net/en/sorting) for ideas on how to show the sort.

AI use (Level 4): I used Claude (Anthropic) to help write parts of the code, the tests and this README. I went through all of it, made sure merge sort is written by hand with no sorted(), .sort() or "in" shortcuts in the algorithm, and ran and tested the app myself.

Anthropic. (2026). Claude Opus 5.5. https://claude.ai
