# Section C KEY (NOT for the founder)

## C1 J-4001 provenance
Source: data/judge_inputs_log.jsonl (6307 rows). Seed 4001. Stratified by judge votes (v1=judge1 mixtral, v2=judge2 falcon3; None = no vote). Items interleaved round-robin across strata so any prefix is balanced. Verdict column = panel verdict field; "how" = how decided. Founder labels to be written to docs/lab/judge_reference_<key>.jsonl (follow F-4388 gold method), then score judges per-judge accuracy + minority-class recall (kappa meaningless on genuine/metaphor).


### cuts: pool 923 rows, picked 60
| item | ts | strata | v1 | v2 | verdict | how | context |
|---|---|---|---|---|---|---|---|
| C1-cut-01 | 1795159808.1 | both_yes | True | True | True | agreed | follow_line:c:c1ad98e0 |
| C1-cut-02 | 1795285197.2 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:9d1b45f4 |
| C1-cut-03 | 1795647655.6 | both_yes | True | True | True | agreed | follow_line:c:f207bd11 |
| C1-cut-04 | 1794766025.0 | other_none | None | True | None | unavailable | follow_line:c:bdaf1970 |
| C1-cut-05 | 1794903712.2 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:6a695224 |
| C1-cut-06 | 1794632324.6 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:bea94aa1 |
| C1-cut-07 | 1795321337.1 | both_yes | True | True | True | agreed | follow_line:c:66330bca |
| C1-cut-08 | 1794681358.1 | both_no | False | False | False | agreed | follow_line:c:2b5d01ef |
| C1-cut-09 | 1795515181.7 | other_none | None | True | None | unavailable | follow_line:c:aa544257 |
| C1-cut-10 | 1795165951.1 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:df78fc2f |
| C1-cut-11 | 1795056596.2 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:99551059 |
| C1-cut-12 | 1795137855.7 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:f8582d70 |
| C1-cut-13 | 1795567120.5 | both_yes | True | True | True | agreed | follow_line:c:9bafbc81 |
| C1-cut-14 | 1795450438.4 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:22e863d4 |
| C1-cut-15 | 1794935687.3 | other_none | None | True | None | unavailable | follow_line:c:d00f27fb |
| C1-cut-16 | 1795640106.4 | j1yes_j2no | True | False | True | tiebreak | follow_line:c:dec41779 |
| C1-cut-17 | 1794649386.5 | other_none | None | True | None | unavailable | follow_line:c:d5d480eb |
| C1-cut-18 | 1795132399.7 | other_none | None | True | None | unavailable | follow_line:c:d552cff9 |
| C1-cut-19 | 1795110995.9 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:def3daa9 |
| C1-cut-20 | 1794786570.4 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:491bf095 |
| C1-cut-21 | 1795435943.5 | both_yes | True | True | True | agreed | follow_line:c:2333bff0 |
| C1-cut-22 | 1795581111.7 | both_yes | True | True | True | agreed | follow_line:c:1cf64b02 |
| C1-cut-23 | 1795160348.5 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:51e62c20 |
| C1-cut-24 | 1795503552.5 | other_none | None | True | None | unavailable | follow_line:c:3ffc8f61 |
| C1-cut-25 | 1795249250.3 | both_yes | True | True | True | agreed | follow_line:c:05da7fe8 |
| C1-cut-26 | 1795099275.7 | both_yes | True | True | True | agreed | follow_line:c:1b0acfd6 |
| C1-cut-27 | 1795043473.3 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:b032e0e6 |
| C1-cut-28 | 1794983797.6 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:52009e7c |
| C1-cut-29 | 1795153498.7 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:60ac3106 |
| C1-cut-30 | 1795319877.4 | both_yes | True | True | True | agreed | follow_line:c:62f6fc07 |
| C1-cut-31 | 1795646860.6 | both_no | False | False | False | agreed | follow_line:c:934f422c |
| C1-cut-32 | 1795519885.4 | both_no | False | False | False | agreed | follow_line:c:048e2a33 |
| C1-cut-33 | 1794737785.1 | other_none | None | True | None | unavailable | follow_line:c:957b490f |
| C1-cut-34 | 1795250541.7 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:1edf4777 |
| C1-cut-35 | 1795264494.9 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:1736ff0c |
| C1-cut-36 | 1795131293.2 | both_yes | True | True | True | agreed | follow_line:c:7033bacc |
| C1-cut-37 | 1795586645.2 | both_yes | True | True | True | agreed | follow_line:c:be0345b4 |
| C1-cut-38 | 1795575077.8 | both_yes | True | True | True | agreed | follow_line:c:50832296 |
| C1-cut-39 | 1795131606.0 | both_no | False | False | False | agreed | follow_line:c:c557dcee |
| C1-cut-40 | 1795640276.1 | both_yes | True | True | True | agreed | follow_line:c:d7737ba3 |
| C1-cut-41 | 1795521871.4 | both_yes | True | True | True | agreed | follow_line:c:005b32a2 |
| C1-cut-42 | 1795264959.8 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:1c0f3804 |
| C1-cut-43 | 1794629140.6 | both_yes | True | True | True | agreed | follow_line:c:217f2d25 |
| C1-cut-44 | 1795643653.5 | both_yes | True | True | True | agreed | follow_line:c:027ba4eb |
| C1-cut-45 | 1794788148.3 | other_none | None | True | None | unavailable | follow_line:c:eb0bcbc4 |
| C1-cut-46 | 1795255031.3 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:97875a35 |
| C1-cut-47 | 1795161939.7 | other_none | None | True | None | unavailable | follow_line:c:83ec79d0 |
| C1-cut-48 | 1794653883.2 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:002b7348 |
| C1-cut-49 | 1794926758.0 | other_none | None | True | None | unavailable | follow_line:c:c23d8a12 |
| C1-cut-50 | 1795134393.2 | both_no | False | False | False | agreed | follow_line:c:2d32e7a7 |
| C1-cut-51 | 1794791808.2 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:689754e4 |
| C1-cut-52 | 1795514441.7 | other_none | None | True | None | unavailable | follow_line:c:3fadb1b1 |
| C1-cut-53 | 1795172756.0 | other_none | None | True | None | unavailable | follow_line:c:d7f9ba56 |
| C1-cut-54 | 1795137350.9 | both_yes | True | True | True | agreed | follow_line:c:e2befd4a |
| C1-cut-55 | 1795578955.3 | both_yes | True | True | True | agreed | follow_line:c:47568514 |
| C1-cut-56 | 1795244900.6 | j1no_j2yes | False | True | True | tiebreak | follow_line:c:92cc38ce |
| C1-cut-57 | 1795586740.2 | both_yes | True | True | True | agreed | follow_line:c:a26c1674 |
| C1-cut-58 | 1795595770.9 | both_yes | True | True | True | agreed | follow_line:c:1b3ee467 |
| C1-cut-59 | 1794631062.7 | both_yes | True | True | True | agreed | follow_line:c:49a63b66 |
| C1-cut-60 | 1795260799.6 | other_none | None | True | None | unavailable | follow_line:c:7265caa6 |

