# Kecleon Colress's Tenacity, up to four

The start is the locked Kecleon 60. Colress's Tenacity is zero.

Each step removes one copy and appends one Colress's Tenacity. Every other name still in the list is tried as that cut. The printed sentence: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
The engine parses that sentence as searching the deck for a Stadium card and an Energy card. Kecleon takes Neutralization Zone, the one ACE SPEC Stadium, and the Energy that pays Colorful Whip: Double Colorless Energy while that attack is unpaid, then Counter Energy, then Prism Energy. Jirachi-EX searches Colress's Tenacity while that Stadium or that Energy is still missing.

The script records the sample. It does not assign `SET_KECLEON_NAMES`.

- **Seed**: `20261231`
- **Games per seat**: 400
- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.
- **Weights**: frozen from this locked start, before any added Colress's Tenacity. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.
- **0-copy field**: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- **Active set** (91.07% of the weight): m60, doll, kecleon, mill, celebi, two-forest, c60, t-meta, starmie, l60, thorns
- **Parked**: t60, d60, g, s60, t-unl, h, g30
- **Archived, no row**: a, b, c, d, e, f, s
- **Archived, not a list**: spare (Spare Cards, 4 cards)
- **Not 60 cards, no row**: t (30)
- **Elapsed**: 5413.8s
- **Complete**: True

Parked foes keep the locked list's win rate below. They are not replayed.

| Foe | Weight | Win rate | Seat A | Seat B |
| :--- | ---: | ---: | ---: | ---: |
| Set T Standard 60 (Dragapult ex) | 3.03% | 88.88% | 346/400 | 365/400 |
| Set D Standard 60 (Charm Ogerpon) | 2.11% | 92.25% | 376/400 | 362/400 |
| Carpet Set G (Clefairy / Ledian 60) | 1.74% | 93.62% | 372/400 | 377/400 |
| Set S Standard 60 (Floragato hunter) | 0.95% | 96.50% | 389/400 | 383/400 |
| Unlimited Dragapult (Pidgeot / Rotom V) | 0.82% | 97.00% | 389/400 | 387/400 |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 0.20% | 99.25% | 396/400 | 398/400 |
| Unlimited 60 (Ambipom Hand Fling) | 0.07% | 99.75% | 399/400 | 399/400 |

## Start weights

| Foe | Win rate | Weight |
| :--- | ---: | ---: |
| Set M Standard 60 (Mew ex / Spiky Energy) | 34.25% | 17.93% |
| Doll | 49.12% | 13.87% |
| Kecleon | 50.00% | 13.63% |
| Mill | 67.00% | 9.00% |
| Celebi Mill | 74.75% | 6.88% |
| 二森林 | 74.75% | 6.88% |
| Set C Standard 60 (Clefairy / Mewtwo) | 79.75% | 5.52% |
| Worlds 2026 Hedrick Dragapult | 81.75% | 4.98% |
| Mega Starmie | 81.88% | 4.94% |
| Chris Brewer Lucario Hariyama | 84.50% | 4.23% |
| Iron Thorns | 88.25% | 3.20% |
| Set T Standard 60 (Dragapult ex) | 88.88% | 3.03% |
| Set D Standard 60 (Charm Ogerpon) | 92.25% | 2.11% |
| Carpet Set G (Clefairy / Ledian 60) | 93.62% | 1.74% |
| Set S Standard 60 (Floragato hunter) | 96.50% | 0.95% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 97.00% | 0.82% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 99.25% | 0.20% |
| Unlimited 60 (Ambipom Hand Fling) | 99.75% | 0.07% |

Unweighted mean of the locked start: 79.62%. Worst foe: Set M Standard 60 (Mew ex / Spiky Energy) 34.25%.

## Path

Each step keeps the first cut in weighted-rate order that is not a 悖论提升. When every finished cut is one, the step keeps the largest 正向提升 minus 负向提升. The next count is played only in that case. The kept cut on this seed sits a little high.

| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | 正向 | 负向 | 悖论 | Colress | Jirachi | Whip | Zone |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| 0 | — | 63.27% | 0.52% | 79.62% | Set M Standard 60 (Mew ex / Spiky Energy) 34.25% | +0.00 pp | — | — | — | — | 0.00 | 0.87 | 5.74 | 4.82 |
| 1 | Energy Loto | 64.59% | 0.52% | 80.53% | Set M Standard 60 (Mew ex / Spiky Energy) 35.50% | +1.32 pp | +1.32 pp | +1.32 pp | -1.24 pp | no | 0.43 | 0.90 | 5.84 | 5.95 |

## Decision

