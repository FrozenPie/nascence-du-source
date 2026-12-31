# Maths method hints, levels 10-17: DRAFT FOR FOUNDER EDIT

**Status:** SHIPPED 2026-11-23 — D-0913 approved the draft and the hints for levels 10-17 are live (HINT_AUTHORED_MAX_LEVEL = 17, J-4630). Earlier status: DRAFT FOR FOUNDER EDIT. (That earlier draft status is history.) Plan: social_world_school. Job J-4521 (from J-3356, D-0583).

```plan-state
stage: shipped
phase: Shipped: D-0913 approved the draft; hints for levels 10-17 live in core/math_drill.py with HINT_AUTHORED_MAX_LEVEL = 17 (J-4630, commit c6fcbd68); J-4521 closed
verified: 2026-12-26
gate: data/math_drill_log.jsonl: first wrong answer at level 10 or above
next: Nothing open; J-5148 closed on the offline check.
```


[Historical text below, written before approval; superseded 2026-11-23: D-0913 approved it and HINT_AUTHORED_MAX_LEVEL is now 17 in core/math_drill.py.] This is a model-written draft. D-0583 says method hints must be Travis-authored, so nothing here reaches Du until the founder edits and approves it. Nothing in code has changed. `math_drill.HINT_AUTHORED_MAX_LEVEL` stays at 9, and levels above 9 still fall through to the generic column-addition hint. J-3356 stays open until the founder approves.

When approved: copy the final text into `core/math_drill.py` `method_hint()` (one `if level == N:` per level, same format as levels 3-9), then raise `HINT_AUTHORED_MAX_LEVEL` to 17. That wiring is a separate step after approval.

Format follows the existing hints for levels 3-9: `Method: ...` then `Worked example: ... = ... = answer.` The examples are not drawn from the live generators' ranges on purpose, and every one has been checked by hand (the check is shown in brackets in this doc only, not in the hint text). The drill asks for digits only and grades the last number in the answer field, so each worked example ends on the final number.

## Level 10: powers

Generator: `a^2 + b^3 - c x d`, or `a x b^2 - c^3 / d`.

Method: a power means multiply the number by itself that many times, and powers happen BEFORE multiplication, division, addition and subtraction. Work out each power first, then multiplication and division, then addition and subtraction, left to right. Worked example: 5^2 + 2^3 − 3 × 4 = 25 + 8 − 12 = 21.

[check: 25 + 8 = 33, 33 − 12 = 21]

## Level 11: brackets inside brackets

Generator: `a x (b + c x (d - e)) - f`, or `((a + b) x c - d) / e`.

Method: start at the INNERMOST bracket and work outwards. Replace each bracket with its value before moving to the next one out, and only then deal with whatever sits outside. Inside a bracket the usual order still applies, so multiply before you add. Worked example: 3 × (2 + 4 × (6 − 3)) − 5 = 3 × (2 + 4 × 3) − 5 = 3 × (2 + 12) − 5 = 3 × 14 − 5 = 42 − 5 = 37.

[check: 6−3=3, 4×3=12, 2+12=14, 3×14=42, 42−5=37]

## Level 12: remainders

Generator: the remainder when `n` (or `a x b`) is divided by `m`.

Method: the remainder is what is left over after taking out as many whole lots of the divisor as fit. Find the biggest multiple of the divisor that is not more than the number, then subtract it. If the number is a product, multiply first to get one number, then do the same. Worked example: the remainder when 250 is divided by 7. 7 × 35 = 245, which is the biggest multiple of 7 not above 250, so 250 − 245 = 5.

[check: 7×35=245, 7×36=252 > 250, 250−245=5]

## Level 13: find x

Generator: `ax + b = c`, or `ax - b = cx + d` (x on both sides).

Method: get x on its own by undoing what was done to it, doing the same to BOTH sides. Undo adding or subtracting first, then undo the multiplying by dividing. If x is on both sides, take the smaller x-term away from both sides so x sits on one side only, then carry on. Check by putting your answer back in. Worked example: 7x − 4 = 3x + 20. Take 3x from both sides: 4x − 4 = 20. Add 4 to both sides: 4x = 24. Divide by 4: x = 6. Check: 7 × 6 − 4 = 38 and 3 × 6 + 20 = 38.

[check: 42−4=38, 18+20=38]

## Level 14: adding a series

Generator: `a + (a+d) + (a+2d) + ... + last`, number of terms not given.