### genuine: pool 143 rows, picked 60
| item | ts | strata | v1 | v2 | verdict | how | context |
|---|---|---|---|---|---|---|---|
| C1-gen-01 | 1795079942.5 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:d2d1291f46 |
| C1-gen-02 | 1794645060.1 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:2566b20ac3 |
| C1-gen-03 | 1795170059.6 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-04 | 1795179973.1 | other_none | None | True | None | unavailable | condensed_thought |
| C1-gen-05 | 1795196431.4 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-06 | 1794934629.8 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:pursuit:e23235c1 |
| C1-gen-07 | 1794732571.0 | other_none | None | True | None | unavailable | self_interrogation:27268bc4 |
| C1-gen-08 | 1795447950.2 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:56859eb7f5 |
| C1-gen-09 | 1794643416.1 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-10 | 1795273161.6 | j1no_j2yes | False | True | None | split_no_tiebreak | self_interrogation:4c2ac6c4 |
| C1-gen-11 | 1795118174.1 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:241c197f65 |
| C1-gen-12 | 1795115509.5 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:stand:7eef7ab1 |
| C1-gen-13 | 1795117423.7 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:533c13bb95 |
| C1-gen-14 | 1794762467.5 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:pursuit:93146722 |
| C1-gen-15 | 1795181571.1 | other_none | None | True | None | unavailable | condensed_thought |
| C1-gen-16 | 1795170135.1 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:1c96e02889 |
| C1-gen-17 | 1795313473.3 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-18 | 1795177519.0 | other_none | None | True | None | unavailable | condensed_thought |
| C1-gen-19 | 1794938708.2 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:pursuit:e23235c1 |
| C1-gen-20 | 1795176155.2 | both_yes | True | True | True | agreed | condensed_thought |
| C1-gen-21 | 1795584083.4 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-22 | 1795135761.9 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-23 | 1795153371.4 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-24 | 1795111921.9 | both_yes | True | True | True | agreed | self_interrogation:8f36e4c2 |
| C1-gen-25 | 1795107878.4 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-26 | 1795301607.4 | j1no_j2yes | False | True | None | split_no_tiebreak | self_interrogation:69084971 |
| C1-gen-27 | 1795201502.1 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-28 | 1795147205.4 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-29 | 1795196893.8 | other_none | None | True | None | unavailable | goal_set_down:question:61698ccf2e |
| C1-gen-30 | 1795183024.7 | other_none | None | True | None | unavailable | condensed_thought |
| C1-gen-31 | 1794784529.4 | both_no | False | False | False | agreed | self_interrogation:2a9a6666 |
| C1-gen-32 | 1794680944.0 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:want:adb9baa343 |
| C1-gen-33 | 1794740723.1 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-34 | 1795581448.5 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-35 | 1795133797.7 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-36 | 1795063026.0 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-37 | 1795325238.5 | j1no_j2yes | False | True | None | split_no_tiebreak | self_interrogation:b2e4a7f0 |
| C1-gen-38 | 1794622914.8 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:a72ebd021d |
| C1-gen-39 | 1794912087.1 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:21ba1ab0fd |
| C1-gen-40 | 1795071734.1 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-41 | 1795563043.2 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-42 | 1794930978.8 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:2b2683f163 |
| C1-gen-43 | 1795575565.1 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-44 | 1795312838.3 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:stand:4345c60b |
| C1-gen-45 | 1794634339.0 | j1yes_j2no | True | False | None | split_no_tiebreak | self_interrogation:60384657 |
| C1-gen-46 | 1794779059.4 | both_yes | True | True | True | agreed | self_interrogation:69593cc6 |
| C1-gen-47 | 1795594665.7 | both_yes | True | True | True | agreed | goal_set_down:question:5be5f9a4dd |
| C1-gen-48 | 1795098514.3 | both_no | False | False | False | agreed | goal_set_down:question:427f2aaeac |
| C1-gen-49 | 1794628296.8 | both_yes | True | True | True | agreed | self_interrogation:60573367 |
| C1-gen-50 | 1794637575.2 | both_yes | True | True | True | agreed | self_interrogation:b3e8322e |
| C1-gen-51 | 1794745419.8 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:ab07d7c22d |
| C1-gen-52 | 1795441569.5 | both_yes | True | True | True | agreed | self_interrogation:d674caae |
| C1-gen-53 | 1795292471.5 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-54 | 1795431635.4 | other_none | None | True | None | unavailable | active_imagination_novelty |
| C1-gen-55 | 1795182096.2 | other_none | None | True | None | unavailable | condensed_thought |
| C1-gen-56 | 1795578815.6 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-57 | 1795244637.4 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-58 | 1795521441.3 | both_yes | True | True | True | agreed | active_imagination_novelty |
| C1-gen-59 | 1794671251.0 | j1yes_j2no | True | False | None | split_no_tiebreak | goal_set_down:question:48f1f8b75d |
| C1-gen-60 | 1794937645.8 | both_yes | True | True | True | agreed | self_interrogation:cc7b04ba |

