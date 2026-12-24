# Kecleon Night Stretcher, up to four

The start is the locked Kecleon 60. Night Stretcher is zero.

Each step removes one copy and appends one Night Stretcher. Every other name still in the list is tried as that cut. The printed sentence: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
The engine parses that sentence as putting one Pokémon or one Basic Energy card from the discard pile into the hand. Kecleon recovers an important Pokémon. With no Kecleon in play or in hand, it takes Kecleon. When the Active is not Kecleon and retreat still costs Energy, it takes Latias ex so Skyliner can free that retreat. When Hoopa-EX is in the discard and not in hand, it takes Hoopa-EX so Scoundrel Ring can search again, including the second copy. Special Energy stays in the discard. Arven can find the Item together with a Tool. The recovered Basic is played on that same turn when a Bench slot is open.

The script records the sample. It does not assign `SET_KECLEON_NAMES`.

- **Seed**: `20261223`
- **Games per seat**: 400
- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.
- **Weights**: frozen from this locked start, before any added Night Stretcher. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.
- **0-copy field**: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- **Active set** (91.18% of the weight): m60, doll, kecleon, t60, t-meta, c60, mill, l60, two-forest, starmie, celebi, t-unl
- **Parked**: thorns, g, d60, s60, g30, h
- **Archived, no row**: a, b, c, d, e, f, s
- **Archived, not a list**: spare (Spare Cards, 4 cards)
- **Not 60 cards, no row**: t (30)
- **Elapsed**: 5045.1s
- **Complete**: True

Parked foes keep the locked list's win rate below. They are not replayed.

| Foe | Weight | Win rate | Seat A | Seat B |
| :--- | ---: | ---: | ---: | ---: |
| Iron Thorns | 2.79% | 86.62% | 354/400 | 339/400 |
| Carpet Set G (Clefairy / Ledian 60) | 2.61% | 87.50% | 350/400 | 350/400 |
| Set D Standard 60 (Charm Ogerpon) | 2.01% | 90.38% | 363/400 | 360/400 |
| Set S Standard 60 (Floragato hunter) | 1.23% | 94.12% | 382/400 | 371/400 |
| Unlimited 60 (Ambipom Hand Fling) | 0.16% | 99.25% | 395/400 | 399/400 |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 0.03% | 99.88% | 400/400 | 399/400 |

## Start weights

| Foe | Win rate | Weight |
| :--- | ---: | ---: |
| Set M Standard 60 (Mew ex / Spiky Energy) | 23.75% | 15.91% |
| Doll | 47.62% | 10.93% |
| Kecleon | 50.00% | 10.44% |
| Set T Standard 60 (Dragapult ex) | 64.75% | 7.36% |
| Worlds 2026 Hedrick Dragapult | 66.00% | 7.10% |
| Set C Standard 60 (Clefairy / Mewtwo) | 67.12% | 6.86% |
| Mill | 67.12% | 6.86% |
| Chris Brewer Lucario Hariyama | 71.25% | 6.00% |
| 二森林 | 71.88% | 5.87% |
| Mega Starmie | 72.50% | 5.74% |
| Celebi Mill | 77.12% | 4.77% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 84.00% | 3.34% |
| Iron Thorns | 86.62% | 2.79% |
| Carpet Set G (Clefairy / Ledian 60) | 87.50% | 2.61% |
| Set D Standard 60 (Charm Ogerpon) | 90.38% | 2.01% |
| Set S Standard 60 (Floragato hunter) | 94.12% | 1.23% |
| Unlimited 60 (Ambipom Hand Fling) | 99.25% | 0.16% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 99.88% | 0.03% |

Unweighted mean of the locked start: 73.38%. Worst foe: Set M Standard 60 (Mew ex / Spiky Energy) 23.75%.

## Path

Each step keeps the first cut in weighted-rate order that is not a 悖论提升. When every finished cut is one, the step keeps the largest 正向提升 minus 负向提升. The next count is played only in that case. The kept cut on this seed sits a little high.

| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | 正向 | 负向 | 悖论 | Stretcher | Hoopa | Whip | Arven |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| 0 | — | 59.86% | 0.47% | 73.38% | Set M Standard 60 (Mew ex / Spiky Energy) 23.75% | +0.00 pp | — | — | — | — | 0.00 | 3.83 | 5.15 | 2.50 |
| 1 | M Tyranitar-EX | 61.93% | 0.48% | 74.60% | Set M Standard 60 (Mew ex / Spiky Energy) 30.25% | +2.07 pp | +2.07 pp | +2.07 pp | -1.91 pp | no | 0.56 | 3.59 | 5.31 | 2.54 |

## Decision