Method: the numbers go up by the same step each time, so first find the step (second term minus first). Then find how many terms there are: (last − first) ÷ step, plus 1. Then pair the first with the last, the second with the second last, and so on. Every pair adds to the same total, so the sum is (first + last) × number of terms ÷ 2. Worked example: 3 + 7 + 11 + ... + 43. The step is 4. The number of terms is (43 − 3) ÷ 4 + 1 = 11. The sum is (3 + 43) × 11 ÷ 2 = 46 × 11 ÷ 2 = 506 ÷ 2 = 253.

[check: 46×11=506, 506/2=253; terms 3,7,...,43: 3+4×10=43 so 11 terms]

## Level 15: ways to choose

Generator: the number of ways to choose `k` things from `n` (order does not matter), sometimes minus another such count.

Method: write the top as `k` numbers counting DOWN from n, multiply them, then divide by `k` × (k − 1) × ... × 1. Cancel before you multiply to keep the numbers small. When the question subtracts a second count, work each count out separately, then subtract. Worked example: choose 4 things from 8 = (8 × 7 × 6 × 5) ÷ (4 × 3 × 2 × 1) = 1680 ÷ 24 = 70.

[check: 8×7=56, ×6=336, ×5=1680; 4!=24; 1680/24=70. Also C(8,4)=70]

## Level 16: number bases

Generator: digits in base 2, 3, 5 or 7 converted to base 10, or a base-10 number written in binary.

Method (to base 10): each place is worth the base times the place to its right, so in base b the places from the right are 1, b, b × b, and so on. Multiply each digit by its place value and add. Worked example: 212 in base 3 = 2 × 9 + 1 × 3 + 2 × 1 = 18 + 3 + 2 = 23.

Method (to binary): the places from the right are 1, 2, 4, 8, 16, 32, ... Take the biggest place value that fits, write 1 there, subtract it, and repeat. Write 0 in any place you skip. The answer is the string of 1s and 0s, written as digits. Worked example: 22 in binary. 16 fits (22 − 16 = 6), 8 does not, 4 fits (6 − 4 = 2), 2 fits (2 − 2 = 0), 1 does not. Places 16, 8, 4, 2, 1 give 1 0 1 1 0, so the answer is 10110.

[check: 18+3+2=23; 16+4+2=22 so 10110. The generator's binary answers are the numeral read as a decimal int, matching "10110"]

Founder note: this level has two sub-kinds and I wrote one worked example for each. Merge them into one `method_hint` string, or keep both, as you prefer. The hint text is one string per level, so I have not guessed which kind the current problem is.

## Level 17: capstone, powers with brackets and remainders, or an equation with brackets

Generator: the remainder when `a^3 - b x (c + d)` is divided by `m`, or `a(x - b) + c = dx + e`.

Method (remainder form): do it in two stages. First get the single number: brackets, then the power, then the multiplication, then the subtraction. Then take the remainder: find the biggest multiple of the divisor not above that number and subtract it. Worked example: the remainder when 6^3 − 4 × (2 + 3) is divided by 9. Bracket: 2 + 3 = 5. Power: 6^3 = 216. Multiply: 4 × 5 = 20. Subtract: 216 − 20 = 196. Now 9 × 21 = 189, so 196 − 189 = 7.

Method (equation form): open the bracket by multiplying EVERY term inside by the number outside, tidy each side, then solve as in the find-x level. Worked example: 3(x − 2) + 4 = 2x + 5. Open the bracket: 3x − 6 + 4 = 2x + 5. Tidy the left: 3x − 2 = 2x + 5. Take 2x from both sides: x − 2 = 5. Add 2: x = 7. Check: 3 × 5 + 4 = 19 and 2 × 7 + 5 = 19.

[check: 216−20=196, 9×21=189, 7; 3x−6+4=3x−2, x=7, 15+4=19=14+5]

## Open questions for the founder

1. Levels 16 and 17 each carry two worked examples because each level draws two kinds of problem. Keep both, or cut to one?
2. Tone and wording are mine, matched to the levels 3-9 text. Rewrite freely.
3. Level 15 uses the cancel-then-multiply route, not the factorial formula. Level 15 problems reach C(14, 6) = 3003 and the product 14 × 13 × 12 × 11 × 10 × 9 = 2162160 is large for him to hold, so cancelling matters. Say if you want a different route taught.
4. D-0583 reasoning stands: nothing is wired until you approve. The decide entry opened for this draft is for that approval.

## Current State — verified 2026-12-26

- **2026-12-26**: J-5148 (2026-12-26): offline check, method_hint() returns the authored text for levels 10-17. The live wrong-answer proof never happened: 149 of 149 correct at levels 10-13. Plan is already in docs/completed.