### metaphor: pool 15 rows, picked 15
| item | ts | strata | v1 | v2 | verdict | how | context |
|---|---|---|---|---|---|---|---|
| C1-met-01 | 1795311502.2 | other_none | None | False | None | unavailable | lane2:metaphor |
| C1-met-02 | 1795049583.0 | both_no | False | False | False | agreed | lane2:metaphor |
| C1-met-03 | 1795463434.8 | both_no | False | False | False | agreed | lane2:metaphor |
| C1-met-04 | 1795278127.5 | j1yes_j2no | True | False | False | tiebreak | lane2:metaphor |
| C1-met-05 | 1795267251.7 | both_no | False | False | False | agreed | lane2:metaphor |
| C1-met-06 | 1795460800.9 | both_no | False | False | False | agreed | lane2:metaphor |
| C1-met-07 | 1795448752.8 | other_none | None | False | None | unavailable | lane2:metaphor |
| C1-met-08 | 1794916605.7 | both_no | False | False | False | agreed | lane2:metaphor |
| C1-met-09 | 1794678841.1 | both_no | False | False | False | agreed | lane2:metaphor |
| C1-met-10 | 1795321544.8 | other_none | None | False | None | unavailable | lane2:metaphor |
| C1-met-11 | 1795586168.8 | other_none | None | None | None | unavailable | lane2:metaphor |
| C1-met-12 | 1795240753.3 | other_none | None | False | None | unavailable | lane2:metaphor |
| C1-met-13 | 1795236756.9 | j1yes_j2no | True | False | False | tiebreak | lane2:metaphor |
| C1-met-14 | 1795308480.7 | both_no | False | False | False | agreed | lane2:metaphor |
| C1-met-15 | 1795246370.3 | other_none | None | False | None | unavailable | lane2:metaphor |

