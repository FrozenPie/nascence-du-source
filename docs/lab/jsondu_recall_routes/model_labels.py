"""J-4606 step 2b: MODEL LABELS (Claude Sonnet 5.5, this session), written from a BLIND listing (label id + text only; no route,
no key membership shown). Rubric: 2 = the thought is about the seed's own object/situation (that plant or item, its
condition, or for the dandelion the salt/nitrogen hypothesis), whether or not it uses the object's word;
1 = same garden scene or a close neighbour (other plant, same kind of weathering, soil); 0 = anything else.
Unlisted ids are 0. These are one model's judgments, not the founder's; the hand-label sheet for the founder is still open."""
L2 = {
 "dan": "00 04 06 16 19 21 25 28 32 34 37 49 52 54 56 57 60",
 "ros": "02 03 04 06 12 13 18 19 23 24 35 36 37 38 41 46 48 49",
 "net": "07 10 11 16 24 34 37",
 "str": "00 01 02 04 06 10 11 12 15 18 19 21 23 27 28 32 33 37 39 49",
 "twi": "03 09 13 21 22 24 25 38 46",
 "par": "03 04 06 14 20 23 28 29 31 32 49",
}
L1 = {
 "dan": "03 07 08 10 13 14 20 27 33 35 40 41 45 47 50 55 58 59",
 "ros": "00 01 07 10 11 15 16 17 20 21 26 30 31 33 39 42 43 44 45",
 "net": "01 40",
 "str": "03 08 16 20 22 24 25 26 36 40 43 44",
 "twi": "11 18",
 "par": "12 18 21 35 44",
}
LABELS = {}
for p, s in L2.items():
    for n in s.split():
        LABELS[p + n] = 2
for p, s in L1.items():
    for n in s.split():
        assert p + n not in LABELS
        LABELS[p + n] = 1