Kept 1 Night Stretcher. Weighted 61.93% against the locked start at 59.86% (+2.07 pp). This is the first cut, in weighted-rate order, that is not a 悖论提升. 正向提升 +2.07 pp, 负向提升 -1.91 pp. The qualifying cut on this seed sits a little high. Count 1 played Night Stretcher 0.56 times per game. The locked start played it 0.00 times per game. 悖论提升 check. 负向提升 is -1.91 pp. Weights are the loss rates of this list. The 90% prefix is the 12 foes played on both lists and leaves out the parked foes: Unlimited 60 (Ambipom Hand Fling), Iron Thorns, Set S Standard 60 (Floragato hunter), Carpet Set H (Team Rocket's Zapdos / Pikachu 60), Carpet Set G (Clefairy / Ledian 60), Set D Standard 60 (Charm Ogerpon). This list scores 62.01% and the reverse list scores 60.10% (-1.91 pp, gap SE 0.66%, -2.88 combined standard errors). The 90% prefix covers 90.76%: Set M Standard 60 (Mew ex / Spiky Energy), Doll, Kecleon, Worlds 2026 Hedrick Dragapult, Set T Standard 60 (Dragapult ex), Mill, Set C Standard 60 (Clefairy / Mewtwo), Chris Brewer Lucario Hariyama, Mega Starmie, Celebi Mill, 二森林, Unlimited Dragapult (Pidgeot / Rotom V). Largest reverse gains: Worlds 2026 Hedrick Dragapult +3.75 pp (contribution +0.31 pp), Celebi Mill +0.25 pp (contribution +0.01 pp). Largest reverse losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.50 pp (contribution -0.99 pp), 二森林 -5.50 pp (contribution -0.27 pp), Set C Standard 60 (Clefairy / Mewtwo) -3.37 pp (contribution -0.22 pp). Foes outside that prefix stay at this list's rate: Iron Thorns, Carpet Set G (Clefairy / Ledian 60), Set D Standard 60 (Charm Ogerpon), Set S Standard 60 (Floragato hunter), Unlimited 60 (Ambipom Hand Fling), Carpet Set H (Team Rocket's Zapdos / Pikachu 60). The reverse rate is not higher, so this cut is not a 悖论提升.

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
- Fire Energy ×2
- Hoopa-EX ×2
- Nest Ball ×2
- Penny ×2
- Rescue Scarf ×2
- Boss's Orders ×1
- Energy Loto ×1
- Jirachi-EX ×1
- Latias ex ×1
- Luxury Ball ×1
- M Gardevoir-EX ×1
- M Latios-EX ×1
- M Manectric-EX ×1
- M Sceptile-EX ×1
- M Steelix-EX ×1
- Neutralization Zone ×1
- Night Stretcher ×1
- Scoop Up Net ×1
- Special Charge ×1
- Volcanion-EX ×1

## Step 1

List entering this step: weighted 59.86% ± 0.47%. Each row replaces one copy of that card with Night Stretcher.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | 正向 | 负向 | 悖论 | Stretcher | Hoopa | Whip | Arven |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| M Tyranitar-EX | 1 | 61.93% | 0.48% | 74.60% | Set M Standard 60 (Mew ex / Spiky Energy) 30.25% | +2.07 pp | +2.07 pp | -1.91 pp | no | 0.56 | 3.59 | 5.31 | 2.54 |
| Fire Energy | 2 | 61.56% | 0.47% | 74.59% | Set M Standard 60 (Mew ex / Spiky Energy) 26.38% | +1.71 pp | +1.71 pp | -1.50 pp | no | 0.54 | 3.95 | 5.26 | 2.53 |
| Psychic Energy | 3 | 61.54% | 0.47% | 74.55% | Set M Standard 60 (Mew ex / Spiky Energy) 26.38% | +1.68 pp | +1.68 pp | -1.51 pp | no | 0.54 | 3.96 | 5.21 | 2.54 |
| Luxury Ball | 1 | 61.49% | 0.47% | 74.35% | Set M Standard 60 (Mew ex / Spiky Energy) 27.25% | +1.64 pp | +1.64 pp | -1.45 pp | no | 0.56 | 4.06 | 5.28 | 2.54 |
| Arven | 4 | 61.38% | 0.47% | 74.44% | Set M Standard 60 (Mew ex / Spiky Energy) 26.25% | +1.52 pp | +1.52 pp | -1.46 pp | no | 0.54 | 3.94 | 5.25 | 2.25 |
| Special Charge | 1 | 61.29% | 0.47% | 74.30% | Set M Standard 60 (Mew ex / Spiky Energy) 27.38% | +1.43 pp | +1.43 pp | -1.25 pp | no | 0.54 | 3.93 | 5.16 | 2.51 |
| Prism Energy | 4 | 61.09% | 0.47% | 74.25% | Set M Standard 60 (Mew ex / Spiky Energy) 25.75% | +1.23 pp | +1.23 pp | -1.00 pp | no | 0.55 | 3.96 | 5.21 | 2.53 |
| Scoop Up Net | 1 | 61.02% | 0.47% | 74.02% | Set M Standard 60 (Mew ex / Spiky Energy) 26.38% | +1.17 pp | +1.17 pp | -1.04 pp | no | 0.57 | 3.33 | 5.32 | 2.36 |
| Poké Radar | 3 | 60.99% | 0.47% | 74.23% | Set M Standard 60 (Mew ex / Spiky Energy) 25.12% | +1.13 pp | +1.13 pp | -1.06 pp | no | 0.54 | 3.98 | 5.24 | 2.51 |
| Rescue Scarf | 2 | 60.93% | 0.47% | 74.23% | Set M Standard 60 (Mew ex / Spiky Energy) 24.00% | +1.07 pp | +1.07 pp | -0.92 pp | no | 0.57 | 3.93 | 5.21 | 2.54 |
| Penny | 2 | 60.85% | 0.47% | 73.96% | Set M Standard 60 (Mew ex / Spiky Energy) 26.25% | +0.99 pp | +0.99 pp | -0.87 pp | no | 0.55 | 3.73 | 5.24 | 2.56 |
| Nest Ball | 2 | 60.70% | 0.47% | 73.89% | Set M Standard 60 (Mew ex / Spiky Energy) 25.87% | +0.84 pp | +0.84 pp | -0.79 pp | no | 0.54 | 3.93 | 5.12 | 2.51 |
| M Latios-EX | 1 | 60.70% | 0.47% | 74.01% | Set M Standard 60 (Mew ex / Spiky Energy) 24.62% | +0.84 pp | +0.84 pp | -0.69 pp | no | 0.55 | 3.56 | 5.27 | 2.53 |
| Counter Energy | 3 | 60.69% | 0.47% | 73.82% | Set M Standard 60 (Mew ex / Spiky Energy) 26.38% | +0.83 pp | +0.83 pp | -0.65 pp | no | 0.55 | 3.93 | 5.18 | 2.53 |
| Teammates | 4 | 60.65% | 0.47% | 73.95% | Set M Standard 60 (Mew ex / Spiky Energy) 26.00% | +0.79 pp | +0.79 pp | -0.65 pp | no | 0.54 | 3.96 | 5.21 | 2.57 |
| Jirachi-EX | 1 | 60.64% | 0.47% | 73.77% | Set M Standard 60 (Mew ex / Spiky Energy) 24.25% | +0.78 pp | +0.78 pp | -0.42 pp | no | 0.53 | 3.69 | 5.24 | 2.21 |
| M Sceptile-EX | 1 | 60.46% | 0.46% | 74.03% | Set M Standard 60 (Mew ex / Spiky Energy) 22.88% | +0.60 pp | +0.60 pp | -0.48 pp | no | 0.56 | 3.57 | 5.33 | 2.55 |
| Hoopa-EX | 2 | 60.44% | 0.46% | 73.72% | Set M Standard 60 (Mew ex / Spiky Energy) 22.25% | +0.59 pp | +0.59 pp | -0.41 pp | no | 0.55 | 3.25 | 5.35 | 2.54 |
| Boss's Orders | 1 | 60.42% | 0.48% | 73.51% | Set M Standard 60 (Mew ex / Spiky Energy) 28.50% | +0.57 pp | +0.57 pp | -0.42 pp | no | 0.56 | 3.92 | 5.27 | 2.55 |
| Energy Loto | 1 | 60.29% | 0.47% | 73.65% | Set M Standard 60 (Mew ex / Spiky Energy) 23.12% | +0.43 pp | +0.43 pp | -0.10 pp | no | 0.57 | 3.92 | 5.13 | 2.58 |
| M Manectric-EX | 1 | 60.08% | 0.46% | 73.95% | Set M Standard 60 (Mew ex / Spiky Energy) 20.00% | +0.23 pp | +0.23 pp | -0.05 pp | no | 0.55 | 3.57 | 5.36 | 2.54 |
| Volcanion-EX | 1 | 59.88% | 0.46% | 73.60% | Set M Standard 60 (Mew ex / Spiky Energy) 18.88% | +0.02 pp | +0.02 pp | +0.14 pp | yes | 0.56 | 3.66 | 5.40 | 2.57 |
| Dual Ball | 4 | 59.87% | 0.47% | 73.49% | Set M Standard 60 (Mew ex / Spiky Energy) 22.38% | +0.02 pp | +0.02 pp | +0.11 pp | yes | 0.55 | 3.77 | 5.21 | 2.51 |
| Latias ex | 1 | 59.23% | 0.48% | 72.31% | Set M Standard 60 (Mew ex / Spiky Energy) 27.75% | -0.63 pp | -0.63 pp | +1.63 pp | yes | 0.56 | 3.99 | 5.02 | 2.61 |
| Neutralization Zone | 1 | 59.15% | 0.47% | 72.58% | Set M Standard 60 (Mew ex / Spiky Energy) 24.75% | -0.71 pp | -0.71 pp | +1.21 pp | yes | 0.55 | 3.90 | 5.07 | 2.50 |
| Fezandipiti ex | 2 | 58.70% | 0.46% | 72.78% | Set M Standard 60 (Mew ex / Spiky Energy) 21.75% | -1.16 pp | -1.16 pp | +1.34 pp | yes | 0.54 | 3.90 | 5.19 | 2.51 |
| Double Colorless Energy | 4 | 58.58% | 0.47% | 72.57% | Set M Standard 60 (Mew ex / Spiky Energy) 21.50% | -1.27 pp | -1.27 pp | +1.43 pp | yes | 0.55 | 3.95 | 5.10 | 2.58 |
| M Steelix-EX | 1 | 58.52% | 0.46% | 72.82% | Set M Standard 60 (Mew ex / Spiky Energy) 17.50% | -1.34 pp | -1.34 pp | +1.53 pp | yes | 0.57 | 3.67 | 5.45 | 2.63 |
| M Gardevoir-EX | 1 | 58.46% | 0.46% | 72.42% | Set M Standard 60 (Mew ex / Spiky Energy) 19.00% | -1.40 pp | -1.40 pp | +1.55 pp | yes | 0.56 | 3.60 | 5.42 | 2.58 |
| Kecleon | 4 | 57.90% | 0.47% | 72.07% | Set M Standard 60 (Mew ex / Spiky Energy) 22.12% | -1.96 pp | -1.96 pp | +2.07 pp | yes | 0.54 | 3.87 | 5.04 | 2.54 |

Kept −M Tyranitar-EX because it is the first cut in weighted-rate order that is not a 悖论提升. Night Stretcher at 61.93% (正向提升 +2.07 pp, 负向提升 -1.91 pp, +2.07 pp against the previous count, 3.12 combined standard errors).

悖论提升 check. 负向提升 is -1.91 pp. Weights are the loss rates of this list. The 90% prefix is the 12 foes played on both lists and leaves out the parked foes: Unlimited 60 (Ambipom Hand Fling), Iron Thorns, Set S Standard 60 (Floragato hunter), Carpet Set H (Team Rocket's Zapdos / Pikachu 60), Carpet Set G (Clefairy / Ledian 60), Set D Standard 60 (Charm Ogerpon). This list scores 62.01% and the reverse list scores 60.10% (-1.91 pp, gap SE 0.66%, -2.88 combined standard errors). The 90% prefix covers 90.76%: Set M Standard 60 (Mew ex / Spiky Energy), Doll, Kecleon, Worlds 2026 Hedrick Dragapult, Set T Standard 60 (Dragapult ex), Mill, Set C Standard 60 (Clefairy / Mewtwo), Chris Brewer Lucario Hariyama, Mega Starmie, Celebi Mill, 二森林, Unlimited Dragapult (Pidgeot / Rotom V). Largest reverse gains: Worlds 2026 Hedrick Dragapult +3.75 pp (contribution +0.31 pp), Celebi Mill +0.25 pp (contribution +0.01 pp). Largest reverse losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.50 pp (contribution -0.99 pp), 二森林 -5.50 pp (contribution -0.27 pp), Set C Standard 60 (Clefairy / Mewtwo) -3.37 pp (contribution -0.22 pp). Foes outside that prefix stay at this list's rate: Iron Thorns, Carpet Set G (Clefairy / Ledian 60), Set D Standard 60 (Charm Ogerpon), Set S Standard 60 (Floragato hunter), Unlimited 60 (Ambipom Hand Fling), Carpet Set H (Team Rocket's Zapdos / Pikachu 60). The reverse rate is not higher, so this cut is not a 悖论提升.

Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −M Tyranitar-EX: Destroyer King [DarknessDarknessColorlessColorless] 110: This attack does 60 more damage for each damage counter on your opponent's Active Pokémon.
Against the start the weighted rate moves +2.07 pp (3.12 combined standard errors, gap SE 0.66%). Against the previous count it moves +2.07 pp (3.12 combined standard errors, gap SE 0.66%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +6.50 pp (contribution +1.03 pp), 二森林 +5.50 pp (contribution +0.32 pp), Set C Standard 60 (Clefairy / Mewtwo) +3.37 pp (contribution +0.23 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -3.75 pp (contribution -0.27 pp), Celebi Mill -0.25 pp (contribution -0.01 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.56 per game. Scoundrel Ring cards 3.83 → 3.59 per game. Colorful Whip 5.15 → 5.31 per game. Arven 2.50 → 2.54 per game. Skyliner retreats 1.17 → 1.21 per game. The sample has no separate counter for −M Tyranitar-EX. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.88%, empty 8.17% → 6.91%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.88%, empty 8.17% → 6.91%.

−Arven moves +1.52 pp against the list entering this step, 2.31 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +1.52 pp (2.31 combined standard errors, gap SE 0.66%). Against the previous count it moves +1.52 pp (2.31 combined standard errors, gap SE 0.66%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.50 pp (contribution +0.40 pp), Set T Standard 60 (Dragapult ex) +4.50 pp (contribution +0.33 pp), Chris Brewer Lucario Hariyama +4.37 pp (contribution +0.26 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -0.50 pp (contribution -0.04 pp), Mill -0.12 pp (contribution -0.01 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.54 per game. Scoundrel Ring cards 3.83 → 3.94 per game. Colorful Whip 5.15 → 5.25 per game. Arven 2.50 → 2.25 per game. Skyliner retreats 1.17 → 1.22 per game. The sample has no separate counter for −Arven. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.80%, empty 8.17% → 6.94%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.80%, empty 8.17% → 6.94%.

−Counter Energy moves +0.83 pp against the list entering this step, 1.26 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Counter Energy: This card provides Colorless Energy. If you have more Prize cards remaining than your opponent, and if this card is attached to a Pokémon that isn't a Pokémon-GX or Pokémon-EX, this card provides every type of Energy but provides only 2 Energy at a time.
Against the start the weighted rate moves +0.83 pp (1.26 combined standard errors, gap SE 0.66%). Against the previous count it moves +0.83 pp (1.26 combined standard errors, gap SE 0.66%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.62 pp (contribution +0.42 pp), Set C Standard 60 (Clefairy / Mewtwo) +5.37 pp (contribution +0.37 pp), Kecleon +2.88 pp (contribution +0.30 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -3.75 pp (contribution -0.27 pp), Mill -2.12 pp (contribution -0.15 pp), Celebi Mill -2.25 pp (contribution -0.11 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.55 per game. Scoundrel Ring cards 3.83 → 3.93 per game. Colorful Whip 5.15 → 5.18 per game. Arven 2.50 → 2.53 per game. Skyliner retreats 1.17 → 1.21 per game. The sample has no separate counter for −Counter Energy. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.74%, empty 8.17% → 6.71%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.74%, empty 8.17% → 6.71%.

−Double Colorless Energy moves -1.27 pp against the list entering this step, -1.94 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Double Colorless Energy: Double Colorless Energy provides ColorlessColorless Energy.
Against the start the weighted rate moves -1.27 pp (-1.94 combined standard errors, gap SE 0.66%). Against the previous count it moves -1.27 pp (-1.94 combined standard errors, gap SE 0.66%).
Largest gains: Mega Starmie +2.75 pp (contribution +0.16 pp), Set T Standard 60 (Dragapult ex) +1.50 pp (contribution +0.11 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.50 pp (contribution +0.03 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -5.88 pp (contribution -0.42 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.25 pp (contribution -0.36 pp), Kecleon -2.75 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.55 per game. Scoundrel Ring cards 3.83 → 3.95 per game. Colorful Whip 5.15 → 5.10 per game. Arven 2.50 → 2.58 per game. Skyliner retreats 1.17 → 1.25 per game. The sample has no separate counter for −Double Colorless Energy. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.74%, empty 8.17% → 6.63%, foe_empty 15.80% → 15.10%, decked 10.76% → 11.28%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 61.52% → 62.74%, empty 8.17% → 6.63%, foe_empty 15.80% → 15.10%, decked 10.76% → 11.28%.

−Fezandipiti ex moves -1.16 pp against the list entering this step, -1.77 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Fezandipiti ex: Flip the Script: Once during your turn, if any of your Pokémon were Knocked Out during your opponent's last turn, you may draw 3 cards. You can't use more than 1 Flip the Script Ability each turn. Cruel Arrow [ColorlessColorlessColorless]: This attack does 100 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)
Against the start the weighted rate moves -1.16 pp (-1.77 combined standard errors, gap SE 0.66%). Against the previous count it moves -1.16 pp (-1.77 combined standard errors, gap SE 0.66%).
Largest gains: Doll +1.50 pp (contribution +0.16 pp), 二森林 +2.12 pp (contribution +0.12 pp), Unlimited Dragapult (Pidgeot / Rotom V) +1.38 pp (contribution +0.05 pp).
Largest losses: Kecleon -6.00 pp (contribution -0.63 pp), Worlds 2026 Hedrick Dragapult -7.25 pp (contribution -0.51 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.00 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.54 per game. Scoundrel Ring cards 3.83 → 3.90 per game. Colorful Whip 5.15 → 5.19 per game. Arven 2.50 → 2.51 per game. Skyliner retreats 1.17 → 1.16 per game. The sample has no separate counter for −Fezandipiti ex. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.12%, foe_empty 15.80% → 15.16%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 61.52% → 62.12%, foe_empty 15.80% → 15.16%.

−Fire Energy moves +1.71 pp against the list entering this step, 2.59 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Fire Energy: Basic Fire Energy.
Against the start the weighted rate moves +1.71 pp (2.59 combined standard errors, gap SE 0.66%). Against the previous count it moves +1.71 pp (2.59 combined standard errors, gap SE 0.66%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.62 pp (contribution +0.42 pp), Set C Standard 60 (Clefairy / Mewtwo) +5.63 pp (contribution +0.39 pp), Set T Standard 60 (Dragapult ex) +4.88 pp (contribution +0.36 pp).
Largest losses: Mill -2.00 pp (contribution -0.14 pp), Doll -1.12 pp (contribution -0.12 pp), 二森林 -1.25 pp (contribution -0.07 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.54 per game. Scoundrel Ring cards 3.83 → 3.95 per game. Colorful Whip 5.15 → 5.26 per game. Arven 2.50 → 2.53 per game. Skyliner retreats 1.17 → 1.21 per game. The sample has no separate counter for −Fire Energy. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.62%, empty 8.17% → 6.31%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.62%, empty 8.17% → 6.31%.

−Jirachi-EX moves +0.78 pp against the list entering this step, 1.19 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Jirachi-EX: Stellar Guidance: When you play this Pokémon from your hand onto your Bench, you may search your deck for a Supporter card, reveal it, and put it into your hand. Shuffle your deck afterward. Hypnostrike [MetalColorlessColorless] 60: Both this Pokémon and the Defending Pokémon are now Asleep.
Against the start the weighted rate moves +0.78 pp (1.19 combined standard errors, gap SE 0.66%). Against the previous count it moves +0.78 pp (1.19 combined standard errors, gap SE 0.66%).
Largest gains: Doll +8.25 pp (contribution +0.90 pp), Set C Standard 60 (Clefairy / Mewtwo) +4.63 pp (contribution +0.32 pp), 二森林 +5.00 pp (contribution +0.29 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -6.00 pp (contribution -0.43 pp), Kecleon -2.50 pp (contribution -0.26 pp), Unlimited Dragapult (Pidgeot / Rotom V) -2.87 pp (contribution -0.10 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.53 per game. Scoundrel Ring cards 3.83 → 3.69 per game. Colorful Whip 5.15 → 5.24 per game. Arven 2.50 → 2.21 per game. Skyliner retreats 1.17 → 1.17 per game. The sample has no separate counter for −Jirachi-EX. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: empty 8.17% → 9.29%, foe_empty 15.80% → 14.94%, decked 10.76% → 9.60%, turn_prizes 1.53% → 2.30%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: empty 8.17% → 9.29%, foe_empty 15.80% → 14.94%, decked 10.76% → 9.60%, turn_prizes 1.53% → 2.30%.

−Kecleon moves -1.96 pp against the list entering this step, -2.98 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Kecleon: Colorful Whip [ColorlessColorless] 30: Reveal any number of Pokémon from your hand, and this attack does 30 damage for each different type of Pokémon you revealed in this way.
Against the start the weighted rate moves -1.96 pp (-2.98 combined standard errors, gap SE 0.66%). Against the previous count it moves -1.96 pp (-2.98 combined standard errors, gap SE 0.66%).
Largest gains: Doll +0.50 pp (contribution +0.05 pp), Chris Brewer Lucario Hariyama +0.75 pp (contribution +0.05 pp), Unlimited Dragapult (Pidgeot / Rotom V) +0.75 pp (contribution +0.03 pp).
Largest losses: Kecleon -6.87 pp (contribution -0.72 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.62 pp (contribution -0.26 pp), Set C Standard 60 (Clefairy / Mewtwo) -3.63 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.54 per game. Scoundrel Ring cards 3.83 → 3.87 per game. Colorful Whip 5.15 → 5.04 per game. Arven 2.50 → 2.54 per game. Skyliner retreats 1.17 → 1.29 per game. The sample has no separate counter for −Kecleon. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: foe_empty 15.80% → 15.03%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_empty 15.80% → 15.03%.

−Luxury Ball moves +1.64 pp against the list entering this step, 2.47 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Luxury Ball: Search your deck for a Pokémon (excluding Pokémon LV.X), show it to your opponent, and put it into your hand. Shuffle your deck afterward. If any Luxury Ball is in your discard pile, you can't play this card.
Against the start the weighted rate moves +1.64 pp (2.47 combined standard errors, gap SE 0.66%). Against the previous count it moves +1.64 pp (2.47 combined standard errors, gap SE 0.66%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.50 pp (contribution +0.56 pp), Kecleon +5.13 pp (contribution +0.53 pp), Chris Brewer Lucario Hariyama +4.50 pp (contribution +0.27 pp).
Largest losses: Celebi Mill -4.87 pp (contribution -0.23 pp), Worlds 2026 Hedrick Dragapult -2.25 pp (contribution -0.16 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.56 per game. Scoundrel Ring cards 3.83 → 4.06 per game. Colorful Whip 5.15 → 5.28 per game. Arven 2.50 → 2.54 per game. Skyliner retreats 1.17 → 1.20 per game. The sample has no separate counter for −Luxury Ball. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.92%, empty 8.17% → 6.31%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.92%, empty 8.17% → 6.31%.

−M Gardevoir-EX moves -1.40 pp against the list entering this step, -2.14 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −M Gardevoir-EX: Despair Ray [FairyColorless] 110: Discard as many of your Benched Pokémon as you like. This attack does 10 more damage for each Benched Pokémon you discarded in this way.
Against the start the weighted rate moves -1.40 pp (-2.14 combined standard errors, gap SE 0.65%). Against the previous count it moves -1.40 pp (-2.14 combined standard errors, gap SE 0.65%).
Largest gains: Kecleon +2.25 pp (contribution +0.23 pp), Chris Brewer Lucario Hariyama +2.12 pp (contribution +0.13 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -4.75 pp (contribution -0.76 pp), Worlds 2026 Hedrick Dragapult -6.00 pp (contribution -0.43 pp), Celebi Mill -4.37 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.56 per game. Scoundrel Ring cards 3.83 → 3.60 per game. Colorful Whip 5.15 → 5.42 per game. Arven 2.50 → 2.58 per game. Skyliner retreats 1.17 → 1.26 per game. The sample has no separate counter for −M Gardevoir-EX. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.37%, empty 8.17% → 7.10%, foe_empty 15.80% → 14.62%, foe_decked 2.09% → 2.81%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 61.52% → 62.37%, empty 8.17% → 7.10%, foe_empty 15.80% → 14.62%, foe_decked 2.09% → 2.81%.

−M Latios-EX moves +0.84 pp against the list entering this step, 1.27 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −M Latios-EX: Sonic Ace [WaterPsychicColorless]: Discard 2 Energy attached to this Pokémon. This attack does 120 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)
Against the start the weighted rate moves +0.84 pp (1.27 combined standard errors, gap SE 0.66%). Against the previous count it moves +0.84 pp (1.27 combined standard errors, gap SE 0.66%).
Largest gains: Set C Standard 60 (Clefairy / Mewtwo) +5.37 pp (contribution +0.37 pp), Chris Brewer Lucario Hariyama +3.63 pp (contribution +0.22 pp), Doll +1.87 pp (contribution +0.20 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -4.13 pp (contribution -0.29 pp), Mill -0.75 pp (contribution -0.05 pp), Celebi Mill -0.88 pp (contribution -0.04 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.55 per game. Scoundrel Ring cards 3.83 → 3.56 per game. Colorful Whip 5.15 → 5.27 per game. Arven 2.50 → 2.53 per game. Skyliner retreats 1.17 → 1.22 per game. The sample has no separate counter for −M Latios-EX. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.76%, empty 8.17% → 6.74%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.76%, empty 8.17% → 6.74%.

−M Steelix-EX moves -1.34 pp against the list entering this step, -2.06 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −M Steelix-EX: Canyon Axe [MetalColorlessColorlessColorlessColorless] 160: This attack does 10 damage to each of your opponent's Benched Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)
Against the start the weighted rate moves -1.34 pp (-2.06 combined standard errors, gap SE 0.65%). Against the previous count it moves -1.34 pp (-2.06 combined standard errors, gap SE 0.65%).
Largest gains: Set C Standard 60 (Clefairy / Mewtwo) +3.25 pp (contribution +0.22 pp), Kecleon +1.75 pp (contribution +0.18 pp), Mill +2.00 pp (contribution +0.14 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.25 pp (contribution -0.99 pp), Doll -4.25 pp (contribution -0.46 pp), Worlds 2026 Hedrick Dragapult -4.00 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.57 per game. Scoundrel Ring cards 3.83 → 3.67 per game. Colorful Whip 5.15 → 5.45 per game. Arven 2.50 → 2.63 per game. Skyliner retreats 1.17 → 1.23 per game. The sample has no separate counter for −M Steelix-EX. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.98%, empty 8.17% → 6.32%, foe_empty 15.80% → 14.91%, decked 10.76% → 11.29%, foe_decked 2.09% → 2.71%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 61.52% → 62.98%, empty 8.17% → 6.32%, foe_empty 15.80% → 14.91%, decked 10.76% → 11.29%, foe_decked 2.09% → 2.71%.

−Nest Ball moves +0.84 pp against the list entering this step, 1.28 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Nest Ball: Search your deck for a Basic Pokémon and put it onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves +0.84 pp (1.28 combined standard errors, gap SE 0.66%). Against the previous count it moves +0.84 pp (1.28 combined standard errors, gap SE 0.66%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.12 pp (contribution +0.34 pp), Set T Standard 60 (Dragapult ex) +3.38 pp (contribution +0.25 pp), Set C Standard 60 (Clefairy / Mewtwo) +3.25 pp (contribution +0.22 pp).
Largest losses: Celebi Mill -1.62 pp (contribution -0.08 pp), Doll -0.38 pp (contribution -0.04 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.54 per game. Scoundrel Ring cards 3.83 → 3.93 per game. Colorful Whip 5.15 → 5.12 per game. Arven 2.50 → 2.51 per game. Skyliner retreats 1.17 → 1.14 per game. The sample has no separate counter for −Nest Ball. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: empty 8.17% → 7.55%, foe_empty 15.80% → 15.27%, foe_decked 2.09% → 2.61%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: empty 8.17% → 7.55%, foe_empty 15.80% → 15.27%, foe_decked 2.09% → 2.61%.

−Neutralization Zone moves -0.71 pp against the list entering this step, -1.07 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Neutralization Zone: You can't have more than 1 ACE SPEC card in your deck. Prevent all damage done to Pokémon that don't have a Rule Box (both yours and your opponent's) by attacks from the opponent's Pokémon ex and Pokémon V. (Pokémon ex, Pokémon V, etc. have Rule Boxes.) This card can't be put into your hand or deck from the discard pile.
Against the start the weighted rate moves -0.71 pp (-1.07 combined standard errors, gap SE 0.66%). Against the previous count it moves -0.71 pp (-1.07 combined standard errors, gap SE 0.66%).
Largest gains: Kecleon +3.63 pp (contribution +0.38 pp), Set C Standard 60 (Clefairy / Mewtwo) +3.37 pp (contribution +0.23 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.00 pp (contribution +0.16 pp).
Largest losses: Set T Standard 60 (Dragapult ex) -13.00 pp (contribution -0.96 pp), Worlds 2026 Hedrick Dragapult -5.00 pp (contribution -0.35 pp), Unlimited Dragapult (Pidgeot / Rotom V) -5.13 pp (contribution -0.17 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.55 per game. Scoundrel Ring cards 3.83 → 3.90 per game. Colorful Whip 5.15 → 5.07 per game. Arven 2.50 → 2.50 per game. Skyliner retreats 1.17 → 1.23 per game. The sample has no separate counter for −Neutralization Zone. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.49%, empty 8.17% → 7.06%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 61.52% → 62.49%, empty 8.17% → 7.06%.

−Penny moves +0.99 pp against the list entering this step, 1.50 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Penny: Put 1 of your Basic Pokémon and all attached cards into your hand.
Against the start the weighted rate moves +0.99 pp (1.50 combined standard errors, gap SE 0.66%). Against the previous count it moves +0.99 pp (1.50 combined standard errors, gap SE 0.66%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.50 pp (contribution +0.40 pp), Set C Standard 60 (Clefairy / Mewtwo) +5.13 pp (contribution +0.35 pp), Doll +2.50 pp (contribution +0.27 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -2.25 pp (contribution -0.16 pp), Kecleon -1.50 pp (contribution -0.16 pp), Mill -1.12 pp (contribution -0.08 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.55 per game. Scoundrel Ring cards 3.83 → 3.73 per game. Colorful Whip 5.15 → 5.24 per game. Arven 2.50 → 2.56 per game. Skyliner retreats 1.17 → 1.20 per game. The sample has no separate counter for −Penny. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 63.10%, empty 8.17% → 6.77%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 63.10%, empty 8.17% → 6.77%.

−Poké Radar moves +1.13 pp against the list entering this step, 1.72 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Poké Radar: Look at the top 5 cards of your deck, choose as many Pokémon as you like, show them to your opponent, and put them into your hand. Put the other cards back on top of your deck. Shuffle your deck afterward.
Against the start the weighted rate moves +1.13 pp (1.72 combined standard errors, gap SE 0.66%). Against the previous count it moves +1.13 pp (1.72 combined standard errors, gap SE 0.66%).
Largest gains: Set T Standard 60 (Dragapult ex) +3.88 pp (contribution +0.29 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.37 pp (contribution +0.22 pp), Chris Brewer Lucario Hariyama +3.25 pp (contribution +0.20 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -2.50 pp (contribution -0.18 pp), 二森林 -0.12 pp (contribution -0.01 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.54 per game. Scoundrel Ring cards 3.83 → 3.98 per game. Colorful Whip 5.15 → 5.24 per game. Arven 2.50 → 2.51 per game. Skyliner retreats 1.17 → 1.20 per game. The sample has no separate counter for −Poké Radar. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.35%, empty 8.17% → 6.88%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.35%, empty 8.17% → 6.88%.

−Prism Energy moves +1.23 pp against the list entering this step, 1.87 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Prism Energy: As long as this card is attached to a Pokémon, it provides {C} Energy. If this card is attached to a Basic Pokémon, this card provides every type of Energy but provides only 1 Energy at a time.
Against the start the weighted rate moves +1.23 pp (1.87 combined standard errors, gap SE 0.66%). Against the previous count it moves +1.23 pp (1.87 combined standard errors, gap SE 0.66%).
Largest gains: Set C Standard 60 (Clefairy / Mewtwo) +8.25 pp (contribution +0.57 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.00 pp (contribution +0.32 pp), Chris Brewer Lucario Hariyama +4.75 pp (contribution +0.29 pp).
Largest losses: Mill -2.25 pp (contribution -0.15 pp), Celebi Mill -1.62 pp (contribution -0.08 pp), Doll -0.50 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.55 per game. Scoundrel Ring cards 3.83 → 3.96 per game. Colorful Whip 5.15 → 5.21 per game. Arven 2.50 → 2.53 per game. Skyliner retreats 1.17 → 1.20 per game. The sample has no separate counter for −Prism Energy. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.99%, empty 8.17% → 6.44%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.99%, empty 8.17% → 6.44%.

−Psychic Energy moves +1.68 pp against the list entering this step, 2.55 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Psychic Energy: Basic Psychic Energy.
Against the start the weighted rate moves +1.68 pp (2.55 combined standard errors, gap SE 0.66%). Against the previous count it moves +1.68 pp (2.55 combined standard errors, gap SE 0.66%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.62 pp (contribution +0.42 pp), Set C Standard 60 (Clefairy / Mewtwo) +5.63 pp (contribution +0.39 pp), Kecleon +3.63 pp (contribution +0.38 pp).
Largest losses: Mill -2.50 pp (contribution -0.17 pp), 二森林 -2.12 pp (contribution -0.12 pp), Worlds 2026 Hedrick Dragapult -0.75 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.54 per game. Scoundrel Ring cards 3.83 → 3.96 per game. Colorful Whip 5.15 → 5.21 per game. Arven 2.50 → 2.54 per game. Skyliner retreats 1.17 → 1.19 per game. The sample has no separate counter for −Psychic Energy. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.82%, empty 8.17% → 6.24%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.82%, empty 8.17% → 6.24%.

−Rescue Scarf moves +1.07 pp against the list entering this step, 1.63 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Rescue Scarf: If the Pokémon this card is attached to is Knocked Out by damage from an attack, put that Pokémon into your hand. (Discard all cards attached to that Pokémon.)
Against the start the weighted rate moves +1.07 pp (1.63 combined standard errors, gap SE 0.66%). Against the previous count it moves +1.07 pp (1.63 combined standard errors, gap SE 0.66%).
Largest gains: Set C Standard 60 (Clefairy / Mewtwo) +4.50 pp (contribution +0.31 pp), 二森林 +4.87 pp (contribution +0.29 pp), Set T Standard 60 (Dragapult ex) +3.50 pp (contribution +0.26 pp).
Largest losses: Mill -2.00 pp (contribution -0.14 pp), Worlds 2026 Hedrick Dragapult -1.88 pp (contribution -0.13 pp), Unlimited Dragapult (Pidgeot / Rotom V) -1.37 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.57 per game. Scoundrel Ring cards 3.83 → 3.93 per game. Colorful Whip 5.15 → 5.21 per game. Arven 2.50 → 2.54 per game. Skyliner retreats 1.17 → 1.20 per game. The sample has no separate counter for −Rescue Scarf. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 63.05%, empty 8.17% → 6.56%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 63.05%, empty 8.17% → 6.56%.

−Scoop Up Net moves +1.17 pp against the list entering this step, 1.77 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Scoop Up Net: Put 1 of your Pokémon that isn't a Pokémon V or a Pokémon-GX into your hand. (Discard all attached cards.)
Against the start the weighted rate moves +1.17 pp (1.77 combined standard errors, gap SE 0.66%). Against the previous count it moves +1.17 pp (1.77 combined standard errors, gap SE 0.66%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.62 pp (contribution +0.42 pp), Doll +3.62 pp (contribution +0.40 pp), Chris Brewer Lucario Hariyama +4.00 pp (contribution +0.24 pp).
Largest losses: Celebi Mill -3.87 pp (contribution -0.19 pp), Worlds 2026 Hedrick Dragapult -1.88 pp (contribution -0.13 pp), Mill -0.38 pp (contribution -0.03 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.57 per game. Scoundrel Ring cards 3.83 → 3.33 per game. Colorful Whip 5.15 → 5.32 per game. Arven 2.50 → 2.36 per game. Skyliner retreats 1.17 → 1.20 per game. The sample has no separate counter for −Scoop Up Net. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.47%, empty 8.17% → 6.83%, turn_prizes 1.53% → 2.07%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.47%, empty 8.17% → 6.83%, turn_prizes 1.53% → 2.07%.

−Special Charge moves +1.43 pp against the list entering this step, 2.16 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Special Charge: Shuffle 2 Special Energy cards from your discard pile into your deck.
Against the start the weighted rate moves +1.43 pp (2.16 combined standard errors, gap SE 0.66%). Against the previous count it moves +1.43 pp (2.16 combined standard errors, gap SE 0.66%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.63 pp (contribution +0.58 pp), Chris Brewer Lucario Hariyama +6.50 pp (contribution +0.39 pp), Set T Standard 60 (Dragapult ex) +3.88 pp (contribution +0.29 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -2.38 pp (contribution -0.17 pp), Doll -1.12 pp (contribution -0.12 pp), Mill -1.75 pp (contribution -0.12 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.54 per game. Scoundrel Ring cards 3.83 → 3.93 per game. Colorful Whip 5.15 → 5.16 per game. Arven 2.50 → 2.51 per game. Skyliner retreats 1.17 → 1.17 per game. The sample has no separate counter for −Special Charge. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.14%, empty 8.17% → 6.95%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.14%, empty 8.17% → 6.95%.

−Teammates moves +0.79 pp against the list entering this step, 1.20 combined standard errors. Night Stretcher: Put a Pokémon or a Basic Energy card from your discard pile into your hand.
Cut, −Teammates: You can play this card only if 1 of your Pokémon was Knocked Out during your opponent's last turn. Search your deck for up to 2 cards and put them into your hand. Shuffle your deck afterward.
Against the start the weighted rate moves +0.79 pp (1.20 combined standard errors, gap SE 0.66%). Against the previous count it moves +0.79 pp (1.20 combined standard errors, gap SE 0.66%).
Largest gains: Set T Standard 60 (Dragapult ex) +5.50 pp (contribution +0.40 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.25 pp (contribution +0.36 pp), Set C Standard 60 (Clefairy / Mewtwo) +4.75 pp (contribution +0.33 pp).
Largest losses: Doll -2.12 pp (contribution -0.23 pp), 二森林 -2.25 pp (contribution -0.13 pp), Kecleon -1.25 pp (contribution -0.13 pp).
The unweighted mean keeps the same cut.
Night Stretcher 0.00 → 0.54 per game. Scoundrel Ring cards 3.83 → 3.96 per game. Colorful Whip 5.15 → 5.21 per game. Arven 2.50 → 2.57 per game. Skyliner retreats 1.17 → 1.19 per game. The sample has no separate counter for −Teammates. colorful_whip, arven, and skyliner_retreat have no seat, so the Kecleon mirror counts both players.
End reasons, weighted: prizes 61.52% → 62.20%, empty 8.17% → 6.79%.
Night Stretcher puts one Pokémon or one Basic Energy card from the discard pile into the hand. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 61.52% → 62.20%, empty 8.17% → 6.79%.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Set M Standard 60 (Mew ex / Spiky Energy) | 131/400 | 111/400 | 30.25% | +6.50 pp | 15.91% |
| Doll | 202/400 | 186/400 | 48.50% | +0.87 pp | 10.93% |
| Kecleon | 200/400 | 210/400 | 51.25% | +1.25 pp | 10.44% |
| Set T Standard 60 (Dragapult ex) | 257/400 | 278/400 | 66.88% | +2.12 pp | 7.36% |
| Worlds 2026 Hedrick Dragapult | 253/400 | 245/400 | 62.25% | -3.75 pp | 7.10% |
| Set C Standard 60 (Clefairy / Mewtwo) | 295/400 | 269/400 | 70.50% | +3.37 pp | 6.86% |
| Mill | 272/400 | 275/400 | 68.38% | +1.25 pp | 6.86% |
| Chris Brewer Lucario Hariyama | 299/400 | 287/400 | 73.25% | +2.00 pp | 6.00% |
| 二森林 | 319/400 | 300/400 | 77.38% | +5.50 pp | 5.87% |
| Mega Starmie | 309/400 | 294/400 | 75.38% | +2.88 pp | 5.74% |
| Celebi Mill | 305/400 | 310/400 | 76.88% | -0.25 pp | 4.77% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 339/400 | 334/400 | 84.12% | +0.13 pp | 3.34% |
| Iron Thorns | 354/400 | 339/400 | 86.62% | 0.00 pp | 2.79% |
| Carpet Set G (Clefairy / Ledian 60) | 350/400 | 350/400 | 87.50% | 0.00 pp | 2.61% |
| Set D Standard 60 (Charm Ogerpon) | 363/400 | 360/400 | 90.38% | 0.00 pp | 2.01% |
| Set S Standard 60 (Floragato hunter) | 382/400 | 371/400 | 94.12% | 0.00 pp | 1.23% |
| Unlimited 60 (Ambipom Hand Fling) | 395/400 | 399/400 | 99.25% | 0.00 pp | 0.16% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 400/400 | 399/400 | 99.88% | 0.00 pp | 0.03% |
