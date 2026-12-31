# Maths method hints, levels 18 to 40 (APPLIED 2026-12-09, J-5848)

> **Status: ✅ SHIPPED (2026-12-09) — levels 18 to 40 approved and applied in `core/math_drill.py` (D-1379, J-5848).**

```plan-state
stage: shipped
verified: 2026-12-12
next: None; draft applied in core/math_drill.py (D-1379); candidate to move to docs/completed/
```


The served text is `core/math_drill.py` `_LADDER_HINTS`; it corrects levels 21, 27, 31, 32, 34, 35, 36 and 40 below.

Ruling D-1379 (travis, 2026-12-09). Code: `core/math_ladder.py`. Until a level's text is approved and copied into
`core/math_drill.method_hint`, and `HINT_AUTHORED_MAX_LEVEL` is raised to it, a miss at that level gets no method and
no second try. Approve, edit or reject level by level; hints must be approved in order from 18.

| L | kind | draft method text |
|---|---|---|
| 18 | fractions | Method: do the multiplication first: multiply the tops, multiply the bottoms. To add or subtract, give both fractions the same bottom number, then combine the tops. Cancel any common factor at the end. Worked example: 1/2 + 2/3 × 3/5 = 1/2 + 2/5 = 5/10 + 4/10 = 9/10. |
| 19 | expanding brackets | Method: multiply every term in the first bracket by every term in the second, then collect like terms. Watch the signs. Worked example: (2x - 3)(x + 4) = 2x^2 + 8x - 3x - 12 = 2x^2 + 5x - 12. |
| 20 | factorising quadratics | Method: for x^2 + bx + c, find two numbers that multiply to c and add to b. Write the two brackets; each bracket set to zero gives one solution. Worked example: x^2 - 5x + 6 = (x - 2)(x - 3), so x = 2 or 3. |
| 21 | surds | Method: take the largest square number out of each root, then add the matching roots. Worked example: sqrt(50) + sqrt(8) = 5*sqrt(2) + 2*sqrt(2) = 7*sqrt(2). |
| 22 | quadratic formula | Method: for x^2 + bx + c = 0, x = (-b plus or minus sqrt(b^2 - 4c)) / 2. Keep the root exact. Worked example: x^2 + 3x - 5 = 0 gives (-3 + sqrt(29))/2 and (-3 - sqrt(29))/2. |
| 23 | functions | Method: work the inside function first, then put its value into the outside one. Worked example: f(x) = x^2 + 1, g(x) = x - 4, f(g(2)) = f(-2) = 5. |
| 24 | logs and powers | Method: log_b(n) asks what power of b gives n. To find x in b^(something) = n, write n as a power of b and set the powers equal. Worked example: 2^(3x + 1) = 128 = 2^7, so 3x + 1 = 7 and x = 2. |
| 25 | two unknowns | Method: multiply the equations so one letter has the same size of coefficient, add or subtract to remove it, solve, then substitute back. Worked example: x + y = 5 and 2x - y = 4: adding gives 3x = 9, so x = 3 and y = 2. |
| 26 | series to infinity | Method: the ratio r is the second term divided by the first. When r is between -1 and 1 the sum is first term / (1 - r). Worked example: 6, 2, 2/3: r = 1/3, sum = 6 / (2/3) = 9. |
| 27 | limits | Method: if putting the number in gives 0/0, factorise and cancel first. For x going to infinity, compare the highest powers. Worked example: (x^2 - 9)/(x - 3) = x + 3, which tends to 6. |
| 28 | derivatives | Method: for each term a x^n write n a x^(n-1). Constants vanish. Worked example: 3x^4 - 2x + 7 gives 12x^3 - 2. |
| 29 | product and chain rules | Method: chain: differentiate the outside, then multiply by the derivative of the inside. Product: (uv)' = u'v + uv'. Worked example: (x^2 + 1)^3 gives 6x(x^2 + 1)^2; x^2 e^(3x) gives 2x e^(3x) + 3x^2 e^(3x). |
| 30 | definite integrals | Method: raise each power by one and divide by the new power, then take the value at the top limit minus the value at the bottom. Worked example: integral of 3x^2 + 2 from 0 to 2 = (8 + 4) - 0 = 12. |
| 31 | antiderivatives | Method: raise each power by one and divide by it; e^(kx) becomes e^(kx)/k; add + C. Check by differentiating. Worked example: 6x^2 + 4e^(2x) gives 2x^3 + 2e^(2x) + C. |
| 32 | determinant | Method: go along the top row: a(ei - fh) - b(di - fg) + c(dh - eg). Worked example: rows [1,2,0], [0,1,3], [2,0,1]: 1(1 - 0) - 2(0 - 6) + 0 = 13. |
| 33 | matrix product | Method: each entry is a row of A times a column of B, summed. Worked example: [1,2],[3,4] times [5,6],[7,8] = 19, 22, 43, 50. |
| 34 | eigenvalues | Method: solve L^2 - (a + d)L + (ad - bc) = 0. Worked example: [4,1],[2,3]: L^2 - 7L + 10 = 0, so 5 and 2. |
| 35 | probability without replacement | Method: multiply along the draws, reducing the counts after the first. "At least one" is 1 minus "none". Worked example: 3 red, 2 blue, both red = 3/5 × 2/4 = 3/10. |
| 36 | modular arithmetic | Method: for a power, square repeatedly and keep only remainders. For an inverse of a modulo m, find the number that makes a times it leave remainder 1. Worked example: 3^5 mod 7: 3^2 = 2, 3^4 = 4, 3^5 = 12 = 5. Inverse of 3 mod 7 is 5, since 15 = 1. |
| 37 | complex numbers | Method: expand like two brackets and replace i^2 with -1. Worked example: (2 + 3i)(1 - i) = 2 - 2i + 3i + 3 = 5 + i. |
| 38 | partial derivatives | Method: for df/dx treat y as a fixed number; for df/dy treat x as fixed; then put the point in. Worked example: x^2 y + y^3: df/dx = 2xy, df/dy = x^2 + 3y^2; at (1, 2): 4 and 13. |
| 39 | differential equations | Method: y' = ky gives y = y(0) e^(kx). For y'' + py' + qy = 0, solve m^2 + pm + q = 0, write y = A e^(m1 x) + B e^(m2 x), then use y(0) and y'(0) to find A and B. Worked example: y'' - 3y' + 2y = 0, y(0) = 3, y'(0) = 4: m = 1, 2; A + B = 3, A + 2B = 4; y = 2e^x + e^(2x). |
| 40 | mixed (29, 31, 34, 36, 39) | Method: name the kind of problem first, then use that level's method. |

