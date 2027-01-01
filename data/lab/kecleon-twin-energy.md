# Kecleon Twin Energy

One step removes one copy and appends one Twin Energy. First replace every Counter Energy, one measured swap at a time; then try every other name as the cut for the fourth Twin. The script records the sample, never edits the lock, and the mirror is the locked 60.

**Final lock (after the experiment):** The user chose to keep M Tyranitar-EX and cut Fire Energy for the fourth Twin. That row measured 68.44% weighted (+4.38 pp versus the old lock; +1.06 pp versus three Twin). The path and decision below still show the greedy result. Reproduce the historical sample with the runner on [the pre-lock implementation revision](https://github.com/YueZhaoDreams/PokemonSimulator/commit/4472c5560ba581e08d01472d3a3b104c220c9cd2), which has the original starting list and mirror.

[Printed Rebel Clash 174](https://www.pokemon.com/us/pokemon-tcg/pokemon-cards/series/swsh2/174/): “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.”
Counter Energy: “This card provides Colorless Energy. If you have more Prize cards remaining than your opponent, and if this card is attached to a Pokémon that isn't a Pokémon-GX or Pokémon-EX, this card provides every type of Energy but provides only 2 Energy at a time.”
The same engine and pilot apply to every count. Double Colorless precedes Twin for Colorful Whip; both may pay two retreat units on Kecleon and are discarded as one card.

- Reviewed implementation: [Twin Energy rules and pilot](https://github.com/YueZhaoDreams/PokemonSimulator/pull/235).
- Seed `20261231`; 400 games per seat, both seats, Standard 60. Each seat cell starts with its own `random.Random(SEED)`; the streams can diverge after choices use different numbers of draws.
- 0-copy field: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- Active (92.85% of 0-copy weight): m60, doll, kecleon, mill, celebi, two-forest, c60, t-meta, l60, starmie, thorns
- Parked: t60, g, d60, t-unl, s60, h, g30. Both rates stay at 0-copy: no later games.
- Archived, no row: a (Carpet Set A (Dondozo / Staraptor)), b (Carpet Set B (Walrein / Pikachu shock)), c (Set C (Clefairy / Mewtwo)), d (Set D (Charm Ogerpon)), e (Carpet Set E (Walrein / Iris)), f (Carpet Set F (Staraptor / Gengar)), s (Set S (Floragato hunter)), spare (Spare Cards)
- Other exclusions: t (30 cards)
- Elapsed this invocation: 4048.1s; complete: True.
- Counters without seat keys (including Colorful Whip) count both players when both use that event. Tutor events for the Energy cards are from the subject's seat. Parked statistics also hold constant.

## Baseline and weights

Unrounded weights are normalized `max(1e-6, 1 - win rate at 0 copies)` and frozen after this pass. Unweighted mean 81.16%; worst Set M Standard 60 (Mew ex / Spiky Energy) 37.38%.

| Foe | Cards | A | B | Mean | Weight | Status |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| m60: Set M Standard 60 (Mew ex / Spiky Energy) | 60 | 38.50% | 36.25% | 37.38% | 18.47% | active |
| doll: Doll | 60 | 50.50% | 48.25% | 49.38% | 14.93% | active |
| kecleon: Kecleon | 60 | 51.75% | 48.25% | 50.00% | 14.74% | active |
| mill: Mill | 60 | 73.75% | 69.75% | 71.75% | 8.33% | active |
| celebi: Celebi Mill | 60 | 75.50% | 79.50% | 77.50% | 6.63% | active |
| two-forest: 二森林 | 60 | 82.00% | 75.75% | 78.88% | 6.23% | active |
| c60: Set C Standard 60 (Clefairy / Mewtwo) | 60 | 79.50% | 80.00% | 79.75% | 5.97% | active |
| t-meta: Worlds 2026 Hedrick Dragapult | 60 | 81.25% | 83.00% | 82.12% | 5.27% | active |
| l60: Chris Brewer Lucario Hariyama | 60 | 84.25% | 85.00% | 84.62% | 4.53% | active |
| starmie: Mega Starmie | 60 | 87.25% | 82.25% | 84.75% | 4.50% | active |
| thorns: Iron Thorns | 60 | 88.75% | 89.25% | 89.00% | 3.24% | active |
| t60: Set T Standard 60 (Dragapult ex) | 60 | 90.75% | 93.50% | 92.12% | 2.32% | parked |
| g: Carpet Set G (Clefairy / Ledian 60) | 60 | 95.00% | 92.25% | 93.62% | 1.88% | parked |
| d60: Set D Standard 60 (Charm Ogerpon) | 60 | 96.25% | 95.25% | 95.75% | 1.25% | parked |
| t-unl: Unlimited Dragapult (Pidgeot / Rotom V) | 60 | 96.50% | 97.75% | 97.12% | 0.85% | parked |
| s60: Set S Standard 60 (Floragato hunter) | 60 | 97.75% | 98.25% | 98.00% | 0.59% | parked |
| h: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 60 | 99.50% | 99.25% | 99.38% | 0.18% | parked |
| g30: Unlimited 60 (Ambipom Hand Fling) | 60 | 99.75% | 99.75% | 99.75% | 0.07% | parked |

## Path

| Count | Cut | Weighted ± SE | Mean | Worst | Δ start | Δ previous (正向提升) | 负向提升 | 悖论提升 | Whip | Twin searches |
| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| 0 | — | 64.06% ± 0.54% | 81.16% | m60 37.38% | — | — | — | — | 5.96 | 0.00 |
| 1 | Counter Energy | 65.04% ± 0.54% | 81.60% | m60 39.00% | +0.98 pp | +0.98 pp | -0.79 pp | no | 5.95 | 0.10 |
| 2 | Counter Energy | 66.29% ± 0.54% | 82.17% | m60 41.25% | +2.24 pp | +1.26 pp | -1.20 pp | no | 5.93 | 0.13 |
| 3 | Counter Energy | 67.38% ± 0.54% | 82.78% | m60 43.62% | +3.32 pp | +1.09 pp | -1.07 pp | no | 5.89 | 0.14 |
| 4 | M Tyranitar-EX | 69.73% ± 0.54% | 83.85% | m60 46.25% | +5.67 pp | +2.35 pp | -2.27 pp | no | 6.11 | 0.15 |

## Decision

4 Twin Energy, 0 Counter Energy, 69.73% ± 0.54% versus locked 64.06% ± 0.54%. Kept −M Tyranitar-EX: first non-paradox cut in the weighted order. The greedy cut was selected on this seed, so its score can sit high. The three forced replacements are setup, not eligible greedy alternatives.

Against the start: +5.67 pp, gap SE 0.76%, 7.44 combined SE. 正向提升 +2.35 pp, gap SE 0.76%, 3.08 combined SE. On this candidate's own loss weights: candidate 70.09% ± 0.53%, undo 67.81% ± 0.53%. 负向提升 -2.27 pp, gap SE 0.75%, -3.04 combined SE; 正向提升 minus 负向提升 +4.62 pp. 悖论提升: no. The played prefix covers 91.66%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Mega Starmie +1.62 pp (weighted +0.08 pp), Iron Thorns +0.50 pp (weighted +0.02 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.25 pp (weighted +0.01 pp); largest losses: Doll -4.13 pp (weighted -0.63 pp), Kecleon -4.87 pp (weighted -0.62 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.62 pp (weighted -0.49 pp).

Counts:
- Arven ×4
- Boss's Orders ×1
- Colress's Tenacity ×1
- Double Colorless Energy ×4
- Dual Ball ×4
- Fezandipiti ex ×2
- Fire Energy ×1
- Hoopa-EX ×2
- Jirachi-EX ×1
- Kecleon ×4
- Latias ex ×1
- Luxury Ball ×1
- M Gardevoir-EX ×1
- M Latios-EX ×1
- M Manectric-EX ×1
- M Sceptile-EX ×1
- M Steelix-EX ×1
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

## Count 1

Mandatory one-for-one Counter Energy replacement.

| Count | Cut | Weighted ± SE | Mean | Worst | Δ start | Δ previous (正向提升) | 负向提升 | 悖论提升 | Whip | Twin searches |
| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| 1 | Counter Energy | 65.04% ± 0.54% | 81.60% | m60 39.00% | +0.98 pp | +0.98 pp | -0.79 pp | no | 5.95 | 0.10 |

**−Counter Energy**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “This card provides Colorless Energy. If you have more Prize cards remaining than your opponent, and if this card is attached to a Pokémon that isn't a Pokémon-GX or Pokémon-EX, this card provides every type of Energy but provides only 2 Energy at a time.”

On frozen 0-copy loss weights, this list is 65.04% ± 0.54%: against start 64.06% ± 0.54%, +0.98 pp, gap SE 0.77%, 1.28 combined SE; against previous 64.06% ± 0.54%, +0.98 pp, gap SE 0.77%, 1.28 combined SE. From the start, largest gains: Kecleon +3.50 pp (weighted +0.52 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.62 pp (weighted +0.30 pp), Set C Standard 60 (Clefairy / Mewtwo) +4.00 pp (weighted +0.24 pp); largest losses: 二森林 -3.75 pp (weighted -0.23 pp), Celebi Mill -2.50 pp (weighted -0.17 pp), Iron Thorns -1.75 pp (weighted -0.06 pp). From the previous count, largest gains: Kecleon +3.50 pp (weighted +0.52 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.62 pp (weighted +0.30 pp), Set C Standard 60 (Clefairy / Mewtwo) +4.00 pp (weighted +0.24 pp); largest losses: 二森林 -3.75 pp (weighted -0.23 pp), Celebi Mill -2.50 pp (weighted -0.17 pp), Iron Thorns -1.75 pp (weighted -0.06 pp). Unweighted mean 81.16% → 81.60%.

Weighted events per game: colorful_whip: 5.96 → 5.95, twin_colress: 0.00 → 0.00, twin_teammates: 0.00 → 0.10, counter_colress: 0.00 → 0.00, counter_teammates: 0.14 → 0.08. No direct Twin provision counter. No separate printed-effect counter for Counter Energy. Weighted endings: loss:decked 12.75% → 13.09% (+0.34 pp); loss:empty 5.62% → 5.76% (+0.14 pp); loss:prizes 17.53% → 16.05% (-1.48 pp); loss:turn_hp 0.01% → 0.01% (0.00 pp); loss:turn_prizes 0.02% → 0.05% (+0.03 pp); tie:tie 0.01% → 0.00% (-0.01 pp); win:foe_decked 1.34% → 1.33% (-0.01 pp); win:foe_empty 15.34% → 15.97% (+0.63 pp); win:foe_no_basic 0.03% → 0.04% (+0.02 pp); win:prizes 45.08% → 45.73% (+0.65 pp); win:turn_hp 0.11% → 0.08% (-0.03 pp); win:turn_prizes 2.16% → 1.88% (-0.28 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count fell; the largest absolute foe contribution came from Kecleon, and the largest end-reason shift was loss:prizes (-1.48 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 +0.98 pp, gap SE 0.77%, 1.28 combined SE. On this candidate's own loss weights: candidate 64.98% ± 0.54%, undo 64.19% ± 0.54%. 负向提升 -0.79 pp, gap SE 0.76%, -1.03 combined SE; 正向提升 minus 负向提升 +1.76 pp. 悖论提升: no. The played prefix covers 92.68%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: 二森林 +3.75 pp (weighted +0.28 pp), Celebi Mill +2.50 pp (weighted +0.19 pp), Iron Thorns +1.75 pp (weighted +0.07 pp); largest losses: Kecleon -3.50 pp (weighted -0.49 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.62 pp (weighted -0.30 pp), Set C Standard 60 (Clefairy / Mewtwo) -4.00 pp (weighted -0.20 pp).

## Count 2

Mandatory one-for-one Counter Energy replacement.

| Count | Cut | Weighted ± SE | Mean | Worst | Δ start | Δ previous (正向提升) | 负向提升 | 悖论提升 | Whip | Twin searches |
| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| 2 | Counter Energy | 66.29% ± 0.54% | 82.17% | m60 41.25% | +2.24 pp | +1.26 pp | -1.20 pp | no | 5.93 | 0.13 |

Count 2 gained +2.24 pp over the start, versus +0.98 pp at count 1. The highest signed contribution relative to the start was Kecleon +0.52 pp before and Kecleon +0.94 pp now. The additional move had largest gains: Kecleon +2.87 pp (weighted +0.42 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.25 pp (weighted +0.42 pp), Celebi Mill +3.50 pp (weighted +0.23 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -1.50 pp (weighted -0.09 pp), 二森林 -1.37 pp (weighted -0.09 pp), Chris Brewer Lucario Hariyama -0.13 pp (weighted -0.01 pp).

**−Counter Energy**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “This card provides Colorless Energy. If you have more Prize cards remaining than your opponent, and if this card is attached to a Pokémon that isn't a Pokémon-GX or Pokémon-EX, this card provides every type of Energy but provides only 2 Energy at a time.”

On frozen 0-copy loss weights, this list is 66.29% ± 0.54%: against start 64.06% ± 0.54%, +2.24 pp, gap SE 0.77%, 2.92 combined SE; against previous 65.04% ± 0.54%, +1.26 pp, gap SE 0.77%, 1.64 combined SE. From the start, largest gains: Kecleon +6.37 pp (weighted +0.94 pp), Set M Standard 60 (Mew ex / Spiky Energy) +3.87 pp (weighted +0.72 pp), Doll +1.87 pp (weighted +0.28 pp); largest losses: 二森林 -5.12 pp (weighted -0.32 pp), Iron Thorns -0.62 pp (weighted -0.02 pp). From the previous count, largest gains: Kecleon +2.87 pp (weighted +0.42 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.25 pp (weighted +0.42 pp), Celebi Mill +3.50 pp (weighted +0.23 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -1.50 pp (weighted -0.09 pp), 二森林 -1.37 pp (weighted -0.09 pp), Chris Brewer Lucario Hariyama -0.13 pp (weighted -0.01 pp). Unweighted mean 81.60% → 82.17%.

Weighted events per game: colorful_whip: 5.95 → 5.93, twin_colress: 0.00 → 0.00, twin_teammates: 0.10 → 0.13, counter_colress: 0.00 → 0.00, counter_teammates: 0.08 → 0.05. No direct Twin provision counter. No separate printed-effect counter for Counter Energy. Weighted endings: loss:decked 13.09% → 12.66% (-0.43 pp); loss:empty 5.76% → 5.40% (-0.36 pp); loss:prizes 16.05% → 15.62% (-0.43 pp); loss:turn_hp 0.01% → 0.00% (-0.01 pp); loss:turn_prizes 0.05% → 0.03% (-0.03 pp); win:foe_decked 1.33% → 1.23% (-0.10 pp); win:foe_empty 15.97% → 16.28% (+0.31 pp); win:foe_no_basic 0.04% → 0.03% (-0.01 pp); win:prizes 45.73% → 46.94% (+1.21 pp); win:turn_hp 0.08% → 0.11% (+0.04 pp); win:turn_prizes 1.88% → 1.70% (-0.18 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count fell; the largest absolute foe contribution came from Kecleon, and the largest end-reason shift was win:prizes (+1.21 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 +1.26 pp, gap SE 0.77%, 1.64 combined SE. On this candidate's own loss weights: candidate 66.39% ± 0.54%, undo 65.18% ± 0.54%. 负向提升 -1.20 pp, gap SE 0.76%, -1.58 combined SE; 正向提升 minus 负向提升 +2.46 pp. 悖论提升: no. The played prefix covers 92.45%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: 二森林 +1.37 pp (weighted +0.11 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.50 pp (weighted +0.08 pp), Chris Brewer Lucario Hariyama +0.13 pp (weighted +0.01 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -2.25 pp (weighted -0.41 pp), Kecleon -2.87 pp (weighted -0.39 pp), Celebi Mill -3.50 pp (weighted -0.23 pp).

## Count 3

Mandatory one-for-one Counter Energy replacement.

| Count | Cut | Weighted ± SE | Mean | Worst | Δ start | Δ previous (正向提升) | 负向提升 | 悖论提升 | Whip | Twin searches |
| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| 3 | Counter Energy | 67.38% ± 0.54% | 82.78% | m60 43.62% | +3.32 pp | +1.09 pp | -1.07 pp | no | 5.89 | 0.14 |

Count 3 gained +3.32 pp over the start, versus +2.24 pp at count 2. The highest signed contribution relative to the start was Kecleon +0.94 pp before and Kecleon +1.16 pp now. The additional move had largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.38 pp (weighted +0.44 pp), Kecleon +1.50 pp (weighted +0.22 pp), 二森林 +3.00 pp (weighted +0.19 pp); largest losses: Celebi Mill -1.88 pp (weighted -0.12 pp), Worlds 2026 Hedrick Dragapult -1.25 pp (weighted -0.07 pp).

**−Counter Energy**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “This card provides Colorless Energy. If you have more Prize cards remaining than your opponent, and if this card is attached to a Pokémon that isn't a Pokémon-GX or Pokémon-EX, this card provides every type of Energy but provides only 2 Energy at a time.”

On frozen 0-copy loss weights, this list is 67.38% ± 0.54%: against start 64.06% ± 0.54%, +3.32 pp, gap SE 0.76%, 4.35 combined SE; against previous 66.29% ± 0.54%, +1.09 pp, gap SE 0.77%, 1.42 combined SE. From the start, largest gains: Kecleon +7.87 pp (weighted +1.16 pp), Set M Standard 60 (Mew ex / Spiky Energy) +6.25 pp (weighted +1.15 pp), Doll +2.00 pp (weighted +0.30 pp); largest losses: 二森林 -2.12 pp (weighted -0.13 pp), Celebi Mill -0.88 pp (weighted -0.06 pp). From the previous count, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.38 pp (weighted +0.44 pp), Kecleon +1.50 pp (weighted +0.22 pp), 二森林 +3.00 pp (weighted +0.19 pp); largest losses: Celebi Mill -1.88 pp (weighted -0.12 pp), Worlds 2026 Hedrick Dragapult -1.25 pp (weighted -0.07 pp). Unweighted mean 82.17% → 82.78%.

Weighted events per game: colorful_whip: 5.93 → 5.89, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.13, counter_colress: 0.00 → 0.00, counter_teammates: 0.05 → 0.00. No direct Twin provision counter. No separate printed-effect counter for Counter Energy. Weighted endings: loss:decked 12.66% → 12.44% (-0.22 pp); loss:empty 5.40% → 5.88% (+0.48 pp); loss:prizes 15.62% → 14.27% (-1.34 pp); loss:turn_hp 0.00% → 0.02% (+0.02 pp); loss:turn_prizes 0.03% → 0.01% (-0.02 pp); win:foe_decked 1.23% → 1.23% (+0.01 pp); win:foe_empty 16.28% → 17.27% (+0.99 pp); win:foe_no_basic 0.03% → 0.04% (+0.01 pp); win:prizes 46.94% → 47.02% (+0.08 pp); win:turn_hp 0.11% → 0.09% (-0.02 pp); win:turn_prizes 1.70% → 1.72% (+0.03 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count fell; the largest absolute foe contribution came from Set M Standard 60 (Mew ex / Spiky Energy), and the largest end-reason shift was loss:prizes (-1.34 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 +1.09 pp, gap SE 0.77%, 1.42 combined SE. On this candidate's own loss weights: candidate 67.43% ± 0.54%, undo 66.36% ± 0.54%. 负向提升 -1.07 pp, gap SE 0.76%, -1.40 combined SE; 正向提升 minus 负向提升 +2.16 pp. 悖论提升: no. The played prefix covers 92.17%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Celebi Mill +1.88 pp (weighted +0.14 pp), Worlds 2026 Hedrick Dragapult +1.25 pp (weighted +0.06 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -2.38 pp (weighted -0.43 pp), 二森林 -3.00 pp (weighted -0.23 pp), Kecleon -1.50 pp (weighted -0.20 pp).

## Count 4

Kept −M Tyranitar-EX: first non-paradox cut in the weighted order.

| Count | Cut | Weighted ± SE | Mean | Worst | Δ start | Δ previous (正向提升) | 负向提升 | 悖论提升 | Whip | Twin searches |
| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| 4 | M Tyranitar-EX | 69.73% ± 0.54% | 83.85% | m60 46.25% | +5.67 pp | +2.35 pp | -2.27 pp | no | 6.11 | 0.15 |
| 4 | Fire Energy | 68.44% ± 0.54% | 83.14% | m60 46.62% | +4.38 pp | +1.06 pp | -1.03 pp | no | 5.99 | 0.12 |
| 4 | Teammates | 68.37% ± 0.54% | 82.99% | m60 45.50% | +4.31 pp | +0.99 pp | -0.92 pp | no | 6.02 | 0.11 |
| 4 | Jirachi-EX | 68.30% ± 0.54% | 83.01% | m60 44.75% | +4.24 pp | +0.92 pp | -0.74 pp | no | 6.01 | 0.10 |
| 4 | Special Charge | 68.26% ± 0.54% | 83.25% | m60 45.88% | +4.20 pp | +0.87 pp | -0.66 pp | no | 5.98 | 0.13 |
| 4 | M Sceptile-EX | 68.10% ± 0.54% | 83.01% | m60 42.00% | +4.04 pp | +0.72 pp | -0.61 pp | no | 6.13 | 0.13 |
| 4 | Psychic Energy | 68.08% ± 0.54% | 83.08% | m60 46.62% | +4.02 pp | +0.69 pp | -0.62 pp | no | 6.02 | 0.12 |
| 4 | Prism Energy | 68.06% ± 0.54% | 83.22% | m60 44.50% | +4.00 pp | +0.68 pp | -0.61 pp | no | 6.04 | 0.11 |
| 4 | Poké Radar | 68.06% ± 0.54% | 83.26% | m60 41.88% | +4.00 pp | +0.67 pp | -0.61 pp | no | 6.07 | 0.12 |
| 4 | M Manectric-EX | 67.79% ± 0.53% | 83.04% | m60 37.38% | +3.73 pp | +0.41 pp | -0.08 pp | no | 6.10 | 0.14 |
| 4 | Luxury Ball | 67.70% ± 0.54% | 83.01% | m60 43.12% | +3.64 pp | +0.31 pp | -0.32 pp | no | 6.06 | 0.11 |
| 4 | Penny | 67.56% ± 0.54% | 83.08% | m60 40.00% | +3.50 pp | +0.18 pp | -0.12 pp | no | 6.03 | 0.12 |
| 4 | Arven | 67.22% ± 0.54% | 82.85% | m60 42.00% | +3.16 pp | -0.16 pp | +0.17 pp | no | 6.05 | 0.12 |
| 4 | M Latios-EX | 67.17% ± 0.54% | 82.69% | m60 39.50% | +3.11 pp | -0.21 pp | +0.38 pp | no | 6.18 | 0.12 |
| 4 | Boss's Orders | 67.00% ± 0.55% | 82.67% | m60 47.75% | +2.94 pp | -0.38 pp | +0.57 pp | no | 6.17 | 0.13 |
| 4 | Scoop Up Net | 66.96% ± 0.54% | 82.56% | m60 38.00% | +2.90 pp | -0.42 pp | +0.54 pp | no | 6.15 | 0.12 |
| 4 | Nest Ball | 66.96% ± 0.54% | 82.65% | m60 40.25% | +2.90 pp | -0.43 pp | +0.47 pp | no | 5.97 | 0.12 |
| 4 | Dual Ball | 66.77% ± 0.54% | 82.59% | m60 40.88% | +2.71 pp | -0.62 pp | +0.67 pp | no | 6.02 | 0.11 |
| 4 | Colress's Tenacity | 66.71% ± 0.54% | 82.17% | m60 43.12% | +2.65 pp | -0.67 pp | +0.96 pp | no | 5.93 | 0.12 |
| 4 | Hoopa-EX | 66.62% ± 0.54% | 82.26% | m60 41.88% | +2.56 pp | -0.77 pp | +0.80 pp | no | 6.17 | 0.11 |
| 4 | Volcanion-EX | 66.61% ± 0.53% | 82.67% | m60 31.87% | +2.55 pp | -0.78 pp | +1.37 pp | no | 6.18 | 0.14 |
| 4 | Rescue Scarf | 66.44% ± 0.54% | 82.42% | m60 39.75% | +2.38 pp | -0.94 pp | +1.06 pp | no | 6.04 | 0.12 |
| 4 | Night Stretcher | 66.39% ± 0.53% | 82.60% | m60 36.75% | +2.33 pp | -0.99 pp | +1.19 pp | no | 5.91 | 0.14 |
| 4 | Neutralization Zone | 65.97% ± 0.54% | 81.70% | m60 37.88% | +1.92 pp | -1.41 pp | +1.58 pp | no | 5.88 | 0.13 |
| 4 | Double Colorless Energy | 65.95% ± 0.54% | 82.03% | m60 41.25% | +1.89 pp | -1.44 pp | +1.41 pp | no | 6.01 | 0.15 |
| 4 | M Gardevoir-EX | 65.87% ± 0.53% | 82.20% | m60 32.88% | +1.81 pp | -1.52 pp | +1.97 pp | no | 6.30 | 0.14 |
| 4 | Kecleon | 65.20% ± 0.54% | 81.65% | m60 39.12% | +1.14 pp | -2.19 pp | +2.26 pp | no | 5.97 | 0.12 |
| 4 | Fezandipiti ex | 65.12% ± 0.54% | 81.69% | m60 37.25% | +1.06 pp | -2.27 pp | +2.44 pp | no | 6.00 | 0.11 |
| 4 | M Steelix-EX | 65.03% ± 0.53% | 81.83% | m60 31.87% | +0.97 pp | -2.36 pp | +2.70 pp | no | 6.22 | 0.14 |
| 4 | Latias ex | 63.55% ± 0.55% | 80.53% | m60 38.88% | -0.51 pp | -3.83 pp | +4.36 pp | no | 5.78 | 0.15 |

Count 4 gained +5.67 pp over the start, versus +3.32 pp at count 3. The highest signed contribution relative to the start was Kecleon +1.16 pp before and Kecleon +1.88 pp now. The additional move had largest gains: Kecleon +4.87 pp (weighted +0.72 pp), Doll +4.13 pp (weighted +0.62 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.62 pp (weighted +0.48 pp); largest losses: Mega Starmie -1.62 pp (weighted -0.07 pp), Iron Thorns -0.50 pp (weighted -0.02 pp), Set C Standard 60 (Clefairy / Mewtwo) -0.25 pp (weighted -0.01 pp).

**−M Tyranitar-EX**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Destroyer King [DarknessDarknessColorlessColorless] 110: This attack does 60 more damage for each damage counter on your opponent's Active Pokémon.”

On frozen 0-copy loss weights, this list is 69.73% ± 0.54%: against start 64.06% ± 0.54%, +5.67 pp, gap SE 0.76%, 7.44 combined SE; against previous 67.38% ± 0.54%, +2.35 pp, gap SE 0.76%, 3.08 combined SE. From the start, largest gains: Kecleon +12.75 pp (weighted +1.88 pp), Set M Standard 60 (Mew ex / Spiky Energy) +8.88 pp (weighted +1.64 pp), Doll +6.13 pp (weighted +0.91 pp); largest losses: none. From the previous count, largest gains: Kecleon +4.87 pp (weighted +0.72 pp), Doll +4.13 pp (weighted +0.62 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.62 pp (weighted +0.48 pp); largest losses: Mega Starmie -1.62 pp (weighted -0.07 pp), Iron Thorns -0.50 pp (weighted -0.02 pp), Set C Standard 60 (Clefairy / Mewtwo) -0.25 pp (weighted -0.01 pp). Unweighted mean 82.78% → 83.85%.

Weighted events per game: colorful_whip: 5.89 → 6.11, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.14, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00. No direct Twin provision counter. No separate printed-effect counter for M Tyranitar-EX. Weighted endings: loss:decked 12.44% → 11.26% (-1.17 pp); loss:empty 5.88% → 5.57% (-0.31 pp); loss:prizes 14.27% → 13.40% (-0.87 pp); loss:turn_hp 0.02% → 0.03% (+0.01 pp); loss:turn_prizes 0.01% → 0.01% (-0.00 pp); win:foe_decked 1.23% → 1.17% (-0.06 pp); win:foe_empty 17.27% → 16.79% (-0.48 pp); win:foe_no_basic 0.04% → 0.04% (0.00 pp); win:prizes 47.02% → 49.47% (+2.45 pp); win:turn_hp 0.09% → 0.09% (0.00 pp); win:turn_prizes 1.72% → 2.15% (+0.43 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Kecleon, and the largest end-reason shift was win:prizes (+2.45 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 +2.35 pp, gap SE 0.76%, 3.08 combined SE. On this candidate's own loss weights: candidate 70.09% ± 0.53%, undo 67.81% ± 0.53%. 负向提升 -2.27 pp, gap SE 0.75%, -3.04 combined SE; 正向提升 minus 负向提升 +4.62 pp. 悖论提升: no. The played prefix covers 91.66%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Mega Starmie +1.62 pp (weighted +0.08 pp), Iron Thorns +0.50 pp (weighted +0.02 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.25 pp (weighted +0.01 pp); largest losses: Doll -4.13 pp (weighted -0.63 pp), Kecleon -4.87 pp (weighted -0.62 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.62 pp (weighted -0.49 pp).

**−Fire Energy**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Basic Fire Energy.”

On frozen 0-copy loss weights, this list is 68.44% ± 0.54%: against start 64.06% ± 0.54%, +4.38 pp, gap SE 0.76%, 5.73 combined SE; against previous 67.38% ± 0.54%, +1.06 pp, gap SE 0.76%, 1.38 combined SE. From the start, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +9.25 pp (weighted +1.71 pp), Kecleon +9.13 pp (weighted +1.35 pp), Doll +3.37 pp (weighted +0.50 pp); largest losses: 二森林 -1.50 pp (weighted -0.09 pp). From the previous count, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.00 pp (weighted +0.55 pp), Doll +1.37 pp (weighted +0.21 pp), Kecleon +1.25 pp (weighted +0.18 pp); largest losses: Mega Starmie -1.75 pp (weighted -0.08 pp), Set C Standard 60 (Clefairy / Mewtwo) -1.00 pp (weighted -0.06 pp), Iron Thorns -1.25 pp (weighted -0.04 pp). Unweighted mean 82.78% → 83.14%.

Weighted events per game: colorful_whip: 5.89 → 5.99, twin_colress: 0.00 → 0.01, twin_teammates: 0.13 → 0.11, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00. No direct Twin provision counter. No separate printed-effect counter for Fire Energy. Weighted endings: loss:decked 12.44% → 11.97% (-0.47 pp); loss:empty 5.88% → 5.30% (-0.58 pp); loss:prizes 14.27% → 14.25% (-0.02 pp); loss:turn_hp 0.02% → 0.02% (-0.00 pp); loss:turn_prizes 0.01% → 0.02% (+0.01 pp); win:foe_decked 1.23% → 1.18% (-0.06 pp); win:foe_empty 17.27% → 16.57% (-0.70 pp); win:foe_no_basic 0.04% → 0.03% (-0.01 pp); win:prizes 47.02% → 48.67% (+1.64 pp); win:turn_hp 0.09% → 0.09% (0.00 pp); win:turn_prizes 1.72% → 1.90% (+0.18 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Set M Standard 60 (Mew ex / Spiky Energy), and the largest end-reason shift was win:prizes (+1.64 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 +1.06 pp, gap SE 0.76%, 1.38 combined SE. On this candidate's own loss weights: candidate 68.88% ± 0.53%, undo 67.85% ± 0.53%. 负向提升 -1.03 pp, gap SE 0.75%, -1.37 combined SE; 正向提升 minus 负向提升 +2.08 pp. 悖论提升: no. The played prefix covers 92.01%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Mega Starmie +1.75 pp (weighted +0.08 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.00 pp (weighted +0.06 pp), Iron Thorns +1.25 pp (weighted +0.05 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -3.00 pp (weighted -0.53 pp), Doll -1.37 pp (weighted -0.21 pp), Kecleon -1.25 pp (weighted -0.17 pp).

**−Teammates**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “You can play this card only if 1 of your Pokémon was Knocked Out during your opponent's last turn. Search your deck for up to 2 cards and put them into your hand. Shuffle your deck afterward.”

On frozen 0-copy loss weights, this list is 68.37% ± 0.54%: against start 64.06% ± 0.54%, +4.31 pp, gap SE 0.76%, 5.64 combined SE; against previous 67.38% ± 0.54%, +0.99 pp, gap SE 0.76%, 1.29 combined SE. From the start, largest gains: Kecleon +10.25 pp (weighted +1.51 pp), Set M Standard 60 (Mew ex / Spiky Energy) +8.12 pp (weighted +1.50 pp), Doll +3.87 pp (weighted +0.58 pp); largest losses: 二森林 -1.62 pp (weighted -0.10 pp), Iron Thorns -0.62 pp (weighted -0.02 pp). From the previous count, largest gains: Kecleon +2.38 pp (weighted +0.35 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.87 pp (weighted +0.35 pp), Doll +1.87 pp (weighted +0.28 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -2.25 pp (weighted -0.13 pp), Mega Starmie -2.12 pp (weighted -0.10 pp), Worlds 2026 Hedrick Dragapult -1.37 pp (weighted -0.07 pp). Unweighted mean 82.78% → 82.99%.

Weighted events per game: colorful_whip: 5.89 → 6.02, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.10, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00; teammates: 0.96 → 0.86. No direct Twin provision counter. Weighted endings: loss:decked 12.44% → 11.72% (-0.72 pp); loss:empty 5.88% → 5.65% (-0.23 pp); loss:prizes 14.27% → 14.25% (-0.03 pp); loss:turn_hp 0.02% → 0.00% (-0.02 pp); loss:turn_prizes 0.01% → 0.01% (+0.00 pp); win:foe_decked 1.23% → 1.15% (-0.09 pp); win:foe_empty 17.27% → 16.74% (-0.53 pp); win:foe_no_basic 0.04% → 0.03% (-0.01 pp); win:prizes 47.02% → 48.25% (+1.23 pp); win:turn_hp 0.09% → 0.04% (-0.05 pp); win:turn_prizes 1.72% → 2.16% (+0.44 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Kecleon, and the largest end-reason shift was win:prizes (+1.23 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 +0.99 pp, gap SE 0.76%, 1.29 combined SE. On this candidate's own loss weights: candidate 69.02% ± 0.53%, undo 68.10% ± 0.53%. 负向提升 -0.92 pp, gap SE 0.74%, -1.23 combined SE; 正向提升 minus 负向提升 +1.90 pp. 悖论提升: no. The played prefix covers 92.08%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Set C Standard 60 (Clefairy / Mewtwo) +2.25 pp (weighted +0.13 pp), Mega Starmie +2.12 pp (weighted +0.10 pp), Worlds 2026 Hedrick Dragapult +1.37 pp (weighted +0.07 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -1.87 pp (weighted -0.33 pp), Kecleon -2.38 pp (weighted -0.31 pp), Doll -1.87 pp (weighted -0.29 pp).

**−Jirachi-EX**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Stellar Guidance: When you play this Pokémon from your hand onto your Bench, you may search your deck for a Supporter card, reveal it, and put it into your hand. Shuffle your deck afterward. Hypnostrike [MetalColorlessColorless] 60: Both this Pokémon and the Defending Pokémon are now Asleep.”

On frozen 0-copy loss weights, this list is 68.30% ± 0.54%: against start 64.06% ± 0.54%, +4.24 pp, gap SE 0.76%, 5.54 combined SE; against previous 67.38% ± 0.54%, +0.92 pp, gap SE 0.76%, 1.20 combined SE. From the start, largest gains: Doll +9.62 pp (weighted +1.44 pp), Set M Standard 60 (Mew ex / Spiky Energy) +7.37 pp (weighted +1.36 pp), Kecleon +5.75 pp (weighted +0.85 pp); largest losses: Mega Starmie -0.50 pp (weighted -0.02 pp), 二森林 -0.25 pp (weighted -0.02 pp). From the previous count, largest gains: Doll +7.62 pp (weighted +1.14 pp), Celebi Mill +4.87 pp (weighted +0.32 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.12 pp (weighted +0.21 pp); largest losses: Kecleon -2.12 pp (weighted -0.31 pp), Set C Standard 60 (Clefairy / Mewtwo) -3.25 pp (weighted -0.19 pp), Mill -2.25 pp (weighted -0.19 pp). Unweighted mean 82.78% → 83.01%.

Weighted events per game: colorful_whip: 5.89 → 6.01, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.10, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00; stellar_guidance: 0.89 → 0.07. No direct Twin provision counter. Weighted endings: loss:decked 12.44% → 11.00% (-1.43 pp); loss:empty 5.88% → 7.28% (+1.40 pp); loss:prizes 14.27% → 13.37% (-0.91 pp); loss:turn_hp 0.02% → 0.00% (-0.02 pp); loss:turn_prizes 0.01% → 0.05% (+0.04 pp); win:foe_decked 1.23% → 1.26% (+0.02 pp); win:foe_empty 17.27% → 16.04% (-1.23 pp); win:foe_no_basic 0.04% → 0.08% (+0.04 pp); win:prizes 47.02% → 47.96% (+0.94 pp); win:turn_hp 0.09% → 0.06% (-0.04 pp); win:turn_prizes 1.72% → 2.90% (+1.18 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Doll, and the largest end-reason shift was loss:decked (-1.43 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 +0.92 pp, gap SE 0.76%, 1.20 combined SE. On this candidate's own loss weights: candidate 68.87% ± 0.53%, undo 68.13% ± 0.53%. 负向提升 -0.74 pp, gap SE 0.74%, -1.00 combined SE; 正向提升 minus 负向提升 +1.66 pp. 悖论提升: no. The played prefix covers 92.07%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Kecleon +2.12 pp (weighted +0.31 pp), Mill +2.25 pp (weighted +0.21 pp), Set C Standard 60 (Clefairy / Mewtwo) +3.25 pp (weighted +0.20 pp); largest losses: Doll -7.62 pp (weighted -1.02 pp), Celebi Mill -4.87 pp (weighted -0.29 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.12 pp (weighted -0.20 pp).

**−Special Charge**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Shuffle 2 Special Energy cards from your discard pile into your deck.”

On frozen 0-copy loss weights, this list is 68.26% ± 0.54%: against start 64.06% ± 0.54%, +4.20 pp, gap SE 0.76%, 5.50 combined SE; against previous 67.38% ± 0.54%, +0.87 pp, gap SE 0.76%, 1.14 combined SE. From the start, largest gains: Kecleon +12.38 pp (weighted +1.82 pp), Set M Standard 60 (Mew ex / Spiky Energy) +8.50 pp (weighted +1.57 pp), Worlds 2026 Hedrick Dragapult +6.50 pp (weighted +0.34 pp); largest losses: Doll -0.88 pp (weighted -0.13 pp), 二森林 -0.75 pp (weighted -0.05 pp). From the previous count, largest gains: Kecleon +4.50 pp (weighted +0.66 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.25 pp (weighted +0.42 pp), Worlds 2026 Hedrick Dragapult +3.50 pp (weighted +0.18 pp); largest losses: Doll -2.88 pp (weighted -0.43 pp), Set C Standard 60 (Clefairy / Mewtwo) -2.25 pp (weighted -0.13 pp), Mill -0.88 pp (weighted -0.07 pp). Unweighted mean 82.78% → 83.25%.

Weighted events per game: colorful_whip: 5.89 → 5.98, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.12, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00; special_charge: 0.67 → 0.13. No direct Twin provision counter. Weighted endings: loss:decked 12.44% → 12.71% (+0.27 pp); loss:empty 5.88% → 5.52% (-0.36 pp); loss:prizes 14.27% → 13.48% (-0.79 pp); loss:turn_hp 0.02% → 0.01% (-0.01 pp); loss:turn_prizes 0.01% → 0.03% (+0.02 pp); win:foe_decked 1.23% → 1.23% (-0.00 pp); win:foe_empty 17.27% → 17.61% (+0.34 pp); win:foe_no_basic 0.04% → 0.05% (+0.01 pp); win:prizes 47.02% → 47.91% (+0.89 pp); win:turn_hp 0.09% → 0.00% (-0.09 pp); win:turn_prizes 1.72% → 1.45% (-0.27 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Kecleon, and the largest end-reason shift was win:prizes (+0.89 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 +0.87 pp, gap SE 0.76%, 1.14 combined SE. On this candidate's own loss weights: candidate 68.04% ± 0.54%, undo 67.38% ± 0.54%. 负向提升 -0.66 pp, gap SE 0.76%, -0.86 combined SE; 正向提升 minus 负向提升 +1.53 pp. 悖论提升: no. The played prefix covers 91.96%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Doll +2.88 pp (weighted +0.49 pp), Set C Standard 60 (Clefairy / Mewtwo) +2.25 pp (weighted +0.13 pp), Mill +0.88 pp (weighted +0.08 pp); largest losses: Kecleon -4.50 pp (weighted -0.56 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.25 pp (weighted -0.40 pp), Celebi Mill -2.25 pp (weighted -0.16 pp).

**−Hoopa-EX**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Scoundrel Ring: When you play this Pokémon from your hand onto your Bench, you may search your deck for up to 3 Pokémon-EX (except for Hoopa-EX), reveal them, and put them into your hand. Shuffle your deck afterward. Hyperspace Fury [PsychicPsychicPsychic]: Discard 2 Energy attached to this Pokémon. This attack does 100 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)”

On frozen 0-copy loss weights, this list is 66.62% ± 0.54%: against start 64.06% ± 0.54%, +2.56 pp, gap SE 0.76%, 3.34 combined SE; against previous 67.38% ± 0.54%, -0.77 pp, gap SE 0.76%, -1.00 combined SE. From the start, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +4.50 pp (weighted +0.83 pp), Kecleon +4.25 pp (weighted +0.63 pp), Doll +3.50 pp (weighted +0.52 pp); largest losses: 二森林 -1.50 pp (weighted -0.09 pp), Iron Thorns -2.88 pp (weighted -0.09 pp). From the previous count, largest gains: Doll +1.50 pp (weighted +0.22 pp), Celebi Mill +3.25 pp (weighted +0.22 pp), 二森林 +0.63 pp (weighted +0.04 pp); largest losses: Kecleon -3.63 pp (weighted -0.53 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.75 pp (weighted -0.32 pp), Iron Thorns -4.13 pp (weighted -0.13 pp). Unweighted mean 82.78% → 82.26%.

Weighted events per game: colorful_whip: 5.89 → 6.17, twin_colress: 0.00 → 0.01, twin_teammates: 0.13 → 0.11, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00; scoundrel_ring: 3.71 → 3.07. No direct Twin provision counter. Weighted endings: loss:decked 12.44% → 11.91% (-0.53 pp); loss:empty 5.88% → 6.58% (+0.70 pp); loss:prizes 14.27% → 14.85% (+0.57 pp); loss:turn_hp 0.02% → 0.01% (-0.00 pp); loss:turn_prizes 0.01% → 0.03% (+0.03 pp); win:foe_decked 1.23% → 1.23% (-0.01 pp); win:foe_empty 17.27% → 16.49% (-0.78 pp); win:foe_no_basic 0.04% → 0.05% (+0.01 pp); win:prizes 47.02% → 46.65% (-0.38 pp); win:turn_hp 0.09% → 0.00% (-0.09 pp); win:turn_prizes 1.72% → 2.21% (+0.49 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Kecleon, and the largest end-reason shift was win:foe_empty (-0.78 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -0.77 pp, gap SE 0.76%, -1.00 combined SE. On this candidate's own loss weights: candidate 66.96% ± 0.53%, undo 67.76% ± 0.53%. 负向提升 +0.80 pp, gap SE 0.75%, 1.06 combined SE; 正向提升 minus 负向提升 -1.56 pp. 悖论提升: no. The played prefix covers 92.40%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Kecleon +3.63 pp (weighted +0.52 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.75 pp (weighted +0.32 pp), Iron Thorns +4.13 pp (weighted +0.18 pp); largest losses: Doll -1.50 pp (weighted -0.22 pp), Celebi Mill -3.25 pp (weighted -0.20 pp), 二森林 -0.63 pp (weighted -0.04 pp).

**−Volcanion-EX**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Steam Up: Once during your turn (before your attack), you may discard a Fire Energy card from your hand. If you do, during this turn, your Basic Fire Pokémon's attacks do 30 more damage to your opponent's Active Pokémon (before applying Weakness and Resistance). Volcanic Heat [FireFireColorless] 130”

On frozen 0-copy loss weights, this list is 66.61% ± 0.53%: against start 64.06% ± 0.54%, +2.55 pp, gap SE 0.75%, 3.38 combined SE; against previous 67.38% ± 0.54%, -0.78 pp, gap SE 0.75%, -1.03 combined SE. From the start, largest gains: Doll +9.38 pp (weighted +1.40 pp), Kecleon +7.25 pp (weighted +1.07 pp), Mill +4.63 pp (weighted +0.39 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.50 pp (weighted -1.02 pp), Iron Thorns -0.75 pp (weighted -0.02 pp). From the previous count, largest gains: Doll +7.37 pp (weighted +1.10 pp), Celebi Mill +5.87 pp (weighted +0.39 pp), 二森林 +3.38 pp (weighted +0.21 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -11.75 pp (weighted -2.17 pp), Kecleon -0.62 pp (weighted -0.09 pp), Set C Standard 60 (Clefairy / Mewtwo) -1.50 pp (weighted -0.09 pp). Unweighted mean 82.78% → 82.67%.

Weighted events per game: colorful_whip: 5.89 → 6.18, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.14, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00. No direct Twin provision counter. No separate printed-effect counter for Volcanion-EX. Weighted endings: loss:decked 12.44% → 10.53% (-1.90 pp); loss:empty 5.88% → 6.47% (+0.60 pp); loss:prizes 14.27% → 16.37% (+2.09 pp); loss:turn_hp 0.02% → 0.01% (-0.01 pp); loss:turn_prizes 0.01% → 0.01% (+0.00 pp); win:foe_decked 1.23% → 1.24% (+0.01 pp); win:foe_empty 17.27% → 17.12% (-0.15 pp); win:foe_no_basic 0.04% → 0.06% (+0.02 pp); win:prizes 47.02% → 45.87% (-1.16 pp); win:turn_hp 0.09% → 0.02% (-0.07 pp); win:turn_prizes 1.72% → 2.30% (+0.58 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Set M Standard 60 (Mew ex / Spiky Energy), and the largest end-reason shift was loss:prizes (+2.09 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -0.78 pp, gap SE 0.75%, -1.03 combined SE. On this candidate's own loss weights: candidate 65.72% ± 0.54%, undo 67.09% ± 0.55%. 负向提升 +1.37 pp, gap SE 0.77%, 1.78 combined SE; 正向提升 minus 负向提升 -2.15 pp. 悖论提升: no. The played prefix covers 92.22%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +11.75 pp (weighted +2.57 pp), Chris Brewer Lucario Hariyama +1.88 pp (weighted +0.09 pp), Worlds 2026 Hedrick Dragapult +1.62 pp (weighted +0.09 pp); largest losses: Doll -7.37 pp (weighted -0.98 pp), Celebi Mill -5.87 pp (weighted -0.33 pp), 二森林 -3.38 pp (weighted -0.22 pp).

**−Rescue Scarf**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “If the Pokémon this card is attached to is Knocked Out by damage from an attack, put that Pokémon into your hand. (Discard all cards attached to that Pokémon.)”

On frozen 0-copy loss weights, this list is 66.44% ± 0.54%: against start 64.06% ± 0.54%, +2.38 pp, gap SE 0.76%, 3.12 combined SE; against previous 67.38% ± 0.54%, -0.94 pp, gap SE 0.76%, -1.24 combined SE. From the start, largest gains: Kecleon +8.25 pp (weighted +1.22 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.37 pp (weighted +0.44 pp), Mill +3.37 pp (weighted +0.28 pp); largest losses: 二森林 -0.62 pp (weighted -0.04 pp), Doll -0.25 pp (weighted -0.04 pp), Set C Standard 60 (Clefairy / Mewtwo) -0.62 pp (weighted -0.04 pp). From the previous count, largest gains: Celebi Mill +4.13 pp (weighted +0.27 pp), 二森林 +1.50 pp (weighted +0.09 pp), Worlds 2026 Hedrick Dragapult +1.38 pp (weighted +0.07 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -3.88 pp (weighted -0.72 pp), Doll -2.25 pp (weighted -0.34 pp), Set C Standard 60 (Clefairy / Mewtwo) -5.13 pp (weighted -0.31 pp). Unweighted mean 82.78% → 82.42%.

Weighted events per game: colorful_whip: 5.89 → 6.04, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.12, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00; rescue_scarf: 0.82 → 0.59. No direct Twin provision counter. Weighted endings: loss:decked 12.44% → 12.30% (-0.14 pp); loss:empty 5.88% → 5.60% (-0.27 pp); loss:prizes 14.27% → 15.62% (+1.34 pp); loss:turn_hp 0.02% → 0.02% (0.00 pp); loss:turn_prizes 0.01% → 0.02% (+0.01 pp); win:foe_decked 1.23% → 1.16% (-0.07 pp); win:foe_empty 17.27% → 16.61% (-0.66 pp); win:foe_no_basic 0.04% → 0.06% (+0.02 pp); win:prizes 47.02% → 46.61% (-0.41 pp); win:turn_hp 0.09% → 0.04% (-0.05 pp); win:turn_prizes 1.72% → 1.95% (+0.23 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Set M Standard 60 (Mew ex / Spiky Energy), and the largest end-reason shift was loss:prizes (+1.34 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -0.94 pp, gap SE 0.76%, -1.24 combined SE. On this candidate's own loss weights: candidate 66.20% ± 0.54%, undo 67.26% ± 0.54%. 负向提升 +1.06 pp, gap SE 0.77%, 1.38 combined SE; 正向提升 minus 负向提升 -2.01 pp. 悖论提升: no. The played prefix covers 92.34%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.88 pp (weighted +0.74 pp), Doll +2.25 pp (weighted +0.36 pp), Set C Standard 60 (Clefairy / Mewtwo) +5.13 pp (weighted +0.34 pp); largest losses: Celebi Mill -4.13 pp (weighted -0.25 pp), 二森林 -1.50 pp (weighted -0.10 pp), Mill -0.75 pp (weighted -0.06 pp).

**−Night Stretcher**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Put a Pokémon or a Basic Energy card from your discard pile into your hand.”

On frozen 0-copy loss weights, this list is 66.39% ± 0.53%: against start 64.06% ± 0.54%, +2.33 pp, gap SE 0.76%, 3.07 combined SE; against previous 67.38% ± 0.54%, -0.99 pp, gap SE 0.76%, -1.31 combined SE. From the start, largest gains: Kecleon +6.13 pp (weighted +0.90 pp), Mill +7.25 pp (weighted +0.60 pp), Doll +2.50 pp (weighted +0.37 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -0.63 pp (weighted -0.12 pp). From the previous count, largest gains: Mill +4.63 pp (weighted +0.39 pp), 二森林 +3.63 pp (weighted +0.23 pp), Celebi Mill +3.00 pp (weighted +0.20 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.88 pp (weighted -1.27 pp), Kecleon -1.75 pp (weighted -0.26 pp), Set C Standard 60 (Clefairy / Mewtwo) -2.25 pp (weighted -0.13 pp). Unweighted mean 82.78% → 82.60%.

Weighted events per game: colorful_whip: 5.89 → 5.91, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.14, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00; night_stretcher: 0.54 → 0.03. No direct Twin provision counter. Weighted endings: loss:decked 12.44% → 11.53% (-0.91 pp); loss:empty 5.88% → 7.30% (+1.42 pp); loss:prizes 14.27% → 14.77% (+0.49 pp); loss:turn_hp 0.02% → 0.00% (-0.02 pp); loss:turn_prizes 0.01% → 0.01% (+0.01 pp); win:foe_decked 1.23% → 1.22% (-0.01 pp); win:foe_empty 17.27% → 17.02% (-0.25 pp); win:foe_no_basic 0.04% → 0.03% (-0.01 pp); win:prizes 47.02% → 46.17% (-0.85 pp); win:turn_hp 0.09% → 0.06% (-0.04 pp); win:turn_prizes 1.72% → 1.90% (+0.17 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Set M Standard 60 (Mew ex / Spiky Energy), and the largest end-reason shift was loss:empty (+1.42 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -0.99 pp, gap SE 0.76%, -1.31 combined SE. On this candidate's own loss weights: candidate 65.75% ± 0.55%, undo 66.93% ± 0.55%. 负向提升 +1.19 pp, gap SE 0.78%, 1.53 combined SE; 正向提升 minus 负向提升 -2.18 pp. 悖论提升: no. The played prefix covers 92.26%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +6.88 pp (weighted +1.39 pp), Kecleon +1.75 pp (weighted +0.25 pp), Set C Standard 60 (Clefairy / Mewtwo) +2.25 pp (weighted +0.13 pp); largest losses: Mill -4.63 pp (weighted -0.31 pp), 二森林 -3.63 pp (weighted -0.23 pp), Celebi Mill -3.00 pp (weighted -0.20 pp).

**−Neutralization Zone**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “You can't have more than 1 ACE SPEC card in your deck. Prevent all damage done to Pokémon that don't have a Rule Box (both yours and your opponent's) by attacks from the opponent's Pokémon ex and Pokémon V. (Pokémon ex, Pokémon V, etc. have Rule Boxes.) This card can't be put into your hand or deck from the discard pile.”

On frozen 0-copy loss weights, this list is 65.97% ± 0.54%: against start 64.06% ± 0.54%, +1.92 pp, gap SE 0.76%, 2.51 combined SE; against previous 67.38% ± 0.54%, -1.41 pp, gap SE 0.76%, -1.84 combined SE. From the start, largest gains: Kecleon +9.62 pp (weighted +1.42 pp), Doll +3.25 pp (weighted +0.49 pp), Mill +2.37 pp (weighted +0.20 pp); largest losses: Chris Brewer Lucario Hariyama -3.87 pp (weighted -0.18 pp), 二森林 -2.62 pp (weighted -0.16 pp), Mega Starmie -0.75 pp (weighted -0.03 pp). From the previous count, largest gains: Kecleon +1.75 pp (weighted +0.26 pp), Doll +1.25 pp (weighted +0.19 pp), Celebi Mill +1.38 pp (weighted +0.09 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.75 pp (weighted -1.06 pp), Chris Brewer Lucario Hariyama -6.00 pp (weighted -0.27 pp), Set C Standard 60 (Clefairy / Mewtwo) -4.00 pp (weighted -0.24 pp). Unweighted mean 82.78% → 81.70%.

Weighted events per game: colorful_whip: 5.89 → 5.88, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.13, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00; stadium:Neutralization Zone: 0.84 → 0.24. No direct Twin provision counter. Stadium entries are counted; the existing damage-block counter also sees forecasts, so it is not used as a count of actual blocks. Weighted endings: loss:decked 12.44% → 12.17% (-0.27 pp); loss:empty 5.88% → 5.96% (+0.09 pp); loss:prizes 14.27% → 15.86% (+1.59 pp); loss:turn_hp 0.02% → 0.01% (-0.01 pp); loss:turn_prizes 0.01% → 0.02% (+0.01 pp); win:foe_decked 1.23% → 0.90% (-0.33 pp); win:foe_empty 17.27% → 16.77% (-0.50 pp); win:foe_no_basic 0.04% → 0.04% (+0.00 pp); win:prizes 47.02% → 46.14% (-0.89 pp); win:turn_hp 0.09% → 0.03% (-0.06 pp); win:turn_prizes 1.72% → 2.09% (+0.37 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count fell; the largest absolute foe contribution came from Set M Standard 60 (Mew ex / Spiky Energy), and the largest end-reason shift was loss:prizes (+1.59 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -1.41 pp, gap SE 0.76%, -1.84 combined SE. On this candidate's own loss weights: candidate 66.53% ± 0.52%, undo 68.11% ± 0.53%. 负向提升 +1.58 pp, gap SE 0.74%, 2.13 combined SE; 正向提升 minus 负向提升 -2.99 pp. 悖论提升: no. The played prefix covers 92.64%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +5.75 pp (weighted +1.08 pp), Chris Brewer Lucario Hariyama +6.00 pp (weighted +0.35 pp), Set C Standard 60 (Clefairy / Mewtwo) +4.00 pp (weighted +0.24 pp); largest losses: Kecleon -1.75 pp (weighted -0.21 pp), Doll -1.25 pp (weighted -0.18 pp), Celebi Mill -1.38 pp (weighted -0.09 pp).

**−Double Colorless Energy**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Double Colorless Energy provides ColorlessColorless Energy.”

On frozen 0-copy loss weights, this list is 65.95% ± 0.54%: against start 64.06% ± 0.54%, +1.89 pp, gap SE 0.77%, 2.46 combined SE; against previous 67.38% ± 0.54%, -1.44 pp, gap SE 0.77%, -1.88 combined SE. From the start, largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.87 pp (weighted +0.72 pp), Kecleon +4.13 pp (weighted +0.61 pp), Doll +1.62 pp (weighted +0.24 pp); largest losses: 二森林 -3.12 pp (weighted -0.19 pp). From the previous count, largest gains: Celebi Mill +2.12 pp (weighted +0.14 pp); largest losses: Kecleon -3.75 pp (weighted -0.55 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.38 pp (weighted -0.44 pp), Mill -1.62 pp (weighted -0.14 pp). Unweighted mean 82.78% → 82.03%.

Weighted events per game: colorful_whip: 5.89 → 6.01, twin_colress: 0.00 → 0.01, twin_teammates: 0.13 → 0.13, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00. No direct Twin provision counter. No separate printed-effect counter for Double Colorless Energy. Weighted endings: loss:decked 12.44% → 12.51% (+0.07 pp); loss:empty 5.88% → 6.02% (+0.15 pp); loss:prizes 14.27% → 15.50% (+1.22 pp); loss:turn_hp 0.02% → 0.01% (-0.01 pp); loss:turn_prizes 0.01% → 0.02% (+0.01 pp); win:foe_decked 1.23% → 1.15% (-0.08 pp); win:foe_empty 17.27% → 15.89% (-1.38 pp); win:foe_no_basic 0.04% → 0.04% (-0.00 pp); win:prizes 47.02% → 46.64% (-0.39 pp); win:turn_hp 0.09% → 0.03% (-0.07 pp); win:turn_prizes 1.72% → 2.20% (+0.48 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Kecleon, and the largest end-reason shift was win:foe_empty (-1.38 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -1.44 pp, gap SE 0.77%, -1.88 combined SE. On this candidate's own loss weights: candidate 66.10% ± 0.54%, undo 67.51% ± 0.54%. 负向提升 +1.41 pp, gap SE 0.76%, 1.86 combined SE; 正向提升 minus 负向提升 -2.85 pp. 悖论提升: no. The played prefix covers 92.50%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Kecleon +3.75 pp (weighted +0.53 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.38 pp (weighted +0.43 pp), Mill +1.62 pp (weighted +0.14 pp); largest losses: Celebi Mill -2.12 pp (weighted -0.14 pp).

**−M Gardevoir-EX**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Despair Ray [FairyColorless] 110: Discard as many of your Benched Pokémon as you like. This attack does 10 more damage for each Benched Pokémon you discarded in this way.”

On frozen 0-copy loss weights, this list is 65.87% ± 0.53%: against start 64.06% ± 0.54%, +1.81 pp, gap SE 0.76%, 2.39 combined SE; against previous 67.38% ± 0.54%, -1.52 pp, gap SE 0.76%, -2.01 combined SE. From the start, largest gains: Kecleon +10.50 pp (weighted +1.55 pp), Mill +3.87 pp (weighted +0.32 pp), Doll +1.75 pp (weighted +0.26 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -4.50 pp (weighted -0.83 pp), Iron Thorns -2.50 pp (weighted -0.08 pp), Chris Brewer Lucario Hariyama -1.62 pp (weighted -0.07 pp). From the previous count, largest gains: Kecleon +2.62 pp (weighted +0.39 pp), Celebi Mill +4.13 pp (weighted +0.27 pp), 二森林 +4.13 pp (weighted +0.26 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -10.75 pp (weighted -1.99 pp), Set C Standard 60 (Clefairy / Mewtwo) -3.38 pp (weighted -0.20 pp), Chris Brewer Lucario Hariyama -3.75 pp (weighted -0.17 pp). Unweighted mean 82.78% → 82.20%.

Weighted events per game: colorful_whip: 5.89 → 6.30, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.14, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00. No direct Twin provision counter. No separate printed-effect counter for M Gardevoir-EX. Weighted endings: loss:decked 12.44% → 11.80% (-0.64 pp); loss:empty 5.88% → 5.34% (-0.53 pp); loss:prizes 14.27% → 16.93% (+2.66 pp); loss:turn_hp 0.02% → 0.01% (-0.01 pp); loss:turn_prizes 0.01% → 0.05% (+0.04 pp); win:foe_decked 1.23% → 1.38% (+0.15 pp); win:foe_empty 17.27% → 15.92% (-1.35 pp); win:foe_no_basic 0.04% → 0.03% (-0.01 pp); win:prizes 47.02% → 46.17% (-0.85 pp); win:turn_hp 0.09% → 0.07% (-0.03 pp); win:turn_prizes 1.72% → 2.29% (+0.57 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Set M Standard 60 (Mew ex / Spiky Energy), and the largest end-reason shift was loss:prizes (+2.66 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -1.52 pp, gap SE 0.76%, -2.01 combined SE. On this candidate's own loss weights: candidate 65.18% ± 0.54%, undo 67.15% ± 0.55%. 负向提升 +1.97 pp, gap SE 0.77%, 2.58 combined SE; 正向提升 minus 负向提升 -3.49 pp. 悖论提升: no. The played prefix covers 92.43%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +10.75 pp (weighted +2.25 pp), Set C Standard 60 (Clefairy / Mewtwo) +3.38 pp (weighted +0.20 pp), Chris Brewer Lucario Hariyama +3.75 pp (weighted +0.20 pp); largest losses: Kecleon -2.62 pp (weighted -0.32 pp), Celebi Mill -4.13 pp (weighted -0.25 pp), 二森林 -4.13 pp (weighted -0.25 pp).

**−Kecleon**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Colorful Whip [ColorlessColorless] 30: Reveal any number of Pokémon from your hand, and this attack does 30 damage for each different type of Pokémon you revealed in this way.”

On frozen 0-copy loss weights, this list is 65.20% ± 0.54%: against start 64.06% ± 0.54%, +1.14 pp, gap SE 0.77%, 1.49 combined SE; against previous 67.38% ± 0.54%, -2.19 pp, gap SE 0.77%, -2.86 combined SE. From the start, largest gains: Doll +2.25 pp (weighted +0.34 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.75 pp (weighted +0.32 pp), Kecleon +1.88 pp (weighted +0.28 pp); largest losses: 二森林 -4.25 pp (weighted -0.26 pp), Iron Thorns -0.88 pp (weighted -0.03 pp). From the previous count, largest gains: Celebi Mill +4.87 pp (weighted +0.32 pp), Doll +0.25 pp (weighted +0.04 pp); largest losses: Kecleon -6.00 pp (weighted -0.88 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.50 pp (weighted -0.83 pp), Set C Standard 60 (Clefairy / Mewtwo) -4.25 pp (weighted -0.25 pp). Unweighted mean 82.78% → 81.65%.

Weighted events per game: colorful_whip: 5.89 → 5.97, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.12, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00. No direct Twin provision counter. Weighted endings: loss:decked 12.44% → 12.33% (-0.11 pp); loss:empty 5.88% → 6.72% (+0.85 pp); loss:prizes 14.27% → 15.74% (+1.46 pp); loss:turn_hp 0.02% → 0.00% (-0.02 pp); loss:turn_prizes 0.01% → 0.02% (+0.01 pp); win:foe_decked 1.23% → 1.06% (-0.17 pp); win:foe_empty 17.27% → 15.99% (-1.28 pp); win:foe_no_basic 0.04% → 0.05% (+0.01 pp); win:prizes 47.02% → 45.81% (-1.22 pp); win:turn_hp 0.09% → 0.05% (-0.05 pp); win:turn_prizes 1.72% → 2.24% (+0.52 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Kecleon, and the largest end-reason shift was loss:prizes (+1.46 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -2.19 pp, gap SE 0.77%, -2.86 combined SE. On this candidate's own loss weights: candidate 65.29% ± 0.54%, undo 67.55% ± 0.54%. 负向提升 +2.26 pp, gap SE 0.76%, 2.97 combined SE; 正向提升 minus 负向提升 -4.44 pp. 悖论提升: no. The played prefix covers 92.66%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Kecleon +6.00 pp (weighted +0.87 pp), Set M Standard 60 (Mew ex / Spiky Energy) +4.50 pp (weighted +0.83 pp), Set C Standard 60 (Clefairy / Mewtwo) +4.25 pp (weighted +0.26 pp); largest losses: Celebi Mill -4.87 pp (weighted -0.27 pp), Doll -0.25 pp (weighted -0.04 pp).

**−Fezandipiti ex**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Flip the Script: Once during your turn, if any of your Pokémon were Knocked Out during your opponent's last turn, you may draw 3 cards. You can't use more than 1 Flip the Script Ability each turn. Cruel Arrow [ColorlessColorlessColorless]: This attack does 100 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)”

On frozen 0-copy loss weights, this list is 65.12% ± 0.54%: against start 64.06% ± 0.54%, +1.06 pp, gap SE 0.76%, 1.39 combined SE; against previous 67.38% ± 0.54%, -2.27 pp, gap SE 0.76%, -2.97 combined SE. From the start, largest gains: Doll +4.13 pp (weighted +0.62 pp), Kecleon +2.00 pp (weighted +0.29 pp), Celebi Mill +2.50 pp (weighted +0.17 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -1.75 pp (weighted -0.10 pp), 二森林 -1.25 pp (weighted -0.08 pp), Set M Standard 60 (Mew ex / Spiky Energy) -0.13 pp (weighted -0.02 pp). From the previous count, largest gains: Doll +2.12 pp (weighted +0.32 pp), Celebi Mill +3.38 pp (weighted +0.22 pp), Iron Thorns +1.75 pp (weighted +0.06 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.38 pp (weighted -1.18 pp), Kecleon -5.87 pp (weighted -0.87 pp), Set C Standard 60 (Clefairy / Mewtwo) -6.25 pp (weighted -0.37 pp). Unweighted mean 82.78% → 81.69%.

Weighted events per game: colorful_whip: 5.89 → 6.00, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.11, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00; flip_the_script: 1.31 → 1.09. No direct Twin provision counter. Weighted endings: loss:decked 12.44% → 11.93% (-0.50 pp); loss:empty 5.88% → 7.58% (+1.71 pp); loss:prizes 14.27% → 15.36% (+1.08 pp); loss:turn_hp 0.02% → 0.00% (-0.02 pp); loss:turn_prizes 0.01% → 0.01% (-0.00 pp); win:foe_decked 1.23% → 1.21% (-0.03 pp); win:foe_empty 17.27% → 16.52% (-0.75 pp); win:foe_no_basic 0.04% → 0.02% (-0.02 pp); win:prizes 47.02% → 45.28% (-1.74 pp); win:turn_hp 0.09% → 0.04% (-0.05 pp); win:turn_prizes 1.72% → 2.05% (+0.32 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Set M Standard 60 (Mew ex / Spiky Energy), and the largest end-reason shift was win:prizes (-1.74 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -2.27 pp, gap SE 0.76%, -2.97 combined SE. On this candidate's own loss weights: candidate 65.07% ± 0.54%, undo 67.51% ± 0.54%. 负向提升 +2.44 pp, gap SE 0.76%, 3.20 combined SE; 正向提升 minus 负向提升 -4.70 pp. 悖论提升: no. The played prefix covers 90.22%; held at candidate rates: thorns, t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +6.38 pp (weighted +1.21 pp), Kecleon +5.87 pp (weighted +0.86 pp), Set C Standard 60 (Clefairy / Mewtwo) +6.25 pp (weighted +0.42 pp); largest losses: Doll -2.12 pp (weighted -0.30 pp), Celebi Mill -3.38 pp (weighted -0.20 pp), 二森林 -0.88 pp (weighted -0.06 pp).

**−M Steelix-EX**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Canyon Axe [MetalColorlessColorlessColorlessColorless] 160: This attack does 10 damage to each of your opponent's Benched Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)”

On frozen 0-copy loss weights, this list is 65.03% ± 0.53%: against start 64.06% ± 0.54%, +0.97 pp, gap SE 0.76%, 1.28 combined SE; against previous 67.38% ± 0.54%, -2.36 pp, gap SE 0.76%, -3.11 combined SE. From the start, largest gains: Kecleon +8.38 pp (weighted +1.23 pp), Doll +1.87 pp (weighted +0.28 pp), Celebi Mill +3.75 pp (weighted +0.25 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.50 pp (weighted -1.02 pp), 二森林 -0.62 pp (weighted -0.04 pp), Mega Starmie -0.62 pp (weighted -0.03 pp). From the previous count, largest gains: Celebi Mill +4.63 pp (weighted +0.31 pp), 二森林 +1.50 pp (weighted +0.09 pp), Kecleon +0.50 pp (weighted +0.07 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -11.75 pp (weighted -2.17 pp), Set C Standard 60 (Clefairy / Mewtwo) -4.38 pp (weighted -0.26 pp), Mega Starmie -3.25 pp (weighted -0.15 pp). Unweighted mean 82.78% → 81.83%.

Weighted events per game: colorful_whip: 5.89 → 6.22, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.14, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00. No direct Twin provision counter. No separate printed-effect counter for M Steelix-EX. Weighted endings: loss:decked 12.44% → 12.17% (-0.27 pp); loss:empty 5.88% → 5.70% (-0.18 pp); loss:prizes 14.27% → 17.07% (+2.80 pp); loss:turn_hp 0.02% → 0.02% (0.00 pp); loss:turn_prizes 0.01% → 0.01% (0.00 pp); win:foe_decked 1.23% → 1.48% (+0.25 pp); win:foe_empty 17.27% → 16.48% (-0.79 pp); win:foe_no_basic 0.04% → 0.04% (+0.00 pp); win:prizes 47.02% → 44.95% (-2.07 pp); win:turn_hp 0.09% → 0.02% (-0.07 pp); win:turn_prizes 1.72% → 2.05% (+0.33 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count rose; the largest absolute foe contribution came from Set M Standard 60 (Mew ex / Spiky Energy), and the largest end-reason shift was loss:prizes (+2.80 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -2.36 pp, gap SE 0.76%, -3.11 combined SE. On this candidate's own loss weights: candidate 64.34% ± 0.54%, undo 67.04% ± 0.55%. 负向提升 +2.70 pp, gap SE 0.77%, 3.51 combined SE; 正向提升 minus 负向提升 -5.05 pp. 悖论提升: no. The played prefix covers 92.58%; held at candidate rates: t60, g, d60, t-unl, s60, h, g30. Reverse largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +11.75 pp (weighted +2.45 pp), Set C Standard 60 (Clefairy / Mewtwo) +4.38 pp (weighted +0.27 pp), Mega Starmie +3.25 pp (weighted +0.16 pp); largest losses: Celebi Mill -4.63 pp (weighted -0.27 pp), 二森林 -1.50 pp (weighted -0.10 pp), Kecleon -0.50 pp (weighted -0.06 pp).

**−Latias ex**. In: “As long as this card is attached to a Pokémon that isn’t a Pokémon V or a Pokémon-GX, it provides ColorlessColorless Energy. If this card is attached to a Pokémon V or a Pokémon-GX, it provides Colorless Energy instead.” Out: “Skyliner: Your Basic Pokémon in play have no Retreat Cost. Eon Blade [PsychicPsychicColorless] 200: During your next turn, this Pokémon can't attack.”

On frozen 0-copy loss weights, this list is 63.55% ± 0.55%: against start 64.06% ± 0.54%, -0.51 pp, gap SE 0.77%, -0.66 combined SE; against previous 67.38% ± 0.54%, -3.83 pp, gap SE 0.77%, -4.98 combined SE. From the start, largest gains: Kecleon +4.25 pp (weighted +0.63 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.50 pp (weighted +0.28 pp), Iron Thorns +3.87 pp (weighted +0.13 pp); largest losses: 二森林 -10.75 pp (weighted -0.67 pp), Celebi Mill -9.25 pp (weighted -0.61 pp), Mill -6.37 pp (weighted -0.53 pp). From the previous count, largest gains: Iron Thorns +2.62 pp (weighted +0.09 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -4.75 pp (weighted -0.88 pp), Mill -9.00 pp (weighted -0.75 pp), Celebi Mill -8.38 pp (weighted -0.56 pp). Unweighted mean 82.78% → 80.53%.

Weighted events per game: colorful_whip: 5.89 → 5.78, twin_colress: 0.00 → 0.00, twin_teammates: 0.13 → 0.15, counter_colress: 0.00 → 0.00, counter_teammates: 0.00 → 0.00; skyliner_retreat: 0.89 → 0.22. No direct Twin provision counter. Weighted endings: loss:decked 12.44% → 14.55% (+2.11 pp); loss:empty 5.88% → 8.10% (+2.23 pp); loss:prizes 14.27% → 13.76% (-0.51 pp); loss:turn_hp 0.02% → 0.02% (-0.00 pp); loss:turn_prizes 0.01% → 0.01% (+0.01 pp); win:foe_decked 1.23% → 1.60% (+0.37 pp); win:foe_empty 17.27% → 14.57% (-2.70 pp); win:foe_no_basic 0.04% → 0.05% (+0.01 pp); win:prizes 47.02% → 45.29% (-1.73 pp); win:turn_hp 0.09% → 0.06% (-0.04 pp); win:turn_prizes 1.72% → 1.98% (+0.26 pp).

Twin can pay both Colorless units of Whip on Kecleon. The recorded Whip count fell; the largest absolute foe contribution came from Set M Standard 60 (Mew ex / Spiky Energy), and the largest end-reason shift was win:foe_empty (-2.70 pp). The engine records Twin searches and Whip attempts, but does not identify which attached card paid an attack.

正向提升 -3.83 pp, gap SE 0.77%, -4.98 combined SE. On this candidate's own loss weights: candidate 63.41% ± 0.54%, undo 67.77% ± 0.53%. 负向提升 +4.36 pp, gap SE 0.76%, 5.73 combined SE; 正向提升 minus 负向提升 -8.19 pp. 悖论提升: no. The played prefix covers 91.05%; held at candidate rates: t60, thorns, g, d60, t-unl, s60, h, g30. Reverse largest gains: Mill +9.00 pp (weighted +0.89 pp), Set M Standard 60 (Mew ex / Spiky Energy) +4.75 pp (weighted +0.83 pp), 二森林 +8.62 pp (weighted +0.78 pp); largest losses: none.

## Kept list by foe

| Foe | A | B | Mean | Δ start |
| --- | ---: | ---: | ---: | ---: |
| Set M Standard 60 (Mew ex / Spiky Energy) | 44.00% | 48.50% | 46.25% | +8.88 pp |
| Doll | 54.50% | 56.50% | 55.50% | +6.13 pp |
| Kecleon | 64.25% | 61.25% | 62.75% | +12.75 pp |
| Mill | 73.50% | 77.00% | 75.25% | +3.50 pp |
| Celebi Mill | 78.25% | 82.00% | 80.12% | +2.62 pp |
| 二森林 | 79.50% | 80.50% | 80.00% | +1.13 pp |
| Set C Standard 60 (Clefairy / Mewtwo) | 86.75% | 81.25% | 84.00% | +4.25 pp |
| Worlds 2026 Hedrick Dragapult | 87.00% | 87.25% | 87.12% | +5.00 pp |
| Chris Brewer Lucario Hariyama | 88.00% | 86.25% | 87.12% | +2.50 pp |
| Mega Starmie | 85.25% | 86.25% | 85.75% | +1.00 pp |
| Iron Thorns | 89.25% | 90.25% | 89.75% | +0.75 pp |
| Set T Standard 60 (Dragapult ex) (parked) | 90.75% | 93.50% | 92.12% | 0.00 pp |
| Carpet Set G (Clefairy / Ledian 60) (parked) | 95.00% | 92.25% | 93.62% | 0.00 pp |
| Set D Standard 60 (Charm Ogerpon) (parked) | 96.25% | 95.25% | 95.75% | 0.00 pp |
| Unlimited Dragapult (Pidgeot / Rotom V) (parked) | 96.50% | 97.75% | 97.12% | 0.00 pp |
| Set S Standard 60 (Floragato hunter) (parked) | 97.75% | 98.25% | 98.00% | 0.00 pp |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) (parked) | 99.50% | 99.25% | 99.38% | 0.00 pp |
| Unlimited 60 (Ambipom Hand Fling) (parked) | 99.75% | 99.75% | 99.75% | 0.00 pp |