### coherent: pool 104 rows, picked 60
| item | ts | strata | v1 | v2 | verdict | how | context |
|---|---|---|---|---|---|---|---|
| C1-coh-01 | 1794778390.9 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-02 | 1795595224.7 | other_none | None | None | None | unavailable | lane2:coherence |
| C1-coh-03 | 1795526234.3 | other_none | None | True | None | unavailable | lane2:coherence |
| C1-coh-04 | 1795246841.4 | other_none | None | False | None | unavailable | lane2:coherence |
| C1-coh-05 | 1795280623.8 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-06 | 1795271043.1 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-07 | 1794627907.3 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-08 | 1795586168.8 | other_none | None | None | None | unavailable | lane2:coherence |
| C1-coh-09 | 1795460806.9 | other_none | None | True | None | unavailable | lane2:coherence |
| C1-coh-10 | 1795253346.4 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-11 | 1795308497.2 | other_none | None | None | None | unavailable | lane2:coherence |
| C1-coh-12 | 1795235397.6 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-13 | 1795437375.6 | other_none | None | None | None | unavailable | lane2:coherence |
| C1-coh-14 | 1795090232.2 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-15 | 1794634305.4 | other_none | None | True | None | unavailable | lane2:coherence |
| C1-coh-16 | 1795300717.4 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-17 | 1795503581.7 | other_none | None | True | None | unavailable | lane2:coherence |
| C1-coh-18 | 1795277256.5 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-19 | 1795120828.9 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-20 | 1795583648.7 | other_none | None | None | None | unavailable | lane2:coherence |
| C1-coh-21 | 1795463464.0 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-22 | 1795267261.8 | other_none | None | True | None | unavailable | lane2:coherence |
| C1-coh-23 | 1795448752.8 | other_none | None | False | None | unavailable | lane2:coherence |
| C1-coh-24 | 1794897361.7 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-25 | 1795287722.6 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-26 | 1794763852.2 | other_none | None | True | None | unavailable | lane2:coherence |
| C1-coh-27 | 1795113620.4 | other_none | None | False | None | unavailable | lane2:coherence |
| C1-coh-28 | 1794636392.1 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-29 | 1795311963.4 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-30 | 1795236659.7 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-31 | 1795149764.6 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-32 | 1794899414.7 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-33 | 1794675982.0 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-34 | 1795513999.4 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-35 | 1795508464.2 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-36 | 1795282988.2 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-37 | 1795435673.5 | other_none | None | None | None | unavailable | lane2:coherence |
| C1-coh-38 | 1795258228.7 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-39 | 1795290742.6 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-40 | 1795310162.8 | j1yes_j2no | True | False | None | split_no_tiebreak | lane2:coherence |
| C1-coh-41 | 1795064676.9 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-42 | 1794747412.2 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-43 | 1795451338.0 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-44 | 1794645018.2 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-45 | 1795172928.0 | other_none | None | True | None | unavailable | lane2:coherence |
| C1-coh-46 | 1795241228.3 | other_none | None | True | None | unavailable | lane2:coherence |
| C1-coh-47 | 1795323353.1 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-48 | 1795262732.8 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-49 | 1795289012.9 | other_none | None | False | None | unavailable | lane2:coherence |
| C1-coh-50 | 1795244666.5 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-51 | 1794681238.4 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-52 | 1794794001.8 | j1yes_j2no | True | False | False | tiebreak | lane2:coherence |
| C1-coh-53 | 1794636840.7 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-54 | 1794624521.2 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-55 | 1795039013.1 | j1yes_j2no | True | False | True | tiebreak | lane2:coherence |
| C1-coh-56 | 1795442243.1 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-57 | 1795321544.8 | other_none | None | False | None | unavailable | lane2:coherence |
| C1-coh-58 | 1795313352.7 | both_yes | True | True | True | agreed | lane2:coherence |
| C1-coh-59 | 1795243032.3 | other_none | None | True | None | unavailable | lane2:coherence |
| C1-coh-60 | 1795317860.3 | j1yes_j2no | True | False | None | split_no_tiebreak | lane2:coherence |