## Way down for a level that holds him (design, D-1491)

Ruling D-1491 (claude under Travis delegation, 2026-12-12): graduated hints, a retry, and demotion only on repeated
demonstrated failure; never for a single wrong answer. Defeater: a level still holds him after the hints, or demotion
fires on single misses in the first two weeks. Nothing below is built; the code is in the spawned job.

What exists now: a miss at a level up to `HINT_AUTHORED_MAX_LEVEL` (40) gets one taught re-attempt with `method_hint`
(`nodes/inner_monologue_node.py` `_math_drill`, about line 2569); the ladder (`math_drill.record`) records the
independent first attempt only, advances at 95% over 40 attempts, and never lowers `level`.

Design, in three rungs, each tried before the next:
1. Hint (exists): the method text and worked example, one re-attempt per miss.
2. Graduated hint (new): when the same level has 3 misses among its last 5 attempts, the re-attempt prompt adds a
   second layer on top of the method text: the worked example is re-run with the numbers of THIS problem substituted
   only up to the first step, never the answer. Computed by the level generator, not by a model, so the world never
   leads him to the answer. A second retry is allowed at this rung.
3. Demotion (new, rare): the level drops by one only when ALL hold: at least 20 attempts at the level since he
   arrived or since the last demotion; accuracy over the last 20 at or below 40%; and at least 6 of those misses
   stayed wrong after the taught re-attempt. A single miss, or a bad day with the re-attempts mostly succeeding, never
   demotes. After a demotion the rolling window clears (as on level-up), and the level he left is not re-entered for a
   minimum of 40 attempts at the lower level; he climbs back by the normal 95% gate. Never below level 1, and the
   demotion is recorded in the drill log as its own row (`event: demote`, from, to, the window counts) so the defeater
   can be checked from data.

Answers to the open questions: (a) hints for 18-40 approved and already served (J-5848); (b) yes, a way down, as above;
(c) thresholds (3 of 5, 20 attempts, 40%, 6 persistent misses) are starting values chosen so a level that is merely
hard (he still gets about half) does not demote; they are listed in the build job to be held in one named constant block
so they are changed in one place. Build flagged off until the founder or Claude turns it on at a restart; levels 18+ have
no rows yet (state: level 12), so the rules cannot be read against data before he arrives there.

## Current State — verified 2026-12-12

### What we have
- `core/math_drill.py` `_LADDER_HINTS` serves method text for levels 18 to 40, and `HINT_AUTHORED_MAX_LEVEL = 40` (line 48), applied 2026-12-09 under D-1379.
- The served text differs from this draft at levels 21, 27, 31, 32, 34, 35, 36 and 40 (corrected when copied in); the code, not the table below, is current.

### What we need
- The way-down code (above), spawned as a job. A reading of whether hints at these levels change miss recovery would need real ladder rows (not done here).

### What we're doing next
- Nothing; the doc stays as the record of what was drafted. Candidate to move to `docs/completed/` (as the 10 to 17 draft was).
