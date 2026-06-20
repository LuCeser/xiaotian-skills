---
name: math-checking
description: Primary-school math homework and worksheet checking from photos or text, with calculation verification, visual-recognition safeguards, P1-P8 error attribution, and concise correction feedback. Use when the user sends math work to check, asks for error analysis, asks where the student is weak, or wants math correction guidance.
---

# Math Checking

Check student math work conservatively. The goal is accurate grading and useful diagnosis, not fast judgment. If visual evidence is unclear, ask the caregiver to confirm the original paper.

## Task Routing

| Task | Action |
|---|---|
| Completed homework or worksheet photo | Extract each problem, verify, grade, and explain errors |
| Wrong-question notebook or marked test | Identify patterns and update attribution summary |
| Weak-point question | Combine current evidence with prior profile data if available |
| Worksheet generation request | Treat as out of scope for this skill unless a separate worksheet skill is loaded |

If a configured math profile exists, read it before broad weak-point analysis. Do not embed student names or private history in this skill.

## P1-P8 Attribution

For each wrong problem, choose the earliest cause of the error as the primary attribution. Add up to two secondary tags. If the problem does not fit the framework, use `P? pending` and explain why; do not force-fit.

| P | Weak Point | Common Sign |
|---|---|---|
| P1 | Operation order / expression structure | Computes left-to-right without reading structure |
| P2 | Reading conditions and constraint words | Misses restrictions, units, or question target |
| P3 | Place value and multiplication/division structure | Misunderstands partial products or counting units |
| P4 | Division inverse, quotient adjustment, remainders | Weak divisor/dividend/quotient relationships |
| P5 | Area model | Struggles with subtractive area, tiling, cutting |
| P6 | Quantity relationships / structured enumeration | Confuses who divides whom or misses cases |
| P7 | Rule memory | Calendar, leap year, fraction comparison, low-frequency facts |
| P8 | Estimation and result monitoring | Does not notice impossible or unreasonable results |

Secondary tags can include: operation order, missed constraint, symbol misread, place value, quotient adjustment, area model, tiling/cutting, quantity relationship, rule memory, calculation monitoring, geometric structure, enumeration, statistics/average.

Output attribution format:

```text
P1 [P8] | operation order, calculation monitoring | brief reason
```

## Photo Extraction

Extract:

- Problem statement and all restrictions.
- Student's full work, not just final answer.
- Teacher marks or corrections if visible.
- Original problem numbering.

Mark low-confidence text as needing confirmation.

### Handwritten Digit Safeguard

When visual recognition implies the student is wrong because of a handwritten digit, do not finalize the error unless at least one condition holds:

1. A focused second visual check reads the same digit.
2. The student's answer is mathematically impossible under the problem constraints.
3. The caregiver confirms the original paper.

Watch especially for `0/8`, `5/6`, `2/3`, `4/9`, and `1/7`.

### Blank or Missing Answer Safeguard

If recognition says a blank contains no answer, do not call it missing immediately. Pencil marks can be faint. Re-check the specific blank. If still unclear, write:

```text
Needs original-paper confirmation: answer not visible.
```

### Bar Charts and Pencil-Filled Columns

In bar-chart completion problems, printed bars and pencil-filled bars may look very different. A faint outline or light shading means the student likely drew something. Only call a column blank if a focused check confirms there is no mark at all.

## Calculation Verification

For arithmetic, vertical calculation, expression evaluation, unit conversion, and equation blanks, verify all items with code before giving a final grading result. Do not rely on mental arithmetic.

Use a printed comparison table containing each expression, correct value, student value, and boolean result.

```python
problems = [
    ("250*40", 10000),
    ("90*90", 8100),        # For: 90 = ( ) / 90
    ("(86-24)*9", 558),     # For: 86-24 = ( ) / 9
]
for expr, student in problems:
    correct = eval(expr)
    ok = abs(correct - student) < 1e-9
    print(expr, correct, student, ok)
```

For reverse equations, convert the blank into the value that belongs in the blank before evaluating.

## Reasonableness Checks

Before telling a student an answer is wrong, ask whether the answer could be mathematically possible.

Useful checks:

- Rectangle perimeter `2(a+b)` is even when side lengths are integers.
- A grid rectangle with each square side `2cm` has perimeter divisible by `4`.
- Square perimeter is divisible by `4`; square area is a perfect square when side length is integer.
- Average must lie between minimum and maximum.
- Probability/fraction answers must lie in `[0, 1]`.
- Counts of people/items cannot be negative or fractional in ordinary primary-school word problems.

For dense grid or geometry photos, prefer mathematical constraints over visual counting. If exact dimensions are required and repeated visual checks disagree, ask the caregiver to count from the original paper.

Read `references/visual-verification.md` for known visual failure modes.

## Judgment Problems

For true/false or checkmark/cross problems, the student's answer is the mark itself. Verify in two steps:

1. Determine whether the statement should be true or false.
2. Compare the student's mark with that expected truth value.

Do not compare a printed fraction or number in the statement directly with the student's mark.

## Output Format

List every original problem number. Keep correct items concise. Expand only wrong, unclear, or inefficient-method items.

```text
Checking result

一(1) correct
一(2) correct
一(3) incorrect
  Student method: ...
  Error type: reasoning error
  Attribution: P1 | operation order | ...
  Correct method: ...

Needs confirmation
- 二(4): the handwritten digit in the blank is unclear.
```

Avoid harsh wording. Say what was done, what failed, and what the next correction step is.

## Records

If the runtime has a configured error-record file, append one JSONL object per confirmed wrong problem. Do not store names, photos, or sensitive identifiers in the record.

```json
{
  "date": "YYYY-MM-DD",
  "source": "worksheet",
  "question_ref": "一(3)",
  "question_summary": "256+144*7",
  "student_answer": "2800",
  "correct_answer": "1264",
  "error_type": "reasoning error",
  "primary_p": "P1",
  "secondary_tags": ["operation order"],
  "note": "added before multiplying"
}
```

Never overwrite historical records.