## C2 J-3773 provenance
Source data/tension_judge_attempts.jsonl, 369 rows (confirmed 32, refuted 161, unavailable 176). Seed 1126: random.Random(1126).sample(range(369),20) over file line index (0-based), then presented in the sampled (shuffled) order. Original job also asks to confirm the join recovered fraction (23%) vs attempts log refused rows, and to re-check kappa verdict vs gold; labels go to gold_labels.json style file. Note: attempts rows hold no member events, so the sheet shows only label + thought.

| item | line idx | tension_id | ts | verdict | sim | cycle |
|---|---|---|---|---|---|---|
| C2-01 | 136 | 98727cf4-bb64-4f1a-9c49-b2c796a5e072 | 1794500512.4514477 | confirmed | 0.7456 | monologue |
| C2-02 | 32 | 646763c4-d44f-40bc-a071-bbb74ef4e0ed | 1794108934.3653677 | unavailable | 0.8195 | monologue |
| C2-03 | 123 | 03d243e8-a9ab-4a83-a8f5-0cb6c82c0e9c | 1794334001.2700598 | unavailable | 0.753 | monologue |
| C2-04 | 10 | 30e97a21-dd35-404d-b6d2-94d98402fbf5 | 1794071482.8590784 | unavailable | 0.7605 | monologue |
| C2-05 | 142 | ccce4cef-4413-48ae-afe8-770fc512790c | 1794511423.4256117 | confirmed | 0.701 | monologue |
| C2-06 | 140 | d9c2d1d4-fd53-48ac-a662-e79ce651e5dc | 1794508390.899437 | refuted | 0.7279 | monologue |
| C2-07 | 292 | 719a5acf-57f0-45df-bfba-6a819a1c4b2f | 1795257785.7187274 | unavailable | 0.717 | monologue |
| C2-08 | 226 | eaf21ec4-00ac-4057-90ae-6dc1f5cd9ade | 1795053216.9642465 | unavailable | 0.7508 | monologue |
| C2-09 | 11 | ccce4cef-4413-48ae-afe8-770fc512790c | 1794071773.4116254 | unavailable | 0.8281 | monologue |
| C2-10 | 83 | 41579bbd-7561-4d81-8fef-34b5b5951d59 | 1794205581.7752292 | unavailable | 0.733 | monologue |
| C2-11 | 359 | 1eb40ce0-fa7c-4754-b616-5f3b70c2b26b | 1795577689.0247378 | refuted | 0.7521 | monologue |
| C2-12 | 214 | 93618bee-178c-442e-9838-d87ab5e2e481 | 1794921858.6476083 | refuted | 0.783 | monologue |
| C2-13 | 84 | fefa378f-f9d3-4651-8932-dd6c4319557f | 1794215060.0757823 | unavailable | 0.7299 | monologue |
| C2-14 | 322 | e0c4c949-6d1d-46c0-a507-9cd16201dc36 | 1795318518.3137798 | unavailable | 0.7235 | monologue |
| C2-15 | 124 | b21bc222-e450-4fff-bf8f-8847c1aea69d | 1794336399.8744378 | refuted | 0.7834 | monologue |
| C2-16 | 198 | e0c4c949-6d1d-46c0-a507-9cd16201dc36 | 1794771380.281535 | unavailable | 0.7829 | monologue |
| C2-17 | 66 | 27686c54-35c8-40f7-8588-83103db07560 | 1794182161.7364917 | refuted | 0.7042 | monologue |
| C2-18 | 64 | 3c92314c-22ce-4c1e-b259-54e5b150715c | 1794178711.684437 | refuted | 0.7475 | monologue |
| C2-19 | 104 | d87058ed-032a-4bd7-816c-76698f5223dc | 1794281834.6132727 | refuted | 0.7002 | monologue |
| C2-20 | 76 | 35b7618b-58b0-4655-841f-3723660b8372 | 1794194566.4404516 | unavailable | 0.7105 | monologue |

