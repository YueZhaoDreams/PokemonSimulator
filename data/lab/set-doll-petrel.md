# Doll Petrel, up to four

The start is the locked Doll 60. Darkness Energy is five. Energy Search is one. Slumbering Forest is one. Battle Cage is three. Team Rocket's Petrel is one. Cleffa, Smoochum, and Crushing Hammer are already gone.

Each step removes one copy and appends one Team Rocket's Petrel. Every other name still in the list is tried as that cut. The printed sentence searches the deck for a Trainer card, reveals it, puts it into the hand, and shuffles. Until two Puzzle of Time are in hand, that search takes Puzzle of Time, then VS Seeker. A Stadium already in the discard stays there once the pair can retrieve it. Against bench damage and Demolish, Battle Cage stays ahead of Slumbering Forest. Against every other deck, Forest scores high when a sleep attack or a sleep ability is about to be used. The search records totals of two, three, and four Petrel.

The script records the sample. It does not assign `SET_DOLL_NAMES`.

- **Seed**: `20261210`
- **Games per seat**: 400
- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.
- **Weights**: frozen from this locked start, before any added Petrel. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.
- **0-copy field**: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- **Active set** (90.41% of the weight): mill, d60, h, starmie, kecleon, doll, m60, g, celebi, t-meta, two-forest, s60, c60
- **Parked**: t60, g30, l60, t-unl, thorns
- **Archived, no row**: a, b, c, d, e, f, s
- **Archived, not a list**: spare (Spare Cards, 4 cards)
- **Not 60 cards, no row**: t (30)
- **Elapsed**: 8797.4s
- **Complete**: False

Parked foes keep the locked list's win rate below. They are not replayed.

| Foe | Weight | Win rate | Seat A | Seat B |
| :--- | ---: | ---: | ---: | ---: |
| Set T Standard 60 (Dragapult ex) | 2.56% | 81.12% | 328/400 | 321/400 |
| Unlimited 60 (Ambipom Hand Fling) | 2.49% | 81.62% | 326/400 | 327/400 |
| Chris Brewer Lucario Hariyama | 1.92% | 85.88% | 343/400 | 344/400 |
| Unlimited Dragapult (Pidgeot / Rotom V) | 1.66% | 87.75% | 346/400 | 356/400 |
| Iron Thorns | 0.95% | 93.00% | 373/400 | 371/400 |

## Start weights

| Foe | Win rate | Weight |
| :--- | ---: | ---: |
| Mill | 3.62% | 13.08% |
| Set D Standard 60 (Charm Ogerpon) | 19.12% | 10.98% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 22.00% | 10.59% |
| Mega Starmie | 38.38% | 8.36% |
| Kecleon | 46.25% | 7.30% |
| Doll | 47.62% | 7.11% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 56.00% | 5.97% |
| Carpet Set G (Clefairy / Ledian 60) | 59.00% | 5.56% |
| Celebi Mill | 61.38% | 5.24% |
| Worlds 2026 Hedrick Dragapult | 62.25% | 5.12% |
| 二森林 | 62.75% | 5.06% |
| Set S Standard 60 (Floragato hunter) | 76.62% | 3.17% |
| Set C Standard 60 (Clefairy / Mewtwo) | 78.88% | 2.87% |
| Set T Standard 60 (Dragapult ex) | 81.12% | 2.56% |
| Unlimited 60 (Ambipom Hand Fling) | 81.62% | 2.49% |
| Chris Brewer Lucario Hariyama | 85.88% | 1.92% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 87.75% | 1.66% |
| Iron Thorns | 93.00% | 0.95% |

Unweighted mean of the locked start: 59.07%. Worst foe: Mill 3.62%.

## Path

The step keeps the best cut on this seed, so the path sits a little high. A later count is built on the list that just added a copy, including when that count is below the one before it.

| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | Petrel | Puzzle | Pairs | Junk Hunt | VS Seeker |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | — | 43.88% | 0.40% | 59.07% | Mill 3.62% | +0.00 pp | — | 0.81 | 3.97 | 2.06 | 5.72 | 2.28 |

## Decision

The cap is not finished. The decision waits until every count has a row.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Mill | 14/400 | 15/400 | 3.62% | 0.00 pp | 13.08% |
| Set D Standard 60 (Charm Ogerpon) | 71/400 | 82/400 | 19.12% | 0.00 pp | 10.98% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 72/400 | 104/400 | 22.00% | 0.00 pp | 10.59% |
| Mega Starmie | 148/400 | 159/400 | 38.38% | 0.00 pp | 8.36% |
| Kecleon | 181/400 | 189/400 | 46.25% | 0.00 pp | 7.30% |
| Doll | 202/400 | 179/400 | 47.62% | 0.00 pp | 7.11% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 221/400 | 227/400 | 56.00% | 0.00 pp | 5.97% |
| Carpet Set G (Clefairy / Ledian 60) | 255/400 | 217/400 | 59.00% | 0.00 pp | 5.56% |
| Celebi Mill | 252/400 | 239/400 | 61.38% | 0.00 pp | 5.24% |
| Worlds 2026 Hedrick Dragapult | 247/400 | 251/400 | 62.25% | 0.00 pp | 5.12% |
| 二森林 | 244/400 | 258/400 | 62.75% | 0.00 pp | 5.06% |
| Set S Standard 60 (Floragato hunter) | 309/400 | 304/400 | 76.62% | 0.00 pp | 3.17% |
| Set C Standard 60 (Clefairy / Mewtwo) | 314/400 | 317/400 | 78.88% | 0.00 pp | 2.87% |
| Set T Standard 60 (Dragapult ex) | 328/400 | 321/400 | 81.12% | 0.00 pp | 2.56% |
| Unlimited 60 (Ambipom Hand Fling) | 326/400 | 327/400 | 81.62% | 0.00 pp | 2.49% |
| Chris Brewer Lucario Hariyama | 343/400 | 344/400 | 85.88% | 0.00 pp | 1.92% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 346/400 | 356/400 | 87.75% | 0.00 pp | 1.66% |
| Iron Thorns | 373/400 | 371/400 | 93.00% | 0.00 pp | 0.95% |
