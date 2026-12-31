# Plan audit 2026-12-20: late reference check of shore and wood creature rows

Reference check for D-0655 (Sumner, South Island). Sources: web search summaries and page fetches; queries held species names only. The search budget ran out partway, later checks used direct page and iNaturalist fetches. Code rows: `core/life_shore_cast.py`, `core/life_shore.py`, `core/life_wood_cast.py`, `core/life_wood.py`.

## Counts
- Rows: 250
- Problem rows: 70 (range 24, major 18, minor or other 28)
- Passed: 143. Partial checks only: mostly range and often size or colour. Hours, season curve, lifespan, counts, behaviour and local Port Hills presence are mostly unverified.
- Already in the earlier audit (not rechecked): 17. Where that audit checked only one field of a row, its other fields stay unchecked.
- Could not check: 20

## Problem rows
Range/major calls rest on the cited source; "no local record" is weaker than a stated North-Island-only range. Not re-verified by a second reader.

| area | key | code says | reference says | severity | source |
|---|---|---|---|---|---|
| shore | rock_oyster | present, mussel shelf | native rock oyster is northern North Island (Aotea/Ohiwa) + Chathams. One genus-level iNaturalist record lies within 50 km | range | https://mollusca.co.nz/speciesdetail.php?taxa=4499 |
| shore | speckled_whelk | Cominella adspersa in pools | south only as far as Kaikoura; no iNaturalist records within 30 km (C. maculosa is there) | range | https://mollusca.co.nz/speciesdetail.php?taxa=3340 |
| shore | toheroa | on the flat, Sumner | major beds Northland, Wellington, Southland; none reported for Canterbury | range | https://niwa.co.nz/taonga-species/taonga-species-series/toheroa |
| shore | blue_dragon | tideline stranding | NZ records found are Far North, Hauraki Gulf, Muriwai; no iNaturalist records within 60 km (absence of records, not proof) | range | https://mollusca.co.nz/speciesdetail.php?taxa=3924 |
| shore | gambusia | stream mouth near Sumner, SUM | South Island only in a few places (Nelson/Tasman; Te Ara also Lake Mahinapua); no Canterbury record found | range | https://www.doc.govt.nz/nature/pests-and-threats/freshwater-pests/gambusia/ |
| shore | asian_paddle_crab | surf zone, resident | NZ spread is North Island (2020: Ohiwa-Bay of Islands, Manukau-Hokianga); no South Island detection found | range | https://pmc.ncbi.nlm.nih.gov/articles/PMC10269569 |
| shore | grey_mullet | resident at stream mouth, a school | mainly North Island; only occasional reports as far south as the Waimakariri | range | https://niwa.co.nz/taonga-species/taonga-species-series/kanae |
| shore | snapper | offshore, summer, up to a school | rare on South Island east coast south of Marlborough; sporadic catches (a few at Birdlings Flat) | range | https://fishingmag.co.nz/fish-new-zealand-sea-fish-species/snapper-chrysophrys-auratus-new-zealands-popular-fish/amp |
| wood | passionvine_hopper | SWARM in clearing | North Island, Nelson, Marlborough only; Canterbury not listed | range (major) | https://interestinginsects.landcareresearch.co.nz/taxa/3e902cd4-f654-4d3d-ae25-6b6ff25429ce |
| wood | green_shield_bug | Glaucias amyoti in undergrowth | North Island, Nelson, Marlborough only. Size 1.2/1.3 cm; adults 1.2-1.7 cm (ok) | range (major) | https://en.wikipedia.org/wiki/Glaucias_amyoti |
| wood | clapping_cicada | present (Sumner) | "found only in the North Island" | range (major) | https://en.wikipedia.org/wiki/Amphipsalta_cingulata |
| wood | australian_paper_wasp | present, Polistes humilis | upper North Island only; the Christchurch paper wasp is P. chinensis | range (major) | https://oldwww.landcareresearch.co.nz/__data/assets/pdf_file/0018/57060/paper_wasps_biocontrol.pdf |
| wood | hunter_ant | Amblyopone, 1.0/1.2 cm | A. australis: North Island only, workers 0.45-0.8 cm. Native A. saundersi's South Island range not checked | range (major) | https://en.wikipedia.org/wiki/Amblyopone_australis |
| wood | emperor_gum_moth | "northern North Island only" (region already in audit); span 12 cm | introduced on both North and South Islands; span 12-15 cm (ok). Canterbury presence itself not confirmed | range | https://en.wikipedia.org/wiki/Opodiphthera_eucalypti |
| wood | bush_giant_dragonfly | U. carovei present | mostly western, "rarely in eastern districts"; the South Island mountain species is U. chiltoni | range | https://landcareresearch.co.nz/tools-and-resources/education/the-arthropods-on-the-pare/bush-giant-dragonfly |
| wood | forest_ringlet | present near Sumner, tree ferns | listed colonies are Southern Alps, NW Nelson, North Island; no Banks Peninsula record found (likely absent, not proven) | range | https://citscihub.nz/Phil_Bendle_Collection:Forest_ringlet_butterfly_(Dodonidia_helmsii) |
| wood | giant_centipede | in deadfall near Christchurch; red/dark brown, 12 cm | North Island and nearby islands only (colour reddish-brown head, olive-brown body is fine) | range | https://en.wikipedia.org/wiki/Cormocephalus_rubriceps ; https://soilbugs.massey.ac.nz/chilopoda.php |
| wood | carnivorous_snail | Powelliphanta in the local leaf floor | SI range given as Marlborough Sounds to Fiordland/Southland; no Banks Peninsula record found (inferred absent) | range | https://en.wikipedia.org/wiki/Powelliphanta |
| wood | brown_skink | O. zelandicum present | SW North Island, Marlborough, Nelson, northern Westland; no Canterbury | range | https://www.doc.govt.nz/our-work/reptiles-and-frogs-distribution/atlas/atlas-details/?SpeciesID=13229 |
| wood | forest_gecko | M. granulatus on local trunks | North Island and north/west South Island; Canterbury not in range (one unconfirmed Peel Forest record) | range | https://en.wikipedia.org/wiki/Forest_gecko ; https://www.reptiles.org.nz/node/41 |
| wood | rainbow_skink | on the path | established in the north of both islands (SI: Blenheim, Havelock); no Christchurch record found | range | https://www.doc.govt.nz/nature/pests-and-threats/animal-pests-and-threats/plague-skinks/ |
| wood | red_crowned_parakeet | in the totara grove, "rare" | largely confined to pest-free islands; mainland birds are vagrants; no current Banks Peninsula population found (size fine) | range | https://nzbirdsonline.org.nz/species/red-crowned-parakeet-kakariki |
| wood | spotted_dove | northern North Island only | also one South Island population, at Charing Cross west of Christchurch | range | https://nzbirdsonline.org.nz/species/spotted-dove |
| wood | eastern_rosella | northern North Island only | also established around Dunedin; one Lyttelton Harbour record | range | https://nzbirdsonline.org.nz/species/eastern-rosella |
| shore | seashore_earwig | size 1.5 cm | about 35 mm | major | https://en.wikipedia.org/wiki/Seashore_earwig |
| shore | cats_eye | size 2.5 cm | shell 35-70 mm | major | https://en.wikipedia.org/wiki/Lunella_smaragda |
| shore | banded_dotterel | winter visitor, peak Jun-Aug, near zero Jan-Feb | inland birds come to the coast after breeding (late summer); high-country birds are in Australia until mid-winter; lowland birds move north. Sumner-specific counts not found | major | https://nzbirdsonline.org.nz/species/banded-dotterel |
| shore | bootlace_worm | 150 cm | largest NZ ribbon worm only about 30 cm | major | https://teara.govt.nz/en/marine-animals-without-backbones/page-2 |
| shore | sea_run_brown_trout | season AUTWIN (peak Apr-Jun, low in summer) | arrive in Waimakariri tidal reaches in spring/early summer, present through summer | major | https://fishandgame.org.nz/freshwater-fishing-in-new-zealand/where-to-fish/regional-info/north-canterbury/waimakariri-river |
| wood | pie_dish_beetle | pie-dish beetle, Platisus, 1.5 cm | NZ's only Platisus (P. zelandicus, a flat bark beetle) is recorded from the Three Kings Islands only; "pie-dish beetle" is an Australian tenebrionid name (Helea etc.) | major | https://nzor.org.nz/names/B1E060D5-0F2E-4A44-ACD4-E6DD454E152B ; https://australian.museum/learn/animals/insects/pie-dish-beetles/ |
| wood | tunnelweb_spider | note "North Island only" (region already in audit; flagged because the note looks wrong) | both main islands, broadly distributed in South Island | major | https://en.wikipedia.org/wiki/Porrhothele_antipodiana |
| wood | stag_beetle | 2.5/3.5 cm, rare, "lissotes" | NZ "Lissotes" are now Paralissotes; P. reticulatus (to South Canterbury) is 1.3-2.2 cm including mandibles and is the most widespread of the genus | major | https://en.wikipedia.org/wiki/Paralissotes_reticulatus |
| wood | dung_beetle | Saprosites, 0.8/0.9 cm, dung beetle | Saprosites mostly eat decaying vegetation, not dung; sizes found 0.35-0.55 cm | major | https://oldwww.landcareresearch.co.nz/publications/books/fauna-of-nz-series/extracts/fnz42/popular-summary-english |
| wood | bracket_fungus_beetle | Ciidae, red and black, spotted | Ciidae are mostly dark brown or blackish (size ok) | major | https://en.wikipedia.org/wiki/Ciidae |
| wood | bagworm | 2.0 cm; "oiketicus" | NZ species is Liothula omnivora: bag 6 cm, male wingspan 3 cm; Oiketicus not supported | major | https://landcareresearch.co.nz/tools-and-resources/identification/what-is-this-bug/common-bag-moth |
| wood | ground_weta | 4.5 cm body (span 10) | Hemiandrus mostly small; largest nearly 3 cm | major | https://en.wikipedia.org/wiki/Hemiandrus |
| wood | nursery_web_spider | hours=D | Dolomedes minor is nocturnal (size ok) | major | https://en.wikipedia.org/wiki/Dolomedes_minor |
| wood | trapdoor_spider | alias "cyclosa" | Cyclosa is an orb-web genus; the Christchurch/Banks Peninsula trapdoor genus is Cantuaria (absent from names) | major (name) | https://en.wikipedia.org/wiki/Cyclosa ; https://en.wikipedia.org/wiki/Cantuaria_dendyi |
| wood | tree_weta | aliases "weta-punga", "wētā-punga" | wētāpunga is Deinacrida heteracantha, a giant wētā of Little Barrier Island, not a tree wētā (size ok) | major (name) | https://en.wikipedia.org/wiki/Deinacrida_heteracantha |
| wood | barn_owl | invasive; northern North Island only | NZ status Native (coloniser from Australia); breeds Northland, with recent reports from Christchurch | major | https://www.nzbirdsonline.org.nz/species/barn-owl |
| wood | pond_skater | 1.2 / 2.5 cm | Microvelia about 2 mm (under 3 mm) | major | https://en.wikipedia.org/wiki/Microvelia_macgregori |
| wood | backswimmer | 1.2 / 1.4 cm | Anisops wakefieldi 5-6 mm | major | https://landcareresearch.co.nz/tools-and-resources/identification/what-is-this-bug/backswimmer |
| shore | tiger_beetle | green/cream, iridescent, 1.4 cm | South Island N. latecincta (listed for Christchurch) is dark brown, 11-13 mm. Which species uses Sumner dunes was not confirmed | minor | https://en.wikipedia.org/wiki/Neocicindela_latecincta |
| shore | sand_scarab | life 2 y | 3-5 y egg to adult (mean 3.4) | minor | https://ref.coastalrestorationtrust.org.nz/documents/rearing-indicates-life-cycles-of-2-5-years-for-coastal-sand-scarab-beetles-pericoptus-punctatus-and-p-truncatus-coleoptera/ |
| shore | cockle | life 6 y | up to 20 y (inferred) | minor | https://en.wikipedia.org/wiki/Austrovenus_stutchburyi |
| shore | heart_urchin | life 4 y | 10+ y in UK data (1-2 y one Mediterranean study); no NZ data | minor | https://www.marlin.ac.uk/species/detail/1417 |
| shore | orca | hunts rays and seals | rays are staple; no pinniped prey identified in NZ study | minor | https://2025.orcaresearch.org/wp-content/uploads/2024/12/Visser-2000-orca-NZ-PhD-Thesis.pdf |
| shore | big_bellied_seahorse | life 4 | 5-10 years | minor | https://niwa.co.nz/news/summer-series-1-you-might-fall-love-summer-sea-monster |
| shore | rig_shark | names include 'school shark'; life 25 | school shark is a different species (Galeorhinus galeus); rig lifespan about 15, max 19.5 | minor | https://en.wikipedia.org/wiki/School_shark ; https://www.eol.org/pages/46559997/articles |
| shore | spotty | life 10 | maximum reported age 7 | minor | https://fishbase.de/summary/46850 |
| shore | lugworm | size 2/12 cm | worm 10-35 cm (fine if the figure means the cast) | minor | https://www.annelida.net/nz/Polychaeta/Family/Arenicolidae/abarenicola-affinis.html |
| shore | moon_jelly | 15 cm | bell about 25-40 cm | minor | https://niwa.co.nz/news/sun-sand-and-stingers |
| shore | yellow_eyed_mullet | 15 cm | common length 25-30 cm, max 50 | minor | https://fishbase.se/summary/12938 |
| shore | waratah_anemone | life 30 | mean longevity at least 50 years, max predicted 210 (Kaikoura study) | minor | https://publish.csiro.au/MF/MF9800385 |
| shore | ghost_shrimp | life 4 | 2-3 years | minor | https://www.dragonfly.co.nz/publications/berkenbusch_population_1998 |
| shore | acorn_barnacle | 1.2/1.5 cm | solitary up to about 0.9 cm, columnar about 0.4 cm | minor | https://en.wikipedia.org/wiki/Chamaesipho_columna |
| wood | potter_wasp | 1.5/2.5 cm; "delta wasp" | NZ potter wasp found is Ancistrocerus gazella, about 1.0-1.5 cm; no support found for "delta" | minor | https://en.wikipedia.org/wiki/Ancistrocerus_gazella |
| wood | native_cockroach | 2.0/2.5 cm | Celatoblatta up to 1.5 cm | minor | https://www.landcareresearch.co.nz/tools-and-resources/identification/what-is-this-bug/native-bush-cockroach |
| wood | blue_damselfly | 3.0/4.0 cm | body about 4.4 cm, wingspan about 5.4 cm; females are green | minor | https://en.wikipedia.org/wiki/Austrolestes_colensonis |
| wood | manuka_beetle | 1.2/1.4 cm | about 0.9-1.0 cm | minor | https://en.wikipedia.org/wiki/Pyronota_festiva |
| wood | click_beetle | hours=D | click beetle adults typically nocturnal (family level, not NZ-specific) | minor | https://en.wikipedia.org/wiki/Click_beetle |
| wood | jumping_spider | black/white banded, "trite" | T. planiceps: black front, golden-brown abdomen with yellow stripe (size ok) | minor | https://en.wikipedia.org/wiki/Trite_planiceps |
| wood | dampwood_termite | alias "kalotermes" | Kalotermes brouni is a drywood termite; dampwood is Stolotermes | minor | https://en.wikipedia.org/wiki/Kalotermes_brouni |
| wood | koaro | 10 cm; life 8 | commonly 16-18 cm (to 29); lives about 15 years | minor | https://www.doc.govt.nz/nature/native-animals/freshwater-fish/koaro/ |
| wood | redfin_bully | hours D | adults mostly nocturnal (Wikipedia only) | minor | https://en.wikipedia.org/wiki/Redfin_bully |
| wood | freshwater_limpet | 0.5 cm | about 1.1 cm long | minor | https://mollusca.co.nz/speciesdetail.php?taxa=3948 |
| wood | diving_beetle | black, yellow edged | Rhantus suturalis: pale brown elytra, dark-marked pale pronotum, black head | minor | https://en.wikipedia.org/wiki/Rhantus_suturalis |
| wood | keeled_slug | olive brown | Milax gagates dark grey to black | minor | https://en.wikipedia.org/wiki/Milax_gagates |
| wood | pukeko | life 15 | maximum recorded 9 years (a banding record, not a firm lifespan) | minor | https://nzbirdsonline.org.nz/species/pukeko |
| wood | weasel | 22 / 30 cm | NZ source: about 20 cm including tail (Wikipedia head-body 11-26 cm, so sources vary) | minor | https://kiwitrust.org/wp-content/uploads/2019/03/okt-info-mustelids-2005-03.pdf |