## C3 J-3910
NOT included: data/reentry_shadow.jsonl has only 7 rows with both first_full and settled_full (need >=8, gate 30).


### 2026-11-26 replacements for the 16 cuts items whose objection was cut off
Cause: `data/judge_inputs_log.jsonl` stores only the first 1200 characters of each judge input (JUDGE_INPUT_USER_CAP), so the objection was lost for rows longer than that. It is not recoverable from any log. The 16 slots below were refilled from intact rows (user_len <= 1200, objection present), seed 4001, same stratum where one existed (only one slot could be matched: the intact pool has 11 both_yes, 3 both_no, 10 other, almost all else j1no_j2yes). Replacement rows skew to short grounds and to j1no_j2yes; judge scoring on these slots must be per stratum, not pooled.

| slot | ts | replaced stratum | actual stratum |
|---|---|---|---|
| C1-cut-03 | 1794673906.4 | both_yes | both_yes |
| C1-cut-13 | 1795280561.6 | both_yes | j1no_j2yes |
| C1-cut-16 | 1794738326.9 | j1yes_j2no | j1no_j2yes |
| C1-cut-21 | 1795095200.4 | both_yes | j1no_j2yes |
| C1-cut-22 | 1794792402.5 | both_yes | j1no_j2yes |
| C1-cut-24 | 1795142057.6 | other_none | j1no_j2yes |
| C1-cut-31 | 1795459931.6 | both_no | j1no_j2yes |
| C1-cut-32 | 1795146674.5 | both_no | j1no_j2yes |
| C1-cut-37 | 1795318115.9 | both_yes | j1no_j2yes |
| C1-cut-38 | 1795446515.8 | both_yes | j1no_j2yes |
| C1-cut-40 | 1795455303.8 | both_yes | j1no_j2yes |
| C1-cut-41 | 1795120832.7 | both_yes | j1no_j2yes |
| C1-cut-44 | 1795280261.3 | both_yes | j1no_j2yes |
| C1-cut-49 | 1795245174.4 | other_none | j1no_j2yes |
| C1-cut-52 | 1795464600.6 | other_none | j1no_j2yes |
| C1-cut-57 | 1794911694.5 | both_yes | j1no_j2yes |
