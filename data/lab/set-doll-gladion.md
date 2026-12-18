# Doll Gladion, up to four

The start is the locked Doll 60. Darkness Energy is four. Energy Search is one. Slumbering Forest is two. Battle Cage is three. Life Dew is one. Team Rocket's Petrel is one. Gladion is zero. Cleffa, Smoochum, and Crushing Hammer are already gone.

Each step removes one copy and appends one Gladion, Crimson Invasion 95. Every other name still in the list is tried as that cut. The printed sentence: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
The engine parses that sentence as putting the printed count of face-down Prize cards into the hand, then shuffling this Gladion into the prizes that remain. The last sentence does nothing when Gladion was not played from the hand. Doll scores the prizes it sees. Life Dew is first, because it is the one copy. A Pokémon whose every copy is in the prizes is next, then Slumbering Forest when that stadium is not already reachable. A Darkness Energy, a replayable doll, Battle Cage, Energy Search, Cursed Shovel, a Puzzle of Time that completes a pair, Switch, or Handiwork follows, and only when no copy is in the hand, the deck, the discard, or play. The card that comes to hand is played by the same turn: a tool attaches, a Basic is benched, a Stadium is played. The search records totals of one, two, three, and four Gladion.

The script records the sample. It does not assign `SET_DOLL_NAMES`. After this sample, the lock is one Gladion and two Igglybuff.

- **Seed**: `20261217`
- **Games per seat**: 400
- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.
- **Weights**: frozen from this locked start, before any added Gladion. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.
- **0-copy field**: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- **Active set** (91.23% of the weight): mill, h, d60, starmie, kecleon, doll, m60, g, two-forest, celebi, t-meta, g30, s60
- **Parked**: c60, t60, t-unl, l60, thorns
- **Archived, no row**: a, b, c, d, e, f, s
- **Archived, not a list**: spare (Spare Cards, 4 cards)
- **Not 60 cards, no row**: t (30)
- **Elapsed**: 4744.5s
- **Complete**: True

Parked foes keep the locked list's win rate below. They are not replayed.

| Foe | Weight | Win rate | Seat A | Seat B |
| :--- | ---: | ---: | ---: | ---: |
| Set C Standard 60 (Clefairy / Mewtwo) | 2.98% | 78.75% | 307/400 | 323/400 |
| Set T Standard 60 (Dragapult ex) | 2.23% | 84.12% | 344/400 | 329/400 |
| Unlimited Dragapult (Pidgeot / Rotom V) | 1.60% | 88.62% | 358/400 | 351/400 |
| Chris Brewer Lucario Hariyama | 1.40% | 90.00% | 364/400 | 356/400 |
| Iron Thorns | 0.56% | 96.00% | 385/400 | 383/400 |

## Start weights

| Foe | Win rate | Weight |
| :--- | ---: | ---: |
| Mill | 4.12% | 13.45% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 20.62% | 11.14% |
| Set D Standard 60 (Charm Ogerpon) | 28.50% | 10.03% |
| Mega Starmie | 38.38% | 8.65% |
| Kecleon | 47.38% | 7.38% |
| Doll | 49.00% | 7.16% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 57.12% | 6.02% |
| Carpet Set G (Clefairy / Ledian 60) | 59.75% | 5.65% |
| 二森林 | 61.88% | 5.35% |
| Celebi Mill | 63.50% | 5.12% |
| Worlds 2026 Hedrick Dragapult | 67.75% | 4.53% |
| Unlimited 60 (Ambipom Hand Fling) | 74.75% | 3.54% |
| Set S Standard 60 (Floragato hunter) | 77.12% | 3.21% |
| Set C Standard 60 (Clefairy / Mewtwo) | 78.75% | 2.98% |
| Set T Standard 60 (Dragapult ex) | 84.12% | 2.23% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 88.62% | 1.60% |
| Chris Brewer Lucario Hariyama | 90.00% | 1.40% |
| Iron Thorns | 96.00% | 0.56% |

Unweighted mean of the locked start: 60.41%. Worst foe: Mill 4.12%.

## Path

Each step keeps the first cut in weighted-rate order that is not a 悖论提升. When every finished cut is one, the step keeps the largest 正向提升 minus 负向提升. The next count is played only in that case. The kept cut on this seed sits a little high.

| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | 正向 | 负向 | 悖论 | Gladion | Handiwork | Dolls | Forest |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| 0 | — | 45.04% | 0.41% | 60.41% | Mill 4.12% | +0.00 pp | — | — | — | — | 0.00 | 5.44 | 4.19 | 4.77 |
| 1 | Igglybuff | 45.94% | 0.41% | 60.94% | Mill 3.25% | +0.90 pp | +0.90 pp | +0.90 pp | -0.82 pp | no | 0.14 | 5.46 | 4.18 | 4.52 |

## Decision

Kept 1 Gladion. Weighted 45.94% against the locked start at 45.04% (+0.90 pp). This is the first cut, in weighted-rate order, that is not a 悖论提升. 正向提升 +0.90 pp, 负向提升 -0.82 pp. The qualifying cut on this seed sits a little high. Count 1 played Gladion 0.14 times per game. The locked start played it 0.00 times per game. 悖论提升 check. 负向提升 is -0.82 pp. Weights are the loss rates of this list. The 90% prefix is the 13 foes played on both lists and leaves out the parked foes: Chris Brewer Lucario Hariyama, Set C Standard 60 (Clefairy / Mewtwo), Set T Standard 60 (Dragapult ex), Iron Thorns, Unlimited Dragapult (Pidgeot / Rotom V). This list scores 46.03% and the reverse list scores 45.21% (-0.82 pp, gap SE 0.57%, -1.45 combined standard errors). The 90% prefix covers 91.11%: Mill, Carpet Set H (Team Rocket's Zapdos / Pikachu 60), Set D Standard 60 (Charm Ogerpon), Mega Starmie, Doll, Kecleon, Set M Standard 60 (Mew ex / Spiky Energy), 二森林, Carpet Set G (Clefairy / Ledian 60), Celebi Mill, Worlds 2026 Hedrick Dragapult, Set S Standard 60 (Floragato hunter), Unlimited 60 (Ambipom Hand Fling). Largest reverse gains: Worlds 2026 Hedrick Dragapult +3.50 pp (contribution +0.18 pp), Mill +0.88 pp (contribution +0.12 pp), Set S Standard 60 (Floragato hunter) +1.62 pp (contribution +0.06 pp). Largest reverse losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.25 pp (contribution -0.35 pp), Set D Standard 60 (Charm Ogerpon) -3.12 pp (contribution -0.30 pp), Kecleon -3.37 pp (contribution -0.24 pp). Foes outside that prefix stay at this list's rate: Set C Standard 60 (Clefairy / Mewtwo), Set T Standard 60 (Dragapult ex), Unlimited Dragapult (Pidgeot / Rotom V), Chris Brewer Lucario Hariyama, Iron Thorns. The reverse rate is not higher, so this cut is not a 悖论提升.

Counts on the kept list:

- Darkness Energy ×4
- Lillie's Determination ×4
- Lillie's Poké Doll ×4
- Puzzle of Time ×4
- Robo Substitute Team Flare Gear ×4
- Team Rocket's Handiwork ×4
- VS Seeker ×4
- Battle Cage ×3
- Cursed Shovel ×3
- Buddy-Buddy Poffin ×2
- Igglybuff ×2
- Level Ball ×2
- Mime Jr. ×2
- Rescue Carrier ×2
- Sableye ×2
- Slumbering Forest ×2
- Snorlax Doll ×2
- Arven ×1
- Energy Search ×1
- Field Blower ×1
- Gladion ×1
- Life Dew ×1
- Manaphy ×1
- Nincada ×1
- Shedinja ×1
- Switch ×1
- Team Rocket's Petrel ×1

## Step 1

List entering this step: weighted 45.04% ± 0.41%. Each row replaces one copy of that card with Gladion.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | 正向 | 负向 | 悖论 | Gladion | Handiwork | Dolls | Forest |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| Igglybuff | 3 | 45.94% | 0.41% | 60.94% | Mill 3.25% | +0.90 pp | +0.90 pp | -0.82 pp | no | 0.14 | 5.46 | 4.18 | 4.52 |
| Battle Cage | 3 | 45.89% | 0.41% | 61.10% | Mill 4.25% | +0.86 pp | +0.86 pp | 0.00 pp | unfinished | 0.15 | 5.44 | 4.16 | 4.71 |
| Energy Search | 1 | 45.46% | 0.41% | 60.85% | Mill 5.25% | +0.42 pp | +0.42 pp | 0.00 pp | unfinished | 0.13 | 5.36 | 4.16 | 4.79 |
| Team Rocket's Petrel | 1 | 45.46% | 0.41% | 60.69% | Mill 3.62% | +0.42 pp | +0.42 pp | -0.31 pp | no | 0.14 | 5.53 | 3.99 | 4.66 |
| Shedinja | 1 | 45.45% | 0.41% | 60.78% | Mill 4.50% | +0.41 pp | +0.41 pp | 0.00 pp | unfinished | 0.13 | 5.49 | 4.09 | 4.56 |
| Nincada | 1 | 45.17% | 0.41% | 60.58% | Mill 3.50% | +0.13 pp | +0.13 pp | +0.02 pp | yes | 0.10 | 5.48 | 4.17 | 4.64 |
| Rescue Carrier | 2 | 45.07% | 0.40% | 60.62% | Mill 4.50% | +0.03 pp | +0.03 pp | +0.02 pp | yes | 0.14 | 5.41 | 4.23 | 4.69 |
| Manaphy | 1 | 44.80% | 0.40% | 60.65% | Mill 4.00% | -0.24 pp | -0.24 pp | 0.00 pp | unfinished | 0.14 | 5.54 | 4.29 | 4.60 |
| Darkness Energy | 4 | 44.80% | 0.40% | 60.42% | Mill 2.75% | -0.24 pp | -0.24 pp | +0.31 pp | yes | 0.15 | 5.37 | 4.15 | 4.78 |
| Robo Substitute Team Flare Gear | 4 | 44.77% | 0.40% | 60.33% | Mill 2.88% | -0.27 pp | -0.27 pp | +0.34 pp | yes | 0.14 | 5.47 | 3.88 | 4.59 |
| Slumbering Forest | 2 | 44.71% | 0.40% | 60.43% | Mill 4.75% | -0.32 pp | -0.32 pp | 0.00 pp | unfinished | 0.16 | 5.40 | 4.20 | 3.71 |
| Field Blower | 1 | 44.70% | 0.41% | 60.12% | Mill 5.00% | -0.34 pp | -0.34 pp | +0.41 pp | yes | 0.14 | 5.51 | 4.15 | 4.82 |
| Mime Jr. | 2 | 44.67% | 0.41% | 59.84% | Mill 4.62% | -0.37 pp | -0.37 pp | +0.45 pp | yes | 0.17 | 5.51 | 4.48 | 4.14 |
| Switch | 1 | 44.66% | 0.40% | 60.15% | Mill 3.88% | -0.38 pp | -0.38 pp | +0.46 pp | yes | 0.12 | 5.40 | 4.21 | 4.46 |
| Level Ball | 2 | 44.57% | 0.41% | 59.92% | Mill 5.25% | -0.47 pp | -0.47 pp | +0.57 pp | yes | 0.15 | 5.36 | 4.16 | 4.64 |
| Arven | 1 | 44.34% | 0.41% | 59.87% | Mill 3.50% | -0.70 pp | -0.70 pp | +0.86 pp | yes | 0.14 | 5.55 | 3.99 | 4.62 |
| Snorlax Doll | 2 | 44.18% | 0.40% | 59.83% | Mill 4.12% | -0.86 pp | -0.86 pp | +0.93 pp | yes | 0.14 | 5.43 | 4.20 | 4.67 |
| Lillie's Poké Doll | 4 | 44.14% | 0.41% | 59.65% | Mill 3.75% | -0.89 pp | -0.89 pp | +0.94 pp | yes | 0.15 | 5.44 | 3.90 | 4.69 |
| Puzzle of Time | 4 | 43.86% | 0.40% | 59.65% | Mill 3.38% | -1.18 pp | -1.18 pp | +1.26 pp | yes | 0.15 | 5.35 | 4.18 | 4.57 |
| Buddy-Buddy Poffin | 2 | 43.82% | 0.41% | 59.41% | Mill 3.88% | -1.21 pp | -1.21 pp | +1.34 pp | yes | 0.14 | 5.31 | 4.27 | 4.57 |
| Lillie's Determination | 4 | 43.62% | 0.40% | 59.25% | Mill 3.62% | -1.42 pp | -1.42 pp | +1.54 pp | yes | 0.14 | 5.37 | 4.04 | 4.52 |
| Cursed Shovel | 3 | 43.42% | 0.40% | 59.30% | Mill 3.12% | -1.62 pp | -1.62 pp | +1.72 pp | yes | 0.15 | 5.46 | 4.16 | 4.75 |
| VS Seeker | 4 | 43.37% | 0.40% | 59.17% | Mill 2.75% | -1.67 pp | -1.67 pp | +1.73 pp | yes | 0.15 | 5.20 | 4.18 | 4.70 |
| Sableye | 2 | 43.11% | 0.40% | 58.98% | Mill 4.25% | -1.93 pp | -1.93 pp | +2.07 pp | yes | 0.15 | 5.13 | 4.18 | 5.06 |
| Life Dew | 1 | 42.92% | 0.40% | 58.76% | Mill 3.25% | -2.12 pp | -2.12 pp | +2.39 pp | yes | 0.10 | 5.43 | 4.13 | 4.60 |
| Team Rocket's Handiwork | 4 | 41.20% | 0.39% | 57.26% | Mill 2.25% | -3.84 pp | -3.84 pp | +4.04 pp | yes | 0.14 | 4.89 | 4.22 | 4.74 |

Kept −Igglybuff because it is the first cut in weighted-rate order that is not a 悖论提升. Gladion at 45.94% (正向提升 +0.90 pp, 负向提升 -0.82 pp, +0.90 pp against the previous count, 1.58 combined standard errors).

悖论提升 check. 负向提升 is -0.82 pp. Weights are the loss rates of this list. The 90% prefix is the 13 foes played on both lists and leaves out the parked foes: Chris Brewer Lucario Hariyama, Set C Standard 60 (Clefairy / Mewtwo), Set T Standard 60 (Dragapult ex), Iron Thorns, Unlimited Dragapult (Pidgeot / Rotom V). This list scores 46.03% and the reverse list scores 45.21% (-0.82 pp, gap SE 0.57%, -1.45 combined standard errors). The 90% prefix covers 91.11%: Mill, Carpet Set H (Team Rocket's Zapdos / Pikachu 60), Set D Standard 60 (Charm Ogerpon), Mega Starmie, Doll, Kecleon, Set M Standard 60 (Mew ex / Spiky Energy), 二森林, Carpet Set G (Clefairy / Ledian 60), Celebi Mill, Worlds 2026 Hedrick Dragapult, Set S Standard 60 (Floragato hunter), Unlimited 60 (Ambipom Hand Fling). Largest reverse gains: Worlds 2026 Hedrick Dragapult +3.50 pp (contribution +0.18 pp), Mill +0.88 pp (contribution +0.12 pp), Set S Standard 60 (Floragato hunter) +1.62 pp (contribution +0.06 pp). Largest reverse losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.25 pp (contribution -0.35 pp), Set D Standard 60 (Charm Ogerpon) -3.12 pp (contribution -0.30 pp), Kecleon -3.37 pp (contribution -0.24 pp). Foes outside that prefix stay at this list's rate: Set C Standard 60 (Clefairy / Mewtwo), Set T Standard 60 (Dragapult ex), Unlimited Dragapult (Pidgeot / Rotom V), Chris Brewer Lucario Hariyama, Iron Thorns. The reverse rate is not higher, so this cut is not a 悖论提升.

Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves +0.90 pp (1.58 combined standard errors, gap SE 0.57%). Against the previous count it moves +0.90 pp (1.58 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.25 pp (contribution +0.36 pp), Set D Standard 60 (Charm Ogerpon) +3.12 pp (contribution +0.31 pp), Kecleon +3.37 pp (contribution +0.25 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -3.50 pp (contribution -0.16 pp), Mill -0.88 pp (contribution -0.12 pp), Set S Standard 60 (Floragato hunter) -1.62 pp (contribution -0.05 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.14 per game. Prizes taken: Life Dew 0.05, Nincada 0.02, Switch 0.02, Energy Search 0.02, Shedinja 0.01, Manaphy 0.01. Handiwork 5.44 → 5.46 per game. Doll plays 4.19 → 4.18 per game. Slumbering Forest checks 4.77 → 4.52 per game. The sample has no separate counter for −Igglybuff.
End reasons, weighted: prizes 8.88% → 7.52%, empty 9.05% → 10.53%, foe_decked 43.81% → 44.73%, turn_prizes 15.62% → 14.68%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.05, Nincada 0.02, Switch 0.02, Energy Search 0.02, Shedinja 0.01, Manaphy 0.01. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 8.88% → 7.52%, empty 9.05% → 10.53%, foe_decked 43.81% → 44.73%, turn_prizes 15.62% → 14.68%.

−Arven moves -0.70 pp against the list entering this step, -1.22 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.70 pp (-1.22 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.70 pp (-1.22 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.25 pp (contribution +0.36 pp), 二森林 +3.00 pp (contribution +0.16 pp), Celebi Mill +1.75 pp (contribution +0.09 pp).
Largest losses: Mega Starmie -6.50 pp (contribution -0.56 pp), Kecleon -5.25 pp (contribution -0.39 pp), Worlds 2026 Hedrick Dragapult -4.75 pp (contribution -0.21 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.14 per game. Prizes taken: Life Dew 0.05, Switch 0.02, Nincada 0.02, Shedinja 0.02, Energy Search 0.02, Manaphy 0.01. Handiwork 5.44 → 5.55 per game. Doll plays 4.19 → 3.99 per game. Slumbering Forest checks 4.77 → 4.62 per game. The sample has no separate counter for −Arven.
End reasons, weighted: prizes 8.88% → 9.68%, foe_decked 43.81% → 43.22%, turn_hp 3.49% → 2.96%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.05, Switch 0.02, Nincada 0.02, Shedinja 0.02, Energy Search 0.02, Manaphy 0.01. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 8.88% → 9.68%, foe_decked 43.81% → 43.22%, turn_hp 3.49% → 2.96%.

−Battle Cage moves +0.86 pp against the list entering this step, 1.50 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves +0.86 pp (1.50 combined standard errors, gap SE 0.57%). Against the previous count it moves +0.86 pp (1.50 combined standard errors, gap SE 0.57%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +5.75 pp (contribution +0.35 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.38 pp (contribution +0.26 pp), Kecleon +3.25 pp (contribution +0.24 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -7.00 pp (contribution -0.32 pp), Mega Starmie -2.62 pp (contribution -0.23 pp), 二森林 -1.38 pp (contribution -0.07 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.15 per game. Prizes taken: Life Dew 0.05, Nincada 0.02, Switch 0.02, Energy Search 0.02, Shedinja 0.01, Manaphy 0.01. Handiwork 5.44 → 5.44 per game. Doll plays 4.19 → 4.16 per game. Slumbering Forest checks 4.77 → 4.71 per game. The sample has no separate counter for −Battle Cage.
End reasons, weighted: foe_decked 43.81% → 44.71%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.05, Nincada 0.02, Switch 0.02, Energy Search 0.02, Shedinja 0.01, Manaphy 0.01. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: foe_decked 43.81% → 44.71%.

−Buddy-Buddy Poffin moves -1.21 pp against the list entering this step, -2.13 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -1.21 pp (-2.13 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.21 pp (-2.13 combined standard errors, gap SE 0.57%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +1.75 pp (contribution +0.18 pp), Unlimited 60 (Ambipom Hand Fling) +3.50 pp (contribution +0.12 pp), Set S Standard 60 (Floragato hunter) +0.88 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -4.62 pp (contribution -0.40 pp), Kecleon -4.63 pp (contribution -0.34 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.25 pp (contribution -0.26 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.14 per game. Prizes taken: Life Dew 0.05, Nincada 0.03, Switch 0.02, Shedinja 0.01, Energy Search 0.01, Manaphy 0.01. Handiwork 5.44 → 5.31 per game. Doll plays 4.19 → 4.27 per game. Slumbering Forest checks 4.77 → 4.57 per game. The sample has no separate counter for −Buddy-Buddy Poffin.
End reasons, weighted: prizes 8.88% → 7.83%, empty 9.05% → 10.66%, foe_decked 43.81% → 42.62%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.05, Nincada 0.03, Switch 0.02, Shedinja 0.01, Energy Search 0.01, Manaphy 0.01. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 8.88% → 7.83%, empty 9.05% → 10.66%, foe_decked 43.81% → 42.62%.

−Cursed Shovel moves -1.62 pp against the list entering this step, -2.88 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -1.62 pp (-2.88 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.62 pp (-2.88 combined standard errors, gap SE 0.56%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +2.62 pp (contribution +0.09 pp), Carpet Set G (Clefairy / Ledian 60) +1.12 pp (contribution +0.06 pp), 二森林 +1.00 pp (contribution +0.05 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -6.00 pp (contribution -0.60 pp), Mega Starmie -4.50 pp (contribution -0.39 pp), Worlds 2026 Hedrick Dragapult -4.13 pp (contribution -0.19 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.15 per game. Prizes taken: Life Dew 0.05, Switch 0.02, Nincada 0.02, Shedinja 0.02, Energy Search 0.02, Manaphy 0.01. Handiwork 5.44 → 5.46 per game. Doll plays 4.19 → 4.16 per game. Slumbering Forest checks 4.77 → 4.75 per game. The sample has no separate counter for −Cursed Shovel.
End reasons, weighted: foe_decked 43.81% → 42.33%, turn_prizes 15.62% → 16.54%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.05, Switch 0.02, Nincada 0.02, Shedinja 0.02, Energy Search 0.02, Manaphy 0.01. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 43.81% → 42.33%, turn_prizes 15.62% → 16.54%.

−Life Dew moves -2.12 pp against the list entering this step, -3.76 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -2.12 pp (-3.76 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.12 pp (-3.76 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +4.00 pp (contribution +0.21 pp), Doll +2.75 pp (contribution +0.20 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.50 pp (contribution +0.17 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -8.12 pp (contribution -0.82 pp), Mega Starmie -6.25 pp (contribution -0.54 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.38 pp (contribution -0.32 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.10 per game. Prizes taken: Nincada 0.02, Switch 0.02, Energy Search 0.02, Shedinja 0.02, Manaphy 0.01. Handiwork 5.44 → 5.43 per game. Doll plays 4.19 → 4.13 per game. Slumbering Forest checks 4.77 → 4.60 per game. The sample has no separate counter for −Life Dew.
End reasons, weighted: prizes 8.88% → 11.99%, foe_decked 43.81% → 41.94%, turn_hp 3.49% → 2.54%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Nincada 0.02, Switch 0.02, Energy Search 0.02, Shedinja 0.02, Manaphy 0.01. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 8.88% → 11.99%, foe_decked 43.81% → 41.94%, turn_hp 3.49% → 2.54%.

−Lillie's Determination moves -1.42 pp against the list entering this step, -2.50 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -1.42 pp (-2.50 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.42 pp (-2.50 combined standard errors, gap SE 0.57%).
Largest gains: Doll +1.75 pp (contribution +0.13 pp), Unlimited 60 (Ambipom Hand Fling) +2.87 pp (contribution +0.10 pp).
Largest losses: Mega Starmie -5.12 pp (contribution -0.44 pp), Worlds 2026 Hedrick Dragapult -6.00 pp (contribution -0.27 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.50 pp (contribution -0.27 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.14 per game. Prizes taken: Life Dew 0.05, Nincada 0.02, Switch 0.02, Energy Search 0.01, Shedinja 0.01, Manaphy 0.01. Handiwork 5.44 → 5.37 per game. Doll plays 4.19 → 4.04 per game. Slumbering Forest checks 4.77 → 4.52 per game. The sample has no separate counter for −Lillie's Determination.
End reasons, weighted: empty 9.05% → 10.39%, foe_decked 43.81% → 42.70%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.05, Nincada 0.02, Switch 0.02, Energy Search 0.01, Shedinja 0.01, Manaphy 0.01. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 9.05% → 10.39%, foe_decked 43.81% → 42.70%.

−Lillie's Poké Doll moves -0.89 pp against the list entering this step, -1.57 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.89 pp (-1.57 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.89 pp (-1.57 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.13 pp (contribution +0.13 pp), Carpet Set G (Clefairy / Ledian 60) +0.75 pp (contribution +0.04 pp), 二森林 +0.50 pp (contribution +0.03 pp).
Largest losses: Doll -3.25 pp (contribution -0.23 pp), Mega Starmie -2.00 pp (contribution -0.17 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.75 pp (contribution -0.17 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.15 per game. Prizes taken: Life Dew 0.05, Nincada 0.02, Switch 0.02, Energy Search 0.02, Shedinja 0.02, Manaphy 0.01. Handiwork 5.44 → 5.44 per game. Doll plays 4.19 → 3.90 per game. Slumbering Forest checks 4.77 → 4.69 per game. The sample has no separate counter for −Lillie's Poké Doll.
End reasons, weighted: prizes 8.88% → 9.56%, empty 9.05% → 9.74%, foe_decked 43.81% → 43.14%, turn_prizes 15.62% → 14.95%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.05, Nincada 0.02, Switch 0.02, Energy Search 0.02, Shedinja 0.02, Manaphy 0.01. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 8.88% → 9.56%, empty 9.05% → 9.74%, foe_decked 43.81% → 43.14%, turn_prizes 15.62% → 14.95%.

−Puzzle of Time moves -1.18 pp against the list entering this step, -2.08 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -1.18 pp (-2.08 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.18 pp (-2.08 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set G (Clefairy / Ledian 60) +2.87 pp (contribution +0.16 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.25 pp (contribution +0.14 pp), Unlimited 60 (Ambipom Hand Fling) +1.25 pp (contribution +0.04 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.25 pp (contribution -0.36 pp), Kecleon -3.63 pp (contribution -0.27 pp), Mega Starmie -2.88 pp (contribution -0.25 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.15 per game. Prizes taken: Life Dew 0.04, Nincada 0.02, Switch 0.02, Energy Search 0.02, Shedinja 0.01, Manaphy 0.01. Handiwork 5.44 → 5.35 per game. Doll plays 4.19 → 4.18 per game. Slumbering Forest checks 4.77 → 4.57 per game. The sample has no separate counter for −Puzzle of Time.
End reasons, weighted: foe_decked 43.81% → 42.63%, turn_prizes 15.62% → 16.51%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.04, Nincada 0.02, Switch 0.02, Energy Search 0.02, Shedinja 0.01, Manaphy 0.01. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 43.81% → 42.63%, turn_prizes 15.62% → 16.51%.

−Sableye moves -1.93 pp against the list entering this step, -3.42 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -1.93 pp (-3.42 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.93 pp (-3.42 combined standard errors, gap SE 0.57%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.37 pp (contribution +0.14 pp), Unlimited 60 (Ambipom Hand Fling) +3.00 pp (contribution +0.11 pp), Kecleon +0.25 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -5.37 pp (contribution -0.46 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.25 pp (contribution -0.36 pp), Doll -4.75 pp (contribution -0.34 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.15 per game. Prizes taken: Life Dew 0.04, Sableye 0.03, Nincada 0.02, Switch 0.02, Shedinja 0.02. Handiwork 5.44 → 5.13 per game. Doll plays 4.19 → 4.18 per game. Slumbering Forest checks 4.77 → 5.06 per game. The sample has no separate counter for −Sableye.
End reasons, weighted: prizes 8.88% → 6.93%, empty 9.05% → 11.60%, decked 18.90% → 19.46%, foe_decked 43.81% → 42.13%, turn_prizes 15.62% → 16.23%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.04, Sableye 0.03, Nincada 0.02, Switch 0.02, Shedinja 0.02. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 8.88% → 6.93%, empty 9.05% → 11.60%, decked 18.90% → 19.46%, foe_decked 43.81% → 42.13%, turn_prizes 15.62% → 16.23%.

−Snorlax Doll moves -0.86 pp against the list entering this step, -1.51 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.86 pp (-1.51 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.86 pp (-1.51 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set G (Clefairy / Ledian 60) +2.87 pp (contribution +0.16 pp), Unlimited 60 (Ambipom Hand Fling) +2.25 pp (contribution +0.08 pp), 二森林 +0.25 pp (contribution +0.01 pp).
Largest losses: Kecleon -4.50 pp (contribution -0.33 pp), Mega Starmie -2.75 pp (contribution -0.24 pp), Doll -3.12 pp (contribution -0.22 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.14 per game. Prizes taken: Life Dew 0.05, Nincada 0.02, Switch 0.02, Shedinja 0.02, Energy Search 0.02, Manaphy 0.01. Handiwork 5.44 → 5.43 per game. Doll plays 4.19 → 4.20 per game. Slumbering Forest checks 4.77 → 4.67 per game. The sample has no separate counter for −Snorlax Doll.
End reasons, weighted: no bucket moved by 0.5 points or more.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.05, Nincada 0.02, Switch 0.02, Shedinja 0.02, Energy Search 0.02, Manaphy 0.01. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: no end-reason bucket moved by 0.5 points.

−Team Rocket's Handiwork moves -3.84 pp against the list entering this step, -6.85 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -3.84 pp (-6.85 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.84 pp (-6.85 combined standard errors, gap SE 0.56%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +0.87 pp (contribution +0.05 pp).
Largest losses: Mega Starmie -8.38 pp (contribution -0.72 pp), Kecleon -9.75 pp (contribution -0.72 pp), Set D Standard 60 (Charm Ogerpon) -4.75 pp (contribution -0.48 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.14 per game. Prizes taken: Life Dew 0.05, Nincada 0.02, Switch 0.02, Shedinja 0.02, Energy Search 0.01, Manaphy 0.01. Handiwork 5.44 → 4.89 per game. Doll plays 4.19 → 4.22 per game. Slumbering Forest checks 4.77 → 4.74 per game. The sample has no separate counter for −Team Rocket's Handiwork.
End reasons, weighted: decked 18.90% → 19.59%, foe_decked 43.81% → 39.91%, turn_prizes 15.62% → 18.12%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.05, Nincada 0.02, Switch 0.02, Shedinja 0.02, Energy Search 0.01, Manaphy 0.01. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: decked 18.90% → 19.59%, foe_decked 43.81% → 39.91%, turn_prizes 15.62% → 18.12%.

−VS Seeker moves -1.67 pp against the list entering this step, -2.95 combined standard errors. Gladion: Look at your face-down Prize cards and put 1 of them into your hand. Then, shuffle this Gladion into your remaining Prize cards and put them back face down. If you didn't play this Gladion from your hand, it does nothing.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -1.67 pp (-2.95 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.67 pp (-2.95 combined standard errors, gap SE 0.56%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +0.75 pp (contribution +0.05 pp), Unlimited 60 (Ambipom Hand Fling) +0.87 pp (contribution +0.03 pp), Carpet Set G (Clefairy / Ledian 60) +0.50 pp (contribution +0.03 pp).
Largest losses: Kecleon -5.13 pp (contribution -0.38 pp), Set D Standard 60 (Charm Ogerpon) -3.25 pp (contribution -0.33 pp), Doll -3.00 pp (contribution -0.21 pp).
The unweighted mean would keep −Battle Cage at 61.10%.
Gladion 0.00 → 0.15 per game. Prizes taken: Life Dew 0.05, Switch 0.03, Nincada 0.02, Shedinja 0.02, Energy Search 0.02, Manaphy 0.01. Handiwork 5.44 → 5.20 per game. Doll plays 4.19 → 4.18 per game. Slumbering Forest checks 4.77 → 4.70 per game. The sample has no separate counter for −VS Seeker.
End reasons, weighted: foe_decked 43.81% → 42.28%, turn_prizes 15.62% → 16.88%.
Gladion puts one face-down Prize card into the hand and is shuffled into the prizes that remain. The prizes it took were Life Dew 0.05, Switch 0.03, Nincada 0.02, Shedinja 0.02, Energy Search 0.02, Manaphy 0.01. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 43.81% → 42.28%, turn_prizes 15.62% → 16.88%.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Mill | 14/400 | 12/400 | 3.25% | -0.88 pp | 13.45% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 92/400 | 99/400 | 23.88% | +3.25 pp | 11.14% |
| Set D Standard 60 (Charm Ogerpon) | 123/400 | 130/400 | 31.62% | +3.12 pp | 10.03% |
| Mega Starmie | 149/400 | 158/400 | 38.38% | 0.00 pp | 8.65% |
| Kecleon | 206/400 | 200/400 | 50.75% | +3.37 pp | 7.38% |
| Doll | 208/400 | 195/400 | 50.38% | +1.38 pp | 7.16% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 228/400 | 223/400 | 56.38% | -0.75 pp | 6.02% |
| Carpet Set G (Clefairy / Ledian 60) | 248/400 | 258/400 | 63.25% | +3.50 pp | 5.65% |
| 二森林 | 245/400 | 248/400 | 61.62% | -0.25 pp | 5.35% |
| Celebi Mill | 242/400 | 267/400 | 63.62% | +0.12 pp | 5.12% |
| Worlds 2026 Hedrick Dragapult | 261/400 | 253/400 | 64.25% | -3.50 pp | 4.53% |
| Unlimited 60 (Ambipom Hand Fling) | 304/400 | 308/400 | 76.50% | +1.75 pp | 3.54% |
| Set S Standard 60 (Floragato hunter) | 294/400 | 310/400 | 75.50% | -1.62 pp | 3.21% |
| Set C Standard 60 (Clefairy / Mewtwo) | 307/400 | 323/400 | 78.75% | 0.00 pp | 2.98% |
| Set T Standard 60 (Dragapult ex) | 344/400 | 329/400 | 84.12% | 0.00 pp | 2.23% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 358/400 | 351/400 | 88.62% | 0.00 pp | 1.60% |
| Chris Brewer Lucario Hariyama | 364/400 | 356/400 | 90.00% | 0.00 pp | 1.40% |
| Iron Thorns | 385/400 | 383/400 | 96.00% | 0.00 pp | 0.56% |
