# Doll Forest, up to four

The start is the locked Doll 60. Darkness Energy is five. Energy Search is one. Slumbering Forest is one. Battle Cage is three. Team Rocket's Petrel is one. Cleffa, Smoochum, and Crushing Hammer are already gone.

Each step removes one copy and appends one Slumbering Forest. Every other name still in the list is tried as that cut. The printed sentence: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
The engine parses that sentence as two coins on the between-turns sleep check. Either tails and the Pokémon is still Asleep. When the opponent's Stadium covers Forest, or no Stadium is up, a Puzzle of Time pair takes Forest back first. The search records totals of two, three, and four Forest.

The script records the sample. It does not assign `SET_DOLL_NAMES`.

- **Seed**: `20261210`
- **Games per seat**: 400
- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.
- **Set M on the starting list was not replayed.** Those two cells are the new-engine games already played on this seed: 219/400 as seat A and 221/400 as seat B. The old Petrel cache is the previous engine and is not read. Every later list plays Set M again.
- **Weights**: frozen from this locked start, before any added Forest. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.
- **0-copy field**: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- **Active set** (91.08% of the weight): mill, d60, h, starmie, kecleon, doll, m60, g, t-meta, two-forest, celebi, s60, c60
- **Parked**: t60, g30, l60, t-unl, thorns
- **Archived, no row**: a, b, c, d, e, f, s
- **Archived, not a list**: spare (Spare Cards, 4 cards)
- **Not 60 cards, no row**: t (30)
- **Elapsed**: 8504.8s
- **Complete**: True

Parked foes keep the locked list's win rate below. They are not replayed.

| Foe | Weight | Win rate | Seat A | Seat B |
| :--- | ---: | ---: | ---: | ---: |
| Set T Standard 60 (Dragapult ex) | 2.62% | 80.75% | 311/400 | 335/400 |
| Unlimited 60 (Ambipom Hand Fling) | 2.40% | 82.38% | 333/400 | 326/400 |
| Chris Brewer Lucario Hariyama | 1.67% | 87.75% | 347/400 | 355/400 |
| Unlimited Dragapult (Pidgeot / Rotom V) | 1.41% | 89.62% | 370/400 | 347/400 |
| Iron Thorns | 0.82% | 94.00% | 373/400 | 379/400 |

## Start weights

| Foe | Win rate | Weight |
| :--- | ---: | ---: |
| Mill | 4.62% | 12.98% |
| Set D Standard 60 (Charm Ogerpon) | 18.50% | 11.09% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 22.00% | 10.62% |
| Mega Starmie | 38.38% | 8.39% |
| Kecleon | 45.12% | 7.47% |
| Doll | 48.50% | 7.01% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 55.00% | 6.13% |
| Carpet Set G (Clefairy / Ledian 60) | 59.00% | 5.58% |
| Worlds 2026 Hedrick Dragapult | 62.25% | 5.14% |
| 二森林 | 62.25% | 5.14% |
| Celebi Mill | 62.50% | 5.10% |
| Set S Standard 60 (Floragato hunter) | 75.25% | 3.37% |
| Set C Standard 60 (Clefairy / Mewtwo) | 77.50% | 3.06% |
| Set T Standard 60 (Dragapult ex) | 80.75% | 2.62% |
| Unlimited 60 (Ambipom Hand Fling) | 82.38% | 2.40% |
| Chris Brewer Lucario Hariyama | 87.75% | 1.67% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 89.62% | 1.41% |
| Iron Thorns | 94.00% | 0.82% |

Unweighted mean of the locked start: 59.19%. Worst foe: Mill 4.62%.

## Path

The step keeps the best cut on this seed, so the path sits a little high. A later count is built on the list that just added a copy, including when that count is below the one before it.

| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | Sleep checks | Puzzle |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | — | 43.73% | 0.40% | 59.19% | Mill 4.62% | +0.00 pp | — | 3.15 | 3.97 |
| 2 | Darkness Energy | 44.62% | 0.40% | 60.08% | Mill 4.25% | +0.89 pp | +0.89 pp | 4.32 | 3.98 |
| 3 | Nincada | 44.41% | 0.40% | 59.88% | Mill 5.25% | +0.68 pp | -0.21 pp | 5.12 | 4.05 |
| 4 | Energy Search | 43.80% | 0.40% | 59.39% | Mill 4.88% | +0.08 pp | -0.61 pp | 5.90 | 3.62 |

## Decision

