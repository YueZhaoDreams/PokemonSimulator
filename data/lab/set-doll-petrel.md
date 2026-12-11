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
- **Elapsed**: 15647.4s
- **Complete**: True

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
| 2 | Slumbering Forest | 44.65% | 0.39% | 60.15% | Mill 4.12% | +0.77 pp | +0.77 pp | 1.45 | 4.31 | 2.22 | 5.91 | 2.24 |
| 3 | Darkness Energy | 44.92% | 0.40% | 60.21% | Mill 4.62% | +1.05 pp | +0.27 pp | 2.05 | 4.30 | 2.22 | 5.48 | 2.20 |
| 4 | Snorlax Doll | 45.05% | 0.40% | 60.26% | Mill 4.00% | +1.18 pp | +0.13 pp | 2.59 | 4.53 | 2.33 | 5.57 | 2.18 |

## Decision

Kept 4 Team Rocket's Petrel. Weighted 45.05% against the locked start at 43.88% (+1.18 pp). The path took the best cut at each count on this seed, so that gain sits a little high. Count 4 gained +1.18 pp over the start, more than count 2's +0.77 pp. Count 4 resolved Petrel 2.59 times per game and Puzzle of Time retrieved 4.53 cards per game. The locked start resolved Petrel 0.81 times per game and retrieved 3.97 cards per game. 悖论提升 check, on the 13 foes played at both count 4 and count 3. The 5 parked foes stay at their stored start rates on both lists. Pretend count 4 is the start. Its loss weights, renormalized on these foes, score that list at 44.24% and the reverse list at 44.28% (+0.03 pp, gap SE 0.56%, 0.06 combined standard errors). The 90% prefix of this vector covers 90.13%: Mill, Carpet Set H (Team Rocket's Zapdos / Pikachu 60), Set D Standard 60 (Charm Ogerpon), Doll, Mega Starmie, Kecleon, Set M Standard 60 (Mew ex / Spiky Energy), Carpet Set G (Clefairy / Ledian 60), 二森林, Celebi Mill, Worlds 2026 Hedrick Dragapult, Set S Standard 60 (Floragato hunter), Set C Standard 60 (Clefairy / Mewtwo). Largest reverse gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.25 pp (contribution +0.50 pp), Doll +4.62 pp (contribution +0.39 pp), Set C Standard 60 (Clefairy / Mewtwo) +3.50 pp (contribution +0.10 pp). Largest reverse losses: Set D Standard 60 (Charm Ogerpon) -4.75 pp (contribution -0.51 pp), 二森林 -4.25 pp (contribution -0.21 pp), Kecleon -2.37 pp (contribution -0.16 pp). Foes in the vector but outside that prefix: Set T Standard 60 (Dragapult ex), Unlimited 60 (Ambipom Hand Fling), Chris Brewer Lucario Hariyama, Unlimited Dragapult (Pidgeot / Rotom V), Iron Thorns. The reverse rate is higher, so this prefix is a 悖论提升. The keeper stays the locked-start weights.

Counts on the kept list:

- Darkness Energy ×4
- Lillie's Determination ×4
- Lillie's Poké Doll ×4
- Puzzle of Time ×4
- Robo Substitute Team Flare Gear ×4
- Team Rocket's Handiwork ×4
- Team Rocket's Petrel ×4
- VS Seeker ×4
- Battle Cage ×3
- Cursed Shovel ×3
- Igglybuff ×3
- Buddy-Buddy Poffin ×2
- Level Ball ×2
- Mime Jr. ×2
- Rescue Carrier ×2
- Sableye ×2
- Arven ×1
- Energy Search ×1
- Field Blower ×1
- Life Dew ×1
- Manaphy ×1
- Nincada ×1
- Shedinja ×1
- Snorlax Doll ×1
- Switch ×1

## Step 2

List entering this step: weighted 43.88% ± 0.40%. Each row replaces one copy of that card with Team Rocket's Petrel.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Petrel | Puzzle | Pairs | Junk Hunt | VS Seeker |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Slumbering Forest | 1 | 44.65% | 0.39% | 60.15% | Mill 4.12% | +0.77 pp | 1.45 | 4.31 | 2.22 | 5.91 | 2.24 |
| Darkness Energy | 5 | 44.51% | 0.40% | 59.78% | Mill 3.50% | +0.63 pp | 1.50 | 4.16 | 2.15 | 5.49 | 2.23 |
| Switch | 1 | 44.27% | 0.40% | 59.47% | Mill 3.38% | +0.40 pp | 1.49 | 4.11 | 2.13 | 5.46 | 2.24 |
| Igglybuff | 3 | 44.20% | 0.40% | 59.40% | Mill 4.38% | +0.33 pp | 1.47 | 4.28 | 2.20 | 5.78 | 2.21 |
| Snorlax Doll | 2 | 44.10% | 0.40% | 59.39% | Mill 3.75% | +0.22 pp | 1.47 | 4.28 | 2.20 | 5.86 | 2.24 |
| Rescue Carrier | 2 | 43.95% | 0.39% | 59.41% | Mill 3.75% | +0.08 pp | 1.46 | 4.12 | 2.13 | 5.52 | 2.22 |
| Shedinja | 1 | 43.92% | 0.40% | 59.17% | Mill 3.88% | +0.04 pp | 1.48 | 4.22 | 2.17 | 5.61 | 2.22 |
| Field Blower | 1 | 43.82% | 0.40% | 59.24% | Mill 5.50% | -0.06 pp | 1.47 | 4.28 | 2.21 | 5.66 | 2.22 |
| Battle Cage | 3 | 43.77% | 0.39% | 59.16% | Mill 3.88% | -0.11 pp | 1.47 | 4.29 | 2.21 | 5.75 | 2.20 |
| Energy Search | 1 | 43.65% | 0.39% | 59.03% | Mill 3.62% | -0.23 pp | 1.45 | 4.08 | 2.11 | 5.24 | 2.16 |
| Nincada | 1 | 43.22% | 0.39% | 58.67% | Mill 3.00% | -0.66 pp | 1.44 | 4.28 | 2.21 | 5.87 | 2.19 |
| Puzzle of Time | 4 | 43.03% | 0.39% | 58.68% | Mill 4.00% | -0.85 pp | 1.28 | 3.06 | 1.57 | 5.60 | 2.49 |
| Buddy-Buddy Poffin | 2 | 42.93% | 0.39% | 58.35% | Mill 4.88% | -0.95 pp | 1.43 | 3.86 | 2.00 | 5.19 | 2.18 |
| Cursed Shovel | 3 | 42.85% | 0.39% | 58.38% | Mill 3.38% | -1.02 pp | 1.47 | 4.26 | 2.20 | 5.78 | 2.25 |
| Robo Substitute Team Flare Gear | 4 | 42.85% | 0.39% | 58.42% | Mill 3.38% | -1.02 pp | 1.47 | 4.24 | 2.19 | 5.84 | 2.24 |
| Lillie's Poké Doll | 4 | 42.84% | 0.39% | 58.34% | Mill 3.12% | -1.04 pp | 1.48 | 4.31 | 2.22 | 5.91 | 2.20 |
| Mime Jr. | 2 | 42.84% | 0.39% | 58.06% | Mill 2.88% | -1.04 pp | 1.48 | 4.37 | 2.25 | 5.95 | 2.25 |
| Level Ball | 2 | 42.70% | 0.39% | 58.17% | Mill 4.00% | -1.18 pp | 1.44 | 4.13 | 2.14 | 5.56 | 2.18 |
| Manaphy | 1 | 42.68% | 0.39% | 58.54% | Mill 3.75% | -1.20 pp | 1.45 | 4.58 | 2.36 | 6.48 | 2.26 |
| Life Dew | 1 | 42.61% | 0.39% | 58.00% | Mill 3.88% | -1.26 pp | 1.46 | 4.23 | 2.18 | 5.77 | 2.22 |
| VS Seeker | 4 | 42.45% | 0.39% | 58.19% | Mill 3.38% | -1.43 pp | 1.45 | 4.27 | 2.20 | 5.72 | 1.84 |
| Arven | 1 | 42.36% | 0.39% | 58.03% | Mill 3.88% | -1.52 pp | 1.61 | 4.14 | 2.14 | 5.75 | 2.27 |
| Sableye | 2 | 42.29% | 0.38% | 58.33% | Mill 4.12% | -1.58 pp | 1.35 | 3.40 | 1.76 | 4.28 | 2.06 |
| Lillie's Determination | 4 | 42.26% | 0.39% | 57.79% | Mill 3.38% | -1.62 pp | 1.38 | 4.04 | 2.08 | 5.58 | 2.17 |
| Team Rocket's Handiwork | 4 | 40.72% | 0.38% | 56.54% | Mill 3.38% | -3.16 pp | 1.55 | 4.34 | 2.24 | 5.75 | 2.08 |

Kept −Slumbering Forest for Team Rocket's Petrel at 44.65% (+0.77 pp against the previous count, 1.39 combined standard errors).

Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves +0.77 pp (1.39 combined standard errors, gap SE 0.55%). Against the previous count it moves +0.77 pp (1.39 combined standard errors, gap SE 0.55%).
Largest gains: Worlds 2026 Hedrick Dragapult +7.87 pp (contribution +0.40 pp), Celebi Mill +6.75 pp (contribution +0.35 pp), Carpet Set G (Clefairy / Ledian 60) +4.63 pp (contribution +0.26 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.45 pp), Mega Starmie -1.62 pp (contribution -0.14 pp), Doll -1.00 pp (contribution -0.07 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.45 per game. Puzzle of Time retrieved 3.97 → 4.31 cards per game. Puzzle pairs 2.06 → 2.22. Junk Hunt 5.72 → 5.91. VS Seeker 2.28 → 2.24.
End reasons, weighted: empty 16.01% → 14.73%, foe_decked 42.89% → 43.67%, turn_prizes 13.23% → 13.73%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: empty 16.01% → 14.73%, foe_decked 42.89% → 43.67%, turn_prizes 13.23% → 13.73%.

−Arven moves -1.52 pp against the list entering this step, -2.74 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.52 pp (-2.74 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.52 pp (-2.74 combined standard errors, gap SE 0.55%).
Largest gains: Worlds 2026 Hedrick Dragapult +1.00 pp (contribution +0.05 pp), Set S Standard 60 (Floragato hunter) +1.25 pp (contribution +0.04 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Kecleon -6.38 pp (contribution -0.47 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.45 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.75 pp (contribution -0.40 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.61 per game. Puzzle of Time retrieved 3.97 → 4.14 cards per game. Puzzle pairs 2.06 → 2.14. Junk Hunt 5.72 → 5.75. VS Seeker 2.28 → 2.27.
End reasons, weighted: foe_decked 42.89% → 41.28%, turn_prizes 13.23% → 14.23%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 42.89% → 41.28%, turn_prizes 13.23% → 14.23%.

−Buddy-Buddy Poffin moves -0.95 pp against the list entering this step, -1.71 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -0.95 pp (-1.71 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.95 pp (-1.71 combined standard errors, gap SE 0.55%).
Largest gains: Worlds 2026 Hedrick Dragapult +3.87 pp (contribution +0.20 pp), Mill +1.25 pp (contribution +0.16 pp), Celebi Mill +2.37 pp (contribution +0.12 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.50 pp (contribution -0.69 pp), Kecleon -2.75 pp (contribution -0.20 pp), Set D Standard 60 (Charm Ogerpon) -1.50 pp (contribution -0.16 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.43 per game. Puzzle of Time retrieved 3.97 → 3.86 cards per game. Puzzle pairs 2.06 → 2.00. Junk Hunt 5.72 → 5.19. VS Seeker 2.28 → 2.18.
End reasons, weighted: prizes 5.99% → 5.05%, empty 16.01% → 17.42%, foe_decked 42.89% → 41.95%, turn_prizes 13.23% → 13.87%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.99% → 5.05%, empty 16.01% → 17.42%, foe_decked 42.89% → 41.95%, turn_prizes 13.23% → 13.87%.

−Cursed Shovel moves -1.02 pp against the list entering this step, -1.86 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -1.02 pp (-1.86 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.02 pp (-1.86 combined standard errors, gap SE 0.55%).
Largest gains: Worlds 2026 Hedrick Dragapult +5.37 pp (contribution +0.28 pp), Celebi Mill +4.50 pp (contribution +0.24 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.87 pp (contribution +0.11 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.00 pp (contribution -0.42 pp), Set D Standard 60 (Charm Ogerpon) -2.50 pp (contribution -0.27 pp), Doll -3.75 pp (contribution -0.27 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.47 per game. Puzzle of Time retrieved 3.97 → 4.26 cards per game. Puzzle pairs 2.06 → 2.20. Junk Hunt 5.72 → 5.78. VS Seeker 2.28 → 2.25.
End reasons, weighted: empty 16.01% → 14.71%, foe_decked 42.89% → 41.81%, turn_prizes 13.23% → 15.35%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 16.01% → 14.71%, foe_decked 42.89% → 41.81%, turn_prizes 13.23% → 15.35%.

−Darkness Energy moves +0.63 pp against the list entering this step, 1.14 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves +0.63 pp (1.14 combined standard errors, gap SE 0.56%). Against the previous count it moves +0.63 pp (1.14 combined standard errors, gap SE 0.56%).
Largest gains: Worlds 2026 Hedrick Dragapult +4.37 pp (contribution +0.22 pp), Set D Standard 60 (Charm Ogerpon) +2.00 pp (contribution +0.22 pp), Set M Standard 60 (Mew ex / Spiky Energy) +3.50 pp (contribution +0.21 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.88 pp (contribution -0.30 pp), Set S Standard 60 (Floragato hunter) -2.25 pp (contribution -0.07 pp), Kecleon -0.75 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.50 per game. Puzzle of Time retrieved 3.97 → 4.16 cards per game. Puzzle pairs 2.06 → 2.15. Junk Hunt 5.72 → 5.49. VS Seeker 2.28 → 2.23.
End reasons, weighted: empty 16.01% → 14.43%, foe_decked 42.89% → 43.51%, turn_prizes 13.23% → 14.43%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: empty 16.01% → 14.43%, foe_decked 42.89% → 43.51%, turn_prizes 13.23% → 14.43%.

−Level Ball moves -1.18 pp against the list entering this step, -2.12 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.18 pp (-2.12 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.18 pp (-2.12 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +2.62 pp (contribution +0.14 pp), Worlds 2026 Hedrick Dragapult +1.50 pp (contribution +0.08 pp), Mill +0.38 pp (contribution +0.05 pp).
Largest losses: Kecleon -5.75 pp (contribution -0.42 pp), Mega Starmie -4.00 pp (contribution -0.33 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.50 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.44 per game. Puzzle of Time retrieved 3.97 → 4.13 cards per game. Puzzle pairs 2.06 → 2.14. Junk Hunt 5.72 → 5.56. VS Seeker 2.28 → 2.18.
End reasons, weighted: empty 16.01% → 16.98%, foe_decked 42.89% → 41.79%, turn_prizes 13.23% → 13.81%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 16.01% → 16.98%, foe_decked 42.89% → 41.79%, turn_prizes 13.23% → 13.81%.

−Life Dew moves -1.26 pp against the list entering this step, -2.28 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -1.26 pp (-2.28 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.26 pp (-2.28 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +4.75 pp (contribution +0.25 pp), 二森林 +1.63 pp (contribution +0.08 pp), Doll +0.50 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -6.37 pp (contribution -0.53 pp), Set D Standard 60 (Charm Ogerpon) -2.75 pp (contribution -0.30 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.25 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.46 per game. Puzzle of Time retrieved 3.97 → 4.23 cards per game. Puzzle pairs 2.06 → 2.18. Junk Hunt 5.72 → 5.77. VS Seeker 2.28 → 2.22.
End reasons, weighted: prizes 5.99% → 8.50%, empty 16.01% → 14.78%, foe_decked 42.89% → 41.76%, turn_prizes 13.23% → 13.96%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.99% → 8.50%, empty 16.01% → 14.78%, foe_decked 42.89% → 41.76%, turn_prizes 13.23% → 13.96%.

−Lillie's Determination moves -1.62 pp against the list entering this step, -2.93 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -1.62 pp (-2.93 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.62 pp (-2.93 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +5.75 pp (contribution +0.30 pp), 二森林 +1.00 pp (contribution +0.05 pp).
Largest losses: Kecleon -6.75 pp (contribution -0.49 pp), Mega Starmie -4.62 pp (contribution -0.39 pp), Carpet Set G (Clefairy / Ledian 60) -5.00 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.38 per game. Puzzle of Time retrieved 3.97 → 4.04 cards per game. Puzzle pairs 2.06 → 2.08. Junk Hunt 5.72 → 5.58. VS Seeker 2.28 → 2.17.
End reasons, weighted: empty 16.01% → 16.90%, foe_decked 42.89% → 41.24%, turn_prizes 13.23% → 14.03%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 16.01% → 16.90%, foe_decked 42.89% → 41.24%, turn_prizes 13.23% → 14.03%.

−Lillie's Poké Doll moves -1.04 pp against the list entering this step, -1.87 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.04 pp (-1.87 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.04 pp (-1.87 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +1.25 pp (contribution +0.07 pp), Carpet Set G (Clefairy / Ledian 60) +1.12 pp (contribution +0.06 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.12 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -4.12 pp (contribution -0.35 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.88 pp (contribution -0.30 pp), Doll -3.12 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.48 per game. Puzzle of Time retrieved 3.97 → 4.31 cards per game. Puzzle pairs 2.06 → 2.22. Junk Hunt 5.72 → 5.91. VS Seeker 2.28 → 2.20.
End reasons, weighted: empty 16.01% → 16.57%, foe_decked 42.89% → 41.88%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 16.01% → 16.57%, foe_decked 42.89% → 41.88%.

−Manaphy moves -1.20 pp against the list entering this step, -2.18 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -1.20 pp (-2.18 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.20 pp (-2.18 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.88 pp (contribution +0.32 pp), Celebi Mill +5.25 pp (contribution +0.28 pp), Worlds 2026 Hedrick Dragapult +4.37 pp (contribution +0.22 pp).
Largest losses: Mega Starmie -23.62 pp (contribution -1.98 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.38 pp (contribution -0.15 pp), Doll -1.50 pp (contribution -0.11 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.45 per game. Puzzle of Time retrieved 3.97 → 4.58 cards per game. Puzzle pairs 2.06 → 2.36. Junk Hunt 5.72 → 6.48. VS Seeker 2.28 → 2.26.
End reasons, weighted: prizes 5.99% → 5.21%, empty 16.01% → 18.28%, foe_decked 42.89% → 41.91%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.99% → 5.21%, empty 16.01% → 18.28%, foe_decked 42.89% → 41.91%.

−Mime Jr. moves -1.04 pp against the list entering this step, -1.87 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -1.04 pp (-1.87 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.04 pp (-1.87 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +3.37 pp (contribution +0.18 pp), Worlds 2026 Hedrick Dragapult +2.25 pp (contribution +0.12 pp), Mega Starmie +1.00 pp (contribution +0.08 pp).
Largest losses: Doll -5.63 pp (contribution -0.40 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.75 pp (contribution -0.29 pp), Set S Standard 60 (Floragato hunter) -6.00 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.48 per game. Puzzle of Time retrieved 3.97 → 4.37 cards per game. Puzzle pairs 2.06 → 2.25. Junk Hunt 5.72 → 5.95. VS Seeker 2.28 → 2.25.
End reasons, weighted: prizes 5.99% → 4.44%, empty 16.01% → 16.62%, foe_decked 42.89% → 41.66%, turn_prizes 13.23% → 14.97%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.99% → 4.44%, empty 16.01% → 16.62%, foe_decked 42.89% → 41.66%, turn_prizes 13.23% → 14.97%.

−Nincada moves -0.66 pp against the list entering this step, -1.19 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Nincada: Dig [Colorless] 10: Flip a coin. If heads, prevent all effects of attacks, including damage, done to this Pokémon during your opponent's next turn.
Against the start the weighted rate moves -0.66 pp (-1.19 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.66 pp (-1.19 combined standard errors, gap SE 0.55%).
Largest gains: Worlds 2026 Hedrick Dragapult +3.87 pp (contribution +0.20 pp), Celebi Mill +3.75 pp (contribution +0.20 pp), Carpet Set G (Clefairy / Ledian 60) +2.12 pp (contribution +0.12 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.00 pp (contribution -0.42 pp), Doll -4.25 pp (contribution -0.30 pp), Mega Starmie -3.00 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.44 per game. Puzzle of Time retrieved 3.97 → 4.28 cards per game. Puzzle pairs 2.06 → 2.21. Junk Hunt 5.72 → 5.87. VS Seeker 2.28 → 2.19.
End reasons, weighted: prizes 5.99% → 6.74%, empty 16.01% → 15.12%, turn_prizes 13.23% → 13.89%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.99% → 6.74%, empty 16.01% → 15.12%, turn_prizes 13.23% → 13.89%.

−Puzzle of Time moves -0.85 pp against the list entering this step, -1.54 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -0.85 pp (-1.54 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.85 pp (-1.54 combined standard errors, gap SE 0.55%).
Largest gains: Worlds 2026 Hedrick Dragapult +4.62 pp (contribution +0.24 pp), Celebi Mill +2.50 pp (contribution +0.13 pp), Set C Standard 60 (Clefairy / Mewtwo) +3.50 pp (contribution +0.10 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.38 pp (contribution -0.36 pp), Kecleon -4.88 pp (contribution -0.36 pp), Doll -3.00 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.28 per game. Puzzle of Time retrieved 3.97 → 3.06 cards per game. Puzzle pairs 2.06 → 1.57. Junk Hunt 5.72 → 5.60. VS Seeker 2.28 → 2.49.
End reasons, weighted: empty 16.01% → 15.28%, foe_decked 42.89% → 42.12%, turn_prizes 13.23% → 14.35%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 16.01% → 15.28%, foe_decked 42.89% → 42.12%, turn_prizes 13.23% → 14.35%.

−Robo Substitute Team Flare Gear moves -1.02 pp against the list entering this step, -1.86 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.02 pp (-1.86 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.02 pp (-1.86 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +5.00 pp (contribution +0.26 pp), Worlds 2026 Hedrick Dragapult +3.12 pp (contribution +0.16 pp), 二森林 +2.13 pp (contribution +0.11 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.88 pp (contribution -0.54 pp), Mega Starmie -3.25 pp (contribution -0.27 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.38 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.47 per game. Puzzle of Time retrieved 3.97 → 4.24 cards per game. Puzzle pairs 2.06 → 2.19. Junk Hunt 5.72 → 5.84. VS Seeker 2.28 → 2.24.
End reasons, weighted: empty 16.01% → 16.92%, foe_decked 42.89% → 41.90%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 16.01% → 16.92%, foe_decked 42.89% → 41.90%.

−Sableye moves -1.58 pp against the list entering this step, -2.90 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -1.58 pp (-2.90 combined standard errors, gap SE 0.54%). Against the previous count it moves -1.58 pp (-2.90 combined standard errors, gap SE 0.54%).
Largest gains: Worlds 2026 Hedrick Dragapult +4.00 pp (contribution +0.20 pp), 二森林 +2.50 pp (contribution +0.13 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.62 pp (contribution +0.10 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.88 pp (contribution -0.83 pp), Set D Standard 60 (Charm Ogerpon) -6.12 pp (contribution -0.67 pp), Doll -4.88 pp (contribution -0.35 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.35 per game. Puzzle of Time retrieved 3.97 → 3.40 cards per game. Puzzle pairs 2.06 → 1.76. Junk Hunt 5.72 → 4.28. VS Seeker 2.28 → 2.06.
End reasons, weighted: prizes 5.99% → 3.96%, empty 16.01% → 19.36%, foe_decked 42.89% → 41.24%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.99% → 3.96%, empty 16.01% → 19.36%, foe_decked 42.89% → 41.24%.

−Team Rocket's Handiwork moves -3.16 pp against the list entering this step, -5.78 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -3.16 pp (-5.78 combined standard errors, gap SE 0.55%). Against the previous count it moves -3.16 pp (-5.78 combined standard errors, gap SE 0.55%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.50 pp (contribution +0.15 pp), Celebi Mill +1.00 pp (contribution +0.05 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.38 pp (contribution -0.67 pp), Doll -7.12 pp (contribution -0.51 pp), Kecleon -6.75 pp (contribution -0.49 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.55 per game. Puzzle of Time retrieved 3.97 → 4.34 cards per game. Puzzle pairs 2.06 → 2.24. Junk Hunt 5.72 → 5.75. VS Seeker 2.28 → 2.08.
End reasons, weighted: prizes 5.99% → 6.57%, empty 16.01% → 14.67%, foe_decked 42.89% → 39.63%, turn_prizes 13.23% → 16.46%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.99% → 6.57%, empty 16.01% → 14.67%, foe_decked 42.89% → 39.63%, turn_prizes 13.23% → 16.46%.

−VS Seeker moves -1.43 pp against the list entering this step, -2.60 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -1.43 pp (-2.60 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.43 pp (-2.60 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +3.87 pp (contribution +0.20 pp), Worlds 2026 Hedrick Dragapult +1.87 pp (contribution +0.10 pp), Set C Standard 60 (Clefairy / Mewtwo) +1.50 pp (contribution +0.04 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.00 pp (contribution -0.64 pp), Doll -5.75 pp (contribution -0.41 pp), Set D Standard 60 (Charm Ogerpon) -2.25 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Petrel 0.81 → 1.45 per game. Puzzle of Time retrieved 3.97 → 4.27 cards per game. Puzzle pairs 2.06 → 2.20. Junk Hunt 5.72 → 5.72. VS Seeker 2.28 → 1.84.
End reasons, weighted: empty 16.01% → 14.86%, foe_decked 42.89% → 41.47%, turn_prizes 13.23% → 15.21%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 16.01% → 14.86%, foe_decked 42.89% → 41.47%, turn_prizes 13.23% → 15.21%.

## Step 3

List entering this step: weighted 44.65% ± 0.39%. Each row replaces one copy of that card with Team Rocket's Petrel.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Petrel | Puzzle | Pairs | Junk Hunt | VS Seeker |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Darkness Energy | 5 | 44.92% | 0.40% | 60.21% | Mill 4.62% | +0.27 pp | 2.05 | 4.30 | 2.22 | 5.48 | 2.20 |
| Shedinja | 1 | 44.80% | 0.39% | 60.24% | Mill 2.88% | +0.15 pp | 2.04 | 4.42 | 2.29 | 5.66 | 2.18 |
| Battle Cage | 3 | 44.64% | 0.40% | 59.78% | Mill 3.88% | -0.01 pp | 2.07 | 4.47 | 2.31 | 5.82 | 2.19 |
| Switch | 1 | 44.55% | 0.40% | 59.76% | Mill 4.38% | -0.10 pp | 2.05 | 4.36 | 2.26 | 5.55 | 2.19 |
| Energy Search | 1 | 44.42% | 0.39% | 59.90% | Mill 4.75% | -0.23 pp | 1.99 | 4.12 | 2.13 | 5.09 | 2.10 |
| Igglybuff | 3 | 43.84% | 0.40% | 59.17% | Mill 4.38% | -0.81 pp | 2.02 | 4.39 | 2.27 | 5.71 | 2.15 |
| Puzzle of Time | 4 | 43.74% | 0.39% | 59.31% | Mill 4.00% | -0.91 pp | 1.81 | 3.32 | 1.70 | 5.61 | 2.44 |
| Snorlax Doll | 2 | 43.72% | 0.39% | 59.31% | Mill 4.00% | -0.93 pp | 2.01 | 4.40 | 2.27 | 5.81 | 2.21 |
| Field Blower | 1 | 43.70% | 0.39% | 59.28% | Mill 3.38% | -0.95 pp | 2.05 | 4.52 | 2.34 | 5.82 | 2.16 |
| VS Seeker | 4 | 43.31% | 0.39% | 58.97% | Mill 3.38% | -1.34 pp | 2.02 | 4.42 | 2.28 | 5.69 | 1.81 |
| Robo Substitute Team Flare Gear | 4 | 43.27% | 0.38% | 59.17% | Mill 3.50% | -1.38 pp | 2.02 | 4.43 | 2.29 | 5.82 | 2.16 |
| Rescue Carrier | 2 | 43.27% | 0.39% | 58.84% | Mill 3.88% | -1.38 pp | 2.00 | 4.39 | 2.27 | 5.61 | 2.17 |
| Nincada | 1 | 43.22% | 0.39% | 58.83% | Mill 3.38% | -1.42 pp | 2.02 | 4.53 | 2.34 | 5.92 | 2.16 |
| Mime Jr. | 2 | 43.16% | 0.39% | 58.61% | Mill 3.25% | -1.48 pp | 2.02 | 4.49 | 2.31 | 5.84 | 2.18 |
| Cursed Shovel | 3 | 43.00% | 0.39% | 58.59% | Mill 3.88% | -1.65 pp | 2.07 | 4.48 | 2.31 | 5.87 | 2.22 |
| Level Ball | 2 | 42.92% | 0.39% | 58.57% | Mill 3.75% | -1.72 pp | 2.02 | 4.32 | 2.23 | 5.48 | 2.13 |
| Manaphy | 1 | 42.90% | 0.39% | 58.65% | Mill 4.62% | -1.75 pp | 2.00 | 4.82 | 2.48 | 6.55 | 2.23 |
| Life Dew | 1 | 42.89% | 0.39% | 58.32% | Mill 3.25% | -1.76 pp | 2.00 | 4.37 | 2.26 | 5.77 | 2.20 |
| Buddy-Buddy Poffin | 2 | 42.73% | 0.39% | 58.45% | Mill 2.75% | -1.91 pp | 1.96 | 4.14 | 2.14 | 5.35 | 2.13 |
| Lillie's Poké Doll | 4 | 42.68% | 0.38% | 58.43% | Mill 2.75% | -1.96 pp | 2.01 | 4.41 | 2.27 | 5.88 | 2.21 |
| Arven | 1 | 42.60% | 0.38% | 58.40% | Mill 2.62% | -2.05 pp | 2.21 | 4.30 | 2.22 | 5.74 | 2.21 |
| Sableye | 2 | 42.47% | 0.38% | 58.33% | Mill 3.00% | -2.17 pp | 1.92 | 3.59 | 1.86 | 4.24 | 2.01 |
| Lillie's Determination | 4 | 42.25% | 0.39% | 57.87% | Mill 3.25% | -2.39 pp | 1.89 | 4.21 | 2.18 | 5.62 | 2.13 |
| Team Rocket's Handiwork | 4 | 40.83% | 0.38% | 56.83% | Mill 3.50% | -3.82 pp | 2.14 | 4.54 | 2.34 | 5.81 | 2.05 |

Kept −Darkness Energy for Team Rocket's Petrel at 44.92% (+0.27 pp against the previous count, 0.50 combined standard errors).

Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves +1.05 pp (1.88 combined standard errors, gap SE 0.56%). Against the previous count it moves +0.27 pp (0.50 combined standard errors, gap SE 0.55%).
Largest gains: Mega Starmie +5.63 pp (contribution +0.47 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.75 pp (contribution +0.29 pp), Set M Standard 60 (Mew ex / Spiky Energy) +3.12 pp (contribution +0.19 pp).
Largest losses: Celebi Mill -5.00 pp (contribution -0.26 pp), 二森林 -4.63 pp (contribution -0.23 pp), Doll -2.75 pp (contribution -0.20 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.05 per game. Puzzle of Time retrieved 4.31 → 4.30 cards per game. Puzzle pairs 2.22 → 2.22. Junk Hunt 5.91 → 5.48. VS Seeker 2.24 → 2.20.
End reasons, weighted: no bucket moved by 0.5 points or more.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved up against the start, and it did not move by a combined standard error against the previous count. The end reasons that moved are: no end-reason bucket moved by 0.5 points.

−Arven moves -2.05 pp against the list entering this step, -3.78 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.28 pp (-2.34 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.05 pp (-3.78 combined standard errors, gap SE 0.54%).
Largest gains: none.
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.38 pp (contribution -0.37 pp), Carpet Set G (Clefairy / Ledian 60) -6.50 pp (contribution -0.36 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.75 pp (contribution -0.29 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.21 per game. Puzzle of Time retrieved 4.31 → 4.30 cards per game. Puzzle pairs 2.22 → 2.22. Junk Hunt 5.91 → 5.74. VS Seeker 2.24 → 2.21.
End reasons, weighted: prizes 6.45% → 7.34%, foe_decked 43.67% → 41.80%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.45% → 7.34%, foe_decked 43.67% → 41.80%.

−Buddy-Buddy Poffin moves -1.91 pp against the list entering this step, -3.51 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -1.14 pp (-2.08 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.91 pp (-3.51 combined standard errors, gap SE 0.55%).
Largest gains: 二森林 +0.12 pp (contribution +0.01 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -7.25 pp (contribution -0.40 pp), Kecleon -4.75 pp (contribution -0.35 pp), Worlds 2026 Hedrick Dragapult -4.38 pp (contribution -0.22 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 1.96 per game. Puzzle of Time retrieved 4.31 → 4.14 cards per game. Puzzle pairs 2.22 → 2.14. Junk Hunt 5.91 → 5.35. VS Seeker 2.24 → 2.13.
End reasons, weighted: prizes 6.45% → 5.53%, empty 14.73% → 17.07%, foe_decked 43.67% → 41.89%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.45% → 5.53%, empty 14.73% → 17.07%, foe_decked 43.67% → 41.89%.

−Cursed Shovel moves -1.65 pp against the list entering this step, -3.01 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -0.88 pp (-1.59 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.65 pp (-3.01 combined standard errors, gap SE 0.55%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.75 pp (contribution +0.16 pp), Mega Starmie +0.75 pp (contribution +0.06 pp), 二森林 +0.88 pp (contribution +0.04 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -7.62 pp (contribution -0.42 pp), Set D Standard 60 (Charm Ogerpon) -3.00 pp (contribution -0.33 pp), Worlds 2026 Hedrick Dragapult -5.75 pp (contribution -0.29 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.07 per game. Puzzle of Time retrieved 4.31 → 4.48 cards per game. Puzzle pairs 2.22 → 2.31. Junk Hunt 5.91 → 5.87. VS Seeker 2.24 → 2.22.
End reasons, weighted: foe_decked 43.67% → 42.13%, turn_prizes 13.73% → 14.74%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 43.67% → 42.13%, turn_prizes 13.73% → 14.74%.

−Field Blower moves -0.95 pp against the list entering this step, -1.73 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves -0.18 pp (-0.32 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.95 pp (-1.73 combined standard errors, gap SE 0.55%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.50 pp (contribution +0.16 pp), Mega Starmie +1.87 pp (contribution +0.16 pp), Set C Standard 60 (Clefairy / Mewtwo) +0.75 pp (contribution +0.02 pp).
Largest losses: Doll -4.63 pp (contribution -0.33 pp), Kecleon -4.00 pp (contribution -0.29 pp), Worlds 2026 Hedrick Dragapult -2.88 pp (contribution -0.15 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.05 per game. Puzzle of Time retrieved 4.31 → 4.52 cards per game. Puzzle pairs 2.22 → 2.34. Junk Hunt 5.91 → 5.82. VS Seeker 2.24 → 2.16.
End reasons, weighted: foe_decked 43.67% → 42.69%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: foe_decked 43.67% → 42.69%.

−Igglybuff moves -0.81 pp against the list entering this step, -1.47 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves -0.04 pp (-0.07 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.81 pp (-1.47 combined standard errors, gap SE 0.55%).
Largest gains: Mega Starmie +1.87 pp (contribution +0.16 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.37 pp (contribution +0.14 pp), Set D Standard 60 (Charm Ogerpon) +1.00 pp (contribution +0.11 pp).
Largest losses: Kecleon -3.88 pp (contribution -0.28 pp), Carpet Set G (Clefairy / Ledian 60) -4.37 pp (contribution -0.24 pp), Celebi Mill -4.50 pp (contribution -0.24 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.02 per game. Puzzle of Time retrieved 4.31 → 4.39 cards per game. Puzzle pairs 2.22 → 2.27. Junk Hunt 5.91 → 5.71. VS Seeker 2.24 → 2.15.
End reasons, weighted: empty 14.73% → 15.55%, foe_decked 43.67% → 42.80%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 14.73% → 15.55%, foe_decked 43.67% → 42.80%.

−Level Ball moves -1.72 pp against the list entering this step, -3.15 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.95 pp (-1.73 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.72 pp (-3.15 combined standard errors, gap SE 0.55%).
Largest gains: Mega Starmie +0.50 pp (contribution +0.04 pp).
Largest losses: Celebi Mill -6.00 pp (contribution -0.31 pp), Kecleon -4.25 pp (contribution -0.31 pp), Carpet Set G (Clefairy / Ledian 60) -3.87 pp (contribution -0.22 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.02 per game. Puzzle of Time retrieved 4.31 → 4.32 cards per game. Puzzle pairs 2.22 → 2.23. Junk Hunt 5.91 → 5.48. VS Seeker 2.24 → 2.13.
End reasons, weighted: empty 14.73% → 16.25%, decked 18.61% → 19.16%, foe_decked 43.67% → 41.99%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.73% → 16.25%, decked 18.61% → 19.16%, foe_decked 43.67% → 41.99%.

−Life Dew moves -1.76 pp against the list entering this step, -3.21 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -0.99 pp (-1.79 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.76 pp (-3.21 combined standard errors, gap SE 0.55%).
Largest gains: Mega Starmie +1.00 pp (contribution +0.08 pp), Doll +0.87 pp (contribution +0.06 pp), Set D Standard 60 (Charm Ogerpon) +0.50 pp (contribution +0.05 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -9.38 pp (contribution -0.52 pp), Kecleon -4.75 pp (contribution -0.35 pp), 二森林 -3.87 pp (contribution -0.20 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.00 per game. Puzzle of Time retrieved 4.31 → 4.37 cards per game. Puzzle pairs 2.22 → 2.26. Junk Hunt 5.91 → 5.77. VS Seeker 2.24 → 2.20.
End reasons, weighted: prizes 6.45% → 9.12%, empty 14.73% → 13.79%, foe_decked 43.67% → 42.03%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.45% → 9.12%, empty 14.73% → 13.79%, foe_decked 43.67% → 42.03%.

−Lillie's Determination moves -2.39 pp against the list entering this step, -4.37 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -1.62 pp (-2.94 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.39 pp (-4.37 combined standard errors, gap SE 0.55%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.88 pp (contribution +0.09 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -10.50 pp (contribution -0.58 pp), Kecleon -7.62 pp (contribution -0.56 pp), Worlds 2026 Hedrick Dragapult -7.87 pp (contribution -0.40 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 1.89 per game. Puzzle of Time retrieved 4.31 → 4.21 cards per game. Puzzle pairs 2.22 → 2.18. Junk Hunt 5.91 → 5.62. VS Seeker 2.24 → 2.13.
End reasons, weighted: empty 14.73% → 16.17%, foe_decked 43.67% → 41.27%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.73% → 16.17%, foe_decked 43.67% → 41.27%.

−Lillie's Poké Doll moves -1.96 pp against the list entering this step, -3.61 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.19 pp (-2.18 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.96 pp (-3.61 combined standard errors, gap SE 0.54%).
Largest gains: Mega Starmie +1.62 pp (contribution +0.14 pp), 二森林 +2.12 pp (contribution +0.11 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.88 pp (contribution -0.54 pp), Carpet Set G (Clefairy / Ledian 60) -6.75 pp (contribution -0.38 pp), Worlds 2026 Hedrick Dragapult -7.00 pp (contribution -0.36 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.01 per game. Puzzle of Time retrieved 4.31 → 4.41 cards per game. Puzzle pairs 2.22 → 2.27. Junk Hunt 5.91 → 5.88. VS Seeker 2.24 → 2.21.
End reasons, weighted: prizes 6.45% → 7.19%, empty 14.73% → 16.55%, foe_decked 43.67% → 41.79%, turn_prizes 13.73% → 12.94%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.45% → 7.19%, empty 14.73% → 16.55%, foe_decked 43.67% → 41.79%, turn_prizes 13.73% → 12.94%.

−Manaphy moves -1.75 pp against the list entering this step, -3.20 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -0.98 pp (-1.77 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.75 pp (-3.20 combined standard errors, gap SE 0.55%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.62 pp (contribution +0.28 pp), Set D Standard 60 (Charm Ogerpon) +2.25 pp (contribution +0.25 pp), Kecleon +1.12 pp (contribution +0.08 pp).
Largest losses: Mega Starmie -20.88 pp (contribution -1.75 pp), Worlds 2026 Hedrick Dragapult -6.88 pp (contribution -0.35 pp), Carpet Set G (Clefairy / Ledian 60) -4.75 pp (contribution -0.26 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.00 per game. Puzzle of Time retrieved 4.31 → 4.82 cards per game. Puzzle pairs 2.22 → 2.48. Junk Hunt 5.91 → 6.55. VS Seeker 2.24 → 2.23.
End reasons, weighted: prizes 6.45% → 5.61%, empty 14.73% → 18.06%, foe_decked 43.67% → 42.18%, turn_prizes 13.73% → 13.04%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.45% → 5.61%, empty 14.73% → 18.06%, foe_decked 43.67% → 42.18%, turn_prizes 13.73% → 13.04%.

−Mime Jr. moves -1.48 pp against the list entering this step, -2.71 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -0.71 pp (-1.29 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.48 pp (-2.71 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +1.75 pp (contribution +0.09 pp), 二森林 +1.12 pp (contribution +0.06 pp), Mega Starmie +0.63 pp (contribution +0.05 pp).
Largest losses: Kecleon -6.38 pp (contribution -0.47 pp), Carpet Set G (Clefairy / Ledian 60) -7.25 pp (contribution -0.40 pp), Set C Standard 60 (Clefairy / Mewtwo) -6.37 pp (contribution -0.18 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.02 per game. Puzzle of Time retrieved 4.31 → 4.49 cards per game. Puzzle pairs 2.22 → 2.31. Junk Hunt 5.91 → 5.84. VS Seeker 2.24 → 2.18.
End reasons, weighted: prizes 6.45% → 4.76%, empty 14.73% → 17.03%, foe_decked 43.67% → 42.02%, turn_prizes 13.73% → 14.36%, turn_hp 2.46% → 3.05%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.45% → 4.76%, empty 14.73% → 17.03%, foe_decked 43.67% → 42.02%, turn_prizes 13.73% → 14.36%, turn_hp 2.46% → 3.05%.

−Nincada moves -1.42 pp against the list entering this step, -2.60 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Nincada: Dig [Colorless] 10: Flip a coin. If heads, prevent all effects of attacks, including damage, done to this Pokémon during your opponent's next turn.
Against the start the weighted rate moves -0.65 pp (-1.18 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.42 pp (-2.60 combined standard errors, gap SE 0.55%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.75 pp (contribution +0.08 pp), Mega Starmie +0.63 pp (contribution +0.05 pp), Celebi Mill +0.75 pp (contribution +0.04 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -6.00 pp (contribution -0.33 pp), Set D Standard 60 (Charm Ogerpon) -2.50 pp (contribution -0.27 pp), Worlds 2026 Hedrick Dragapult -5.25 pp (contribution -0.27 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.02 per game. Puzzle of Time retrieved 4.31 → 4.53 cards per game. Puzzle pairs 2.22 → 2.34. Junk Hunt 5.91 → 5.92. VS Seeker 2.24 → 2.16.
End reasons, weighted: prizes 6.45% → 7.32%, foe_decked 43.67% → 42.52%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.45% → 7.32%, foe_decked 43.67% → 42.52%.

−Puzzle of Time moves -0.91 pp against the list entering this step, -1.65 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -0.13 pp (-0.24 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.91 pp (-1.65 combined standard errors, gap SE 0.55%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +1.87 pp (contribution +0.11 pp), Mega Starmie +1.12 pp (contribution +0.09 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.38 pp (contribution +0.04 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -2.38 pp (contribution -0.26 pp), 二森林 -4.25 pp (contribution -0.21 pp), Carpet Set G (Clefairy / Ledian 60) -3.25 pp (contribution -0.18 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 1.81 per game. Puzzle of Time retrieved 4.31 → 3.32 cards per game. Puzzle pairs 2.22 → 1.70. Junk Hunt 5.91 → 5.61. VS Seeker 2.24 → 2.44.
End reasons, weighted: foe_decked 43.67% → 42.76%, turn_prizes 13.73% → 14.40%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: foe_decked 43.67% → 42.76%, turn_prizes 13.73% → 14.40%.

−Rescue Carrier moves -1.38 pp against the list entering this step, -2.52 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -0.61 pp (-1.11 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.38 pp (-2.52 combined standard errors, gap SE 0.55%).
Largest gains: Mega Starmie +3.50 pp (contribution +0.29 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.88 pp (contribution +0.09 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.12 pp (contribution -0.34 pp), Doll -4.38 pp (contribution -0.31 pp), Kecleon -3.63 pp (contribution -0.26 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.00 per game. Puzzle of Time retrieved 4.31 → 4.39 cards per game. Puzzle pairs 2.22 → 2.27. Junk Hunt 5.91 → 5.61. VS Seeker 2.24 → 2.17.
End reasons, weighted: prizes 6.45% → 4.85%, empty 14.73% → 17.43%, foe_decked 43.67% → 42.37%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.45% → 4.85%, empty 14.73% → 17.43%, foe_decked 43.67% → 42.37%.

−Robo Substitute Team Flare Gear moves -1.38 pp against the list entering this step, -2.54 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.61 pp (-1.11 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.38 pp (-2.54 combined standard errors, gap SE 0.54%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.38 pp (contribution +0.15 pp), Mega Starmie +1.50 pp (contribution +0.13 pp), Celebi Mill +0.87 pp (contribution +0.05 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -7.00 pp (contribution -0.77 pp), Carpet Set G (Clefairy / Ledian 60) -5.87 pp (contribution -0.33 pp), Doll -3.63 pp (contribution -0.26 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.02 per game. Puzzle of Time retrieved 4.31 → 4.43 cards per game. Puzzle pairs 2.22 → 2.29. Junk Hunt 5.91 → 5.82. VS Seeker 2.24 → 2.16.
End reasons, weighted: empty 14.73% → 16.61%, foe_decked 43.67% → 42.30%, turn_prizes 13.73% → 12.74%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.73% → 16.61%, foe_decked 43.67% → 42.30%, turn_prizes 13.73% → 12.74%.

−Sableye moves -2.17 pp against the list entering this step, -4.00 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -1.40 pp (-2.56 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.17 pp (-4.00 combined standard errors, gap SE 0.54%).
Largest gains: Mega Starmie +0.63 pp (contribution +0.05 pp), Set S Standard 60 (Floragato hunter) +0.12 pp (contribution +0.00 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.88 pp (contribution -0.43 pp), Carpet Set G (Clefairy / Ledian 60) -5.75 pp (contribution -0.32 pp), Worlds 2026 Hedrick Dragapult -5.63 pp (contribution -0.29 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 1.92 per game. Puzzle of Time retrieved 4.31 → 3.59 cards per game. Puzzle pairs 2.22 → 1.86. Junk Hunt 5.91 → 4.24. VS Seeker 2.24 → 2.01.
End reasons, weighted: prizes 6.45% → 4.36%, empty 14.73% → 18.92%, foe_decked 43.67% → 41.47%, turn_prizes 13.73% → 13.12%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.45% → 4.36%, empty 14.73% → 18.92%, foe_decked 43.67% → 41.47%, turn_prizes 13.73% → 13.12%.

−Snorlax Doll moves -0.93 pp against the list entering this step, -1.70 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.16 pp (-0.29 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.93 pp (-1.70 combined standard errors, gap SE 0.55%).
Largest gains: Mega Starmie +0.75 pp (contribution +0.06 pp), Set S Standard 60 (Floragato hunter) +0.87 pp (contribution +0.03 pp), Set D Standard 60 (Charm Ogerpon) +0.25 pp (contribution +0.03 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -4.50 pp (contribution -0.25 pp), Worlds 2026 Hedrick Dragapult -4.75 pp (contribution -0.24 pp), Doll -3.38 pp (contribution -0.24 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.01 per game. Puzzle of Time retrieved 4.31 → 4.40 cards per game. Puzzle pairs 2.22 → 2.27. Junk Hunt 5.91 → 5.81. VS Seeker 2.24 → 2.21.
End reasons, weighted: foe_decked 43.67% → 42.91%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: foe_decked 43.67% → 42.91%.

−Team Rocket's Handiwork moves -3.82 pp against the list entering this step, -7.07 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -3.05 pp (-5.60 combined standard errors, gap SE 0.54%). Against the previous count it moves -3.82 pp (-7.07 combined standard errors, gap SE 0.54%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +0.62 pp (contribution +0.04 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -11.12 pp (contribution -0.62 pp), Set D Standard 60 (Charm Ogerpon) -4.75 pp (contribution -0.52 pp), Kecleon -6.75 pp (contribution -0.49 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.14 per game. Puzzle of Time retrieved 4.31 → 4.54 cards per game. Puzzle pairs 2.22 → 2.34. Junk Hunt 5.91 → 5.81. VS Seeker 2.24 → 2.05.
End reasons, weighted: prizes 6.45% → 7.15%, foe_decked 43.67% → 39.95%, turn_prizes 13.73% → 15.87%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.45% → 7.15%, foe_decked 43.67% → 39.95%, turn_prizes 13.73% → 15.87%.

−VS Seeker moves -1.34 pp against the list entering this step, -2.46 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -0.57 pp (-1.04 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.34 pp (-2.46 combined standard errors, gap SE 0.55%).
Largest gains: Mega Starmie +3.63 pp (contribution +0.30 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.50 pp (contribution +0.15 pp), Doll +0.25 pp (contribution +0.02 pp).
Largest losses: Kecleon -5.25 pp (contribution -0.38 pp), Celebi Mill -6.25 pp (contribution -0.33 pp), Carpet Set G (Clefairy / Ledian 60) -5.13 pp (contribution -0.29 pp).
The unweighted mean would keep −Shedinja at 60.24%.
Petrel 1.45 → 2.02 per game. Puzzle of Time retrieved 4.31 → 4.42 cards per game. Puzzle pairs 2.22 → 2.28. Junk Hunt 5.91 → 5.69. VS Seeker 2.24 → 1.81.
End reasons, weighted: foe_decked 43.67% → 42.28%, turn_prizes 13.73% → 14.45%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 43.67% → 42.28%, turn_prizes 13.73% → 14.45%.

## Step 4

List entering this step: weighted 44.92% ± 0.40%. Each row replaces one copy of that card with Team Rocket's Petrel.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Petrel | Puzzle | Pairs | Junk Hunt | VS Seeker |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Snorlax Doll | 2 | 45.05% | 0.40% | 60.26% | Mill 4.00% | +0.13 pp | 2.59 | 4.53 | 2.33 | 5.57 | 2.18 |
| Field Blower | 1 | 44.56% | 0.39% | 60.06% | Mill 5.00% | -0.36 pp | 2.60 | 4.58 | 2.36 | 5.54 | 2.16 |
| Darkness Energy | 4 | 44.52% | 0.39% | 59.84% | Mill 2.88% | -0.40 pp | 2.54 | 4.28 | 2.21 | 5.12 | 2.15 |
| Energy Search | 1 | 44.46% | 0.39% | 60.03% | Mill 3.12% | -0.46 pp | 2.49 | 4.06 | 2.10 | 4.65 | 2.05 |
| Shedinja | 1 | 44.15% | 0.39% | 59.68% | Mill 4.25% | -0.77 pp | 2.57 | 4.46 | 2.30 | 5.46 | 2.16 |
| Rescue Carrier | 2 | 43.85% | 0.39% | 59.54% | Mill 3.12% | -1.07 pp | 2.54 | 4.44 | 2.29 | 5.35 | 2.09 |
| Igglybuff | 3 | 43.71% | 0.40% | 58.97% | Mill 4.50% | -1.21 pp | 2.56 | 4.49 | 2.31 | 5.52 | 2.14 |
| Level Ball | 2 | 43.71% | 0.39% | 59.40% | Mill 3.00% | -1.22 pp | 2.54 | 4.38 | 2.26 | 5.28 | 2.12 |
| Puzzle of Time | 4 | 43.58% | 0.38% | 59.42% | Mill 2.50% | -1.34 pp | 2.29 | 3.38 | 1.73 | 5.35 | 2.34 |
| Nincada | 1 | 43.54% | 0.39% | 59.14% | Mill 3.12% | -1.38 pp | 2.54 | 4.57 | 2.36 | 5.76 | 2.16 |
| Switch | 1 | 43.52% | 0.39% | 59.20% | Mill 3.75% | -1.40 pp | 2.55 | 4.37 | 2.27 | 5.28 | 2.16 |
| Life Dew | 1 | 43.51% | 0.39% | 59.00% | Mill 4.50% | -1.41 pp | 2.54 | 4.50 | 2.32 | 5.52 | 2.15 |
| Lillie's Poké Doll | 4 | 43.45% | 0.39% | 59.03% | Mill 4.12% | -1.47 pp | 2.57 | 4.46 | 2.29 | 5.55 | 2.16 |
| Arven | 1 | 43.33% | 0.39% | 58.76% | Mill 3.00% | -1.59 pp | 2.78 | 4.33 | 2.23 | 5.48 | 2.19 |
| VS Seeker | 4 | 43.30% | 0.38% | 59.18% | Mill 3.25% | -1.62 pp | 2.59 | 4.55 | 2.34 | 5.51 | 1.77 |
| Battle Cage | 3 | 43.29% | 0.39% | 59.03% | Mill 2.88% | -1.63 pp | 2.53 | 4.41 | 2.27 | 5.44 | 2.14 |
| Robo Substitute Team Flare Gear | 4 | 43.26% | 0.39% | 58.77% | Mill 3.12% | -1.66 pp | 2.53 | 4.58 | 2.36 | 5.61 | 2.09 |
| Buddy-Buddy Poffin | 2 | 43.12% | 0.39% | 58.62% | Mill 4.00% | -1.80 pp | 2.49 | 4.21 | 2.17 | 5.11 | 2.11 |
| Cursed Shovel | 3 | 42.85% | 0.38% | 58.71% | Mill 3.38% | -2.07 pp | 2.61 | 4.52 | 2.33 | 5.50 | 2.14 |
| Sableye | 2 | 42.84% | 0.38% | 58.85% | Mill 3.75% | -2.08 pp | 2.47 | 3.66 | 1.89 | 4.10 | 2.02 |
| Manaphy | 1 | 42.82% | 0.38% | 58.82% | Mill 3.38% | -2.10 pp | 2.53 | 4.81 | 2.48 | 6.14 | 2.15 |
| Mime Jr. | 2 | 42.31% | 0.38% | 58.03% | Mill 2.88% | -2.61 pp | 2.55 | 4.60 | 2.37 | 5.66 | 2.15 |
| Lillie's Determination | 4 | 42.21% | 0.39% | 58.10% | Mill 3.62% | -2.71 pp | 2.38 | 4.16 | 2.15 | 5.26 | 2.08 |
| Team Rocket's Handiwork | 4 | 41.75% | 0.38% | 57.66% | Mill 4.00% | -3.17 pp | 2.69 | 4.55 | 2.34 | 5.47 | 2.04 |

Kept −Snorlax Doll for Team Rocket's Petrel at 45.05% (+0.13 pp against the previous count, 0.24 combined standard errors).

Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +1.18 pp (2.12 combined standard errors, gap SE 0.55%). Against the previous count it moves +0.13 pp (0.24 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +4.75 pp (contribution +0.52 pp), 二森林 +4.25 pp (contribution +0.21 pp), Kecleon +2.37 pp (contribution +0.17 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.45 pp), Doll -4.62 pp (contribution -0.33 pp), Set C Standard 60 (Clefairy / Mewtwo) -3.50 pp (contribution -0.10 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.59 per game. Puzzle of Time retrieved 4.30 → 4.53 cards per game. Puzzle pairs 2.22 → 2.33. Junk Hunt 5.48 → 5.57. VS Seeker 2.20 → 2.18.
End reasons, weighted: empty 14.66% → 13.93%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved up against the start, and it did not move by a combined standard error against the previous count. The end reasons that moved are: empty 14.66% → 13.93%.

−Arven moves -1.59 pp against the list entering this step, -2.89 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.55 pp (-0.99 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.59 pp (-2.89 combined standard errors, gap SE 0.55%).
Largest gains: 二森林 +4.38 pp (contribution +0.22 pp), Set D Standard 60 (Charm Ogerpon) +1.25 pp (contribution +0.14 pp), Celebi Mill +2.00 pp (contribution +0.10 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.12 pp (contribution -0.44 pp), Carpet Set G (Clefairy / Ledian 60) -6.00 pp (contribution -0.33 pp), Mega Starmie -3.12 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.78 per game. Puzzle of Time retrieved 4.30 → 4.33 cards per game. Puzzle pairs 2.22 → 2.23. Junk Hunt 5.48 → 5.48. VS Seeker 2.20 → 2.19.
End reasons, weighted: prizes 6.00% → 6.87%, foe_decked 44.02% → 42.41%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 6.00% → 6.87%, foe_decked 44.02% → 42.41%.

−Battle Cage moves -1.63 pp against the list entering this step, -2.97 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves -0.59 pp (-1.07 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.63 pp (-2.97 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +1.75 pp (contribution +0.19 pp), 二森林 +1.62 pp (contribution +0.08 pp), Carpet Set G (Clefairy / Ledian 60) +0.50 pp (contribution +0.03 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.88 pp (contribution -0.62 pp), Mega Starmie -5.00 pp (contribution -0.42 pp), Worlds 2026 Hedrick Dragapult -5.00 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.53 per game. Puzzle of Time retrieved 4.30 → 4.41 cards per game. Puzzle pairs 2.22 → 2.27. Junk Hunt 5.48 → 5.44. VS Seeker 2.20 → 2.14.
End reasons, weighted: prizes 6.00% → 6.60%, foe_decked 44.02% → 42.49%, turn_prizes 13.51% → 14.19%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.00% → 6.60%, foe_decked 44.02% → 42.49%, turn_prizes 13.51% → 14.19%.

−Buddy-Buddy Poffin moves -1.80 pp against the list entering this step, -3.27 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -0.76 pp (-1.37 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.80 pp (-3.27 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.00 pp (contribution +0.33 pp), Celebi Mill +1.75 pp (contribution +0.09 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.12 pp (contribution -0.75 pp), Mega Starmie -4.13 pp (contribution -0.35 pp), Worlds 2026 Hedrick Dragapult -5.38 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.49 per game. Puzzle of Time retrieved 4.30 → 4.21 cards per game. Puzzle pairs 2.22 → 2.17. Junk Hunt 5.48 → 5.11. VS Seeker 2.20 → 2.11.
End reasons, weighted: prizes 6.00% → 4.73%, empty 14.66% → 16.39%, foe_decked 44.02% → 42.23%, turn_prizes 13.51% → 14.49%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.00% → 4.73%, empty 14.66% → 16.39%, foe_decked 44.02% → 42.23%, turn_prizes 13.51% → 14.49%.

−Cursed Shovel moves -2.07 pp against the list entering this step, -3.80 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -1.03 pp (-1.88 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.07 pp (-3.80 combined standard errors, gap SE 0.55%).
Largest gains: 二森林 +2.75 pp (contribution +0.14 pp), Celebi Mill +1.75 pp (contribution +0.09 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.87 pp (contribution +0.05 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.00 pp (contribution -0.64 pp), Mega Starmie -4.25 pp (contribution -0.36 pp), Set D Standard 60 (Charm Ogerpon) -2.75 pp (contribution -0.30 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.61 per game. Puzzle of Time retrieved 4.30 → 4.52 cards per game. Puzzle pairs 2.22 → 2.33. Junk Hunt 5.48 → 5.50. VS Seeker 2.20 → 2.14.
End reasons, weighted: foe_decked 44.02% → 42.03%, turn_prizes 13.51% → 15.08%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 44.02% → 42.03%, turn_prizes 13.51% → 15.08%.

−Igglybuff moves -1.21 pp against the list entering this step, -2.19 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves -0.17 pp (-0.30 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.21 pp (-2.19 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +4.50 pp (contribution +0.24 pp), Set D Standard 60 (Charm Ogerpon) +2.00 pp (contribution +0.22 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.87 pp (contribution -0.41 pp), Carpet Set G (Clefairy / Ledian 60) -5.12 pp (contribution -0.29 pp), Kecleon -2.12 pp (contribution -0.16 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.56 per game. Puzzle of Time retrieved 4.30 → 4.49 cards per game. Puzzle pairs 2.22 → 2.31. Junk Hunt 5.48 → 5.52. VS Seeker 2.20 → 2.14.
End reasons, weighted: prizes 6.00% → 5.21%, empty 14.66% → 15.85%, foe_decked 44.02% → 42.95%, turn_prizes 13.51% → 14.26%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 6.00% → 5.21%, empty 14.66% → 15.85%, foe_decked 44.02% → 42.95%, turn_prizes 13.51% → 14.26%.

−Level Ball moves -1.22 pp against the list entering this step, -2.21 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.17 pp (-0.31 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.22 pp (-2.21 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.12 pp (contribution +0.23 pp), Celebi Mill +4.38 pp (contribution +0.23 pp), 二森林 +2.75 pp (contribution +0.14 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.50 pp (contribution -0.48 pp), Mega Starmie -5.50 pp (contribution -0.46 pp), Kecleon -3.25 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.54 per game. Puzzle of Time retrieved 4.30 → 4.38 cards per game. Puzzle pairs 2.22 → 2.26. Junk Hunt 5.48 → 5.28. VS Seeker 2.20 → 2.12.
End reasons, weighted: empty 14.66% → 15.36%, foe_decked 44.02% → 42.68%, turn_prizes 13.51% → 14.23%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 14.66% → 15.36%, foe_decked 44.02% → 42.68%, turn_prizes 13.51% → 14.23%.

−Life Dew moves -1.41 pp against the list entering this step, -2.55 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -0.36 pp (-0.65 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.41 pp (-2.55 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +6.50 pp (contribution +0.34 pp), Set D Standard 60 (Charm Ogerpon) +1.50 pp (contribution +0.16 pp), 二森林 +1.25 pp (contribution +0.06 pp).
Largest losses: Mega Starmie -6.25 pp (contribution -0.52 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.37 pp (contribution -0.46 pp), Carpet Set G (Clefairy / Ledian 60) -5.00 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.54 per game. Puzzle of Time retrieved 4.30 → 4.50 cards per game. Puzzle pairs 2.22 → 2.32. Junk Hunt 5.48 → 5.52. VS Seeker 2.20 → 2.15.
End reasons, weighted: prizes 6.00% → 8.43%, empty 14.66% → 13.52%, foe_decked 44.02% → 42.60%, turn_prizes 13.51% → 14.13%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 6.00% → 8.43%, empty 14.66% → 13.52%, foe_decked 44.02% → 42.60%, turn_prizes 13.51% → 14.13%.

−Lillie's Determination moves -2.71 pp against the list entering this step, -4.95 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -1.66 pp (-3.03 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.71 pp (-4.95 combined standard errors, gap SE 0.55%).
Largest gains: 二森林 +3.88 pp (contribution +0.20 pp), Set D Standard 60 (Charm Ogerpon) +1.13 pp (contribution +0.12 pp), Celebi Mill +2.25 pp (contribution +0.12 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -8.62 pp (contribution -0.91 pp), Kecleon -6.75 pp (contribution -0.49 pp), Mega Starmie -5.50 pp (contribution -0.46 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.38 per game. Puzzle of Time retrieved 4.30 → 4.16 cards per game. Puzzle pairs 2.22 → 2.15. Junk Hunt 5.48 → 5.26. VS Seeker 2.20 → 2.08.
End reasons, weighted: empty 14.66% → 16.27%, foe_decked 44.02% → 41.27%, turn_prizes 13.51% → 14.19%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.66% → 16.27%, foe_decked 44.02% → 41.27%, turn_prizes 13.51% → 14.19%.

−Lillie's Poké Doll moves -1.47 pp against the list entering this step, -2.68 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.43 pp (-0.78 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.47 pp (-2.68 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +3.38 pp (contribution +0.18 pp), 二森林 +3.12 pp (contribution +0.16 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.12 pp (contribution -0.34 pp), Mega Starmie -3.63 pp (contribution -0.30 pp), Kecleon -3.63 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.57 per game. Puzzle of Time retrieved 4.30 → 4.46 cards per game. Puzzle pairs 2.22 → 2.29. Junk Hunt 5.48 → 5.55. VS Seeker 2.20 → 2.16.
End reasons, weighted: prizes 6.00% → 6.55%, empty 14.66% → 16.06%, foe_decked 44.02% → 42.36%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 6.00% → 6.55%, empty 14.66% → 16.06%, foe_decked 44.02% → 42.36%.

−Manaphy moves -2.10 pp against the list entering this step, -3.85 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -1.06 pp (-1.93 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.10 pp (-3.85 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.25 pp (contribution +0.36 pp), 二森林 +3.88 pp (contribution +0.20 pp), Celebi Mill +1.62 pp (contribution +0.09 pp).
Largest losses: Mega Starmie -24.13 pp (contribution -2.02 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.00 pp (contribution -0.30 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.62 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.53 per game. Puzzle of Time retrieved 4.30 → 4.81 cards per game. Puzzle pairs 2.22 → 2.48. Junk Hunt 5.48 → 6.14. VS Seeker 2.20 → 2.15.
End reasons, weighted: prizes 6.00% → 5.11%, empty 14.66% → 18.10%, foe_decked 44.02% → 42.22%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.00% → 5.11%, empty 14.66% → 18.10%, foe_decked 44.02% → 42.22%.

−Mime Jr. moves -2.61 pp against the list entering this step, -4.78 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -1.57 pp (-2.87 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.61 pp (-4.78 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +4.25 pp (contribution +0.22 pp), 二森林 +1.62 pp (contribution +0.08 pp), Set D Standard 60 (Charm Ogerpon) +0.50 pp (contribution +0.05 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.75 pp (contribution -0.82 pp), Mega Starmie -4.88 pp (contribution -0.41 pp), Kecleon -4.63 pp (contribution -0.34 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.55 per game. Puzzle of Time retrieved 4.30 → 4.60 cards per game. Puzzle pairs 2.22 → 2.37. Junk Hunt 5.48 → 5.66. VS Seeker 2.20 → 2.15.
End reasons, weighted: prizes 6.00% → 4.46%, empty 14.66% → 16.68%, foe_decked 44.02% → 41.24%, turn_prizes 13.51% → 15.03%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.00% → 4.46%, empty 14.66% → 16.68%, foe_decked 44.02% → 41.24%, turn_prizes 13.51% → 15.03%.

−Nincada moves -1.38 pp against the list entering this step, -2.50 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Nincada: Dig [Colorless] 10: Flip a coin. If heads, prevent all effects of attacks, including damage, done to this Pokémon during your opponent's next turn.
Against the start the weighted rate moves -0.33 pp (-0.60 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.38 pp (-2.50 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.12 pp (contribution +0.23 pp), 二森林 +4.13 pp (contribution +0.21 pp), Celebi Mill +3.00 pp (contribution +0.16 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.45 pp), Mega Starmie -4.13 pp (contribution -0.35 pp), Kecleon -4.25 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.54 per game. Puzzle of Time retrieved 4.30 → 4.57 cards per game. Puzzle pairs 2.22 → 2.36. Junk Hunt 5.48 → 5.76. VS Seeker 2.20 → 2.16.
End reasons, weighted: prizes 6.00% → 7.31%, foe_decked 44.02% → 42.86%, turn_prizes 13.51% → 14.01%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 6.00% → 7.31%, foe_decked 44.02% → 42.86%, turn_prizes 13.51% → 14.01%.

−Puzzle of Time moves -1.34 pp against the list entering this step, -2.46 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -0.30 pp (-0.55 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.34 pp (-2.46 combined standard errors, gap SE 0.55%).
Largest gains: 二森林 +5.75 pp (contribution +0.29 pp), Celebi Mill +3.25 pp (contribution +0.17 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.62 pp (contribution +0.04 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.50 pp (contribution -0.48 pp), Mega Starmie -4.63 pp (contribution -0.39 pp), Kecleon -4.88 pp (contribution -0.36 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.29 per game. Puzzle of Time retrieved 4.30 → 3.38 cards per game. Puzzle pairs 2.22 → 1.73. Junk Hunt 5.48 → 5.35. VS Seeker 2.20 → 2.34.
End reasons, weighted: foe_decked 44.02% → 42.69%, turn_prizes 13.51% → 14.86%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: foe_decked 44.02% → 42.69%, turn_prizes 13.51% → 14.86%.

−Rescue Carrier moves -1.07 pp against the list entering this step, -1.96 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -0.03 pp (-0.05 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.07 pp (-1.96 combined standard errors, gap SE 0.55%).
Largest gains: 二森林 +4.38 pp (contribution +0.22 pp), Celebi Mill +1.88 pp (contribution +0.10 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.50 pp (contribution +0.09 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.50 pp (contribution -0.58 pp), Mill -1.50 pp (contribution -0.20 pp), Carpet Set G (Clefairy / Ledian 60) -3.50 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.54 per game. Puzzle of Time retrieved 4.30 → 4.44 cards per game. Puzzle pairs 2.22 → 2.29. Junk Hunt 5.48 → 5.35. VS Seeker 2.20 → 2.09.
End reasons, weighted: prizes 6.00% → 4.51%, empty 14.66% → 16.87%, foe_decked 44.02% → 43.01%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 6.00% → 4.51%, empty 14.66% → 16.87%, foe_decked 44.02% → 43.01%.

−Robo Substitute Team Flare Gear moves -1.66 pp against the list entering this step, -3.02 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.62 pp (-1.12 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.66 pp (-3.02 combined standard errors, gap SE 0.55%).
Largest gains: 二森林 +3.38 pp (contribution +0.17 pp), Doll +1.00 pp (contribution +0.07 pp), Set D Standard 60 (Charm Ogerpon) +0.13 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -4.00 pp (contribution -0.33 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.12 pp (contribution -0.33 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.13 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.53 per game. Puzzle of Time retrieved 4.30 → 4.58 cards per game. Puzzle pairs 2.22 → 2.36. Junk Hunt 5.48 → 5.61. VS Seeker 2.20 → 2.09.
End reasons, weighted: prizes 6.00% → 6.52%, empty 14.66% → 16.10%, foe_decked 44.02% → 42.16%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.00% → 6.52%, empty 14.66% → 16.10%, foe_decked 44.02% → 42.16%.

−Sableye moves -2.08 pp against the list entering this step, -3.81 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -1.03 pp (-1.89 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.08 pp (-3.81 combined standard errors, gap SE 0.55%).
Largest gains: 二森林 +2.25 pp (contribution +0.11 pp), Set S Standard 60 (Floragato hunter) +1.87 pp (contribution +0.06 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.38 pp (contribution -0.67 pp), Carpet Set G (Clefairy / Ledian 60) -6.50 pp (contribution -0.36 pp), Set D Standard 60 (Charm Ogerpon) -3.00 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.47 per game. Puzzle of Time retrieved 4.30 → 3.66 cards per game. Puzzle pairs 2.22 → 1.89. Junk Hunt 5.48 → 4.10. VS Seeker 2.20 → 2.02.
End reasons, weighted: prizes 6.00% → 4.26%, empty 14.66% → 18.25%, foe_decked 44.02% → 41.85%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.00% → 4.26%, empty 14.66% → 18.25%, foe_decked 44.02% → 41.85%.

−Shedinja moves -0.77 pp against the list entering this step, -1.40 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless]: Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves +0.27 pp (0.49 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.77 pp (-1.40 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.00 pp (contribution +0.22 pp), 二森林 +3.63 pp (contribution +0.18 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.87 pp (contribution +0.11 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.45 pp), Mega Starmie -3.75 pp (contribution -0.31 pp), Carpet Set G (Clefairy / Ledian 60) -5.12 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.57 per game. Puzzle of Time retrieved 4.30 → 4.46 cards per game. Puzzle pairs 2.22 → 2.30. Junk Hunt 5.48 → 5.46. VS Seeker 2.20 → 2.16.
End reasons, weighted: prizes 6.00% → 7.53%, empty 14.66% → 13.20%, foe_decked 44.02% → 43.24%, turn_prizes 13.51% → 14.51%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 6.00% → 7.53%, empty 14.66% → 13.20%, foe_decked 44.02% → 43.24%, turn_prizes 13.51% → 14.51%.

−Switch moves -1.40 pp against the list entering this step, -2.56 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves -0.36 pp (-0.65 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.40 pp (-2.56 combined standard errors, gap SE 0.55%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +1.87 pp (contribution +0.11 pp), Carpet Set G (Clefairy / Ledian 60) +1.88 pp (contribution +0.10 pp), 二森林 +2.00 pp (contribution +0.10 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.37 pp (contribution -0.57 pp), Mega Starmie -3.50 pp (contribution -0.29 pp), Doll -3.87 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.55 per game. Puzzle of Time retrieved 4.30 → 4.37 cards per game. Puzzle pairs 2.22 → 2.27. Junk Hunt 5.48 → 5.28. VS Seeker 2.20 → 2.16.
End reasons, weighted: foe_decked 44.02% → 42.58%, turn_prizes 13.51% → 14.24%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: foe_decked 44.02% → 42.58%, turn_prizes 13.51% → 14.24%.

−Team Rocket's Handiwork moves -3.17 pp against the list entering this step, -5.82 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -2.13 pp (-3.90 combined standard errors, gap SE 0.55%). Against the previous count it moves -3.17 pp (-5.82 combined standard errors, gap SE 0.54%).
Largest gains: 二森林 +2.62 pp (contribution +0.13 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.12 pp (contribution -0.75 pp), Set D Standard 60 (Charm Ogerpon) -4.50 pp (contribution -0.49 pp), Kecleon -5.63 pp (contribution -0.41 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.69 per game. Puzzle of Time retrieved 4.30 → 4.55 cards per game. Puzzle pairs 2.22 → 2.34. Junk Hunt 5.48 → 5.47. VS Seeker 2.20 → 2.04.
End reasons, weighted: foe_decked 44.02% → 40.96%, turn_prizes 13.51% → 15.81%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 44.02% → 40.96%, turn_prizes 13.51% → 15.81%.

−VS Seeker moves -1.62 pp against the list entering this step, -2.97 combined standard errors. Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -0.58 pp (-1.05 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.62 pp (-2.97 combined standard errors, gap SE 0.55%).
Largest gains: 二森林 +3.12 pp (contribution +0.16 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.87 pp (contribution +0.11 pp), Celebi Mill +2.12 pp (contribution +0.11 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.12 pp (contribution -0.75 pp), Mega Starmie -3.75 pp (contribution -0.31 pp), Doll -4.00 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Petrel 2.05 → 2.59 per game. Puzzle of Time retrieved 4.30 → 4.55 cards per game. Puzzle pairs 2.22 → 2.34. Junk Hunt 5.48 → 5.51. VS Seeker 2.20 → 1.77.
End reasons, weighted: empty 14.66% → 13.95%, foe_decked 44.02% → 42.28%, turn_prizes 13.51% → 15.15%.
Petrel searches the deck for one Trainer. Once two Puzzle of Time are in hand, that pair takes a card from the discard, including the Stadium this position would play. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.66% → 13.95%, foe_decked 44.02% → 42.28%, turn_prizes 13.51% → 15.15%.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Mill | 14/400 | 18/400 | 4.00% | +0.38 pp | 13.08% |
| Set D Standard 60 (Charm Ogerpon) | 92/400 | 95/400 | 23.38% | +4.25 pp | 10.98% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 64/400 | 66/400 | 16.25% | -5.75 pp | 10.59% |
| Mega Starmie | 170/400 | 173/400 | 42.88% | +4.50 pp | 8.36% |
| Kecleon | 201/400 | 203/400 | 50.50% | +4.25 pp | 7.30% |
| Doll | 155/400 | 159/400 | 39.25% | -8.38 pp | 7.11% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 241/400 | 242/400 | 60.38% | +4.37 pp | 5.97% |
| Carpet Set G (Clefairy / Ledian 60) | 262/400 | 238/400 | 62.50% | +3.50 pp | 5.56% |
| Celebi Mill | 256/400 | 269/400 | 65.62% | +4.25 pp | 5.24% |
| Worlds 2026 Hedrick Dragapult | 276/400 | 283/400 | 69.88% | +7.62 pp | 5.12% |
| 二森林 | 263/400 | 255/400 | 64.75% | +2.00 pp | 5.06% |
| Set S Standard 60 (Floragato hunter) | 300/400 | 307/400 | 75.88% | -0.75 pp | 3.17% |
| Set C Standard 60 (Clefairy / Mewtwo) | 313/400 | 327/400 | 80.00% | +1.13 pp | 2.87% |
| Set T Standard 60 (Dragapult ex) | 328/400 | 321/400 | 81.12% | 0.00 pp | 2.56% |
| Unlimited 60 (Ambipom Hand Fling) | 326/400 | 327/400 | 81.62% | 0.00 pp | 2.49% |
| Chris Brewer Lucario Hariyama | 343/400 | 344/400 | 85.88% | 0.00 pp | 1.92% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 346/400 | 356/400 | 87.75% | 0.00 pp | 1.66% |
| Iron Thorns | 373/400 | 371/400 | 93.00% | 0.00 pp | 0.95% |
