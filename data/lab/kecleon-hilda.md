# Kecleon Hilda greedy

**Deck lock** — Replace one of two Penny copies with one Hilda and keep Jirachi-EX. This row scored 66.80% weighted versus 65.44% at baseline. The automated search path below records its own selection.

Each step tries every other name as the one copy to replace with Hilda. The starting 60 and its mirror come from the live Kecleon lock. The runner records the sample and never edits a lock.

White Flare 84 (`sv10.5w-084`): “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.”
Colorful Whip needs two Colorless and does 30 damage per distinct Pokémon type revealed from hand. Hilda can find Double Colorless or Twin Energy and keep a dual-type Evolution in hand for 60 base damage when a Kecleon can attack and attach this turn. Basic Volcanion-EX is not a Hilda target.

- Reviewed engine and pilot: [implementation PR](https://github.com/YueZhaoDreams/PokemonSimulator/pull/236); revision `526ac94a382da9224fefe2f93016313358e60db8`.
- Seed `20261231`, 400 games per seat, both seats, Standard 60. Each seat starts a fresh `random.Random(SEED)`; the streams can diverge once choices consume different numbers of draws.
- 0-copy field: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- Active (92.96% of 0-copy weight): m60, kecleon, doll, mill, two-forest, celebi, c60, starmie, t-meta, l60, thorns
- Parked: d60, t60, g, t-unl, s60, h, g30; both 0-copy seat rates below are held constant and never replayed.
- Archived, no row: a (Carpet Set A (Dondozo / Staraptor)), b (Carpet Set B (Walrein / Pikachu shock)), c (Set C (Clefairy / Mewtwo)), d (Set D (Charm Ogerpon)), e (Carpet Set E (Walrein / Iris)), f (Carpet Set F (Staraptor / Gengar)), s (Set S (Floragato hunter)), spare (Spare Cards)
- Other exclusions: t (30 cards)
- Elapsed this invocation: 3146.9s; complete: True.

Hilda searches and Whips are subject-seat events. “Paired Whip” means an attack got to damage calculation with the Evolution Hilda found still in hand and the Energy Hilda found attached to the attacker that turn. Whips where the Energy paid retreat are in the overall Whip count only. Paired Whip damage is base damage, before prevention. Other events with no seat key include both sides if both fired them. Parked event and ending contributions stay fixed.

## Baseline and weights

Frozen weights are normalized `max(1e-6, 1 − 0-copy win rate)`. Baseline mean 83.42%; worst Set M Standard 60 (Mew ex / Spiky Energy) 43.00%.

| Foe | Cards | A | B | Mean | Weight | Status |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| m60: Set M Standard 60 (Mew ex / Spiky Energy) | 60 | 42.50% | 43.50% | 43.00% | 19.10% | active |
| kecleon: Kecleon | 60 | 48.00% | 52.00% | 50.00% | 16.76% | active |
| doll: Doll | 60 | 49.75% | 51.75% | 50.75% | 16.51% | active |
| mill: Mill | 60 | 70.50% | 78.25% | 74.38% | 8.59% | active |
| two-forest: 二森林 | 60 | 78.50% | 80.25% | 79.38% | 6.91% | active |
| celebi: Celebi Mill | 60 | 81.75% | 85.75% | 83.75% | 5.45% | active |
| c60: Set C Standard 60 (Clefairy / Mewtwo) | 60 | 86.00% | 87.25% | 86.62% | 4.48% | active |
| starmie: Mega Starmie | 60 | 88.50% | 87.00% | 87.75% | 4.11% | active |
| t-meta: Worlds 2026 Hedrick Dragapult | 60 | 89.25% | 87.00% | 88.12% | 3.98% | active |
| l60: Chris Brewer Lucario Hariyama | 60 | 92.00% | 85.00% | 88.50% | 3.85% | active |
| thorns: Iron Thorns | 60 | 91.50% | 89.25% | 90.38% | 3.23% | active |
| d60: Set D Standard 60 (Charm Ogerpon) | 60 | 93.25% | 94.50% | 93.88% | 2.05% | parked |
| t60: Set T Standard 60 (Dragapult ex) | 60 | 94.25% | 94.75% | 94.50% | 1.84% | parked |
| g: Carpet Set G (Clefairy / Ledian 60) | 60 | 95.25% | 96.50% | 95.88% | 1.38% | parked |
| t-unl: Unlimited Dragapult (Pidgeot / Rotom V) | 60 | 97.00% | 97.50% | 97.25% | 0.92% | parked |
| s60: Set S Standard 60 (Floragato hunter) | 60 | 98.75% | 97.75% | 98.25% | 0.59% | parked |
| h: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 60 | 99.50% | 99.50% | 99.50% | 0.17% | parked |
| g30: Unlimited 60 (Ambipom Hand Fling) | 60 | 100.00% | 99.50% | 99.75% | 0.08% | parked |

## Path

| Count | Cut | Before | Weighted ± SE | Mean | Worst | Δ start | Δ previous (正向提升) | 负向提升 | 悖论提升 | Hilda | Evo | Energy | Whip | Paired Whip |
| ---: | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 0 | — | — | 65.44% ± 0.57% | 83.42% | m60 43.00% | — | — | — | — | 0.000 | 0.000 | 0.000 | 5.545 | 0.000 |
| 1 | Jirachi-EX | 1 | 67.24% ± 0.57% | 83.81% | m60 45.50% | +1.80 pp | +1.80 pp | -1.51 pp | no | 0.206 | 0.185 | 0.206 | 5.436 | 0.080 |

## Decision

Count 1 kept −Jirachi-EX: first non-paradox cut in the weighted order.

Kept 1 Hilda: 67.24% ± 0.57% versus the locked list at 65.44% ± 0.57%. The cut was selected on this search seed, so its score can sit high.

**−Jirachi-EX**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Stellar Guidance: When you play this Pokémon from your hand onto your Bench, you may search your deck for a Supporter card, reveal it, and put it into your hand. Shuffle your deck afterward. Hypnostrike [MetalColorlessColorless] 60: Both this Pokémon and the Defending Pokémon are now Asleep.”

On frozen 0-copy loss weights this list is 67.24% ± 0.57%: against start 65.44% ± 0.57%, +1.80 pp, gap SE 0.81%, 2.23 combined SE; against previous 65.44% ± 0.57%, +1.80 pp, gap SE 0.81%, 2.23 combined SE. From start, largest gains: Doll +6.88 pp (weighted +1.13 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.50 pp (weighted +0.48 pp), Mill +3.25 pp (weighted +0.28 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -2.75 pp (weighted -0.12 pp), Worlds 2026 Hedrick Dragapult -2.75 pp (weighted -0.11 pp), Chris Brewer Lucario Hariyama -2.50 pp (weighted -0.10 pp). From previous, largest gains: Doll +6.88 pp (weighted +1.13 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.50 pp (weighted +0.48 pp), Mill +3.25 pp (weighted +0.28 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -2.75 pp (weighted -0.12 pp), Worlds 2026 Hedrick Dragapult -2.75 pp (weighted -0.11 pp), Chris Brewer Lucario Hariyama -2.50 pp (weighted -0.10 pp). Unweighted mean 83.42% at the start; 83.42% → 83.81% this count.

Weighted events per game: hilda 0.000 → 0.206, evo_from_hilda 0.000 → 0.185, energy_from_hilda 0.000 → 0.206, colorful_whip 5.545 → 5.436, colorful_whip_with_hilda 0.000 → 0.080, colorful_whip_with_hilda_damage 0.000 → 14.058, stellar_guidance 0.875 → 0.068. Weighted endings: loss:decked 12.67% → 11.09% (-1.58 pp); loss:empty 6.31% → 7.39% (+1.07 pp); loss:prizes 15.56% → 14.27% (-1.29 pp); loss:turn_prizes 0.01% → 0.01% (-0.00 pp); win:foe_decked 0.94% → 0.93% (-0.01 pp); win:foe_empty 17.97% → 18.10% (+0.13 pp); win:foe_no_basic 0.05% → 0.05% (+0.00 pp); win:prizes 44.42% → 45.10% (+0.68 pp); win:turn_hp 0.05% → 0.04% (-0.00 pp); win:turn_prizes 2.02% → 3.02% (+1.01 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.080 same-turn Whips per game (175.8 base damage per such Whip); Doll moved the weighted result most (+1.13 pp); the largest ending shift was loss:decked (-1.58 pp).

正向提升 +1.80 pp, gap SE 0.81%, 2.23 combined SE. On this candidate's own loss weights: candidate 67.97% ± 0.55%, undo 66.46% ± 0.55%. 负向提升 -1.51 pp, gap SE 0.78%, -1.94 combined SE; 正向提升 minus 负向提升 +3.32 pp. 悖论提升: no. The played prefix covers 92.79%; held at candidate rates: d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Set C Standard 60 (Clefairy / Mewtwo) +2.75 pp (weighted +0.15 pp), Worlds 2026 Hedrick Dragapult +2.75 pp (weighted +0.14 pp), Chris Brewer Lucario Hariyama +2.50 pp (weighted +0.12 pp); largest losses: Doll -6.88 pp (weighted -1.00 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.50 pp (weighted -0.47 pp), Mill -3.25 pp (weighted -0.25 pp).

Reverse loss weights use candidate rates on played foes and hold original parked rates as proxies. A check is unfinished if that prefix promotes a foe lacking either actual cell. Finished comparisons omit the rest of the field from the reverse gap and gap SE.

Counts on the kept list:
- Arven ×4
- Boss's Orders ×1
- Colress's Tenacity ×1
- Double Colorless Energy ×4
- Dual Ball ×4
- Fezandipiti ex ×2
- Hilda ×1
- Hoopa-EX ×2
- Kecleon ×4
- Latias ex ×1
- Luxury Ball ×1
- M Gardevoir-EX ×1
- M Latios-EX ×1
- M Manectric-EX ×1
- M Sceptile-EX ×1
- M Steelix-EX ×1
- M Tyranitar-EX ×1
- Nest Ball ×2
- Neutralization Zone ×1
- Night Stretcher ×1
- Penny ×2
- Poké Radar ×3
- Prism Energy ×4
- Psychic Energy ×3
- Rescue Scarf ×2
- Scoop Up Net ×1
- Special Charge ×1
- Teammates ×4
- Twin Energy ×4
- Volcanion-EX ×1

Count status: 0: baseline; 1: measured and kept on path; 2: not played: path stopped; 3: not played: path stopped; 4: not played: path stopped.

## Count 1

Count 1 kept −Jirachi-EX: first non-paradox cut in the weighted order.

| Count | Cut | Before | Weighted ± SE | Mean | Worst | Δ start | Δ previous (正向提升) | 负向提升 | 悖论提升 | Hilda | Evo | Energy | Whip | Paired Whip |
| ---: | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | Jirachi-EX | 1 | 67.24% ± 0.57% | 83.81% | m60 45.50% | +1.80 pp | +1.80 pp | -1.51 pp | no | 0.206 | 0.185 | 0.206 | 5.436 | 0.080 |
| 1 | Scoop Up Net | 1 | 66.88% ± 0.57% | 83.47% | m60 47.00% | +1.43 pp | +1.43 pp | -1.18 pp | no | 0.300 | 0.287 | 0.300 | 5.594 | 0.119 |
| 1 | M Latios-EX | 1 | 66.83% ± 0.57% | 83.98% | m60 41.75% | +1.38 pp | +1.38 pp | -1.18 pp | no | 0.264 | 0.244 | 0.264 | 5.584 | 0.111 |
| 1 | Penny | 2 | 66.80% ± 0.57% | 83.85% | m60 45.88% | +1.36 pp | +1.36 pp | -1.16 pp | no | 0.288 | 0.273 | 0.288 | 5.455 | 0.113 |
| 1 | M Sceptile-EX | 1 | 66.71% ± 0.57% | 83.95% | m60 44.00% | +1.27 pp | +1.27 pp | -1.14 pp | no | 0.262 | 0.244 | 0.262 | 5.576 | 0.108 |
| 1 | M Tyranitar-EX | 1 | 66.70% ± 0.57% | 83.88% | m60 44.12% | +1.25 pp | +1.25 pp | -1.11 pp | no | 0.278 | 0.259 | 0.278 | 5.502 | 0.113 |
| 1 | Teammates | 4 | 66.59% ± 0.57% | 83.72% | m60 45.75% | +1.15 pp | +1.15 pp | -0.94 pp | no | 0.285 | 0.271 | 0.285 | 5.447 | 0.115 |
| 1 | Prism Energy | 4 | 66.54% ± 0.57% | 83.64% | kecleon 49.38% | +1.10 pp | +1.10 pp | -0.81 pp | no | 0.277 | 0.262 | 0.277 | 5.490 | 0.114 |
| 1 | Nest Ball | 2 | 66.29% ± 0.58% | 83.09% | m60 46.75% | +0.85 pp | +0.85 pp | -0.52 pp | no | 0.281 | 0.265 | 0.281 | 5.380 | 0.122 |
| 1 | Psychic Energy | 3 | 66.17% ± 0.57% | 83.75% | m60 42.88% | +0.73 pp | +0.73 pp | -0.53 pp | no | 0.293 | 0.277 | 0.293 | 5.495 | 0.122 |
| 1 | Colress's Tenacity | 1 | 66.16% ± 0.58% | 83.10% | m60 45.88% | +0.72 pp | +0.72 pp | -0.52 pp | no | 0.289 | 0.267 | 0.288 | 5.360 | 0.118 |
| 1 | M Manectric-EX | 1 | 66.15% ± 0.57% | 83.63% | m60 44.00% | +0.71 pp | +0.71 pp | -0.64 pp | no | 0.263 | 0.246 | 0.263 | 5.575 | 0.109 |
| 1 | Arven | 4 | 66.03% ± 0.57% | 83.53% | m60 42.88% | +0.59 pp | +0.59 pp | -0.50 pp | no | 0.285 | 0.269 | 0.285 | 5.461 | 0.117 |
| 1 | Double Colorless Energy | 4 | 65.95% ± 0.57% | 83.53% | m60 42.50% | +0.51 pp | +0.51 pp | -0.35 pp | no | 0.274 | 0.255 | 0.274 | 5.414 | 0.120 |
| 1 | Special Charge | 1 | 65.83% ± 0.58% | 83.31% | m60 48.25% | +0.39 pp | +0.39 pp | -0.09 pp | no | 0.278 | 0.264 | 0.278 | 5.448 | 0.116 |
| 1 | Hoopa-EX | 2 | 65.78% ± 0.57% | 83.12% | m60 43.88% | +0.34 pp | +0.34 pp | -0.11 pp | no | 0.304 | 0.292 | 0.304 | 5.560 | 0.126 |
| 1 | Luxury Ball | 1 | 65.76% ± 0.57% | 83.35% | m60 41.50% | +0.32 pp | +0.32 pp | -0.22 pp | no | 0.279 | 0.265 | 0.279 | 5.549 | 0.114 |
| 1 | Rescue Scarf | 2 | 65.64% ± 0.57% | 83.08% | m60 46.12% | +0.20 pp | +0.20 pp | +0.06 pp | yes | 0.271 | 0.261 | 0.270 | 5.465 | 0.114 |
| 1 | Neutralization Zone | 1 | 65.53% ± 0.57% | 82.53% | m60 41.62% | +0.09 pp | +0.09 pp | +0.53 pp | yes | 0.267 | 0.250 | 0.267 | 5.311 | 0.114 |
| 1 | Poké Radar | 3 | 65.40% ± 0.57% | 83.14% | m60 43.38% | -0.05 pp | -0.05 pp | +0.25 pp | no | 0.281 | 0.264 | 0.281 | 5.459 | 0.114 |
| 1 | Dual Ball | 4 | 65.31% ± 0.57% | 83.12% | m60 43.00% | -0.13 pp | -0.13 pp | +0.34 pp | no | 0.281 | 0.262 | 0.281 | 5.476 | 0.113 |
| 1 | Boss's Orders | 1 | 65.02% ± 0.57% | 83.26% | kecleon 44.75% | -0.42 pp | -0.42 pp | +0.74 pp | no | 0.286 | 0.274 | 0.286 | 5.596 | 0.119 |
| 1 | Twin Energy | 4 | 64.87% ± 0.57% | 83.01% | m60 43.75% | -0.57 pp | -0.57 pp | +0.73 pp | no | 0.272 | 0.252 | 0.272 | 5.418 | 0.114 |
| 1 | Volcanion-EX | 1 | 64.81% ± 0.56% | 83.20% | m60 34.12% | -0.64 pp | -0.64 pp | +1.02 pp | no | 0.270 | 0.254 | 0.269 | 5.708 | 0.114 |
| 1 | Fezandipiti ex | 2 | 64.78% ± 0.57% | 82.73% | m60 39.38% | -0.66 pp | -0.66 pp | +1.05 pp | no | 0.277 | 0.263 | 0.277 | 5.394 | 0.120 |
| 1 | M Steelix-EX | 1 | 64.74% ± 0.57% | 82.82% | m60 35.25% | -0.70 pp | -0.70 pp | +1.05 pp | no | 0.266 | 0.249 | 0.266 | 5.753 | 0.107 |
| 1 | Latias ex | 1 | 64.25% ± 0.58% | 82.42% | kecleon 44.75% | -1.19 pp | -1.19 pp | +1.58 pp | no | 0.272 | 0.258 | 0.272 | 5.374 | 0.097 |
| 1 | M Gardevoir-EX | 1 | 64.04% ± 0.57% | 82.44% | m60 36.25% | -1.41 pp | -1.41 pp | +1.65 pp | no | 0.275 | 0.257 | 0.275 | 5.721 | 0.108 |
| 1 | Night Stretcher | 1 | 63.61% ± 0.57% | 82.15% | m60 42.38% | -1.84 pp | -1.84 pp | +2.10 pp | no | 0.271 | 0.259 | 0.271 | 5.362 | 0.109 |
| 1 | Kecleon | 4 | 63.29% ± 0.57% | 81.81% | m60 40.88% | -2.16 pp | -2.16 pp | +2.22 pp | no | 0.279 | 0.265 | 0.279 | 5.362 | 0.113 |

**−Jirachi-EX**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Stellar Guidance: When you play this Pokémon from your hand onto your Bench, you may search your deck for a Supporter card, reveal it, and put it into your hand. Shuffle your deck afterward. Hypnostrike [MetalColorlessColorless] 60: Both this Pokémon and the Defending Pokémon are now Asleep.”

On frozen 0-copy loss weights this list is 67.24% ± 0.57%: against start 65.44% ± 0.57%, +1.80 pp, gap SE 0.81%, 2.23 combined SE; against previous 65.44% ± 0.57%, +1.80 pp, gap SE 0.81%, 2.23 combined SE. From start, largest gains: Doll +6.88 pp (weighted +1.13 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.50 pp (weighted +0.48 pp), Mill +3.25 pp (weighted +0.28 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -2.75 pp (weighted -0.12 pp), Worlds 2026 Hedrick Dragapult -2.75 pp (weighted -0.11 pp), Chris Brewer Lucario Hariyama -2.50 pp (weighted -0.10 pp). From previous, largest gains: Doll +6.88 pp (weighted +1.13 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.50 pp (weighted +0.48 pp), Mill +3.25 pp (weighted +0.28 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -2.75 pp (weighted -0.12 pp), Worlds 2026 Hedrick Dragapult -2.75 pp (weighted -0.11 pp), Chris Brewer Lucario Hariyama -2.50 pp (weighted -0.10 pp). Unweighted mean 83.42% at the start; 83.42% → 83.81% this count. Mean would rank count 1, −M Latios-EX at 83.98% above count 1, −Jirachi-EX at 83.81%; equal-weight largest gains: Worlds 2026 Hedrick Dragapult +3.25 pp (equal-weight +0.18 pp), Kecleon +3.12 pp (equal-weight +0.17 pp), Mega Starmie +2.50 pp (equal-weight +0.14 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -3.75 pp (equal-weight -0.21 pp), Celebi Mill -2.88 pp (equal-weight -0.16 pp), Doll -2.38 pp (equal-weight -0.13 pp).

Weighted events per game: hilda 0.000 → 0.206, evo_from_hilda 0.000 → 0.185, energy_from_hilda 0.000 → 0.206, colorful_whip 5.545 → 5.436, colorful_whip_with_hilda 0.000 → 0.080, colorful_whip_with_hilda_damage 0.000 → 14.058, stellar_guidance 0.875 → 0.068. Weighted endings: loss:decked 12.67% → 11.09% (-1.58 pp); loss:empty 6.31% → 7.39% (+1.07 pp); loss:prizes 15.56% → 14.27% (-1.29 pp); loss:turn_prizes 0.01% → 0.01% (-0.00 pp); win:foe_decked 0.94% → 0.93% (-0.01 pp); win:foe_empty 17.97% → 18.10% (+0.13 pp); win:foe_no_basic 0.05% → 0.05% (+0.00 pp); win:prizes 44.42% → 45.10% (+0.68 pp); win:turn_hp 0.05% → 0.04% (-0.00 pp); win:turn_prizes 2.02% → 3.02% (+1.01 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.080 same-turn Whips per game (175.8 base damage per such Whip); Doll moved the weighted result most (+1.13 pp); the largest ending shift was loss:decked (-1.58 pp).

正向提升 +1.80 pp, gap SE 0.81%, 2.23 combined SE. On this candidate's own loss weights: candidate 67.97% ± 0.55%, undo 66.46% ± 0.55%. 负向提升 -1.51 pp, gap SE 0.78%, -1.94 combined SE; 正向提升 minus 负向提升 +3.32 pp. 悖论提升: no. The played prefix covers 92.79%; held at candidate rates: d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Set C Standard 60 (Clefairy / Mewtwo) +2.75 pp (weighted +0.15 pp), Worlds 2026 Hedrick Dragapult +2.75 pp (weighted +0.14 pp), Chris Brewer Lucario Hariyama +2.50 pp (weighted +0.12 pp); largest losses: Doll -6.88 pp (weighted -1.00 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.50 pp (weighted -0.47 pp), Mill -3.25 pp (weighted -0.25 pp).

**−Scoop Up Net**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Put 1 of your Pokémon that isn't a Pokémon V or a Pokémon-GX into your hand. (Discard all attached cards.)”

On frozen 0-copy loss weights this list is 66.88% ± 0.57%: against start 65.44% ± 0.57%, +1.43 pp, gap SE 0.81%, 1.77 combined SE; against previous 65.44% ± 0.57%, +1.43 pp, gap SE 0.81%, 1.77 combined SE. From start, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +4.00 pp (weighted +0.76 pp), Doll +4.00 pp (weighted +0.66 pp), Kecleon +1.62 pp (weighted +0.27 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -3.63 pp (weighted -0.16 pp), Chris Brewer Lucario Hariyama -4.00 pp (weighted -0.15 pp), Celebi Mill -2.25 pp (weighted -0.12 pp). From previous, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +4.00 pp (weighted +0.76 pp), Doll +4.00 pp (weighted +0.66 pp), Kecleon +1.62 pp (weighted +0.27 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -3.63 pp (weighted -0.16 pp), Chris Brewer Lucario Hariyama -4.00 pp (weighted -0.15 pp), Celebi Mill -2.25 pp (weighted -0.12 pp). Unweighted mean 83.42% at the start; 83.42% → 83.47% this count.

Weighted events per game: hilda 0.000 → 0.300, evo_from_hilda 0.000 → 0.287, energy_from_hilda 0.000 → 0.300, colorful_whip 5.545 → 5.594, colorful_whip_with_hilda 0.000 → 0.119, colorful_whip_with_hilda_damage 0.000 → 20.854, scoop_net 0.846 → 0.177. Weighted endings: loss:decked 12.67% → 11.82% (-0.85 pp); loss:empty 6.31% → 6.13% (-0.19 pp); loss:prizes 15.56% → 15.13% (-0.43 pp); loss:turn_hp 0.00% → 0.01% (+0.01 pp); loss:turn_prizes 0.01% → 0.03% (+0.01 pp); win:foe_decked 0.94% → 0.86% (-0.09 pp); win:foe_empty 17.97% → 17.82% (-0.15 pp); win:foe_no_basic 0.05% → 0.05% (+0.00 pp); win:prizes 44.42% → 45.81% (+1.39 pp); win:turn_hp 0.05% → 0.11% (+0.06 pp); win:turn_prizes 2.02% → 2.23% (+0.21 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.119 same-turn Whips per game (175.5 base damage per such Whip); Set M Standard 60 (Mew ex / Spiky Energy) moved the weighted result most (+0.76 pp); the largest ending shift was win:prizes (+1.39 pp).

正向提升 +1.43 pp, gap SE 0.81%, 1.77 combined SE. On this candidate's own loss weights: candidate 67.97% ± 0.55%, undo 66.79% ± 0.54%. 负向提升 -1.18 pp, gap SE 0.77%, -1.53 combined SE; 正向提升 minus 负向提升 +2.61 pp. 悖论提升: no. The played prefix covers 92.94%; held at candidate rates: d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Chris Brewer Lucario Hariyama +4.00 pp (weighted +0.21 pp), Set C Standard 60 (Clefairy / Mewtwo) +3.63 pp (weighted +0.21 pp), Celebi Mill +2.25 pp (weighted +0.14 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -4.00 pp (weighted -0.71 pp), Doll -4.00 pp (weighted -0.61 pp), Kecleon -1.62 pp (weighted -0.26 pp).

**−M Latios-EX**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Sonic Ace [WaterPsychicColorless]: Discard 2 Energy attached to this Pokémon. This attack does 120 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)”

On frozen 0-copy loss weights this list is 66.83% ± 0.57%: against start 65.44% ± 0.57%, +1.38 pp, gap SE 0.81%, 1.72 combined SE; against previous 65.44% ± 0.57%, +1.38 pp, gap SE 0.81%, 1.72 combined SE. From start, largest gains: Doll +4.50 pp (weighted +0.74 pp), Kecleon +4.00 pp (weighted +0.67 pp), Mill +2.37 pp (weighted +0.20 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -1.25 pp (weighted -0.24 pp), Set C Standard 60 (Clefairy / Mewtwo) -2.12 pp (weighted -0.10 pp), Celebi Mill -1.25 pp (weighted -0.07 pp). From previous, largest gains: Doll +4.50 pp (weighted +0.74 pp), Kecleon +4.00 pp (weighted +0.67 pp), Mill +2.37 pp (weighted +0.20 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -1.25 pp (weighted -0.24 pp), Set C Standard 60 (Clefairy / Mewtwo) -2.12 pp (weighted -0.10 pp), Celebi Mill -1.25 pp (weighted -0.07 pp). Unweighted mean 83.42% at the start; 83.42% → 83.98% this count.

Weighted events per game: hilda 0.000 → 0.264, evo_from_hilda 0.000 → 0.244, energy_from_hilda 0.000 → 0.264, colorful_whip 5.545 → 5.584, colorful_whip_with_hilda 0.000 → 0.111, colorful_whip_with_hilda_damage 0.000 → 18.312, attack:M Latios-EX:Sonic Ace 0.000 → 0.000. Weighted endings: loss:decked 12.67% → 11.67% (-1.00 pp); loss:empty 6.31% → 6.06% (-0.25 pp); loss:prizes 15.56% → 15.44% (-0.13 pp); loss:turn_hp 0.00% → 0.00% (+0.00 pp); loss:turn_prizes 0.01% → 0.00% (-0.01 pp); win:foe_decked 0.94% → 0.97% (+0.03 pp); win:foe_empty 17.97% → 18.41% (+0.44 pp); win:foe_no_basic 0.05% → 0.06% (+0.01 pp); win:prizes 44.42% → 45.06% (+0.64 pp); win:turn_hp 0.05% → 0.02% (-0.02 pp); win:turn_prizes 2.02% → 2.31% (+0.29 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.111 same-turn Whips per game (164.3 base damage per such Whip); Doll moved the weighted result most (+0.74 pp); the largest ending shift was loss:decked (-1.00 pp).

正向提升 +1.38 pp, gap SE 0.81%, 1.72 combined SE. On this candidate's own loss weights: candidate 66.91% ± 0.57%, undo 65.73% ± 0.57%. 负向提升 -1.18 pp, gap SE 0.80%, -1.47 combined SE; 正向提升 minus 负向提升 +2.56 pp. 悖论提升: no. The played prefix covers 90.16%; held at candidate rates: thorns, d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +1.25 pp (weighted +0.25 pp), Set C Standard 60 (Clefairy / Mewtwo) +2.12 pp (weighted +0.11 pp), Celebi Mill +1.25 pp (weighted +0.08 pp); largest losses: Doll -4.50 pp (weighted -0.70 pp), Kecleon -4.00 pp (weighted -0.64 pp), Mill -2.37 pp (weighted -0.19 pp).

**−Penny**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Put 1 of your Basic Pokémon and all attached cards into your hand.”

On frozen 0-copy loss weights this list is 66.80% ± 0.57%: against start 65.44% ± 0.57%, +1.36 pp, gap SE 0.81%, 1.68 combined SE; against previous 65.44% ± 0.57%, +1.36 pp, gap SE 0.81%, 1.68 combined SE. From start, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.88 pp (weighted +0.55 pp), Kecleon +2.50 pp (weighted +0.42 pp), Mill +2.50 pp (weighted +0.21 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -3.63 pp (weighted -0.16 pp), Worlds 2026 Hedrick Dragapult -2.12 pp (weighted -0.08 pp), Celebi Mill -1.00 pp (weighted -0.05 pp). From previous, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.88 pp (weighted +0.55 pp), Kecleon +2.50 pp (weighted +0.42 pp), Mill +2.50 pp (weighted +0.21 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -3.63 pp (weighted -0.16 pp), Worlds 2026 Hedrick Dragapult -2.12 pp (weighted -0.08 pp), Celebi Mill -1.00 pp (weighted -0.05 pp). Unweighted mean 83.42% at the start; 83.42% → 83.85% this count.

Weighted events per game: hilda 0.000 → 0.288, evo_from_hilda 0.000 → 0.273, energy_from_hilda 0.000 → 0.288, colorful_whip 5.545 → 5.455, colorful_whip_with_hilda 0.000 → 0.113, colorful_whip_with_hilda_damage 0.000 → 20.277, bounce_penny 0.409 → 0.228. Weighted endings: loss:decked 12.67% → 12.11% (-0.56 pp); loss:empty 6.31% → 5.91% (-0.41 pp); loss:prizes 15.56% → 15.17% (-0.39 pp); loss:turn_hp 0.00% → 0.00% (+0.00 pp); loss:turn_prizes 0.01% → 0.01% (-0.00 pp); win:foe_decked 0.94% → 0.87% (-0.07 pp); win:foe_empty 17.97% → 18.60% (+0.63 pp); win:foe_no_basic 0.05% → 0.08% (+0.03 pp); win:prizes 44.42% → 45.34% (+0.92 pp); win:turn_hp 0.05% → 0.00% (-0.05 pp); win:turn_prizes 2.02% → 1.91% (-0.10 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.113 same-turn Whips per game (179.6 base damage per such Whip); Set M Standard 60 (Mew ex / Spiky Energy) moved the weighted result most (+0.55 pp); the largest ending shift was win:prizes (+0.92 pp).

正向提升 +1.36 pp, gap SE 0.81%, 1.68 combined SE. On this candidate's own loss weights: candidate 67.13% ± 0.56%, undo 65.98% ± 0.56%. 负向提升 -1.16 pp, gap SE 0.79%, -1.45 combined SE; 正向提升 minus 负向提升 +2.51 pp. 悖论提升: no. The played prefix covers 90.07%; held at candidate rates: thorns, d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Set C Standard 60 (Clefairy / Mewtwo) +3.63 pp (weighted +0.21 pp), Worlds 2026 Hedrick Dragapult +2.12 pp (weighted +0.10 pp), Celebi Mill +1.00 pp (weighted +0.06 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -2.88 pp (weighted -0.54 pp), Kecleon -2.50 pp (weighted -0.41 pp), Doll -1.25 pp (weighted -0.21 pp).

**−M Sceptile-EX**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Jagged Saber [GrassColorless] 100: You may attach up to 2 Grass Energy cards from your hand to your Benched Pokémon in any way you like. If you attached Energy to a Pokémon in this way, heal all damage from that Pokémon.”

On frozen 0-copy loss weights this list is 66.71% ± 0.57%: against start 65.44% ± 0.57%, +1.27 pp, gap SE 0.81%, 1.57 combined SE; against previous 65.44% ± 0.57%, +1.27 pp, gap SE 0.81%, 1.57 combined SE. From start, largest gains: Kecleon +3.25 pp (weighted +0.54 pp), Doll +1.50 pp (weighted +0.25 pp), Mill +2.62 pp (weighted +0.23 pp); largest losses: Celebi Mill -1.50 pp (weighted -0.08 pp), Worlds 2026 Hedrick Dragapult -1.75 pp (weighted -0.07 pp), Set C Standard 60 (Clefairy / Mewtwo) -0.25 pp (weighted -0.01 pp). From previous, largest gains: Kecleon +3.25 pp (weighted +0.54 pp), Doll +1.50 pp (weighted +0.25 pp), Mill +2.62 pp (weighted +0.23 pp); largest losses: Celebi Mill -1.50 pp (weighted -0.08 pp), Worlds 2026 Hedrick Dragapult -1.75 pp (weighted -0.07 pp), Set C Standard 60 (Clefairy / Mewtwo) -0.25 pp (weighted -0.01 pp). Unweighted mean 83.42% at the start; 83.42% → 83.95% this count.

Weighted events per game: hilda 0.000 → 0.262, evo_from_hilda 0.000 → 0.244, energy_from_hilda 0.000 → 0.262, colorful_whip 5.545 → 5.576, colorful_whip_with_hilda 0.000 → 0.108, colorful_whip_with_hilda_damage 0.000 → 18.361, attack:M Sceptile-EX:Jagged Saber 0.000 → 0.000. Weighted endings: loss:decked 12.67% → 12.12% (-0.54 pp); loss:empty 6.31% → 6.25% (-0.07 pp); loss:prizes 15.56% → 14.89% (-0.67 pp); loss:turn_hp 0.00% → 0.00% (+0.00 pp); loss:turn_prizes 0.01% → 0.02% (+0.01 pp); win:foe_decked 0.94% → 0.92% (-0.02 pp); win:foe_empty 17.97% → 18.15% (+0.18 pp); win:foe_no_basic 0.05% → 0.04% (-0.01 pp); win:prizes 44.42% → 45.68% (+1.26 pp); win:turn_hp 0.05% → 0.00% (-0.05 pp); win:turn_prizes 2.02% → 1.92% (-0.09 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.108 same-turn Whips per game (169.2 base damage per such Whip); Kecleon moved the weighted result most (+0.54 pp); the largest ending shift was win:prizes (+1.26 pp).

正向提升 +1.27 pp, gap SE 0.81%, 1.57 combined SE. On this candidate's own loss weights: candidate 66.81% ± 0.57%, undo 65.67% ± 0.57%. 负向提升 -1.14 pp, gap SE 0.80%, -1.42 combined SE; 正向提升 minus 负向提升 +2.41 pp. 悖论提升: no. The played prefix covers 90.09%; held at candidate rates: thorns, d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Celebi Mill +1.50 pp (weighted +0.09 pp), Worlds 2026 Hedrick Dragapult +1.75 pp (weighted +0.08 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.25 pp (weighted +0.01 pp); largest losses: Kecleon -3.25 pp (weighted -0.53 pp), Doll -1.50 pp (weighted -0.25 pp), Mill -2.62 pp (weighted -0.21 pp).

**−M Tyranitar-EX**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Destroyer King [DarknessDarknessColorlessColorless] 110: This attack does 60 more damage for each damage counter on your opponent's Active Pokémon.”

On frozen 0-copy loss weights this list is 66.70% ± 0.57%: against start 65.44% ± 0.57%, +1.25 pp, gap SE 0.81%, 1.55 combined SE; against previous 65.44% ± 0.57%, +1.25 pp, gap SE 0.81%, 1.55 combined SE. From start, largest gains: Kecleon +3.12 pp (weighted +0.52 pp), Doll +2.50 pp (weighted +0.41 pp), 二森林 +4.13 pp (weighted +0.29 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -2.25 pp (weighted -0.10 pp), Celebi Mill -1.75 pp (weighted -0.10 pp), Mill -0.75 pp (weighted -0.06 pp). From previous, largest gains: Kecleon +3.12 pp (weighted +0.52 pp), Doll +2.50 pp (weighted +0.41 pp), 二森林 +4.13 pp (weighted +0.29 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -2.25 pp (weighted -0.10 pp), Celebi Mill -1.75 pp (weighted -0.10 pp), Mill -0.75 pp (weighted -0.06 pp). Unweighted mean 83.42% at the start; 83.42% → 83.88% this count.

Weighted events per game: hilda 0.000 → 0.278, evo_from_hilda 0.000 → 0.259, energy_from_hilda 0.000 → 0.278, colorful_whip 5.545 → 5.502, colorful_whip_with_hilda 0.000 → 0.113, colorful_whip_with_hilda_damage 0.000 → 18.760, attack:M Tyranitar-EX:Destroyer King 0.000 → 0.000. Weighted endings: loss:decked 12.67% → 12.13% (-0.54 pp); loss:empty 6.31% → 5.94% (-0.37 pp); loss:prizes 15.56% → 15.22% (-0.34 pp); loss:turn_prizes 0.01% → 0.02% (+0.00 pp); win:foe_decked 0.94% → 0.87% (-0.07 pp); win:foe_empty 17.97% → 18.60% (+0.64 pp); win:foe_no_basic 0.05% → 0.06% (+0.01 pp); win:prizes 44.42% → 45.58% (+1.16 pp); win:turn_hp 0.05% → 0.00% (-0.05 pp); win:turn_prizes 2.02% → 1.58% (-0.43 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.113 same-turn Whips per game (166.7 base damage per such Whip); Kecleon moved the weighted result most (+0.52 pp); the largest ending shift was win:prizes (+1.16 pp).

正向提升 +1.25 pp, gap SE 0.81%, 1.55 combined SE. On this candidate's own loss weights: candidate 66.88% ± 0.57%, undo 65.76% ± 0.57%. 负向提升 -1.11 pp, gap SE 0.80%, -1.39 combined SE; 正向提升 minus 负向提升 +2.37 pp. 悖论提升: no. The played prefix covers 92.76%; held at candidate rates: d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Set C Standard 60 (Clefairy / Mewtwo) +2.25 pp (weighted +0.12 pp), Celebi Mill +1.75 pp (weighted +0.11 pp), Mill +0.75 pp (weighted +0.07 pp); largest losses: Kecleon -3.12 pp (weighted -0.50 pp), Doll -2.50 pp (weighted -0.40 pp), 二森林 -4.13 pp (weighted -0.23 pp).

**−Teammates**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “You can play this card only if 1 of your Pokémon was Knocked Out during your opponent's last turn. Search your deck for up to 2 cards and put them into your hand. Shuffle your deck afterward.”

On frozen 0-copy loss weights this list is 66.59% ± 0.57%: against start 65.44% ± 0.57%, +1.15 pp, gap SE 0.81%, 1.43 combined SE; against previous 65.44% ± 0.57%, +1.15 pp, gap SE 0.81%, 1.43 combined SE. From start, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.75 pp (weighted +0.53 pp), Doll +3.12 pp (weighted +0.52 pp), Mill +5.87 pp (weighted +0.50 pp); largest losses: Kecleon -1.25 pp (weighted -0.21 pp), Mega Starmie -3.12 pp (weighted -0.13 pp), Set C Standard 60 (Clefairy / Mewtwo) -1.75 pp (weighted -0.08 pp). From previous, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.75 pp (weighted +0.53 pp), Doll +3.12 pp (weighted +0.52 pp), Mill +5.87 pp (weighted +0.50 pp); largest losses: Kecleon -1.25 pp (weighted -0.21 pp), Mega Starmie -3.12 pp (weighted -0.13 pp), Set C Standard 60 (Clefairy / Mewtwo) -1.75 pp (weighted -0.08 pp). Unweighted mean 83.42% at the start; 83.42% → 83.72% this count.

Weighted events per game: hilda 0.000 → 0.285, evo_from_hilda 0.000 → 0.271, energy_from_hilda 0.000 → 0.285, colorful_whip 5.545 → 5.447, colorful_whip_with_hilda 0.000 → 0.115, colorful_whip_with_hilda_damage 0.000 → 21.036, teammates 0.999 → 0.833. Weighted endings: loss:decked 12.67% → 11.57% (-1.10 pp); loss:empty 6.31% → 6.53% (+0.22 pp); loss:prizes 15.56% → 15.29% (-0.27 pp); loss:turn_hp 0.00% → 0.01% (+0.01 pp); loss:turn_prizes 0.01% → 0.00% (-0.01 pp); win:foe_decked 0.94% → 0.86% (-0.08 pp); win:foe_empty 17.97% → 18.97% (+1.00 pp); win:foe_no_basic 0.05% → 0.05% (+0.00 pp); win:prizes 44.42% → 44.76% (+0.34 pp); win:turn_hp 0.05% → 0.00% (-0.04 pp); win:turn_prizes 2.02% → 1.95% (-0.07 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.115 same-turn Whips per game (182.9 base damage per such Whip); Set M Standard 60 (Mew ex / Spiky Energy) moved the weighted result most (+0.53 pp); the largest ending shift was loss:decked (-1.10 pp).

正向提升 +1.15 pp, gap SE 0.81%, 1.43 combined SE. On this candidate's own loss weights: candidate 66.93% ± 0.56%, undo 65.99% ± 0.56%. 负向提升 -0.94 pp, gap SE 0.79%, -1.18 combined SE; 正向提升 minus 负向提升 +2.09 pp. 悖论提升: no. The played prefix covers 92.84%; held at candidate rates: d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Kecleon +1.25 pp (weighted +0.22 pp), Mega Starmie +3.12 pp (weighted +0.16 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.75 pp (weighted +0.09 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -2.75 pp (weighted -0.51 pp), Doll -3.12 pp (weighted -0.49 pp), Mill -5.87 pp (weighted -0.40 pp).

**−Prism Energy**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “As long as this card is attached to a Pokémon, it provides {C} Energy. If this card is attached to a Basic Pokémon, this card provides every type of Energy but provides only 1 Energy at a time.”

On frozen 0-copy loss weights this list is 66.54% ± 0.57%: against start 65.44% ± 0.57%, +1.10 pp, gap SE 0.81%, 1.36 combined SE; against previous 65.44% ± 0.57%, +1.10 pp, gap SE 0.81%, 1.36 combined SE. From start, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +6.75 pp (weighted +1.29 pp), Mill +1.62 pp (weighted +0.14 pp), Doll +0.38 pp (weighted +0.06 pp); largest losses: 二森林 -3.63 pp (weighted -0.25 pp), Chris Brewer Lucario Hariyama -2.75 pp (weighted -0.11 pp), Kecleon -0.62 pp (weighted -0.10 pp). From previous, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +6.75 pp (weighted +1.29 pp), Mill +1.62 pp (weighted +0.14 pp), Doll +0.38 pp (weighted +0.06 pp); largest losses: 二森林 -3.63 pp (weighted -0.25 pp), Chris Brewer Lucario Hariyama -2.75 pp (weighted -0.11 pp), Kecleon -0.62 pp (weighted -0.10 pp). Unweighted mean 83.42% at the start; 83.42% → 83.64% this count.

Weighted events per game: hilda 0.000 → 0.277, evo_from_hilda 0.000 → 0.262, energy_from_hilda 0.000 → 0.277, colorful_whip 5.545 → 5.490, colorful_whip_with_hilda 0.000 → 0.114, colorful_whip_with_hilda_damage 0.000 → 19.769. No separate printed-effect counter for Prism Energy. Weighted endings: loss:decked 12.67% → 12.68% (+0.01 pp); loss:empty 6.31% → 6.28% (-0.04 pp); loss:prizes 15.56% → 14.49% (-1.07 pp); loss:turn_prizes 0.01% → 0.00% (-0.01 pp); win:foe_decked 0.94% → 0.82% (-0.12 pp); win:foe_empty 17.97% → 17.82% (-0.15 pp); win:foe_no_basic 0.05% → 0.07% (+0.02 pp); win:prizes 44.42% → 45.91% (+1.49 pp); win:turn_hp 0.05% → 0.05% (+0.00 pp); win:turn_prizes 2.02% → 1.87% (-0.15 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.114 same-turn Whips per game (172.8 base damage per such Whip); Set M Standard 60 (Mew ex / Spiky Energy) moved the weighted result most (+1.29 pp); the largest ending shift was win:prizes (+1.49 pp).

正向提升 +1.10 pp, gap SE 0.81%, 1.36 combined SE. On this candidate's own loss weights: candidate 66.96% ± 0.56%, undo 66.15% ± 0.56%. 负向提升 -0.81 pp, gap SE 0.79%, -1.02 combined SE; 正向提升 minus 负向提升 +1.91 pp. 悖论提升: no. The played prefix covers 90.20%; held at candidate rates: thorns, d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: 二森林 +3.63 pp (weighted +0.30 pp), Chris Brewer Lucario Hariyama +2.75 pp (weighted +0.13 pp), Kecleon +0.62 pp (weighted +0.11 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.75 pp (weighted -1.15 pp), Mill -1.62 pp (weighted -0.13 pp), Doll -0.38 pp (weighted -0.06 pp).

**−Nest Ball**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Search your deck for a Basic Pokémon and put it onto your Bench. Then, shuffle your deck.”

On frozen 0-copy loss weights this list is 66.29% ± 0.58%: against start 65.44% ± 0.57%, +0.85 pp, gap SE 0.81%, 1.05 combined SE; against previous 65.44% ± 0.57%, +0.85 pp, gap SE 0.81%, 1.05 combined SE. From start, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.75 pp (weighted +0.72 pp), Doll +2.88 pp (weighted +0.47 pp), Kecleon +1.75 pp (weighted +0.29 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -4.75 pp (weighted -0.21 pp), Celebi Mill -3.63 pp (weighted -0.20 pp), Chris Brewer Lucario Hariyama -3.75 pp (weighted -0.14 pp). From previous, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.75 pp (weighted +0.72 pp), Doll +2.88 pp (weighted +0.47 pp), Kecleon +1.75 pp (weighted +0.29 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -4.75 pp (weighted -0.21 pp), Celebi Mill -3.63 pp (weighted -0.20 pp), Chris Brewer Lucario Hariyama -3.75 pp (weighted -0.14 pp). Unweighted mean 83.42% at the start; 83.42% → 83.09% this count.

Weighted events per game: hilda 0.000 → 0.281, evo_from_hilda 0.000 → 0.265, energy_from_hilda 0.000 → 0.281, colorful_whip 5.545 → 5.380, colorful_whip_with_hilda 0.000 → 0.122, colorful_whip_with_hilda_damage 0.000 → 21.674, nest_ball 1.153 → 0.871. Weighted endings: loss:decked 12.67% → 12.32% (-0.35 pp); loss:empty 6.31% → 6.04% (-0.28 pp); loss:prizes 15.56% → 15.34% (-0.22 pp); loss:turn_hp 0.00% → 0.00% (+0.00 pp); loss:turn_prizes 0.01% → 0.00% (-0.01 pp); win:foe_decked 0.94% → 0.86% (-0.09 pp); win:foe_empty 17.97% → 18.55% (+0.58 pp); win:foe_no_basic 0.05% → 0.06% (+0.02 pp); win:prizes 44.42% → 44.74% (+0.32 pp); win:turn_hp 0.05% → 0.08% (+0.04 pp); win:turn_prizes 2.02% → 1.99% (-0.02 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.122 same-turn Whips per game (177.1 base damage per such Whip); Set M Standard 60 (Mew ex / Spiky Energy) moved the weighted result most (+0.72 pp); the largest ending shift was win:foe_empty (+0.58 pp).

正向提升 +0.85 pp, gap SE 0.81%, 1.05 combined SE. On this candidate's own loss weights: candidate 67.50% ± 0.55%, undo 66.99% ± 0.54%. 负向提升 -0.52 pp, gap SE 0.77%, -0.68 combined SE; 正向提升 minus 负向提升 +1.37 pp. 悖论提升: no. The played prefix covers 90.31%; held at candidate rates: thorns, d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Set C Standard 60 (Clefairy / Mewtwo) +4.75 pp (weighted +0.28 pp), Celebi Mill +3.63 pp (weighted +0.24 pp), Chris Brewer Lucario Hariyama +3.75 pp (weighted +0.19 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -3.75 pp (weighted -0.66 pp), Doll -2.88 pp (weighted -0.44 pp), Kecleon -1.75 pp (weighted -0.28 pp).

**−Latias ex**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Skyliner: Your Basic Pokémon in play have no Retreat Cost. Eon Blade [PsychicPsychicColorless] 200: During your next turn, this Pokémon can't attack.”

On frozen 0-copy loss weights this list is 64.25% ± 0.58%: against start 65.44% ± 0.57%, -1.19 pp, gap SE 0.81%, -1.47 combined SE; against previous 65.44% ± 0.57%, -1.19 pp, gap SE 0.81%, -1.47 combined SE. From start, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.25 pp (weighted +0.62 pp), Mill +2.25 pp (weighted +0.19 pp), Iron Thorns +1.12 pp (weighted +0.04 pp); largest losses: Kecleon -5.25 pp (weighted -0.88 pp), 二森林 -7.12 pp (weighted -0.49 pp), Celebi Mill -5.00 pp (weighted -0.27 pp). From previous, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.25 pp (weighted +0.62 pp), Mill +2.25 pp (weighted +0.19 pp), Iron Thorns +1.12 pp (weighted +0.04 pp); largest losses: Kecleon -5.25 pp (weighted -0.88 pp), 二森林 -7.12 pp (weighted -0.49 pp), Celebi Mill -5.00 pp (weighted -0.27 pp). Unweighted mean 83.42% at the start; 83.42% → 82.42% this count.

Weighted events per game: hilda 0.000 → 0.272, evo_from_hilda 0.000 → 0.258, energy_from_hilda 0.000 → 0.272, colorful_whip 5.545 → 5.374, colorful_whip_with_hilda 0.000 → 0.097, colorful_whip_with_hilda_damage 0.000 → 17.450, skyliner_retreat 0.901 → 0.228. Weighted endings: loss:decked 12.67% → 13.34% (+0.67 pp); loss:empty 6.31% → 6.82% (+0.51 pp); loss:prizes 15.56% → 15.57% (+0.01 pp); loss:turn_hp 0.00% → 0.01% (+0.01 pp); loss:turn_prizes 0.01% → 0.01% (-0.01 pp); win:foe_decked 0.94% → 0.90% (-0.04 pp); win:foe_empty 17.97% → 17.36% (-0.61 pp); win:foe_no_basic 0.05% → 0.06% (+0.01 pp); win:prizes 44.42% → 44.09% (-0.33 pp); win:turn_hp 0.05% → 0.02% (-0.02 pp); win:turn_prizes 2.02% → 1.81% (-0.20 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.097 same-turn Whips per game (180.8 base damage per such Whip); Kecleon moved the weighted result most (-0.88 pp); the largest ending shift was loss:decked (+0.67 pp).

正向提升 -1.19 pp, gap SE 0.81%, -1.47 combined SE. On this candidate's own loss weights: candidate 64.75% ± 0.56%, undo 66.33% ± 0.56%. 负向提升 +1.58 pp, gap SE 0.79%, 2.00 combined SE; 正向提升 minus 负向提升 -2.77 pp. 悖论提升: no. The played prefix covers 90.68%; held at candidate rates: thorns, d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Kecleon +5.25 pp (weighted +0.92 pp), 二森林 +7.12 pp (weighted +0.62 pp), Celebi Mill +5.00 pp (weighted +0.34 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -3.25 pp (weighted -0.55 pp), Mill -2.25 pp (weighted -0.17 pp).

**−M Gardevoir-EX**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Despair Ray [FairyColorless] 110: Discard as many of your Benched Pokémon as you like. This attack does 10 more damage for each Benched Pokémon you discarded in this way.”

On frozen 0-copy loss weights this list is 64.04% ± 0.57%: against start 65.44% ± 0.57%, -1.41 pp, gap SE 0.81%, -1.75 combined SE; against previous 65.44% ± 0.57%, -1.41 pp, gap SE 0.81%, -1.75 combined SE. From start, largest gains: Doll +2.38 pp (weighted +0.39 pp), 二森林 +1.38 pp (weighted +0.10 pp), Mill +0.50 pp (weighted +0.04 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.75 pp (weighted -1.29 pp), Set C Standard 60 (Clefairy / Mewtwo) -4.87 pp (weighted -0.22 pp), Mega Starmie -2.87 pp (weighted -0.12 pp). From previous, largest gains: Doll +2.38 pp (weighted +0.39 pp), 二森林 +1.38 pp (weighted +0.10 pp), Mill +0.50 pp (weighted +0.04 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.75 pp (weighted -1.29 pp), Set C Standard 60 (Clefairy / Mewtwo) -4.87 pp (weighted -0.22 pp), Mega Starmie -2.87 pp (weighted -0.12 pp). Unweighted mean 83.42% at the start; 83.42% → 82.44% this count.

Weighted events per game: hilda 0.000 → 0.275, evo_from_hilda 0.000 → 0.257, energy_from_hilda 0.000 → 0.275, colorful_whip 5.545 → 5.721, colorful_whip_with_hilda 0.000 → 0.108, colorful_whip_with_hilda_damage 0.000 → 15.594, attack:M Gardevoir-EX:Despair Ray 0.000 → 0.000. Weighted endings: loss:decked 12.67% → 12.26% (-0.41 pp); loss:empty 6.31% → 6.40% (+0.09 pp); loss:prizes 15.56% → 17.30% (+1.73 pp); loss:turn_prizes 0.01% → 0.01% (-0.00 pp); win:foe_decked 0.94% → 0.90% (-0.05 pp); win:foe_empty 17.97% → 17.46% (-0.51 pp); win:foe_no_basic 0.05% → 0.04% (-0.00 pp); win:prizes 44.42% → 43.67% (-0.76 pp); win:turn_hp 0.05% → 0.04% (-0.00 pp); win:turn_prizes 2.02% → 1.93% (-0.08 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.108 same-turn Whips per game (144.3 base damage per such Whip); Set M Standard 60 (Mew ex / Spiky Energy) moved the weighted result most (-1.29 pp); the largest ending shift was loss:prizes (+1.73 pp).

正向提升 -1.41 pp, gap SE 0.81%, -1.75 combined SE. On this candidate's own loss weights: candidate 64.40% ± 0.56%, undo 66.05% ± 0.56%. 负向提升 +1.65 pp, gap SE 0.79%, 2.09 combined SE; 正向提升 minus 负向提升 -3.06 pp. 悖论提升: no. The played prefix covers 93.36%; held at candidate rates: d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +6.75 pp (weighted +1.36 pp), Set C Standard 60 (Clefairy / Mewtwo) +4.87 pp (weighted +0.28 pp), Mega Starmie +2.87 pp (weighted +0.14 pp); largest losses: Doll -2.38 pp (weighted -0.35 pp), 二森林 -1.38 pp (weighted -0.08 pp), Mill -0.50 pp (weighted -0.04 pp).

**−Night Stretcher**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Put a Pokémon or a Basic Energy card from your discard pile into your hand.”

On frozen 0-copy loss weights this list is 63.61% ± 0.57%: against start 65.44% ± 0.57%, -1.84 pp, gap SE 0.81%, -2.27 combined SE; against previous 65.44% ± 0.57%, -1.84 pp, gap SE 0.81%, -2.27 combined SE. From start, largest gains: Iron Thorns +1.62 pp (weighted +0.05 pp), 二森林 +0.38 pp (weighted +0.03 pp); largest losses: Kecleon -4.88 pp (weighted -0.82 pp), Set C Standard 60 (Clefairy / Mewtwo) -6.25 pp (weighted -0.28 pp), Celebi Mill -4.25 pp (weighted -0.23 pp). From previous, largest gains: Iron Thorns +1.62 pp (weighted +0.05 pp), 二森林 +0.38 pp (weighted +0.03 pp); largest losses: Kecleon -4.88 pp (weighted -0.82 pp), Set C Standard 60 (Clefairy / Mewtwo) -6.25 pp (weighted -0.28 pp), Celebi Mill -4.25 pp (weighted -0.23 pp). Unweighted mean 83.42% at the start; 83.42% → 82.15% this count.

Weighted events per game: hilda 0.000 → 0.271, evo_from_hilda 0.000 → 0.259, energy_from_hilda 0.000 → 0.271, colorful_whip 5.545 → 5.362, colorful_whip_with_hilda 0.000 → 0.109, colorful_whip_with_hilda_damage 0.000 → 19.468, night_stretcher 0.523 → 0.024. Weighted endings: loss:decked 12.67% → 12.99% (+0.32 pp); loss:empty 6.31% → 7.18% (+0.87 pp); loss:prizes 15.56% → 16.20% (+0.64 pp); loss:turn_prizes 0.01% → 0.02% (+0.00 pp); win:foe_decked 0.94% → 0.72% (-0.22 pp); win:foe_empty 17.97% → 18.55% (+0.58 pp); win:foe_no_basic 0.05% → 0.07% (+0.02 pp); win:prizes 44.42% → 42.73% (-1.69 pp); win:turn_hp 0.05% → 0.02% (-0.03 pp); win:turn_prizes 2.02% → 1.52% (-0.50 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.109 same-turn Whips per game (178.7 base damage per such Whip); Kecleon moved the weighted result most (-0.82 pp); the largest ending shift was win:prizes (-1.69 pp).

正向提升 -1.84 pp, gap SE 0.81%, -2.27 combined SE. On this candidate's own loss weights: candidate 64.15% ± 0.56%, undo 66.25% ± 0.56%. 负向提升 +2.10 pp, gap SE 0.79%, 2.67 combined SE; 正向提升 minus 负向提升 -3.94 pp. 悖论提升: no. The played prefix covers 90.98%; held at candidate rates: thorns, d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Kecleon +4.88 pp (weighted +0.83 pp), Set C Standard 60 (Clefairy / Mewtwo) +6.25 pp (weighted +0.38 pp), Celebi Mill +4.25 pp (weighted +0.27 pp); largest losses: 二森林 -0.38 pp (weighted -0.02 pp).

**−Kecleon**. In: “Search your deck for an Evolution Pokémon and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.” Out: “Colorful Whip [ColorlessColorless] 30: Reveal any number of Pokémon from your hand, and this attack does 30 damage for each different type of Pokémon you revealed in this way.”

On frozen 0-copy loss weights this list is 63.29% ± 0.57%: against start 65.44% ± 0.57%, -2.16 pp, gap SE 0.81%, -2.66 combined SE; against previous 65.44% ± 0.57%, -2.16 pp, gap SE 0.81%, -2.66 combined SE. From start, largest gains: Mill +0.38 pp (weighted +0.03 pp); largest losses: Kecleon -3.00 pp (weighted -0.50 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.12 pp (weighted -0.41 pp), Doll -1.50 pp (weighted -0.25 pp). From previous, largest gains: Mill +0.38 pp (weighted +0.03 pp); largest losses: Kecleon -3.00 pp (weighted -0.50 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.12 pp (weighted -0.41 pp), Doll -1.50 pp (weighted -0.25 pp). Unweighted mean 83.42% at the start; 83.42% → 81.81% this count.

Weighted events per game: hilda 0.000 → 0.279, evo_from_hilda 0.000 → 0.265, energy_from_hilda 0.000 → 0.279, colorful_whip 5.545 → 5.362, colorful_whip_with_hilda 0.000 → 0.113, colorful_whip_with_hilda_damage 0.000 → 20.343. Weighted endings: loss:decked 12.67% → 13.18% (+0.51 pp); loss:empty 6.31% → 6.69% (+0.37 pp); loss:prizes 15.56% → 16.83% (+1.27 pp); loss:turn_hp 0.00% → 0.00% (+0.00 pp); loss:turn_prizes 0.01% → 0.01% (0.00 pp); win:foe_decked 0.94% → 0.84% (-0.10 pp); win:foe_empty 17.97% → 17.12% (-0.85 pp); win:foe_no_basic 0.05% → 0.04% (-0.01 pp); win:prizes 44.42% → 43.43% (-0.99 pp); win:turn_hp 0.05% → 0.09% (+0.04 pp); win:turn_prizes 2.02% → 1.77% (-0.24 pp).

Hilda can find Energy and an Evolution in one play: both fetched cards were used by 0.113 same-turn Whips per game (179.9 base damage per such Whip); Kecleon moved the weighted result most (-0.50 pp); the largest ending shift was loss:prizes (+1.27 pp).

正向提升 -2.16 pp, gap SE 0.81%, -2.66 combined SE. On this candidate's own loss weights: candidate 64.28% ± 0.55%, undo 66.50% ± 0.55%. 负向提升 +2.22 pp, gap SE 0.78%, 2.86 combined SE; 正向提升 minus 负向提升 -4.38 pp. 悖论提升: no. The played prefix covers 90.23%; held at candidate rates: thorns, d60, t60, g, t-unl, s60, h, g30. Reverse largest gains: Kecleon +3.00 pp (weighted +0.49 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.12 pp (weighted +0.38 pp), Chris Brewer Lucario Hariyama +5.25 pp (weighted +0.27 pp); largest losses: Mill -0.38 pp (weighted -0.03 pp).

## Kept list by foe

| Foe | A | B | Mean | Δ start |
| --- | ---: | ---: | ---: | ---: |
| Set M Standard 60 (Mew ex / Spiky Energy) | 44.25% | 46.75% | 45.50% | +2.50 pp |
| Kecleon | 50.75% | 51.00% | 50.88% | +0.88 pp |
| Doll | 60.50% | 54.75% | 57.63% | +6.88 pp |
| Mill | 76.50% | 78.75% | 77.62% | +3.25 pp |
| 二森林 | 79.75% | 80.50% | 80.12% | +0.75 pp |
| Celebi Mill | 84.75% | 86.00% | 85.38% | +1.62 pp |
| Set C Standard 60 (Clefairy / Mewtwo) | 83.25% | 84.50% | 83.88% | -2.75 pp |
| Mega Starmie | 85.50% | 85.50% | 85.50% | -2.25 pp |
| Worlds 2026 Hedrick Dragapult | 87.00% | 83.75% | 85.38% | -2.75 pp |
| Chris Brewer Lucario Hariyama | 86.50% | 85.50% | 86.00% | -2.50 pp |
| Iron Thorns | 89.75% | 93.75% | 91.75% | +1.37 pp |
| Set D Standard 60 (Charm Ogerpon) (parked) | 93.25% | 94.50% | 93.88% | 0.00 pp |
| Set T Standard 60 (Dragapult ex) (parked) | 94.25% | 94.75% | 94.50% | 0.00 pp |
| Carpet Set G (Clefairy / Ledian 60) (parked) | 95.25% | 96.50% | 95.88% | 0.00 pp |
| Unlimited Dragapult (Pidgeot / Rotom V) (parked) | 97.00% | 97.50% | 97.25% | 0.00 pp |
| Set S Standard 60 (Floragato hunter) (parked) | 98.75% | 97.75% | 98.25% | 0.00 pp |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) (parked) | 99.50% | 99.50% | 99.50% | 0.00 pp |
| Unlimited 60 (Ambipom Hand Fling) (parked) | 100.00% | 99.50% | 99.75% | 0.00 pp |