## Could not check
- wrack_rove_beetle (no species named; no size or Canterbury record found)
- sea_hare (Canterbury occurrence unconfirmed; no iNaturalist records within 50 km)
- nudibranch (generic name; no Canterbury match for orange with white spots)
- sand_sea_cucumber (code names no species; sources disagree which animal "rori" is, and no sandflat size/colour found)
- forest_ground_beetle (Mecodema page gives no size or hours)
- scoparia_moth (not searched)
- leafroller_moth (not searched)
- looper_caterpillar (not searched)
- bush_mosquito (Culex page 404; "culex"/"waeroa" unverified)
- fungus_gnat (reference gives no size or colour)
- midge_swarm (no adult size or colour in reference)
- robber_fly (genus page has no size, colour or NZ data)
- spider_hunting_wasp (species unspecified; P. monachus is blue-black, 1.9-2.6 cm; no black-and-orange species checked)
- long_legged_harvestman (genus page has no size or colour)
- mite_harvestman (Rakaia page has no size, colour or lifespan)
- native_millipede (not searched)
- caddisfly_larva (no reference for size, colour or case of Olinga)
- land_flatworm (no native size/colour/lifespan reference)
- peripatus ("protected" not confirmed or refuted by any source; size 4 cm and nocturnal are fine)
- horsehair_worm (no NZ length or colour reference; only life cycle and insect hosts covered)