Kept 2 Slumbering Forest. Weighted 44.62% against the locked start at 43.73% (+0.89 pp). The path took the best cut at each count on this seed, so that gain sits a little high. Count 2 resolved the two-coin sleep check 4.32 times per game and Puzzle of Time retrieved 3.98 cards per game. The locked start resolved the check 3.15 times per game and retrieved 3.97 cards per game. 悖论提升 check, on the 13 foes played at both count 2 and count 1. The 5 parked foes stay at their stored start rates on both lists. Pretend count 2 is the start. Its loss weights, renormalized on these foes, score that list at 44.19% and the reverse list at 43.38% (-0.80 pp, gap SE 0.56%, -1.43 combined standard errors). The 90% prefix of this vector covers 90.89%: Mill, Set D Standard 60 (Charm Ogerpon), Carpet Set H (Team Rocket's Zapdos / Pikachu 60), Mega Starmie, Kecleon, Doll, Set M Standard 60 (Mew ex / Spiky Energy), Carpet Set G (Clefairy / Ledian 60), Celebi Mill, 二森林, Worlds 2026 Hedrick Dragapult, Set S Standard 60 (Floragato hunter), Set C Standard 60 (Clefairy / Mewtwo). Largest reverse gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.00 pp (contribution +0.22 pp), Celebi Mill +1.12 pp (contribution +0.06 pp), Mill +0.37 pp (contribution +0.05 pp). Largest reverse losses: Mega Starmie -4.25 pp (contribution -0.34 pp), Worlds 2026 Hedrick Dragapult -4.87 pp (contribution -0.22 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.63 pp (contribution -0.21 pp). Foes in the vector but outside that prefix: Set T Standard 60 (Dragapult ex), Unlimited 60 (Ambipom Hand Fling), Chris Brewer Lucario Hariyama, Unlimited Dragapult (Pidgeot / Rotom V), Iron Thorns. The reverse rate is not higher, so this is not a 悖论提升.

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
- Igglybuff ×3
- Buddy-Buddy Poffin ×2
- Level Ball ×2
- Mime Jr. ×2
- Rescue Carrier ×2
- Sableye ×2
- Slumbering Forest ×2
- Snorlax Doll ×2
- Arven ×1
- Energy Search ×1
- Field Blower ×1
- Life Dew ×1
- Manaphy ×1
- Nincada ×1
- Shedinja ×1
- Switch ×1
- Team Rocket's Petrel ×1

## Step 2

List entering this step: weighted 43.73% ± 0.40%. Each row replaces one copy of that card with Slumbering Forest.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sleep checks | Puzzle |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Darkness Energy | 5 | 44.62% | 0.40% | 60.08% | Mill 4.25% | +0.89 pp | 4.32 | 3.98 |
| Snorlax Doll | 2 | 44.25% | 0.41% | 59.52% | Mill 5.00% | +0.52 pp | 4.28 | 4.02 |
| Battle Cage | 3 | 44.12% | 0.40% | 59.72% | Mill 3.62% | +0.39 pp | 4.39 | 4.02 |
| Nincada | 1 | 44.01% | 0.40% | 59.41% | Mill 4.88% | +0.28 pp | 4.35 | 4.05 |
| Team Rocket's Petrel | 1 | 43.96% | 0.40% | 59.45% | Mill 4.12% | +0.24 pp | 4.21 | 3.78 |
| Shedinja | 1 | 43.74% | 0.40% | 59.38% | Mill 4.62% | +0.01 pp | 4.25 | 4.00 |
| Igglybuff | 3 | 43.71% | 0.40% | 59.44% | Mill 3.00% | -0.01 pp | 4.21 | 3.96 |
| Mime Jr. | 2 | 43.70% | 0.40% | 59.15% | Mill 4.12% | -0.03 pp | 3.73 | 4.09 |
| Field Blower | 1 | 43.66% | 0.40% | 59.22% | Mill 5.00% | -0.07 pp | 4.40 | 4.08 |
| Switch | 1 | 43.62% | 0.40% | 59.14% | Mill 4.25% | -0.11 pp | 4.29 | 3.94 |
| Rescue Carrier | 2 | 43.47% | 0.40% | 58.96% | Mill 5.12% | -0.26 pp | 4.23 | 3.93 |
| Energy Search | 1 | 43.40% | 0.40% | 59.16% | Mill 4.12% | -0.32 pp | 4.36 | 3.78 |
| Level Ball | 2 | 43.34% | 0.40% | 58.97% | Mill 3.50% | -0.39 pp | 4.24 | 3.93 |
| Manaphy | 1 | 43.19% | 0.39% | 59.00% | Mill 4.62% | -0.54 pp | 4.16 | 4.38 |
| Arven | 1 | 43.02% | 0.40% | 58.71% | Mill 5.38% | -0.71 pp | 4.32 | 3.93 |
| Life Dew | 1 | 42.71% | 0.40% | 58.38% | Mill 4.25% | -1.01 pp | 4.36 | 4.01 |
| Robo Substitute Team Flare Gear | 4 | 42.59% | 0.39% | 58.64% | Mill 4.75% | -1.14 pp | 4.26 | 4.04 |
| Cursed Shovel | 3 | 42.53% | 0.40% | 58.25% | Mill 3.50% | -1.20 pp | 4.21 | 4.00 |
| VS Seeker | 4 | 42.36% | 0.39% | 58.33% | Mill 2.50% | -1.37 pp | 4.33 | 4.16 |
| Puzzle of Time | 4 | 42.17% | 0.40% | 57.97% | Mill 3.62% | -1.56 pp | 4.27 | 2.91 |
| Buddy-Buddy Poffin | 2 | 42.05% | 0.40% | 57.80% | Mill 4.88% | -1.68 pp | 4.19 | 3.86 |
| Lillie's Poké Doll | 4 | 41.93% | 0.39% | 57.90% | Mill 4.25% | -1.80 pp | 4.19 | 4.04 |
| Lillie's Determination | 4 | 41.60% | 0.40% | 57.47% | Mill 4.12% | -2.12 pp | 4.09 | 3.78 |
| Sableye | 2 | 41.51% | 0.39% | 57.67% | Mill 4.75% | -2.21 pp | 4.71 | 3.27 |
| Team Rocket's Handiwork | 4 | 40.18% | 0.38% | 56.47% | Mill 3.12% | -3.54 pp | 4.33 | 4.05 |

Kept −Darkness Energy for Slumbering Forest at 44.62% (+0.89 pp against the previous count, 1.58 combined standard errors).

Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves +0.89 pp (1.58 combined standard errors, gap SE 0.56%). Against the previous count it moves +0.89 pp (1.58 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +4.25 pp (contribution +0.36 pp), Worlds 2026 Hedrick Dragapult +4.87 pp (contribution +0.25 pp), Set M Standard 60 (Mew ex / Spiky Energy) +3.63 pp (contribution +0.22 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.00 pp (contribution -0.21 pp), Celebi Mill -1.12 pp (contribution -0.06 pp), Mill -0.37 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.32 per game. Puzzle of Time retrieved 3.97 → 3.98 cards per game. The sample has no separate counter for −Darkness Energy.
End reasons, weighted: prizes 6.25% → 5.27%, empty 15.84% → 15.27%, foe_decked 42.69% → 43.61%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 6.25% → 5.27%, empty 15.84% → 15.27%, foe_decked 42.69% → 43.61%.

−Arven moves -0.71 pp against the list entering this step, -1.26 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.71 pp (-1.26 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.71 pp (-1.26 combined standard errors, gap SE 0.56%).
Largest gains: Doll +3.12 pp (contribution +0.22 pp), Mill +0.75 pp (contribution +0.10 pp), Worlds 2026 Hedrick Dragapult +1.50 pp (contribution +0.08 pp).
Largest losses: Mega Starmie -4.50 pp (contribution -0.38 pp), Kecleon -3.75 pp (contribution -0.28 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.38 pp (contribution -0.15 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.32 per game. Puzzle of Time retrieved 3.97 → 3.93 cards per game. The sample has no separate counter for −Arven.
End reasons, weighted: prizes 6.25% → 6.85%, foe_decked 42.69% → 41.94%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.25% → 6.85%, foe_decked 42.69% → 41.94%.

−Buddy-Buddy Poffin moves -1.68 pp against the list entering this step, -2.99 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -1.68 pp (-2.99 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.68 pp (-2.99 combined standard errors, gap SE 0.56%).
Largest gains: Worlds 2026 Hedrick Dragapult +2.00 pp (contribution +0.10 pp), Celebi Mill +2.00 pp (contribution +0.10 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -5.87 pp (contribution -0.49 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.88 pp (contribution -0.36 pp), Kecleon -3.50 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.19 per game. Puzzle of Time retrieved 3.97 → 3.86 cards per game. The sample has no separate counter for −Buddy-Buddy Poffin.
End reasons, weighted: prizes 6.25% → 5.55%, empty 15.84% → 17.77%, foe_decked 42.69% → 41.06%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.25% → 5.55%, empty 15.84% → 17.77%, foe_decked 42.69% → 41.06%.

−Cursed Shovel moves -1.20 pp against the list entering this step, -2.14 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -1.20 pp (-2.14 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.20 pp (-2.14 combined standard errors, gap SE 0.56%).
Largest gains: Worlds 2026 Hedrick Dragapult +0.75 pp (contribution +0.04 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.25 pp (contribution +0.01 pp).
Largest losses: Doll -3.25 pp (contribution -0.23 pp), Celebi Mill -3.25 pp (contribution -0.17 pp), Kecleon -2.12 pp (contribution -0.16 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.21 per game. Puzzle of Time retrieved 3.97 → 4.00 cards per game. The sample has no separate counter for −Cursed Shovel.
End reasons, weighted: prizes 6.25% → 6.78%, empty 15.84% → 14.92%, foe_decked 42.69% → 41.67%, turn_prizes 13.86% → 14.49%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.25% → 6.78%, empty 15.84% → 14.92%, foe_decked 42.69% → 41.67%, turn_prizes 13.86% → 14.49%.

−Life Dew moves -1.01 pp against the list entering this step, -1.81 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -1.01 pp (-1.81 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.01 pp (-1.81 combined standard errors, gap SE 0.56%).
Largest gains: Worlds 2026 Hedrick Dragapult +2.75 pp (contribution +0.14 pp), Doll +1.25 pp (contribution +0.09 pp), 二森林 +1.12 pp (contribution +0.06 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.25 pp (contribution -0.38 pp), Set D Standard 60 (Charm Ogerpon) -1.87 pp (contribution -0.21 pp), Kecleon -2.62 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.36 per game. Puzzle of Time retrieved 3.97 → 4.01 cards per game. The sample has no separate counter for −Life Dew.
End reasons, weighted: prizes 6.25% → 8.72%, empty 15.84% → 14.43%, foe_decked 42.69% → 41.82%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.25% → 8.72%, empty 15.84% → 14.43%, foe_decked 42.69% → 41.82%.

−Lillie's Determination moves -2.12 pp against the list entering this step, -3.80 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -2.12 pp (-3.80 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.12 pp (-3.80 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +1.50 pp (contribution +0.08 pp).
Largest losses: Mega Starmie -11.50 pp (contribution -0.96 pp), Carpet Set G (Clefairy / Ledian 60) -4.75 pp (contribution -0.27 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.00 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.09 per game. Puzzle of Time retrieved 3.97 → 3.78 cards per game. The sample has no separate counter for −Lillie's Determination.
End reasons, weighted: empty 15.84% → 17.49%, foe_decked 42.69% → 40.54%, turn_hp 2.59% → 3.10%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.84% → 17.49%, foe_decked 42.69% → 40.54%, turn_hp 2.59% → 3.10%.

−Lillie's Poké Doll moves -1.80 pp against the list entering this step, -3.22 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.80 pp (-3.22 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.80 pp (-3.22 combined standard errors, gap SE 0.56%).
Largest gains: Doll +1.00 pp (contribution +0.07 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.62 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -5.37 pp (contribution -0.45 pp), Set D Standard 60 (Charm Ogerpon) -4.00 pp (contribution -0.44 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.38 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.19 per game. Puzzle of Time retrieved 3.97 → 4.04 cards per game. The sample has no separate counter for −Lillie's Poké Doll.
End reasons, weighted: empty 15.84% → 17.85%, foe_decked 42.69% → 41.01%, turn_prizes 13.86% → 12.90%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.84% → 17.85%, foe_decked 42.69% → 41.01%, turn_prizes 13.86% → 12.90%.

−Puzzle of Time moves -1.56 pp against the list entering this step, -2.79 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -1.56 pp (-2.79 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.56 pp (-2.79 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +0.38 pp (contribution +0.04 pp), Worlds 2026 Hedrick Dragapult +0.25 pp (contribution +0.01 pp), 二森林 +0.25 pp (contribution +0.01 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.12 pp (contribution -0.33 pp), Doll -3.50 pp (contribution -0.25 pp), Kecleon -3.00 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.27 per game. Puzzle of Time retrieved 3.97 → 2.91 cards per game. Puzzle of Time is the cut, and its retrieve counter is the Puzzle line above.
End reasons, weighted: foe_decked 42.69% → 41.18%, turn_prizes 13.86% → 14.95%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 42.69% → 41.18%, turn_prizes 13.86% → 14.95%.

−Robo Substitute Team Flare Gear moves -1.14 pp against the list entering this step, -2.05 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.14 pp (-2.05 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.14 pp (-2.05 combined standard errors, gap SE 0.56%).
Largest gains: Worlds 2026 Hedrick Dragapult +2.50 pp (contribution +0.13 pp), Set S Standard 60 (Floragato hunter) +1.63 pp (contribution +0.05 pp), Celebi Mill +0.88 pp (contribution +0.04 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -5.37 pp (contribution -0.60 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.75 pp (contribution -0.29 pp), Doll -3.00 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.26 per game. Puzzle of Time retrieved 3.97 → 4.04 cards per game. The sample has no separate counter for −Robo Substitute Team Flare Gear.
End reasons, weighted: empty 15.84% → 16.85%, foe_decked 42.69% → 41.56%, turn_prizes 13.86% → 13.36%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.84% → 16.85%, foe_decked 42.69% → 41.56%, turn_prizes 13.86% → 13.36%.

−Sableye moves -2.21 pp against the list entering this step, -3.98 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -2.21 pp (-3.98 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.21 pp (-3.98 combined standard errors, gap SE 0.56%).
Largest gains: Set S Standard 60 (Floragato hunter) +2.00 pp (contribution +0.07 pp), Worlds 2026 Hedrick Dragapult +0.62 pp (contribution +0.03 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.00 pp (contribution +0.03 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.88 pp (contribution -0.62 pp), Doll -5.00 pp (contribution -0.35 pp), Mega Starmie -4.00 pp (contribution -0.34 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.71 per game. Puzzle of Time retrieved 3.97 → 3.27 cards per game. The sample has no separate counter for −Sableye.
End reasons, weighted: prizes 6.25% → 4.05%, empty 15.84% → 19.45%, foe_decked 42.69% → 40.47%, turn_hp 2.59% → 3.16%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.25% → 4.05%, empty 15.84% → 19.45%, foe_decked 42.69% → 40.47%, turn_hp 2.59% → 3.16%.

−Team Rocket's Handiwork moves -3.54 pp against the list entering this step, -6.44 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -3.54 pp (-6.44 combined standard errors, gap SE 0.55%). Against the previous count it moves -3.54 pp (-6.44 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +0.38 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.50 pp (contribution -0.80 pp), Set D Standard 60 (Charm Ogerpon) -4.25 pp (contribution -0.47 pp), Mega Starmie -5.12 pp (contribution -0.43 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.33 per game. Puzzle of Time retrieved 3.97 → 4.05 cards per game. The sample has no separate counter for −Team Rocket's Handiwork.
End reasons, weighted: foe_decked 42.69% → 39.06%, turn_prizes 13.86% → 16.47%, turn_hp 2.59% → 3.23%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 42.69% → 39.06%, turn_prizes 13.86% → 16.47%, turn_hp 2.59% → 3.23%.

−VS Seeker moves -1.37 pp against the list entering this step, -2.47 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -1.37 pp (-2.47 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.37 pp (-2.47 combined standard errors, gap SE 0.55%).
Largest gains: Doll +1.62 pp (contribution +0.11 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.75 pp (contribution +0.05 pp), Worlds 2026 Hedrick Dragapult +0.75 pp (contribution +0.04 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.75 pp (contribution -0.42 pp), Kecleon -4.00 pp (contribution -0.30 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.62 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 3.15 → 4.33 per game. Puzzle of Time retrieved 3.97 → 4.16 cards per game. The sample has no separate counter for −VS Seeker.
End reasons, weighted: foe_decked 42.69% → 41.12%, turn_prizes 13.86% → 14.73%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 42.69% → 41.12%, turn_prizes 13.86% → 14.73%.

## Step 3

List entering this step: weighted 44.62% ± 0.40%. Each row replaces one copy of that card with Slumbering Forest.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sleep checks | Puzzle |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nincada | 1 | 44.41% | 0.40% | 59.88% | Mill 5.25% | -0.21 pp | 5.12 | 4.05 |
| Team Rocket's Petrel | 1 | 44.05% | 0.40% | 59.42% | Mill 4.38% | -0.56 pp | 5.01 | 3.74 |
| Battle Cage | 3 | 43.77% | 0.39% | 59.60% | Mill 3.25% | -0.84 pp | 5.13 | 4.01 |
| Energy Search | 1 | 43.67% | 0.40% | 59.28% | Mill 3.38% | -0.95 pp | 5.34 | 3.56 |
| Shedinja | 1 | 43.54% | 0.40% | 59.17% | Mill 2.75% | -1.08 pp | 5.11 | 3.90 |
| Switch | 1 | 43.54% | 0.40% | 59.17% | Mill 3.88% | -1.08 pp | 4.97 | 3.81 |
| Life Dew | 1 | 43.42% | 0.40% | 59.07% | Mill 4.12% | -1.20 pp | 5.20 | 3.93 |
| Igglybuff | 3 | 43.42% | 0.39% | 59.31% | Mill 3.88% | -1.20 pp | 4.97 | 3.92 |
| Rescue Carrier | 2 | 43.31% | 0.40% | 59.13% | Mill 4.12% | -1.31 pp | 4.96 | 3.84 |
| Snorlax Doll | 2 | 43.10% | 0.40% | 58.83% | Mill 3.88% | -1.51 pp | 5.09 | 3.93 |
| Arven | 1 | 43.04% | 0.40% | 58.70% | Mill 4.38% | -1.58 pp | 5.18 | 3.78 |
| Field Blower | 1 | 43.04% | 0.40% | 58.75% | Mill 4.50% | -1.58 pp | 5.25 | 3.97 |
| Manaphy | 1 | 42.73% | 0.39% | 58.87% | Mill 4.00% | -1.89 pp | 5.01 | 4.17 |
| Robo Substitute Team Flare Gear | 4 | 42.66% | 0.39% | 58.62% | Mill 3.50% | -1.95 pp | 4.96 | 3.99 |
| Mime Jr. | 2 | 42.60% | 0.40% | 58.28% | Mill 3.75% | -2.02 pp | 4.39 | 3.95 |
| Cursed Shovel | 3 | 42.54% | 0.39% | 58.56% | Mill 4.00% | -2.08 pp | 5.21 | 3.95 |
| Lillie's Poké Doll | 4 | 42.45% | 0.39% | 58.37% | Mill 3.50% | -2.17 pp | 5.09 | 3.95 |
| Darkness Energy | 4 | 42.36% | 0.39% | 58.29% | Mill 2.88% | -2.26 pp | 5.24 | 3.70 |
| Puzzle of Time | 4 | 42.24% | 0.39% | 58.33% | Mill 3.75% | -2.38 pp | 5.10 | 2.86 |
| Level Ball | 2 | 42.11% | 0.39% | 57.99% | Mill 3.75% | -2.51 pp | 5.11 | 3.77 |
| VS Seeker | 4 | 42.08% | 0.39% | 58.17% | Mill 3.00% | -2.54 pp | 5.17 | 3.92 |
| Sableye | 2 | 41.93% | 0.39% | 57.88% | Mill 3.88% | -2.69 pp | 5.47 | 3.24 |
| Lillie's Determination | 4 | 41.69% | 0.39% | 57.96% | Mill 3.38% | -2.92 pp | 4.89 | 3.60 |
| Buddy-Buddy Poffin | 2 | 41.40% | 0.39% | 57.48% | Mill 3.88% | -3.22 pp | 5.00 | 3.60 |
| Team Rocket's Handiwork | 4 | 40.19% | 0.39% | 56.31% | Mill 3.88% | -4.42 pp | 5.26 | 4.05 |

Kept −Nincada for Slumbering Forest at 44.41% (-0.21 pp against the previous count, -0.37 combined standard errors).

Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Nincada: Dig [Colorless] 10: Flip a coin. If heads, prevent all effects of attacks, including damage, done to this Pokémon during your opponent's next turn.
Against the start the weighted rate moves +0.68 pp (1.21 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.21 pp (-0.37 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set G (Clefairy / Ledian 60) +4.00 pp (contribution +0.22 pp), Celebi Mill +3.37 pp (contribution +0.17 pp), Mill +1.00 pp (contribution +0.13 pp).
Largest losses: Mega Starmie -7.38 pp (contribution -0.62 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.50 pp (contribution -0.21 pp), Worlds 2026 Hedrick Dragapult -4.00 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.12 per game. Puzzle of Time retrieved 3.98 → 4.05 cards per game. The sample has no separate counter for −Nincada.
End reasons, weighted: prizes 5.27% → 6.03%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved up against the start, and it did not move by a combined standard error against the previous count. The end reasons that moved are: prizes 5.27% → 6.03%.

−Arven moves -1.58 pp against the list entering this step, -2.83 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.69 pp (-1.23 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.58 pp (-2.83 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +1.00 pp (contribution +0.05 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.37 pp (contribution +0.04 pp), Doll +0.37 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -7.63 pp (contribution -0.64 pp), Worlds 2026 Hedrick Dragapult -5.37 pp (contribution -0.28 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.00 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.18 per game. Puzzle of Time retrieved 3.98 → 3.78 cards per game. The sample has no separate counter for −Arven.
End reasons, weighted: prizes 5.27% → 6.22%, empty 15.27% → 15.83%, foe_decked 43.61% → 41.84%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.27% → 6.22%, empty 15.27% → 15.83%, foe_decked 43.61% → 41.84%.

−Battle Cage moves -0.84 pp against the list entering this step, -1.52 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves +0.05 pp (0.08 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.84 pp (-1.52 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.12 pp (contribution +0.33 pp), Carpet Set G (Clefairy / Ledian 60) +4.00 pp (contribution +0.22 pp), Celebi Mill +3.63 pp (contribution +0.19 pp).
Largest losses: Mega Starmie -9.25 pp (contribution -0.78 pp), Worlds 2026 Hedrick Dragapult -6.00 pp (contribution -0.31 pp), Set D Standard 60 (Charm Ogerpon) -2.25 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.13 per game. Puzzle of Time retrieved 3.98 → 4.01 cards per game. The sample has no separate counter for −Battle Cage.
End reasons, weighted: empty 15.27% → 15.85%, foe_decked 43.61% → 42.69%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 15.27% → 15.85%, foe_decked 43.61% → 42.69%.

−Buddy-Buddy Poffin moves -3.22 pp against the list entering this step, -5.81 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -2.33 pp (-4.19 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.22 pp (-5.81 combined standard errors, gap SE 0.55%).
Largest gains: 二森林 +0.38 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -8.38 pp (contribution -0.70 pp), Kecleon -8.62 pp (contribution -0.64 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.75 pp (contribution -0.35 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.00 per game. Puzzle of Time retrieved 3.98 → 3.60 cards per game. The sample has no separate counter for −Buddy-Buddy Poffin.
End reasons, weighted: empty 15.27% → 17.92%, foe_decked 43.61% → 40.48%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.27% → 17.92%, foe_decked 43.61% → 40.48%.

−Cursed Shovel moves -2.08 pp against the list entering this step, -3.75 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -1.19 pp (-2.14 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.08 pp (-3.75 combined standard errors, gap SE 0.55%).
Largest gains: Set C Standard 60 (Clefairy / Mewtwo) +1.88 pp (contribution +0.06 pp), 二森林 +1.00 pp (contribution +0.05 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.62 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -8.62 pp (contribution -0.72 pp), Kecleon -4.37 pp (contribution -0.33 pp), Set D Standard 60 (Charm Ogerpon) -2.62 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.21 per game. Puzzle of Time retrieved 3.98 → 3.95 cards per game. The sample has no separate counter for −Cursed Shovel.
End reasons, weighted: foe_decked 43.61% → 41.48%, turn_prizes 14.22% → 15.50%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 43.61% → 41.48%, turn_prizes 14.22% → 15.50%.

−Darkness Energy moves -2.26 pp against the list entering this step, -4.07 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves -1.37 pp (-2.46 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.26 pp (-4.07 combined standard errors, gap SE 0.55%).
Largest gains: Set C Standard 60 (Clefairy / Mewtwo) +1.25 pp (contribution +0.04 pp), Carpet Set G (Clefairy / Ledian 60) +0.38 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -6.88 pp (contribution -0.58 pp), Doll -5.38 pp (contribution -0.38 pp), Worlds 2026 Hedrick Dragapult -5.37 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.24 per game. Puzzle of Time retrieved 3.98 → 3.70 cards per game. The sample has no separate counter for −Darkness Energy.
End reasons, weighted: empty 15.27% → 15.92%, decked 18.47% → 19.05%, foe_decked 43.61% → 41.33%, turn_prizes 14.22% → 15.06%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.27% → 15.92%, decked 18.47% → 19.05%, foe_decked 43.61% → 41.33%, turn_prizes 14.22% → 15.06%.

−Energy Search moves -0.95 pp against the list entering this step, -1.70 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.06 pp (-0.11 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.95 pp (-1.70 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.75 pp (contribution +0.29 pp), Kecleon +2.25 pp (contribution +0.17 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.37 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -8.13 pp (contribution -0.68 pp), Doll -4.38 pp (contribution -0.31 pp), Worlds 2026 Hedrick Dragapult -3.75 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.34 per game. Puzzle of Time retrieved 3.98 → 3.56 cards per game. The sample has no separate counter for −Energy Search.
End reasons, weighted: empty 15.27% → 15.83%, decked 18.47% → 19.01%, foe_decked 43.61% → 42.60%, turn_prizes 14.22% → 13.68%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 15.27% → 15.83%, decked 18.47% → 19.01%, foe_decked 43.61% → 42.60%, turn_prizes 14.22% → 13.68%.

−Field Blower moves -1.58 pp against the list entering this step, -2.83 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves -0.69 pp (-1.23 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.58 pp (-2.83 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +1.50 pp (contribution +0.08 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -6.75 pp (contribution -0.57 pp), Doll -5.00 pp (contribution -0.35 pp), Worlds 2026 Hedrick Dragapult -6.25 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.25 per game. Puzzle of Time retrieved 3.98 → 3.97 cards per game. The sample has no separate counter for −Field Blower.
End reasons, weighted: empty 15.27% → 15.80%, foe_decked 43.61% → 42.04%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.27% → 15.80%, foe_decked 43.61% → 42.04%.

−Igglybuff moves -1.20 pp against the list entering this step, -2.16 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves -0.31 pp (-0.56 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.20 pp (-2.16 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +2.62 pp (contribution +0.13 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.12 pp (contribution +0.03 pp), Celebi Mill +0.62 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -8.00 pp (contribution -0.67 pp), Set D Standard 60 (Charm Ogerpon) -3.00 pp (contribution -0.33 pp), Worlds 2026 Hedrick Dragapult -4.75 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 4.97 per game. Puzzle of Time retrieved 3.98 → 3.92 cards per game. The sample has no separate counter for −Igglybuff.
End reasons, weighted: empty 15.27% → 17.04%, foe_decked 43.61% → 42.42%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 15.27% → 17.04%, foe_decked 43.61% → 42.42%.

−Level Ball moves -2.51 pp against the list entering this step, -4.51 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.62 pp (-2.90 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.51 pp (-4.51 combined standard errors, gap SE 0.56%).
Largest gains: none.
Largest losses: Mega Starmie -11.25 pp (contribution -0.94 pp), Kecleon -6.25 pp (contribution -0.47 pp), Worlds 2026 Hedrick Dragapult -3.75 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.11 per game. Puzzle of Time retrieved 3.98 → 3.77 cards per game. The sample has no separate counter for −Level Ball.
End reasons, weighted: empty 15.27% → 17.10%, foe_decked 43.61% → 40.93%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.27% → 17.10%, foe_decked 43.61% → 40.93%.

−Life Dew moves -1.20 pp against the list entering this step, -2.14 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -0.31 pp (-0.55 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.20 pp (-2.14 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.25 pp (contribution +0.13 pp), Celebi Mill +2.50 pp (contribution +0.13 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.75 pp (contribution +0.05 pp).
Largest losses: Mega Starmie -8.50 pp (contribution -0.71 pp), Worlds 2026 Hedrick Dragapult -5.87 pp (contribution -0.30 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.13 pp (contribution -0.13 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.20 per game. Puzzle of Time retrieved 3.98 → 3.93 cards per game. The sample has no separate counter for −Life Dew.
End reasons, weighted: prizes 5.27% → 8.08%, empty 15.27% → 14.12%, foe_decked 43.61% → 42.48%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.27% → 8.08%, empty 15.27% → 14.12%, foe_decked 43.61% → 42.48%.

−Lillie's Determination moves -2.92 pp against the list entering this step, -5.30 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -2.03 pp (-3.67 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.92 pp (-5.30 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +3.25 pp (contribution +0.17 pp), 二森林 +1.75 pp (contribution +0.09 pp), Set S Standard 60 (Floragato hunter) +0.37 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -13.88 pp (contribution -1.16 pp), Kecleon -6.00 pp (contribution -0.45 pp), Set D Standard 60 (Charm Ogerpon) -3.25 pp (contribution -0.36 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 4.89 per game. Puzzle of Time retrieved 3.98 → 3.60 cards per game. The sample has no separate counter for −Lillie's Determination.
End reasons, weighted: empty 15.27% → 17.51%, foe_decked 43.61% → 40.63%, turn_hp 2.74% → 3.30%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.27% → 17.51%, foe_decked 43.61% → 40.63%, turn_hp 2.74% → 3.30%.

−Lillie's Poké Doll moves -2.17 pp against the list entering this step, -3.90 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.28 pp (-2.30 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.17 pp (-3.90 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.87 pp (contribution +0.41 pp), Celebi Mill +4.75 pp (contribution +0.24 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.00 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -8.00 pp (contribution -0.67 pp), Set D Standard 60 (Charm Ogerpon) -5.00 pp (contribution -0.55 pp), Set M Standard 60 (Mew ex / Spiky Energy) -7.38 pp (contribution -0.45 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.09 per game. Puzzle of Time retrieved 3.98 → 3.95 cards per game. The sample has no separate counter for −Lillie's Poké Doll.
End reasons, weighted: empty 15.27% → 17.97%, foe_decked 43.61% → 41.52%, turn_prizes 14.22% → 13.14%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.27% → 17.97%, foe_decked 43.61% → 41.52%, turn_prizes 14.22% → 13.14%.

−Manaphy moves -1.89 pp against the list entering this step, -3.42 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -1.00 pp (-1.80 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.89 pp (-3.42 combined standard errors, gap SE 0.55%).
Largest gains: Carpet Set G (Clefairy / Ledian 60) +5.37 pp (contribution +0.30 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.62 pp (contribution +0.28 pp), Celebi Mill +3.00 pp (contribution +0.15 pp).
Largest losses: Mega Starmie -28.50 pp (contribution -2.39 pp), Worlds 2026 Hedrick Dragapult -5.00 pp (contribution -0.26 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.88 pp (contribution -0.11 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.01 per game. Puzzle of Time retrieved 3.98 → 4.17 cards per game. The sample has no separate counter for −Manaphy.
End reasons, weighted: empty 15.27% → 18.75%, foe_decked 43.61% → 41.84%, turn_prizes 14.22% → 13.07%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.27% → 18.75%, foe_decked 43.61% → 41.84%, turn_prizes 14.22% → 13.07%.

−Mime Jr. moves -2.02 pp against the list entering this step, -3.62 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -1.13 pp (-2.02 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.02 pp (-3.62 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +1.50 pp (contribution +0.08 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.13 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -8.13 pp (contribution -0.68 pp), Set M Standard 60 (Mew ex / Spiky Energy) -7.63 pp (contribution -0.47 pp), Worlds 2026 Hedrick Dragapult -6.00 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 4.39 per game. Puzzle of Time retrieved 3.98 → 3.95 cards per game. The sample has no separate counter for −Mime Jr..
End reasons, weighted: prizes 5.27% → 4.47%, empty 15.27% → 17.89%, foe_decked 43.61% → 41.47%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.27% → 4.47%, empty 15.27% → 17.89%, foe_decked 43.61% → 41.47%.

−Puzzle of Time moves -2.38 pp against the list entering this step, -4.29 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -1.49 pp (-2.67 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.38 pp (-4.29 combined standard errors, gap SE 0.55%).
Largest gains: Set C Standard 60 (Clefairy / Mewtwo) +2.00 pp (contribution +0.06 pp).
Largest losses: Mega Starmie -7.50 pp (contribution -0.63 pp), Kecleon -6.37 pp (contribution -0.48 pp), Set D Standard 60 (Charm Ogerpon) -2.62 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.10 per game. Puzzle of Time retrieved 3.98 → 2.86 cards per game. Puzzle of Time is the cut, and its retrieve counter is the Puzzle line above.
End reasons, weighted: empty 15.27% → 16.49%, foe_decked 43.61% → 41.18%, turn_hp 2.74% → 3.29%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.27% → 16.49%, foe_decked 43.61% → 41.18%, turn_hp 2.74% → 3.29%.

−Rescue Carrier moves -1.31 pp against the list entering this step, -2.35 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -0.42 pp (-0.75 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.31 pp (-2.35 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +2.50 pp (contribution +0.13 pp), Carpet Set G (Clefairy / Ledian 60) +1.38 pp (contribution +0.08 pp), 二森林 +0.50 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -6.75 pp (contribution -0.57 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.75 pp (contribution -0.23 pp), Kecleon -2.62 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 4.96 per game. Puzzle of Time retrieved 3.98 → 3.84 cards per game. The sample has no separate counter for −Rescue Carrier.
End reasons, weighted: prizes 5.27% → 4.07%, empty 15.27% → 17.77%, foe_decked 43.61% → 42.04%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.27% → 4.07%, empty 15.27% → 17.77%, foe_decked 43.61% → 42.04%.

−Robo Substitute Team Flare Gear moves -1.95 pp against the list entering this step, -3.53 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.06 pp (-1.91 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.95 pp (-3.53 combined standard errors, gap SE 0.55%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.62 pp (contribution +0.17 pp), Celebi Mill +2.37 pp (contribution +0.12 pp), 二森林 +1.62 pp (contribution +0.08 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -5.25 pp (contribution -0.58 pp), Mega Starmie -5.25 pp (contribution -0.44 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.38 pp (contribution -0.39 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 4.96 per game. Puzzle of Time retrieved 3.98 → 3.99 cards per game. The sample has no separate counter for −Robo Substitute Team Flare Gear.
End reasons, weighted: prizes 5.27% → 5.92%, empty 15.27% → 17.59%, foe_decked 43.61% → 41.61%, turn_prizes 14.22% → 13.00%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.27% → 5.92%, empty 15.27% → 17.59%, foe_decked 43.61% → 41.61%, turn_prizes 14.22% → 13.00%.

−Sableye moves -2.69 pp against the list entering this step, -4.84 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -1.80 pp (-3.23 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.69 pp (-4.84 combined standard errors, gap SE 0.55%).
Largest gains: none.
Largest losses: Mega Starmie -8.13 pp (contribution -0.68 pp), Set D Standard 60 (Charm Ogerpon) -3.38 pp (contribution -0.37 pp), Doll -4.75 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.47 per game. Puzzle of Time retrieved 3.98 → 3.24 cards per game. The sample has no separate counter for −Sableye.
End reasons, weighted: prizes 5.27% → 3.73%, empty 15.27% → 19.49%, foe_decked 43.61% → 40.77%, turn_prizes 14.22% → 13.42%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.27% → 3.73%, empty 15.27% → 19.49%, foe_decked 43.61% → 40.77%, turn_prizes 14.22% → 13.42%.

−Shedinja moves -1.08 pp against the list entering this step, -1.93 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless]: Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves -0.19 pp (-0.33 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.08 pp (-1.93 combined standard errors, gap SE 0.56%).
Largest gains: Kecleon +2.50 pp (contribution +0.19 pp), Set D Standard 60 (Charm Ogerpon) +1.38 pp (contribution +0.15 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.00 pp (contribution +0.11 pp).
Largest losses: Mega Starmie -7.63 pp (contribution -0.64 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.00 pp (contribution -0.25 pp), Mill -1.50 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.11 per game. Puzzle of Time retrieved 3.98 → 3.90 cards per game. The sample has no separate counter for −Shedinja.
End reasons, weighted: prizes 5.27% → 6.95%, empty 15.27% → 14.20%, foe_decked 43.61% → 42.44%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.27% → 6.95%, empty 15.27% → 14.20%, foe_decked 43.61% → 42.44%.

−Snorlax Doll moves -1.51 pp against the list entering this step, -2.71 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.63 pp (-1.12 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.51 pp (-2.71 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.75 pp (contribution +0.19 pp), Set S Standard 60 (Floragato hunter) +1.12 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -4.75 pp (contribution -0.40 pp), Doll -4.75 pp (contribution -0.33 pp), Kecleon -3.88 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.09 per game. Puzzle of Time retrieved 3.98 → 3.93 cards per game. The sample has no separate counter for −Snorlax Doll.
End reasons, weighted: empty 15.27% → 15.95%, foe_decked 43.61% → 42.15%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.27% → 15.95%, foe_decked 43.61% → 42.15%.

−Switch moves -1.08 pp against the list entering this step, -1.93 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves -0.19 pp (-0.34 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.08 pp (-1.93 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.50 pp (contribution +0.05 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.62 pp (contribution +0.05 pp), Celebi Mill +0.25 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -2.62 pp (contribution -0.22 pp), Carpet Set G (Clefairy / Ledian 60) -3.87 pp (contribution -0.22 pp), 二森林 -3.12 pp (contribution -0.16 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 4.97 per game. Puzzle of Time retrieved 3.98 → 3.81 cards per game. The sample has no separate counter for −Switch.
End reasons, weighted: foe_decked 43.61% → 42.42%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: foe_decked 43.61% → 42.42%.

−Team Rocket's Handiwork moves -4.42 pp against the list entering this step, -8.02 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -3.53 pp (-6.39 combined standard errors, gap SE 0.55%). Against the previous count it moves -4.42 pp (-8.02 combined standard errors, gap SE 0.55%).
Largest gains: none.
Largest losses: Mega Starmie -10.63 pp (contribution -0.89 pp), Kecleon -9.50 pp (contribution -0.71 pp), Set D Standard 60 (Charm Ogerpon) -5.12 pp (contribution -0.57 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.26 per game. Puzzle of Time retrieved 3.98 → 4.05 cards per game. The sample has no separate counter for −Team Rocket's Handiwork.
End reasons, weighted: prizes 5.27% → 5.94%, empty 15.27% → 15.84%, decked 18.47% → 19.19%, foe_decked 43.61% → 38.95%, turn_prizes 14.22% → 16.40%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.27% → 5.94%, empty 15.27% → 15.84%, decked 18.47% → 19.19%, foe_decked 43.61% → 38.95%, turn_prizes 14.22% → 16.40%.

−Team Rocket's Petrel moves -0.56 pp against the list entering this step, -1.00 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +0.33 pp (0.58 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.56 pp (-1.00 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +6.12 pp (contribution +0.65 pp), Doll +3.38 pp (contribution +0.24 pp), 二森林 +0.38 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -9.00 pp (contribution -0.75 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.88 pp (contribution -0.24 pp), Worlds 2026 Hedrick Dragapult -4.13 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.01 per game. Puzzle of Time retrieved 3.98 → 3.74 cards per game. The sample has no separate counter for −Team Rocket's Petrel.
End reasons, weighted: empty 15.27% → 16.66%, foe_decked 43.61% → 43.00%, turn_prizes 14.22% → 13.28%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 15.27% → 16.66%, foe_decked 43.61% → 43.00%, turn_prizes 14.22% → 13.28%.

−VS Seeker moves -2.54 pp against the list entering this step, -4.60 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -1.65 pp (-2.98 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.54 pp (-4.60 combined standard errors, gap SE 0.55%).
Largest gains: Set C Standard 60 (Clefairy / Mewtwo) +1.12 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -7.75 pp (contribution -0.65 pp), Kecleon -4.62 pp (contribution -0.35 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.25 pp (contribution -0.35 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 4.32 → 5.17 per game. Puzzle of Time retrieved 3.98 → 3.92 cards per game. The sample has no separate counter for −VS Seeker.
End reasons, weighted: prizes 5.27% → 5.78%, foe_decked 43.61% → 40.94%, turn_prizes 14.22% → 15.38%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.27% → 5.78%, foe_decked 43.61% → 40.94%, turn_prizes 14.22% → 15.38%.

## Step 4

List entering this step: weighted 44.41% ± 0.40%. Each row replaces one copy of that card with Slumbering Forest.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sleep checks | Puzzle |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Energy Search | 1 | 43.80% | 0.40% | 59.39% | Mill 4.88% | -0.61 pp | 5.90 | 3.62 |
| Level Ball | 2 | 43.78% | 0.40% | 59.35% | Mill 3.62% | -0.63 pp | 5.59 | 3.87 |
| Team Rocket's Petrel | 1 | 43.53% | 0.40% | 59.01% | Mill 4.25% | -0.88 pp | 5.57 | 3.82 |
| Snorlax Doll | 2 | 43.51% | 0.40% | 59.26% | Mill 4.50% | -0.90 pp | 5.62 | 4.04 |
| Battle Cage | 3 | 43.20% | 0.40% | 58.90% | Mill 3.75% | -1.22 pp | 5.72 | 3.95 |
| Darkness Energy | 4 | 43.16% | 0.40% | 58.84% | Mill 4.50% | -1.25 pp | 5.85 | 3.79 |
| Igglybuff | 3 | 43.12% | 0.40% | 58.92% | Mill 3.88% | -1.29 pp | 5.52 | 4.01 |
| Switch | 1 | 43.10% | 0.40% | 58.81% | Mill 5.50% | -1.31 pp | 5.62 | 3.94 |
| Shedinja | 1 | 43.09% | 0.39% | 59.08% | Mill 3.12% | -1.32 pp | 5.63 | 3.99 |
| Arven | 1 | 42.87% | 0.40% | 58.43% | Mill 6.00% | -1.54 pp | 5.62 | 3.87 |
| Rescue Carrier | 2 | 42.80% | 0.39% | 58.81% | Mill 3.38% | -1.61 pp | 5.62 | 3.91 |
| Robo Substitute Team Flare Gear | 4 | 42.73% | 0.39% | 58.78% | Mill 4.38% | -1.68 pp | 5.64 | 4.08 |
| Field Blower | 1 | 42.73% | 0.40% | 58.51% | Mill 4.00% | -1.68 pp | 5.73 | 3.90 |
| Cursed Shovel | 3 | 42.65% | 0.39% | 58.58% | Mill 4.12% | -1.76 pp | 5.62 | 4.13 |
| Mime Jr. | 2 | 42.50% | 0.40% | 58.01% | Mill 4.38% | -1.91 pp | 4.92 | 4.05 |
| Manaphy | 1 | 42.17% | 0.39% | 58.21% | Mill 4.75% | -2.24 pp | 5.65 | 4.36 |
| Puzzle of Time | 4 | 42.06% | 0.39% | 57.97% | Mill 4.00% | -2.35 pp | 5.66 | 2.90 |
| VS Seeker | 4 | 41.91% | 0.39% | 57.81% | Mill 2.62% | -2.50 pp | 5.73 | 4.10 |
| Lillie's Poké Doll | 4 | 41.90% | 0.39% | 57.99% | Mill 4.12% | -2.51 pp | 5.69 | 3.98 |
| Life Dew | 1 | 41.69% | 0.39% | 57.72% | Mill 3.62% | -2.72 pp | 5.62 | 4.01 |
| Buddy-Buddy Poffin | 2 | 41.61% | 0.39% | 57.54% | Mill 3.88% | -2.80 pp | 5.52 | 3.76 |
| Sableye | 2 | 40.93% | 0.38% | 57.39% | Mill 3.50% | -3.48 pp | 6.29 | 3.18 |
| Lillie's Determination | 4 | 40.85% | 0.39% | 56.89% | Mill 4.25% | -3.56 pp | 5.48 | 3.79 |
| Team Rocket's Handiwork | 4 | 40.28% | 0.38% | 56.60% | Mill 3.00% | -4.14 pp | 5.87 | 4.07 |

Kept −Energy Search for Slumbering Forest at 43.80% (-0.61 pp against the previous count, -1.08 combined standard errors).

Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +0.08 pp (0.13 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.61 pp (-1.08 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +3.38 pp (contribution +0.28 pp), Set M Standard 60 (Mew ex / Spiky Energy) +3.50 pp (contribution +0.21 pp), Worlds 2026 Hedrick Dragapult +1.62 pp (contribution +0.08 pp).
Largest losses: Celebi Mill -8.12 pp (contribution -0.41 pp), Set D Standard 60 (Charm Ogerpon) -2.13 pp (contribution -0.24 pp), Kecleon -1.87 pp (contribution -0.14 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.90 per game. Puzzle of Time retrieved 4.05 → 3.62 cards per game. The sample has no separate counter for −Energy Search.
End reasons, weighted: foe_decked 43.53% → 42.65%, turn_hp 2.30% → 2.90%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: foe_decked 43.53% → 42.65%, turn_hp 2.30% → 2.90%.

−Arven moves -1.54 pp against the list entering this step, -2.73 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.85 pp (-1.52 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.54 pp (-2.73 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.00 pp (contribution +0.21 pp), Mill +0.75 pp (contribution +0.10 pp), 二森林 +1.50 pp (contribution +0.08 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -7.50 pp (contribution -0.42 pp), Set D Standard 60 (Charm Ogerpon) -3.00 pp (contribution -0.33 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.00 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.62 per game. Puzzle of Time retrieved 4.05 → 3.87 cards per game. The sample has no separate counter for −Arven.
End reasons, weighted: prizes 6.03% → 6.89%, empty 15.18% → 16.61%, foe_decked 43.53% → 41.98%, turn_prizes 14.28% → 13.70%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.03% → 6.89%, empty 15.18% → 16.61%, foe_decked 43.53% → 41.98%, turn_prizes 14.28% → 13.70%.

−Battle Cage moves -1.22 pp against the list entering this step, -2.16 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves -0.53 pp (-0.95 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.22 pp (-2.16 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +1.75 pp (contribution +0.19 pp), Set S Standard 60 (Floragato hunter) +1.88 pp (contribution +0.06 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.50 pp (contribution +0.05 pp).
Largest losses: Doll -8.38 pp (contribution -0.59 pp), Mill -1.50 pp (contribution -0.19 pp), 二森林 -3.63 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.72 per game. Puzzle of Time retrieved 4.05 → 3.95 cards per game. The sample has no separate counter for −Battle Cage.
End reasons, weighted: decked 18.21% → 18.91%, foe_decked 43.53% → 42.33%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: decked 18.21% → 18.91%, foe_decked 43.53% → 42.33%.

−Buddy-Buddy Poffin moves -2.80 pp against the list entering this step, -5.03 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -2.12 pp (-3.80 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.80 pp (-5.03 combined standard errors, gap SE 0.56%).
Largest gains: Worlds 2026 Hedrick Dragapult +2.12 pp (contribution +0.11 pp).
Largest losses: Doll -8.75 pp (contribution -0.61 pp), Set D Standard 60 (Charm Ogerpon) -4.38 pp (contribution -0.49 pp), Carpet Set G (Clefairy / Ledian 60) -8.00 pp (contribution -0.45 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.52 per game. Puzzle of Time retrieved 4.05 → 3.76 cards per game. The sample has no separate counter for −Buddy-Buddy Poffin.
End reasons, weighted: prizes 6.03% → 5.33%, empty 15.18% → 17.52%, decked 18.21% → 18.84%, foe_decked 43.53% → 40.79%, turn_hp 2.30% → 2.83%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.03% → 5.33%, empty 15.18% → 17.52%, decked 18.21% → 18.84%, foe_decked 43.53% → 40.79%, turn_hp 2.30% → 2.83%.

−Cursed Shovel moves -1.76 pp against the list entering this step, -3.16 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -1.08 pp (-1.94 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.76 pp (-3.16 combined standard errors, gap SE 0.56%).
Largest gains: Worlds 2026 Hedrick Dragapult +1.25 pp (contribution +0.06 pp), 二森林 +0.62 pp (contribution +0.03 pp), Doll +0.12 pp (contribution +0.01 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.75 pp (contribution -0.42 pp), Mega Starmie -4.37 pp (contribution -0.37 pp), Carpet Set G (Clefairy / Ledian 60) -5.13 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.62 per game. Puzzle of Time retrieved 4.05 → 4.13 cards per game. The sample has no separate counter for −Cursed Shovel.
End reasons, weighted: foe_decked 43.53% → 41.77%, turn_prizes 14.28% → 15.12%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 43.53% → 41.77%, turn_prizes 14.28% → 15.12%.

−Darkness Energy moves -1.25 pp against the list entering this step, -2.23 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves -0.57 pp (-1.01 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.25 pp (-2.23 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +1.50 pp (contribution +0.13 pp), Worlds 2026 Hedrick Dragapult +1.25 pp (contribution +0.06 pp), Set D Standard 60 (Charm Ogerpon) +0.38 pp (contribution +0.04 pp).
Largest losses: Doll -5.88 pp (contribution -0.41 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.00 pp (contribution -0.32 pp), Carpet Set G (Clefairy / Ledian 60) -3.63 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.85 per game. Puzzle of Time retrieved 4.05 → 3.79 cards per game. The sample has no separate counter for −Darkness Energy.
End reasons, weighted: decked 18.21% → 18.78%, foe_decked 43.53% → 42.36%, turn_prizes 14.28% → 14.97%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: decked 18.21% → 18.78%, foe_decked 43.53% → 42.36%, turn_prizes 14.28% → 14.97%.

−Field Blower moves -1.68 pp against the list entering this step, -3.00 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves -1.00 pp (-1.78 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.68 pp (-3.00 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +1.25 pp (contribution +0.10 pp), Set C Standard 60 (Clefairy / Mewtwo) +3.00 pp (contribution +0.09 pp), Kecleon +0.37 pp (contribution +0.03 pp).
Largest losses: Doll -6.25 pp (contribution -0.44 pp), Celebi Mill -6.75 pp (contribution -0.34 pp), Set D Standard 60 (Charm Ogerpon) -2.75 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.73 per game. Puzzle of Time retrieved 4.05 → 3.90 cards per game. The sample has no separate counter for −Field Blower.
End reasons, weighted: decked 18.21% → 18.93%, foe_decked 43.53% → 41.80%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: decked 18.21% → 18.93%, foe_decked 43.53% → 41.80%.

−Igglybuff moves -1.29 pp against the list entering this step, -2.31 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves -0.61 pp (-1.09 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.29 pp (-2.31 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +1.37 pp (contribution +0.07 pp), Celebi Mill +1.00 pp (contribution +0.05 pp), Worlds 2026 Hedrick Dragapult +0.38 pp (contribution +0.02 pp).
Largest losses: Kecleon -4.50 pp (contribution -0.34 pp), Doll -4.13 pp (contribution -0.29 pp), Carpet Set G (Clefairy / Ledian 60) -3.75 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.52 per game. Puzzle of Time retrieved 4.05 → 4.01 cards per game. The sample has no separate counter for −Igglybuff.
End reasons, weighted: empty 15.18% → 16.78%, foe_decked 43.53% → 42.33%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.18% → 16.78%, foe_decked 43.53% → 42.33%.

−Level Ball moves -0.63 pp against the list entering this step, -1.12 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +0.05 pp (0.10 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.63 pp (-1.12 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +2.00 pp (contribution +0.17 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.50 pp (contribution +0.16 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.75 pp (contribution +0.02 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -4.00 pp (contribution -0.22 pp), Mill -1.62 pp (contribution -0.21 pp), Kecleon -2.25 pp (contribution -0.17 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.59 per game. Puzzle of Time retrieved 4.05 → 3.87 cards per game. The sample has no separate counter for −Level Ball.
End reasons, weighted: prizes 6.03% → 5.15%, empty 15.18% → 16.82%, foe_decked 43.53% → 42.80%, turn_prizes 14.28% → 13.74%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 6.03% → 5.15%, empty 15.18% → 16.82%, foe_decked 43.53% → 42.80%, turn_prizes 14.28% → 13.74%.

−Life Dew moves -2.72 pp against the list entering this step, -4.89 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -2.04 pp (-3.66 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.72 pp (-4.89 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.25 pp (contribution +0.13 pp), 二森林 +1.50 pp (contribution +0.08 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.75 pp (contribution +0.02 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -10.25 pp (contribution -0.57 pp), Set D Standard 60 (Charm Ogerpon) -4.88 pp (contribution -0.54 pp), Kecleon -6.50 pp (contribution -0.49 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.62 per game. Puzzle of Time retrieved 4.05 → 4.01 cards per game. The sample has no separate counter for −Life Dew.
End reasons, weighted: prizes 6.03% → 8.84%, foe_decked 43.53% → 40.88%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.03% → 8.84%, foe_decked 43.53% → 40.88%.

−Lillie's Determination moves -3.56 pp against the list entering this step, -6.40 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -2.88 pp (-5.17 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.56 pp (-6.40 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +1.62 pp (contribution +0.08 pp).
Largest losses: Kecleon -8.88 pp (contribution -0.66 pp), Set D Standard 60 (Charm Ogerpon) -4.00 pp (contribution -0.44 pp), Mega Starmie -4.75 pp (contribution -0.40 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.48 per game. Puzzle of Time retrieved 4.05 → 3.79 cards per game. The sample has no separate counter for −Lillie's Determination.
End reasons, weighted: empty 15.18% → 18.01%, foe_decked 43.53% → 39.98%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.18% → 18.01%, foe_decked 43.53% → 39.98%.

−Lillie's Poké Doll moves -2.51 pp against the list entering this step, -4.53 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.83 pp (-3.30 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.51 pp (-4.53 combined standard errors, gap SE 0.55%).
Largest gains: none.
Largest losses: Set D Standard 60 (Charm Ogerpon) -6.88 pp (contribution -0.76 pp), Carpet Set G (Clefairy / Ledian 60) -5.75 pp (contribution -0.32 pp), Kecleon -3.12 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.69 per game. Puzzle of Time retrieved 4.05 → 3.98 cards per game. The sample has no separate counter for −Lillie's Poké Doll.
End reasons, weighted: empty 15.18% → 17.07%, foe_decked 43.53% → 40.96%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.18% → 17.07%, foe_decked 43.53% → 40.96%.

−Manaphy moves -2.24 pp against the list entering this step, -4.02 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -1.55 pp (-2.79 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.24 pp (-4.02 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.50 pp (contribution +0.16 pp), Doll +2.25 pp (contribution +0.16 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.13 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -20.50 pp (contribution -1.72 pp), Kecleon -4.00 pp (contribution -0.30 pp), Carpet Set G (Clefairy / Ledian 60) -2.75 pp (contribution -0.15 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.65 per game. Puzzle of Time retrieved 4.05 → 4.36 cards per game. The sample has no separate counter for −Manaphy.
End reasons, weighted: prizes 6.03% → 5.42%, empty 15.18% → 18.49%, foe_decked 43.53% → 41.58%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.03% → 5.42%, empty 15.18% → 18.49%, foe_decked 43.53% → 41.58%.

−Mime Jr. moves -1.91 pp against the list entering this step, -3.41 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -1.23 pp (-2.19 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.91 pp (-3.41 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +0.25 pp (contribution +0.02 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.13 pp (contribution +0.01 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -8.00 pp (contribution -0.45 pp), Doll -4.25 pp (contribution -0.30 pp), Set D Standard 60 (Charm Ogerpon) -1.88 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 4.92 per game. Puzzle of Time retrieved 4.05 → 4.05 cards per game. The sample has no separate counter for −Mime Jr..
End reasons, weighted: prizes 6.03% → 4.75%, empty 15.18% → 17.68%, decked 18.21% → 18.77%, foe_decked 43.53% → 41.52%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.03% → 4.75%, empty 15.18% → 17.68%, decked 18.21% → 18.77%, foe_decked 43.53% → 41.52%.

−Puzzle of Time moves -2.35 pp against the list entering this step, -4.22 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -1.67 pp (-2.99 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.35 pp (-4.22 combined standard errors, gap SE 0.56%).
Largest gains: Set C Standard 60 (Clefairy / Mewtwo) +0.88 pp (contribution +0.03 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.50 pp (contribution -0.39 pp), Carpet Set G (Clefairy / Ledian 60) -6.50 pp (contribution -0.36 pp), Kecleon -3.75 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.66 per game. Puzzle of Time retrieved 4.05 → 2.90 cards per game. Puzzle of Time is the cut, and its retrieve counter is the Puzzle line above.
End reasons, weighted: empty 15.18% → 15.90%, foe_decked 43.53% → 41.17%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.18% → 15.90%, foe_decked 43.53% → 41.17%.

−Rescue Carrier moves -1.61 pp against the list entering this step, -2.91 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -0.93 pp (-1.67 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.61 pp (-2.91 combined standard errors, gap SE 0.55%).
Largest gains: Worlds 2026 Hedrick Dragapult +2.75 pp (contribution +0.14 pp), Mega Starmie +0.88 pp (contribution +0.07 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.88 pp (contribution -0.54 pp), Kecleon -3.63 pp (contribution -0.27 pp), Mill -1.87 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.62 per game. Puzzle of Time retrieved 4.05 → 3.91 cards per game. The sample has no separate counter for −Rescue Carrier.
End reasons, weighted: prizes 6.03% → 4.40%, empty 15.18% → 17.45%, foe_decked 43.53% → 41.95%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.03% → 4.40%, empty 15.18% → 17.45%, foe_decked 43.53% → 41.95%.

−Robo Substitute Team Flare Gear moves -1.68 pp against the list entering this step, -3.02 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.99 pp (-1.79 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.68 pp (-3.02 combined standard errors, gap SE 0.56%).
Largest gains: Worlds 2026 Hedrick Dragapult +2.50 pp (contribution +0.13 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.00 pp (contribution +0.03 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.75 pp (contribution -0.53 pp), Kecleon -5.88 pp (contribution -0.44 pp), Carpet Set G (Clefairy / Ledian 60) -4.25 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.64 per game. Puzzle of Time retrieved 4.05 → 4.08 cards per game. The sample has no separate counter for −Robo Substitute Team Flare Gear.
End reasons, weighted: empty 15.18% → 17.35%, foe_decked 43.53% → 41.87%, turn_prizes 14.28% → 13.48%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.18% → 17.35%, foe_decked 43.53% → 41.87%, turn_prizes 14.28% → 13.48%.

−Sableye moves -3.48 pp against the list entering this step, -6.33 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -2.79 pp (-5.08 combined standard errors, gap SE 0.55%). Against the previous count it moves -3.48 pp (-6.33 combined standard errors, gap SE 0.55%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.37 pp (contribution +0.15 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.38 pp (contribution +0.01 pp), Set S Standard 60 (Floragato hunter) +0.25 pp (contribution +0.01 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -8.13 pp (contribution -0.90 pp), Doll -7.88 pp (contribution -0.55 pp), Kecleon -6.13 pp (contribution -0.46 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 6.29 per game. Puzzle of Time retrieved 4.05 → 3.18 cards per game. The sample has no separate counter for −Sableye.
End reasons, weighted: prizes 6.03% → 3.88%, empty 15.18% → 19.73%, decked 18.21% → 18.96%, foe_decked 43.53% → 40.06%, turn_hp 2.30% → 3.04%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.03% → 3.88%, empty 15.18% → 19.73%, decked 18.21% → 18.96%, foe_decked 43.53% → 40.06%, turn_hp 2.30% → 3.04%.

−Shedinja moves -1.32 pp against the list entering this step, -2.37 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless]: Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves -0.63 pp (-1.14 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.32 pp (-2.37 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +1.25 pp (contribution +0.06 pp), Set S Standard 60 (Floragato hunter) +1.63 pp (contribution +0.05 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.13 pp (contribution +0.03 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.25 pp (contribution -0.36 pp), Carpet Set G (Clefairy / Ledian 60) -5.25 pp (contribution -0.29 pp), Mill -2.12 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.63 per game. Puzzle of Time retrieved 4.05 → 3.99 cards per game. The sample has no separate counter for −Shedinja.
End reasons, weighted: foe_decked 43.53% → 42.18%, turn_prizes 14.28% → 14.89%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 43.53% → 42.18%, turn_prizes 14.28% → 14.89%.

−Snorlax Doll moves -0.90 pp against the list entering this step, -1.60 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.21 pp (-0.38 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.90 pp (-1.60 combined standard errors, gap SE 0.56%).
Largest gains: Worlds 2026 Hedrick Dragapult +3.63 pp (contribution +0.19 pp), Mega Starmie +1.75 pp (contribution +0.15 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.38 pp (contribution +0.01 pp).
Largest losses: Kecleon -4.63 pp (contribution -0.35 pp), Doll -3.88 pp (contribution -0.27 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.75 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.62 per game. Puzzle of Time retrieved 4.05 → 4.04 cards per game. The sample has no separate counter for −Snorlax Doll.
End reasons, weighted: empty 15.18% → 15.76%, foe_decked 43.53% → 42.91%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 15.18% → 15.76%, foe_decked 43.53% → 42.91%.

−Switch moves -1.31 pp against the list entering this step, -2.34 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves -0.63 pp (-1.12 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.31 pp (-2.34 combined standard errors, gap SE 0.56%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.87 pp (contribution +0.18 pp), Worlds 2026 Hedrick Dragapult +2.38 pp (contribution +0.12 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.63 pp (contribution -0.40 pp), Doll -3.63 pp (contribution -0.25 pp), Mega Starmie -3.00 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.62 per game. Puzzle of Time retrieved 4.05 → 3.94 cards per game. The sample has no separate counter for −Switch.
End reasons, weighted: empty 15.18% → 16.13%, foe_decked 43.53% → 42.10%, turn_hp 2.30% → 2.84%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.18% → 16.13%, foe_decked 43.53% → 42.10%, turn_hp 2.30% → 2.84%.

−Team Rocket's Handiwork moves -4.14 pp against the list entering this step, -7.53 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -3.45 pp (-6.28 combined standard errors, gap SE 0.55%). Against the previous count it moves -4.14 pp (-7.53 combined standard errors, gap SE 0.55%).
Largest gains: none.
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.25 pp (contribution -0.66 pp), Set D Standard 60 (Charm Ogerpon) -5.88 pp (contribution -0.65 pp), Kecleon -8.00 pp (contribution -0.60 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.87 per game. Puzzle of Time retrieved 4.05 → 4.07 cards per game. The sample has no separate counter for −Team Rocket's Handiwork.
End reasons, weighted: prizes 6.03% → 6.74%, decked 18.21% → 18.92%, foe_decked 43.53% → 39.29%, turn_prizes 14.28% → 16.51%, turn_hp 2.30% → 2.92%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.03% → 6.74%, decked 18.21% → 18.92%, foe_decked 43.53% → 39.29%, turn_prizes 14.28% → 16.51%, turn_hp 2.30% → 2.92%.

−Team Rocket's Petrel moves -0.88 pp against the list entering this step, -1.57 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.20 pp (-0.36 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.88 pp (-1.57 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.38 pp (contribution +0.25 pp), Mega Starmie +0.88 pp (contribution +0.07 pp), Doll +0.75 pp (contribution +0.05 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -7.63 pp (contribution -0.43 pp), Set D Standard 60 (Charm Ogerpon) -1.88 pp (contribution -0.21 pp), Kecleon -2.75 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.57 per game. Puzzle of Time retrieved 4.05 → 3.82 cards per game. The sample has no separate counter for −Team Rocket's Petrel.
End reasons, weighted: empty 15.18% → 16.14%, foe_decked 43.53% → 42.81%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 15.18% → 16.14%, foe_decked 43.53% → 42.81%.

−VS Seeker moves -2.50 pp against the list entering this step, -4.49 combined standard errors. Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -1.81 pp (-3.26 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.50 pp (-4.49 combined standard errors, gap SE 0.56%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +0.75 pp (contribution +0.05 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -8.38 pp (contribution -0.47 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.50 pp (contribution -0.37 pp), Mill -2.62 pp (contribution -0.34 pp).
The unweighted mean keeps the same cut.
Two-coin sleep checks 5.12 → 5.73 per game. Puzzle of Time retrieved 4.05 → 4.10 cards per game. The sample has no separate counter for −VS Seeker.
End reasons, weighted: decked 18.21% → 18.85%, foe_decked 43.53% → 41.07%, turn_prizes 14.28% → 15.83%.
Slumbering Forest makes an Asleep Pokémon flip 2 coins between turns. Either tails and it is still Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: decked 18.21% → 18.85%, foe_decked 43.53% → 41.07%, turn_prizes 14.28% → 15.83%.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Mill | 19/400 | 15/400 | 4.25% | -0.37 pp | 12.98% |
| Set D Standard 60 (Charm Ogerpon) | 70/400 | 81/400 | 18.88% | +0.38 pp | 11.09% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 86/400 | 74/400 | 20.00% | -2.00 pp | 10.62% |
| Mega Starmie | 165/400 | 176/400 | 42.62% | +4.25 pp | 8.39% |
| Kecleon | 188/400 | 194/400 | 47.75% | +2.62 pp | 7.47% |
| Doll | 194/400 | 191/400 | 48.12% | -0.37 pp | 7.01% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 232/400 | 237/400 | 58.63% | +3.63 pp | 6.13% |
| Carpet Set G (Clefairy / Ledian 60) | 241/400 | 247/400 | 61.00% | +2.00 pp | 5.58% |
| Worlds 2026 Hedrick Dragapult | 268/400 | 269/400 | 67.12% | +4.87 pp | 5.14% |
| 二森林 | 257/400 | 235/400 | 61.50% | -0.75 pp | 5.14% |
| Celebi Mill | 245/400 | 246/400 | 61.38% | -1.12 pp | 5.10% |
| Set S Standard 60 (Floragato hunter) | 319/400 | 300/400 | 77.38% | +2.13 pp | 3.37% |
| Set C Standard 60 (Clefairy / Mewtwo) | 319/400 | 307/400 | 78.25% | +0.75 pp | 3.06% |
| Set T Standard 60 (Dragapult ex) | 311/400 | 335/400 | 80.75% | 0.00 pp | 2.62% |
| Unlimited 60 (Ambipom Hand Fling) | 333/400 | 326/400 | 82.38% | 0.00 pp | 2.40% |
| Chris Brewer Lucario Hariyama | 347/400 | 355/400 | 87.75% | 0.00 pp | 1.67% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 370/400 | 347/400 | 89.62% | 0.00 pp | 1.41% |
| Iron Thorns | 373/400 | 379/400 | 94.00% | 0.00 pp | 0.82% |