Kept 1 Colress's Tenacity. Weighted 64.59% against the locked start at 63.27% (+1.32 pp). This is the first cut, in weighted-rate order, that is not a 悖论提升. 正向提升 +1.32 pp, 负向提升 -1.24 pp. The qualifying cut on this seed sits a little high. Count 1 played Colress's Tenacity 0.43 times per game. The locked start played it 0.00 times per game. 悖论提升 check. 负向提升 is -1.24 pp. Weights are the loss rates of this list. The 90% prefix is the 11 foes played on both lists and leaves out the parked foes: Set T Standard 60 (Dragapult ex), Carpet Set H (Team Rocket's Zapdos / Pikachu 60), Set D Standard 60 (Charm Ogerpon), Unlimited Dragapult (Pidgeot / Rotom V), Unlimited 60 (Ambipom Hand Fling), Set S Standard 60 (Floragato hunter), Carpet Set G (Clefairy / Ledian 60). This list scores 64.17% and the reverse list scores 62.94% (-1.24 pp, gap SE 0.75%, -1.66 combined standard errors). The 90% prefix covers 90.65%: Set M Standard 60 (Mew ex / Spiky Energy), Doll, Kecleon, Mill, Celebi Mill, 二森林, Set C Standard 60 (Clefairy / Mewtwo), Worlds 2026 Hedrick Dragapult, Mega Starmie, Chris Brewer Lucario Hariyama, Iron Thorns. Largest reverse gains: Celebi Mill +1.13 pp (contribution +0.08 pp), 二森林 +0.25 pp (contribution +0.02 pp), Iron Thorns +0.12 pp (contribution +0.00 pp). Largest reverse losses: Mill -4.25 pp (contribution -0.35 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.25 pp (contribution -0.23 pp), Doll -1.25 pp (contribution -0.18 pp). Foes outside that prefix stay at this list's rate: Set T Standard 60 (Dragapult ex), Set D Standard 60 (Charm Ogerpon), Carpet Set G (Clefairy / Ledian 60), Set S Standard 60 (Floragato hunter), Unlimited Dragapult (Pidgeot / Rotom V), Carpet Set H (Team Rocket's Zapdos / Pikachu 60), Unlimited 60 (Ambipom Hand Fling). The reverse rate is not higher, so this cut is not a 悖论提升.

Counts on the kept list:

- Arven ×4
- Double Colorless Energy ×4
- Dual Ball ×4
- Kecleon ×4
- Prism Energy ×4
- Teammates ×4
- Counter Energy ×3
- Poké Radar ×3
- Psychic Energy ×3
- Fezandipiti ex ×2
- Hoopa-EX ×2
- Nest Ball ×2
- Penny ×2
- Rescue Scarf ×2
- Boss's Orders ×1
- Colress's Tenacity ×1
- Fire Energy ×1
- Jirachi-EX ×1
- Latias ex ×1
- Luxury Ball ×1
- M Gardevoir-EX ×1
- M Latios-EX ×1
- M Manectric-EX ×1
- M Sceptile-EX ×1
- M Steelix-EX ×1
- M Tyranitar-EX ×1
- Neutralization Zone ×1
- Night Stretcher ×1
- Scoop Up Net ×1
- Special Charge ×1
- Volcanion-EX ×1

## Step 1

List entering this step: weighted 63.27% ± 0.52%. Each row replaces one copy of that card with Colress's Tenacity.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | 正向 | 负向 | 悖论 | Colress | Jirachi | Whip | Zone |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| Energy Loto | 1 | 64.59% | 0.52% | 80.53% | Set M Standard 60 (Mew ex / Spiky Energy) 35.50% | +1.32 pp | +1.32 pp | -1.24 pp | no | 0.43 | 0.90 | 5.84 | 5.95 |
| Rescue Scarf | 2 | 64.48% | 0.52% | 80.36% | Set M Standard 60 (Mew ex / Spiky Energy) 34.75% | +1.21 pp | +1.21 pp | -0.96 pp | no | 0.40 | 0.86 | 5.81 | 5.74 |
| Fire Energy | 1 | 64.36% | 0.52% | 80.38% | Set M Standard 60 (Mew ex / Spiky Energy) 37.25% | +1.09 pp | +1.09 pp | 0.00 pp | unfinished | 0.41 | 0.87 | 5.91 | 5.59 |
| M Sceptile-EX | 1 | 64.22% | 0.52% | 80.24% | Set M Standard 60 (Mew ex / Spiky Energy) 34.25% | +0.95 pp | +0.95 pp | -0.86 pp | no | 0.40 | 0.90 | 5.95 | 6.62 |
| Arven | 4 | 64.18% | 0.52% | 80.11% | Set M Standard 60 (Mew ex / Spiky Energy) 37.25% | +0.91 pp | +0.91 pp | -0.79 pp | no | 0.40 | 0.87 | 5.81 | 5.62 |
| Jirachi-EX | 1 | 64.12% | 0.52% | 80.06% | Set M Standard 60 (Mew ex / Spiky Energy) 33.75% | +0.86 pp | +0.86 pp | 0.00 pp | unfinished | 0.21 | 0.09 | 5.81 | 5.63 |
| M Manectric-EX | 1 | 64.10% | 0.52% | 80.12% | Set M Standard 60 (Mew ex / Spiky Energy) 33.88% | +0.84 pp | +0.84 pp | -0.74 pp | no | 0.40 | 0.90 | 5.96 | 6.32 |
| Hoopa-EX | 2 | 63.99% | 0.52% | 79.69% | Set M Standard 60 (Mew ex / Spiky Energy) 34.50% | +0.72 pp | +0.72 pp | -0.54 pp | no | 0.40 | 0.90 | 5.93 | 6.68 |
| Psychic Energy | 3 | 63.92% | 0.52% | 80.20% | Set M Standard 60 (Mew ex / Spiky Energy) 34.62% | +0.66 pp | +0.66 pp | 0.00 pp | unfinished | 0.41 | 0.87 | 5.85 | 5.93 |
| Prism Energy | 4 | 63.73% | 0.53% | 79.85% | Set M Standard 60 (Mew ex / Spiky Energy) 37.12% | +0.46 pp | +0.46 pp | -0.38 pp | no | 0.40 | 0.85 | 5.70 | 5.61 |
| M Tyranitar-EX | 1 | 63.72% | 0.52% | 80.24% | Set M Standard 60 (Mew ex / Spiky Energy) 32.75% | +0.45 pp | +0.45 pp | -0.30 pp | no | 0.41 | 0.90 | 5.96 | 6.41 |
| Poké Radar | 3 | 63.53% | 0.52% | 79.74% | Set M Standard 60 (Mew ex / Spiky Energy) 33.50% | +0.26 pp | +0.26 pp | -0.12 pp | no | 0.39 | 0.84 | 5.78 | 6.04 |
| Dual Ball | 4 | 63.51% | 0.52% | 79.58% | Set M Standard 60 (Mew ex / Spiky Energy) 35.25% | +0.24 pp | +0.24 pp | -0.11 pp | no | 0.39 | 0.85 | 5.80 | 6.91 |
| Scoop Up Net | 1 | 63.43% | 0.52% | 79.71% | Set M Standard 60 (Mew ex / Spiky Energy) 33.50% | +0.16 pp | +0.16 pp | 0.00 pp | unfinished | 0.37 | 0.67 | 5.91 | 6.52 |
| Teammates | 4 | 63.34% | 0.52% | 79.59% | Set M Standard 60 (Mew ex / Spiky Energy) 34.12% | +0.08 pp | +0.08 pp | +0.02 pp | yes | 0.42 | 0.85 | 5.78 | 5.66 |
| Penny | 2 | 63.28% | 0.52% | 79.88% | Set M Standard 60 (Mew ex / Spiky Energy) 31.37% | +0.01 pp | +0.01 pp | +0.10 pp | yes | 0.40 | 0.84 | 5.86 | 6.41 |
| Luxury Ball | 1 | 63.19% | 0.52% | 79.58% | Set M Standard 60 (Mew ex / Spiky Energy) 32.12% | -0.08 pp | -0.08 pp | 0.00 pp | unfinished | 0.40 | 0.87 | 5.89 | 6.46 |
| Nest Ball | 2 | 63.18% | 0.53% | 79.47% | Set M Standard 60 (Mew ex / Spiky Energy) 36.12% | -0.09 pp | -0.09 pp | 0.00 pp | unfinished | 0.40 | 0.86 | 5.70 | 5.92 |
| Volcanion-EX | 1 | 63.10% | 0.51% | 79.69% | Set M Standard 60 (Mew ex / Spiky Energy) 27.50% | -0.17 pp | -0.17 pp | +0.59 pp | yes | 0.41 | 0.89 | 5.96 | 7.08 |
| Special Charge | 1 | 62.95% | 0.52% | 79.78% | Set M Standard 60 (Mew ex / Spiky Energy) 33.12% | -0.32 pp | -0.32 pp | 0.00 pp | unfinished | 0.41 | 0.86 | 5.75 | 6.39 |
| Counter Energy | 3 | 62.91% | 0.52% | 79.68% | Set M Standard 60 (Mew ex / Spiky Energy) 33.25% | -0.35 pp | -0.35 pp | +0.44 pp | yes | 0.41 | 0.87 | 5.79 | 6.10 |
| Night Stretcher | 1 | 62.54% | 0.52% | 79.38% | Set M Standard 60 (Mew ex / Spiky Energy) 30.25% | -0.73 pp | -0.73 pp | 0.00 pp | unfinished | 0.40 | 0.84 | 5.78 | 6.00 |
| M Latios-EX | 1 | 62.45% | 0.52% | 79.58% | Set M Standard 60 (Mew ex / Spiky Energy) 31.00% | -0.82 pp | -0.82 pp | +1.06 pp | yes | 0.41 | 0.89 | 5.94 | 5.99 |
| Boss's Orders | 1 | 62.44% | 0.52% | 79.43% | Set M Standard 60 (Mew ex / Spiky Energy) 37.50% | -0.83 pp | -0.83 pp | 0.00 pp | unfinished | 0.42 | 0.88 | 5.87 | 6.21 |
| Neutralization Zone | 1 | 62.01% | 0.52% | 78.44% | Set M Standard 60 (Mew ex / Spiky Energy) 29.25% | -1.26 pp | -1.26 pp | +1.66 pp | yes | 0.18 | 0.88 | 5.66 | 0.42 |
| Fezandipiti ex | 2 | 61.79% | 0.52% | 78.87% | Set M Standard 60 (Mew ex / Spiky Energy) 29.12% | -1.47 pp | -1.47 pp | 0.00 pp | unfinished | 0.40 | 0.84 | 5.78 | 6.24 |
| M Steelix-EX | 1 | 61.34% | 0.51% | 78.53% | Set M Standard 60 (Mew ex / Spiky Energy) 23.38% | -1.93 pp | -1.93 pp | +2.47 pp | yes | 0.40 | 0.89 | 6.06 | 7.23 |
| Double Colorless Energy | 4 | 61.28% | 0.51% | 78.84% | Set M Standard 60 (Mew ex / Spiky Energy) 29.12% | -1.99 pp | -1.99 pp | +2.23 pp | yes | 0.42 | 0.87 | 5.80 | 6.41 |
| Latias ex | 1 | 61.18% | 0.53% | 78.03% | Set M Standard 60 (Mew ex / Spiky Energy) 34.88% | -2.09 pp | -2.09 pp | +2.62 pp | yes | 0.40 | 0.91 | 5.48 | 5.56 |
| M Gardevoir-EX | 1 | 61.14% | 0.51% | 78.70% | Set M Standard 60 (Mew ex / Spiky Energy) 25.00% | -2.13 pp | -2.13 pp | +2.42 pp | yes | 0.40 | 0.91 | 6.04 | 7.48 |
| Kecleon | 4 | 60.72% | 0.52% | 78.08% | Set M Standard 60 (Mew ex / Spiky Energy) 30.00% | -2.55 pp | -2.55 pp | +2.78 pp | yes | 0.40 | 0.87 | 5.65 | 6.33 |

Kept −Energy Loto because it is the first cut in weighted-rate order that is not a 悖论提升. Colress's Tenacity at 64.59% (正向提升 +1.32 pp, 负向提升 -1.24 pp, +1.32 pp against the previous count, 1.80 combined standard errors).

悖论提升 check. 负向提升 is -1.24 pp. Weights are the loss rates of this list. The 90% prefix is the 11 foes played on both lists and leaves out the parked foes: Set T Standard 60 (Dragapult ex), Carpet Set H (Team Rocket's Zapdos / Pikachu 60), Set D Standard 60 (Charm Ogerpon), Unlimited Dragapult (Pidgeot / Rotom V), Unlimited 60 (Ambipom Hand Fling), Set S Standard 60 (Floragato hunter), Carpet Set G (Clefairy / Ledian 60). This list scores 64.17% and the reverse list scores 62.94% (-1.24 pp, gap SE 0.75%, -1.66 combined standard errors). The 90% prefix covers 90.65%: Set M Standard 60 (Mew ex / Spiky Energy), Doll, Kecleon, Mill, Celebi Mill, 二森林, Set C Standard 60 (Clefairy / Mewtwo), Worlds 2026 Hedrick Dragapult, Mega Starmie, Chris Brewer Lucario Hariyama, Iron Thorns. Largest reverse gains: Celebi Mill +1.13 pp (contribution +0.08 pp), 二森林 +0.25 pp (contribution +0.02 pp), Iron Thorns +0.12 pp (contribution +0.00 pp). Largest reverse losses: Mill -4.25 pp (contribution -0.35 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.25 pp (contribution -0.23 pp), Doll -1.25 pp (contribution -0.18 pp). Foes outside that prefix stay at this list's rate: Set T Standard 60 (Dragapult ex), Set D Standard 60 (Charm Ogerpon), Carpet Set G (Clefairy / Ledian 60), Set S Standard 60 (Floragato hunter), Unlimited Dragapult (Pidgeot / Rotom V), Carpet Set H (Team Rocket's Zapdos / Pikachu 60), Unlimited 60 (Ambipom Hand Fling). The reverse rate is not higher, so this cut is not a 悖论提升.

Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Energy Loto: Look at the top 7 cards of your deck. You may reveal an Energy card you find there and put it into your hand. Shuffle the other cards back into your deck.
Against the start the weighted rate moves +1.32 pp (1.80 combined standard errors, gap SE 0.74%). Against the previous count it moves +1.32 pp (1.80 combined standard errors, gap SE 0.74%).
Largest gains: Mill +4.25 pp (contribution +0.38 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.25 pp (contribution +0.22 pp), Doll +1.25 pp (contribution +0.17 pp).
Largest losses: Celebi Mill -1.13 pp (contribution -0.08 pp), 二森林 -0.25 pp (contribution -0.02 pp), Iron Thorns -0.12 pp (contribution -0.00 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.43 per game. Stellar Guidance 0.87 → 0.90 per game. Colorful Whip 5.74 → 5.84 per game. Neutralization Zone prevention 4.82 → 5.95 per game. Arven 2.61 → 2.40 per game. The sample has no counter for Energy Loto. That Item looks at the top 7 cards and may take an Energy card. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 62.15%, empty 6.80% → 5.13%, foe_empty 15.75% → 16.29%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 60.27% → 62.15%, empty 6.80% → 5.13%, foe_empty 15.75% → 16.29%.

−Arven moves +0.91 pp against the list entering this step, 1.23 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +0.91 pp (1.23 combined standard errors, gap SE 0.74%). Against the previous count it moves +0.91 pp (1.23 combined standard errors, gap SE 0.74%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.00 pp (contribution +0.54 pp), Mill +4.13 pp (contribution +0.37 pp), 二森林 +3.50 pp (contribution +0.24 pp).
Largest losses: Kecleon -2.00 pp (contribution -0.27 pp), Set C Standard 60 (Clefairy / Mewtwo) -2.12 pp (contribution -0.12 pp), Chris Brewer Lucario Hariyama -0.75 pp (contribution -0.03 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.40 per game. Stellar Guidance 0.87 → 0.87 per game. Colorful Whip 5.74 → 5.81 per game. Neutralization Zone prevention 4.82 → 5.62 per game. Arven 2.61 → 2.11 per game. The sample has no separate counter for −Arven. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: foe_empty 15.75% → 16.30%, decked 13.53% → 12.86%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: foe_empty 15.75% → 16.30%, decked 13.53% → 12.86%.

−Boss's Orders moves -0.83 pp against the list entering this step, -1.12 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Boss's Orders: Switch in 1 of your opponent's Benched Pokémon to the Active Spot.
Against the start the weighted rate moves -0.83 pp (-1.12 combined standard errors, gap SE 0.74%). Against the previous count it moves -0.83 pp (-1.12 combined standard errors, gap SE 0.74%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.25 pp (contribution +0.58 pp), Mill +3.50 pp (contribution +0.31 pp), Celebi Mill +3.00 pp (contribution +0.21 pp).
Largest losses: Kecleon -7.75 pp (contribution -1.06 pp), Doll -6.13 pp (contribution -0.85 pp), Set C Standard 60 (Clefairy / Mewtwo) -2.25 pp (contribution -0.12 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.42 per game. Stellar Guidance 0.87 → 0.88 per game. Colorful Whip 5.74 → 5.87 per game. Neutralization Zone prevention 4.82 → 6.21 per game. Arven 2.61 → 2.40 per game. The sample has no separate counter for −Boss's Orders. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 59.59%, foe_empty 15.75% → 16.53%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 60.27% → 59.59%, foe_empty 15.75% → 16.53%.

−Double Colorless Energy moves -1.99 pp against the list entering this step, -2.72 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Double Colorless Energy: Double Colorless Energy provides ColorlessColorless Energy.
Against the start the weighted rate moves -1.99 pp (-2.72 combined standard errors, gap SE 0.73%). Against the previous count it moves -1.99 pp (-2.72 combined standard errors, gap SE 0.73%).
Largest gains: Mill +2.12 pp (contribution +0.19 pp), Celebi Mill +2.62 pp (contribution +0.18 pp), 二森林 +1.87 pp (contribution +0.13 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.13 pp (contribution -0.92 pp), Kecleon -5.13 pp (contribution -0.70 pp), Doll -3.63 pp (contribution -0.50 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.42 per game. Stellar Guidance 0.87 → 0.87 per game. Colorful Whip 5.74 → 5.80 per game. Neutralization Zone prevention 4.82 → 6.41 per game. Arven 2.61 → 2.44 per game. The sample has no separate counter for −Double Colorless Energy. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: turn_prizes 2.01% → 1.46%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: turn_prizes 2.01% → 1.46%.

−Fezandipiti ex moves -1.47 pp against the list entering this step, -2.01 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Fezandipiti ex: Flip the Script: Once during your turn, if any of your Pokémon were Knocked Out during your opponent's last turn, you may draw 3 cards. You can't use more than 1 Flip the Script Ability each turn. Cruel Arrow [ColorlessColorlessColorless]: This attack does 100 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)
Against the start the weighted rate moves -1.47 pp (-2.01 combined standard errors, gap SE 0.73%). Against the previous count it moves -1.47 pp (-2.01 combined standard errors, gap SE 0.73%).
Largest gains: Mill +6.00 pp (contribution +0.54 pp), Celebi Mill +2.75 pp (contribution +0.19 pp), 二森林 +0.62 pp (contribution +0.04 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.13 pp (contribution -0.92 pp), Kecleon -4.75 pp (contribution -0.65 pp), Set C Standard 60 (Clefairy / Mewtwo) -5.87 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.40 per game. Stellar Guidance 0.87 → 0.84 per game. Colorful Whip 5.74 → 5.78 per game. Neutralization Zone prevention 4.82 → 6.24 per game. Arven 2.61 → 2.33 per game. The sample has no separate counter for −Fezandipiti ex. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 59.11%, empty 6.80% → 7.83%, foe_empty 15.75% → 16.89%, decked 13.53% → 12.74%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 60.27% → 59.11%, empty 6.80% → 7.83%, foe_empty 15.75% → 16.89%, decked 13.53% → 12.74%.

−Fire Energy moves +1.09 pp against the list entering this step, 1.48 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Fire Energy: Basic Fire Energy.
Against the start the weighted rate moves +1.09 pp (1.48 combined standard errors, gap SE 0.74%). Against the previous count it moves +1.09 pp (1.48 combined standard errors, gap SE 0.74%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.00 pp (contribution +0.54 pp), Mill +3.75 pp (contribution +0.34 pp), Kecleon +2.12 pp (contribution +0.29 pp).
Largest losses: Doll -3.75 pp (contribution -0.52 pp), Chris Brewer Lucario Hariyama -2.12 pp (contribution -0.09 pp), 二森林 -0.25 pp (contribution -0.02 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.41 per game. Stellar Guidance 0.87 → 0.87 per game. Colorful Whip 5.74 → 5.91 per game. Neutralization Zone prevention 4.82 → 5.59 per game. Arven 2.61 → 2.38 per game. The sample has no separate counter for −Fire Energy. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 61.01%, turn_prizes 2.01% → 1.45%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 60.27% → 61.01%, turn_prizes 2.01% → 1.45%.

−Jirachi-EX moves +0.86 pp against the list entering this step, 1.16 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Jirachi-EX: Stellar Guidance: When you play this Pokémon from your hand onto your Bench, you may search your deck for a Supporter card, reveal it, and put it into your hand. Shuffle your deck afterward. Hypnostrike [MetalColorlessColorless] 60: Both this Pokémon and the Defending Pokémon are now Asleep.
Against the start the weighted rate moves +0.86 pp (1.16 combined standard errors, gap SE 0.74%). Against the previous count it moves +0.86 pp (1.16 combined standard errors, gap SE 0.74%).
Largest gains: Doll +7.00 pp (contribution +0.97 pp), Mill +4.63 pp (contribution +0.42 pp), Celebi Mill +4.87 pp (contribution +0.34 pp).
Largest losses: Kecleon -3.63 pp (contribution -0.49 pp), 二森林 -2.38 pp (contribution -0.16 pp), Chris Brewer Lucario Hariyama -2.62 pp (contribution -0.11 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.21 per game. Stellar Guidance 0.87 → 0.09 per game. Colorful Whip 5.74 → 5.81 per game. Neutralization Zone prevention 4.82 → 5.63 per game. Arven 2.61 → 2.26 per game. The sample has no separate counter for −Jirachi-EX. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: empty 6.80% → 8.52%, decked 13.53% → 11.95%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: empty 6.80% → 8.52%, decked 13.53% → 11.95%.

−Kecleon moves -2.55 pp against the list entering this step, -3.46 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Kecleon: Colorful Whip [ColorlessColorless] 30: Reveal any number of Pokémon from your hand, and this attack does 30 damage for each different type of Pokémon you revealed in this way.
Against the start the weighted rate moves -2.55 pp (-3.46 combined standard errors, gap SE 0.74%). Against the previous count it moves -2.55 pp (-3.46 combined standard errors, gap SE 0.74%).
Largest gains: Mill +2.25 pp (contribution +0.20 pp), Celebi Mill +0.75 pp (contribution +0.05 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -4.25 pp (contribution -0.76 pp), Kecleon -4.50 pp (contribution -0.61 pp), Set C Standard 60 (Clefairy / Mewtwo) -9.00 pp (contribution -0.50 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.40 per game. Stellar Guidance 0.87 → 0.87 per game. Colorful Whip 5.74 → 5.65 per game. Neutralization Zone prevention 4.82 → 6.33 per game. Arven 2.61 → 2.41 per game. The sample has no separate counter for −Kecleon. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 58.93%, empty 6.80% → 7.67%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 60.27% → 58.93%, empty 6.80% → 7.67%.

−Latias ex moves -2.09 pp against the list entering this step, -2.81 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Latias ex: Skyliner: Your Basic Pokémon in play have no Retreat Cost. Eon Blade [PsychicPsychicColorless] 200: During your next turn, this Pokémon can't attack.
Against the start the weighted rate moves -2.09 pp (-2.81 combined standard errors, gap SE 0.74%). Against the previous count it moves -2.09 pp (-2.81 combined standard errors, gap SE 0.74%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +0.62 pp (contribution +0.11 pp), Mega Starmie +1.12 pp (contribution +0.06 pp), Kecleon +0.25 pp (contribution +0.03 pp).
Largest losses: 二森林 -12.38 pp (contribution -0.85 pp), Celebi Mill -8.88 pp (contribution -0.61 pp), Mill -5.25 pp (contribution -0.47 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.40 per game. Stellar Guidance 0.87 → 0.91 per game. Colorful Whip 5.74 → 5.48 per game. Neutralization Zone prevention 4.82 → 5.56 per game. Arven 2.61 → 2.43 per game. The sample has no separate counter for −Latias ex. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 56.96%, empty 6.80% → 8.47%, foe_empty 15.75% → 15.20%, decked 13.53% → 15.66%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 60.27% → 56.96%, empty 6.80% → 8.47%, foe_empty 15.75% → 15.20%, decked 13.53% → 15.66%.

−M Gardevoir-EX moves -2.13 pp against the list entering this step, -2.93 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −M Gardevoir-EX: Despair Ray [FairyColorless] 110: Discard as many of your Benched Pokémon as you like. This attack does 10 more damage for each Benched Pokémon you discarded in this way.
Against the start the weighted rate moves -2.13 pp (-2.93 combined standard errors, gap SE 0.73%). Against the previous count it moves -2.13 pp (-2.93 combined standard errors, gap SE 0.73%).
Largest gains: Mill +3.37 pp (contribution +0.30 pp), Celebi Mill +2.62 pp (contribution +0.18 pp), Worlds 2026 Hedrick Dragapult +0.12 pp (contribution +0.01 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -9.25 pp (contribution -1.66 pp), Kecleon -3.00 pp (contribution -0.41 pp), Set C Standard 60 (Clefairy / Mewtwo) -4.63 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.40 per game. Stellar Guidance 0.87 → 0.91 per game. Colorful Whip 5.74 → 6.04 per game. Neutralization Zone prevention 4.82 → 7.48 per game. Arven 2.61 → 2.47 per game. The sample has no separate counter for −M Gardevoir-EX. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 61.12%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 60.27% → 61.12%.

−M Latios-EX moves -0.82 pp against the list entering this step, -1.11 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −M Latios-EX: Sonic Ace [WaterPsychicColorless]: Discard 2 Energy attached to this Pokémon. This attack does 120 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)
Against the start the weighted rate moves -0.82 pp (-1.11 combined standard errors, gap SE 0.73%). Against the previous count it moves -0.82 pp (-1.11 combined standard errors, gap SE 0.73%).
Largest gains: Mill +3.75 pp (contribution +0.34 pp), Celebi Mill +4.12 pp (contribution +0.28 pp), Mega Starmie +3.00 pp (contribution +0.15 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -3.25 pp (contribution -0.58 pp), Doll -4.13 pp (contribution -0.57 pp), Kecleon -2.75 pp (contribution -0.37 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.41 per game. Stellar Guidance 0.87 → 0.89 per game. Colorful Whip 5.74 → 5.94 per game. Neutralization Zone prevention 4.82 → 5.99 per game. Arven 2.61 → 2.42 per game. The sample has no separate counter for −M Latios-EX. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 60.99%, turn_prizes 2.01% → 1.37%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 60.27% → 60.99%, turn_prizes 2.01% → 1.37%.

−M Manectric-EX moves +0.84 pp against the list entering this step, 1.14 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −M Manectric-EX: Turbo Bolt [LightningColorless] 110: Attach 2 basic Energy cards from your discard pile to 1 of your Benched Pokémon.
Against the start the weighted rate moves +0.84 pp (1.14 combined standard errors, gap SE 0.74%). Against the previous count it moves +0.84 pp (1.14 combined standard errors, gap SE 0.74%).
Largest gains: Kecleon +3.12 pp (contribution +0.43 pp), Celebi Mill +3.87 pp (contribution +0.27 pp), Mill +2.62 pp (contribution +0.24 pp).
Largest losses: Set C Standard 60 (Clefairy / Mewtwo) -1.62 pp (contribution -0.09 pp), Set M Standard 60 (Mew ex / Spiky Energy) -0.38 pp (contribution -0.07 pp), Doll -0.38 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.40 per game. Stellar Guidance 0.87 → 0.90 per game. Colorful Whip 5.74 → 5.96 per game. Neutralization Zone prevention 4.82 → 6.32 per game. Arven 2.61 → 2.40 per game. The sample has no separate counter for −M Manectric-EX. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 61.62%, decked 13.53% → 12.95%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 60.27% → 61.62%, decked 13.53% → 12.95%.

−M Sceptile-EX moves +0.95 pp against the list entering this step, 1.29 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −M Sceptile-EX: Jagged Saber [GrassColorless] 100: You may attach up to 2 Grass Energy cards from your hand to your Benched Pokémon in any way you like. If you attached Energy to a Pokémon in this way, heal all damage from that Pokémon.
Against the start the weighted rate moves +0.95 pp (1.29 combined standard errors, gap SE 0.74%). Against the previous count it moves +0.95 pp (1.29 combined standard errors, gap SE 0.74%).
Largest gains: Kecleon +2.62 pp (contribution +0.36 pp), Celebi Mill +3.87 pp (contribution +0.27 pp), Mill +2.62 pp (contribution +0.24 pp).
Largest losses: Set C Standard 60 (Clefairy / Mewtwo) -2.12 pp (contribution -0.12 pp), Doll -0.38 pp (contribution -0.05 pp), Iron Thorns -0.50 pp (contribution -0.02 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.40 per game. Stellar Guidance 0.87 → 0.90 per game. Colorful Whip 5.74 → 5.95 per game. Neutralization Zone prevention 4.82 → 6.62 per game. Arven 2.61 → 2.40 per game. The sample has no separate counter for −M Sceptile-EX. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 61.48%, decked 13.53% → 12.95%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 60.27% → 61.48%, decked 13.53% → 12.95%.

−M Steelix-EX moves -1.93 pp against the list entering this step, -2.66 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −M Steelix-EX: Canyon Axe [MetalColorlessColorlessColorlessColorless] 160: This attack does 10 damage to each of your opponent's Benched Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)
Against the start the weighted rate moves -1.93 pp (-2.66 combined standard errors, gap SE 0.73%). Against the previous count it moves -1.93 pp (-2.66 combined standard errors, gap SE 0.73%).
Largest gains: Mill +6.12 pp (contribution +0.55 pp), Kecleon +1.75 pp (contribution +0.24 pp), Celebi Mill +0.75 pp (contribution +0.05 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -10.88 pp (contribution -1.95 pp), Set C Standard 60 (Clefairy / Mewtwo) -6.37 pp (contribution -0.35 pp), Iron Thorns -6.12 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.40 per game. Stellar Guidance 0.87 → 0.89 per game. Colorful Whip 5.74 → 6.06 per game. Neutralization Zone prevention 4.82 → 7.23 per game. Arven 2.61 → 2.46 per game. The sample has no separate counter for −M Steelix-EX. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 60.90%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 60.27% → 60.90%.

−Neutralization Zone moves -1.26 pp against the list entering this step, -1.71 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Neutralization Zone: You can't have more than 1 ACE SPEC card in your deck. Prevent all damage done to Pokémon that don't have a Rule Box (both yours and your opponent's) by attacks from the opponent's Pokémon ex and Pokémon V. (Pokémon ex, Pokémon V, etc. have Rule Boxes.) This card can't be put into your hand or deck from the discard pile.
Against the start the weighted rate moves -1.26 pp (-1.71 combined standard errors, gap SE 0.73%). Against the previous count it moves -1.26 pp (-1.71 combined standard errors, gap SE 0.73%).
Largest gains: Kecleon +3.87 pp (contribution +0.53 pp), Mill +3.37 pp (contribution +0.30 pp), Celebi Mill +2.50 pp (contribution +0.17 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.00 pp (contribution -0.90 pp), Set C Standard 60 (Clefairy / Mewtwo) -5.75 pp (contribution -0.32 pp), Chris Brewer Lucario Hariyama -7.00 pp (contribution -0.30 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.18 per game. Stellar Guidance 0.87 → 0.88 per game. Colorful Whip 5.74 → 5.66 per game. Neutralization Zone prevention 4.82 → 0.42 per game. Arven 2.61 → 2.47 per game. The sample has no separate counter for −Neutralization Zone. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: foe_empty 15.75% → 16.54%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_empty 15.75% → 16.54%.

−Rescue Scarf moves +1.21 pp against the list entering this step, 1.65 combined standard errors. Colress's Tenacity: Search your deck for a Stadium card and an Energy card, reveal them, and put them into your hand. Then, shuffle your deck.
Cut, −Rescue Scarf: If the Pokémon this card is attached to is Knocked Out by damage from an attack, put that Pokémon into your hand. (Discard all cards attached to that Pokémon.)
Against the start the weighted rate moves +1.21 pp (1.65 combined standard errors, gap SE 0.74%). Against the previous count it moves +1.21 pp (1.65 combined standard errors, gap SE 0.74%).
Largest gains: Mill +7.87 pp (contribution +0.71 pp), Celebi Mill +5.50 pp (contribution +0.38 pp), Doll +2.00 pp (contribution +0.28 pp).
Largest losses: Kecleon -1.62 pp (contribution -0.22 pp), Chris Brewer Lucario Hariyama -1.87 pp (contribution -0.08 pp), Set C Standard 60 (Clefairy / Mewtwo) -0.75 pp (contribution -0.04 pp).
The unweighted mean keeps the same cut.
Colress's Tenacity 0.00 → 0.40 per game. Stellar Guidance 0.87 → 0.86 per game. Colorful Whip 5.74 → 5.81 per game. Neutralization Zone prevention 4.82 → 5.74 per game. Arven 2.61 → 2.38 per game. The sample has no separate counter for −Rescue Scarf. colorful_whip, neutralization_zone, and arven have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 60.27% → 60.86%, decked 13.53% → 12.11%.
Colress's Tenacity searches the deck for a Stadium card and an Energy card. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 60.27% → 60.86%, decked 13.53% → 12.11%.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Set M Standard 60 (Mew ex / Spiky Energy) | 125/400 | 159/400 | 35.50% | +1.25 pp | 17.93% |
| Doll | 204/400 | 199/400 | 50.38% | +1.25 pp | 13.87% |
| Kecleon | 219/400 | 190/400 | 51.12% | +1.12 pp | 13.63% |
| Mill | 290/400 | 280/400 | 71.25% | +4.25 pp | 9.00% |
| Celebi Mill | 297/400 | 292/400 | 73.62% | -1.13 pp | 6.88% |
| 二森林 | 288/400 | 308/400 | 74.50% | -0.25 pp | 6.88% |
| Set C Standard 60 (Clefairy / Mewtwo) | 331/400 | 318/400 | 81.12% | +1.38 pp | 5.52% |
| Worlds 2026 Hedrick Dragapult | 328/400 | 352/400 | 85.00% | +3.25 pp | 4.98% |
| Mega Starmie | 337/400 | 346/400 | 85.38% | +3.50 pp | 4.94% |
| Chris Brewer Lucario Hariyama | 352/400 | 339/400 | 86.38% | +1.88 pp | 4.23% |
| Iron Thorns | 355/400 | 350/400 | 88.12% | -0.12 pp | 3.20% |
| Set T Standard 60 (Dragapult ex) | 346/400 | 365/400 | 88.88% | 0.00 pp | 3.03% |
| Set D Standard 60 (Charm Ogerpon) | 376/400 | 362/400 | 92.25% | 0.00 pp | 2.11% |
| Carpet Set G (Clefairy / Ledian 60) | 372/400 | 377/400 | 93.62% | 0.00 pp | 1.74% |
| Set S Standard 60 (Floragato hunter) | 389/400 | 383/400 | 96.50% | 0.00 pp | 0.95% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 389/400 | 387/400 | 97.00% | 0.00 pp | 0.82% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 396/400 | 398/400 | 99.25% | 0.00 pp | 0.20% |
| Unlimited 60 (Ambipom Hand Fling) | 399/400 | 399/400 | 99.75% | 0.00 pp | 0.07% |