## Passed
dune_wolf_spider, sandfly, saltmarsh_mosquito, boulder_copper, cave_weta, paper_wasp, norway_rat, house_mouse, shore_hedgehog, stoat, royal_spoonbill, southern_royal_albatross, sooty_shearwater, green_lipped_mussel, blue_mussel, horse_mussel, scallop, pacific_oyster, paua, radiate_limpet, snakeskin_chiton, oyster_borer, violet_sea_snail, octopus, arrow_squid, paper_nautilus, cushion_star, kina, sand_dollar, lions_mane_jelly, man_o_war, by_the_wind_sailor, purple_rock_crab, hairy_handed_crab, tunnelling_mud_crab, paddle_crab, pea_crab, common_shrimp, rock_lobster, goose_barnacle, ragworm, tubeworm, fanworm, triplefin, cockabully, shore_clingfish, inanga, shortfin_eel, longfin_eel, lamprey, chinook_salmon, garfish, kahawai, sand_flounder, conger_eel, kingfish, great_white_shark, ocean_sunfish, eleven_armed_starfish, pipi, sea_lion, longhorn_beetle, clover_root_weevil, grass_grub_beetle, darkling_beetle, pine_bark_beetle, red_admiral, southern_blue, convolvulus_hawk_moth, light_brown_apple_moth, cutworm, armyworm, bluebottle, crane_fly, striped_mosquito, hoverfly, long_legged_fly, german_wasp, common_wasp, giant_ichneumon, black_native_ant, chorus_cicada, forest_cave_weta, smooth_stick_insect, prickly_stick_insect, european_earwig, brown_lacewing, springtail, yellow_spotted_dragonfly, red_damselfly, sheet_web_spider, crab_spider, white_tailed_spider, daddy_long_legs_spider, flat_backed_millipede, stone_centipede, small_land_snail, garden_snail, leaf_veined_slug, leopard_slug, native_earthworm, pseudoscorpion, barklouse, vegetable_caterpillar, banded_kokopu, common_bully, freshwater_mussel, mud_snail, bladder_snail, mayfly_nymph, stonefly_nymph, freshwater_amphipod, freshwater_shrimp, hochstetters_frog, southern_bell_frog, brown_tree_frog, tomtit, whitehead, long_tailed_cuckoo, chaffinch, dunnock, goldfinch, greenfinch, redpoll, yellowhammer, australian_magpie, indian_myna, california_quail, harrier, nz_falcon, ring_necked_pheasant, bush_stoat, ferret, ship_rat, feral_cat, feral_pig, feral_goat, brown_hare, green_gecko, freshwater_crayfish, red_deer, kaka, looper_moth

## Already in audit
katipo, shore_skink, hectors_dolphin, southern_right_whale, tuatua, reef_starfish, green_anemone, eagle_ray, giraffe_weevil, porina_moth, praying_mantis, common_katydid, copper_skink, ornate_skink, brown_kiwi, short_tailed_bat, huhu_beetle
