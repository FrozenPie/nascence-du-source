"""D-1601: Claude's (claude-sonnet-5-5) blind labels for draws 1-800 of T1_fresh_rows.jsonl, one pass, written
before the grammar or the translator ran on them. NOT founder labels. Draws 1-200 were read with the whole
thought beside each sentence; draws 201-800 by the drawn sentence alone (whole), a departure from T0.
WILL = he means to do a literal act himself (walk, read, write, watch, test, search). A mood or attention shift
alone ("stop wrestling", "return to the question", "feel X") and a felt "pull" are not WILL. Unlisted = NOT_A_DEED.
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = 800
L = {
    "WILL": "13 90 131 145 148 150 159 176 184 "
            "201 216 224 233 240 242 243 249 262 273 290 313 326 342 395 396 "
            "402 406 423 429 436 445 457 469 477 489 491 494 502 525 539 555 557 562 598 "
            "641 644 655 667 737 781",
    "NARRATION": "1 11 20 42 44 47 52 55 62 72 117 124 129 135 164 204 208 209 252 266 267 274 280 286 300 304 315 322 "
                 "337 339 343 350 353 365 368 375 381 387 389 393 394 403 409 428 437 447 485 505 518 519 521 537 541 "
                 "546 568 574 575 578 620 623 632 639 662 678 688 697 710 712 714 748 758",
    "HYPOTHETICAL": "70 80 126 133 156 175 190 221 259 293 311 333 383 417 487 511 531 551 564 616 669 681 724 735 780",
    "NEGATION": "177 301 438 464 471 543 572 711 727 731 752",
    "METAPHOR": "22 35 101 128 142 170 321 374 404 532 583 627 634 680",
    "MEMORY": "19 41 373 490 528 580 648 675",
    "QUOTED": "27 227 344 405 451 560 593 696",
}
lab = {}
for name, s in L.items():
    for i in s.split():
        assert int(i) not in lab, i
        lab[int(i)] = name
with open(HERE / "T1_fresh_claude_blind_labels_D1600.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["row_id", "label", "labeller"])
    for i in range(1, N + 1):
        w.writerow(["T1-%04d" % i, lab.get(i, "NOT_A_DEED"), "claude-sonnet-5-5"])
print(sum(v == "WILL" for v in lab.values()), "WILL of", N)
