# Doll Energy Search, up to two

The start is the five-Darkness list frozen in this file. Cleffa, Smoochum, and Crushing Hammer are already gone. Darkness Energy is five. Energy Search is zero. Slumbering Forest is two. Nincada is Dragons Exalted 10. The live lock keeps one Energy Search and one Slumbering Forest.

Each step removes one copy and appends one Energy Search. Every other name still in the list is tried as that cut. The printed sentence searches the deck for a Basic Energy card, reveals it, puts it into the hand, and shuffles. On this list the only Basic Energy is Darkness Energy, which pays Sableye's Junk Hunt. When that attack is unpaid and the Darkness Energy is still in the deck, Arven's Item and Petrel take Energy Search, and VS Seeker takes Arven or Petrel from the discard ahead of Handiwork. Dig is one Colorless for 10. Heads prevents all effects of attacks, including damage, done to Nincada during the opponent's next turn. While Nincada is Active and Dig is unpaid, that Darkness Energy attaches to Nincada before a Benched Sableye. The 20261208 sample used Lost Thunder Fury Swipes and is not reused. The search records counts 1 and 2.

The script records the sample. It does not assign `SET_DOLL_NAMES`.

- **Seed**: `20261209`
- **Games per seat**: 400
- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.
- **Weights**: frozen from this five-Darkness start, before any Energy Search. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.
- **0-copy field**: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- **Active set** (90.89% of the weight): mill, d60, h, starmie, doll, kecleon, m60, two-forest, celebi, g, t-meta, s60, g30
- **Parked**: c60, t60, l60, t-unl, thorns
- **Archived, no row**: a, b, c, d, e, f, s
- **Archived, not a list**: spare (Spare Cards, 4 cards)
- **Not 60 cards, no row**: t (30)
- **Elapsed**: 14463.7s
- **Complete**: True

Parked foes keep the locked list's win rate below. They are not replayed.

| Foe | Weight | Win rate | Seat A | Seat B |
| :--- | ---: | ---: | ---: | ---: |
| Set C Standard 60 (Clefairy / Mewtwo) | 3.02% | 78.38% | 317/400 | 310/400 |
| Set T Standard 60 (Dragapult ex) | 2.12% | 84.88% | 335/400 | 344/400 |
| Chris Brewer Lucario Hariyama | 1.68% | 88.00% | 343/400 | 361/400 |
| Unlimited Dragapult (Pidgeot / Rotom V) | 1.47% | 89.50% | 358/400 | 358/400 |
| Iron Thorns | 0.82% | 94.12% | 379/400 | 374/400 |

## Start weights

| Foe | Win rate | Weight |
| :--- | ---: | ---: |
| Mill | 4.50% | 13.35% |
| Set D Standard 60 (Charm Ogerpon) | 23.50% | 10.70% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 23.50% | 10.70% |
| Mega Starmie | 38.12% | 8.65% |
| Doll | 48.75% | 7.17% |
| Kecleon | 50.50% | 6.92% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 59.62% | 5.65% |
| 二森林 | 60.62% | 5.51% |
| Celebi Mill | 61.75% | 5.35% |
| Carpet Set G (Clefairy / Ledian 60) | 61.75% | 5.35% |
| Worlds 2026 Hedrick Dragapult | 63.38% | 5.12% |
| Set S Standard 60 (Floragato hunter) | 76.12% | 3.34% |
| Unlimited 60 (Ambipom Hand Fling) | 77.88% | 3.09% |
| Set C Standard 60 (Clefairy / Mewtwo) | 78.38% | 3.02% |
| Set T Standard 60 (Dragapult ex) | 84.88% | 2.12% |
| Chris Brewer Lucario Hariyama | 88.00% | 1.68% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 89.50% | 1.47% |
| Iron Thorns | 94.12% | 0.82% |

Unweighted mean of the locked start: 60.27%. Worst foe: Mill 4.50%.

## Path

The step keeps the best cut on this seed, so the path sits a little high. A later count is built on the list that just added a copy, including when that count is below the one before it.

| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | Search | Arven | Petrel | Junk Hunt | On Sableye | Dig | Heads |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | — | 45.15% | 0.41% | 60.27% | Mill 4.50% | +0.00 pp | — | 0.00 | 0.00 | 0.00 | 5.00 | 1.23 | 0.18 | 0.09 |
| 1 | Slumbering Forest | 45.96% | 0.40% | 61.23% | Mill 4.00% | +0.81 pp | +0.81 pp | 0.65 | 0.03 | 0.03 | 5.93 | 1.36 | 0.20 | 0.10 |
| 2 | Snorlax Doll | 45.73% | 0.41% | 61.03% | Mill 5.12% | +0.58 pp | -0.23 pp | 1.16 | 0.04 | 0.03 | 6.50 | 1.43 | 0.20 | 0.10 |

## Decision

Kept 1 Energy Search. Weighted 45.96% against the locked start at 45.15% (+0.81 pp). The path took the best cut at each count on this seed, so that gain sits a little high. The reverse is not a 悖论提升. Pretend the one-Energy-Search list is the start and rebuild the loss weights from its own win rates. Putting Slumbering Forest back and taking Energy Search out scores 41.16% → 40.48% on the 13 foes played at both counts (−0.68 pp, gap standard error 0.63 pp, −1.07 combined standard errors). Kecleon carries the reverse the other way: 44.25% → 50.50%, and its weight rises from 6.92% to 8.81%, a contribution of +0.55 pp. Celebi Mill, Hedrick, Set H, and 二森林 outweigh that. Set C, Set T, Lucario, Unlimited Dragapult, and Iron Thorns were not replayed on the Energy Search list. Imputing their lock rates gives 45.24% → 44.63%, and that vector would pull Set C into the 90% prefix, so it is not a finished full-field check. Count 1 resolved Energy Search 0.65 times per game, Arven took it 0.03 times, Petrel took it 0.03 times, and it found Darkness Energy 0.65 times. Junk Hunt resolved 5.93 times per game and Darkness attached to Sableye 1.36 times. Dig resolved 0.20 times per game and the coin was heads 0.10 times. The locked start resolved Junk Hunt 5.00 times per game, attached Darkness to Sableye 1.23 times, resolved Dig 0.18 times, and the coin was heads 0.09 times.

Counts on the kept list:

- Darkness Energy ×5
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
- Snorlax Doll ×2
- Arven ×1
- Energy Search ×1
- Field Blower ×1
- Life Dew ×1
- Manaphy ×1
- Nincada ×1
- Shedinja ×1
- Slumbering Forest ×1
- Switch ×1
- Team Rocket's Petrel ×1

## Step 1

List entering this step: weighted 45.15% ± 0.41%. Each row replaces one copy of that card with Energy Search.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Search | Arven | Petrel | Junk Hunt | On Sableye | Dig | Heads |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Slumbering Forest | 2 | 45.96% | 0.40% | 61.23% | Mill 4.00% | +0.81 pp | 0.65 | 0.03 | 0.03 | 5.93 | 1.36 | 0.20 | 0.10 |
| Darkness Energy | 5 | 45.44% | 0.40% | 60.88% | Mill 4.38% | +0.29 pp | 0.64 | 0.04 | 0.03 | 5.67 | 1.27 | 0.17 | 0.09 |
| Battle Cage | 3 | 45.30% | 0.41% | 60.43% | Mill 4.12% | +0.14 pp | 0.65 | 0.04 | 0.02 | 5.99 | 1.37 | 0.20 | 0.10 |
| Field Blower | 1 | 45.12% | 0.40% | 60.44% | Mill 4.50% | -0.03 pp | 0.64 | 0.04 | 0.02 | 5.83 | 1.36 | 0.19 | 0.09 |
| Switch | 1 | 45.12% | 0.41% | 60.23% | Mill 5.25% | -0.04 pp | 0.66 | 0.04 | 0.03 | 5.68 | 1.36 | 0.23 | 0.11 |
| Team Rocket's Petrel | 1 | 44.89% | 0.41% | 60.10% | Mill 4.12% | -0.26 pp | 0.62 | 0.03 | 0.00 | 5.91 | 1.34 | 0.17 | 0.09 |
| Nincada | 1 | 44.82% | 0.41% | 60.07% | Mill 4.25% | -0.33 pp | 0.65 | 0.03 | 0.03 | 6.18 | 1.38 | 0.01 | 0.01 |
| Snorlax Doll | 2 | 44.73% | 0.40% | 60.26% | Mill 3.75% | -0.42 pp | 0.63 | 0.04 | 0.03 | 6.07 | 1.37 | 0.17 | 0.09 |
| Igglybuff | 3 | 44.63% | 0.41% | 59.92% | Mill 5.88% | -0.52 pp | 0.64 | 0.03 | 0.03 | 5.85 | 1.35 | 0.21 | 0.11 |
| Rescue Carrier | 2 | 44.60% | 0.40% | 60.15% | Mill 3.88% | -0.56 pp | 0.63 | 0.03 | 0.02 | 5.69 | 1.24 | 0.17 | 0.08 |
| Shedinja | 1 | 44.24% | 0.40% | 59.73% | Mill 4.25% | -0.91 pp | 0.65 | 0.03 | 0.03 | 5.72 | 1.32 | 0.35 | 0.18 |
| Mime Jr. | 2 | 44.16% | 0.41% | 59.31% | Mill 4.00% | -0.99 pp | 0.65 | 0.04 | 0.02 | 6.04 | 1.41 | 0.22 | 0.11 |
| Robo Substitute Team Flare Gear | 4 | 43.84% | 0.40% | 59.53% | Mill 3.38% | -1.31 pp | 0.65 | 0.04 | 0.02 | 6.09 | 1.35 | 0.18 | 0.09 |
| Level Ball | 2 | 43.82% | 0.39% | 59.62% | Mill 3.00% | -1.34 pp | 0.64 | 0.03 | 0.02 | 5.78 | 1.31 | 0.21 | 0.11 |
| Lillie's Poké Doll | 4 | 43.71% | 0.40% | 59.31% | Mill 4.75% | -1.44 pp | 0.66 | 0.04 | 0.03 | 6.22 | 1.36 | 0.17 | 0.08 |
| Puzzle of Time | 4 | 43.61% | 0.40% | 59.21% | Mill 3.88% | -1.54 pp | 0.63 | 0.03 | 0.02 | 5.69 | 1.33 | 0.20 | 0.10 |
| VS Seeker | 4 | 43.50% | 0.40% | 59.26% | Mill 4.75% | -1.65 pp | 0.63 | 0.03 | 0.02 | 5.96 | 1.36 | 0.18 | 0.09 |
| Buddy-Buddy Poffin | 2 | 43.39% | 0.40% | 58.97% | Mill 4.38% | -1.76 pp | 0.62 | 0.03 | 0.02 | 5.48 | 1.27 | 0.19 | 0.09 |
| Life Dew | 1 | 43.29% | 0.40% | 59.04% | Mill 4.25% | -1.86 pp | 0.64 | 0.03 | 0.03 | 5.89 | 1.35 | 0.17 | 0.09 |
| Arven | 1 | 43.26% | 0.40% | 59.03% | Mill 4.25% | -1.89 pp | 0.62 | 0.00 | 0.04 | 5.93 | 1.34 | 0.19 | 0.09 |
| Manaphy | 1 | 43.24% | 0.39% | 59.42% | Mill 3.00% | -1.91 pp | 0.65 | 0.03 | 0.03 | 6.68 | 1.42 | 0.19 | 0.09 |
| Lillie's Determination | 4 | 43.00% | 0.39% | 58.83% | Mill 3.00% | -2.15 pp | 0.60 | 0.03 | 0.03 | 5.65 | 1.29 | 0.19 | 0.10 |
| Cursed Shovel | 3 | 42.87% | 0.40% | 58.65% | Mill 4.62% | -2.29 pp | 0.64 | 0.03 | 0.03 | 5.89 | 1.34 | 0.20 | 0.10 |
| Sableye | 2 | 42.52% | 0.39% | 58.52% | Mill 4.88% | -2.63 pp | 0.56 | 0.02 | 0.02 | 4.39 | 0.93 | 0.23 | 0.12 |
| Team Rocket's Handiwork | 4 | 42.41% | 0.39% | 58.17% | Mill 3.75% | -2.74 pp | 0.64 | 0.03 | 0.03 | 5.94 | 1.36 | 0.21 | 0.11 |

Kept −Slumbering Forest for Energy Search at 45.96% (+0.81 pp against the previous count, 1.43 combined standard errors).

Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves +0.81 pp (1.43 combined standard errors, gap SE 0.57%). Against the previous count it moves +0.81 pp (1.43 combined standard errors, gap SE 0.57%).
Largest gains: Worlds 2026 Hedrick Dragapult +6.25 pp (contribution +0.32 pp), Celebi Mill +5.75 pp (contribution +0.31 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.50 pp (contribution +0.27 pp).
Largest losses: Kecleon -6.25 pp (contribution -0.43 pp), Mill -0.50 pp (contribution -0.07 pp), Carpet Set G (Clefairy / Ledian 60) -1.00 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.65 per game. It found Darkness Energy 0.00 → 0.65. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.26 → 2.39, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.06. Junk Hunt 5.00 → 5.93. Darkness attached to Sableye 1.23 → 1.36. Dig 0.18 → 0.20. Dig heads 0.09 → 0.10. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 41.84% → 43.10%.
End reasons, weighted: prizes 5.23% → 6.13%, empty 14.80% → 14.21%, foe_decked 44.08% → 44.78%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 5.23% → 6.13%, empty 14.80% → 14.21%, foe_decked 44.08% → 44.78%.

−Arven moves -1.89 pp against the list entering this step, -3.36 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.89 pp (-3.36 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.89 pp (-3.36 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +4.50 pp (contribution +0.24 pp), 二森林 +3.38 pp (contribution +0.19 pp), Doll +2.50 pp (contribution +0.18 pp).
Largest losses: Kecleon -10.50 pp (contribution -0.73 pp), Set M Standard 60 (Mew ex / Spiky Energy) -9.38 pp (contribution -0.53 pp), Mega Starmie -5.37 pp (contribution -0.47 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.62 per game. It found Darkness Energy 0.00 → 0.62. Arven took Energy Search 0.00 → 0.00. Petrel took Energy Search 0.00 → 0.04. VS Seeker 2.26 → 2.39, of which Arven 0.00 → 0.00 and Petrel 0.00 → 0.07. Junk Hunt 5.00 → 5.93. Darkness attached to Sableye 1.23 → 1.34. Dig 0.18 → 0.19. Dig heads 0.09 → 0.09. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 41.84% → 42.18%.
End reasons, weighted: prizes 5.23% → 6.61%, empty 14.80% → 16.09%, decked 19.13% → 18.63%, foe_decked 44.08% → 42.33%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.23% → 6.61%, empty 14.80% → 16.09%, decked 19.13% → 18.63%, foe_decked 44.08% → 42.33%.

−Buddy-Buddy Poffin moves -1.76 pp against the list entering this step, -3.12 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -1.76 pp (-3.12 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.76 pp (-3.12 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +2.12 pp (contribution +0.11 pp), Worlds 2026 Hedrick Dragapult +2.12 pp (contribution +0.11 pp), 二森林 +0.63 pp (contribution +0.03 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.45 pp), Kecleon -5.63 pp (contribution -0.39 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.25 pp (contribution -0.35 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.62 per game. It found Darkness Energy 0.00 → 0.62. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.26 → 2.30, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.04. Junk Hunt 5.00 → 5.48. Darkness attached to Sableye 1.23 → 1.27. Dig 0.18 → 0.19. Dig heads 0.09 → 0.09. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 41.84% → 41.58%.
End reasons, weighted: empty 14.80% → 17.07%, foe_decked 44.08% → 42.42%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.80% → 17.07%, foe_decked 44.08% → 42.42%.

−Cursed Shovel moves -2.29 pp against the list entering this step, -4.07 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -2.29 pp (-4.07 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.29 pp (-4.07 combined standard errors, gap SE 0.56%).
Largest gains: Mill +0.13 pp (contribution +0.02 pp), Worlds 2026 Hedrick Dragapult +0.25 pp (contribution +0.01 pp), Unlimited 60 (Ambipom Hand Fling) +0.37 pp (contribution +0.01 pp).
Largest losses: Kecleon -9.50 pp (contribution -0.66 pp), Set D Standard 60 (Charm Ogerpon) -5.75 pp (contribution -0.62 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.25 pp (contribution -0.35 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.64 per game. It found Darkness Energy 0.00 → 0.64. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.26 → 2.38, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.05. Junk Hunt 5.00 → 5.89. Darkness attached to Sableye 1.23 → 1.34. Dig 0.18 → 0.20. Dig heads 0.09 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 41.84% → 42.37%.
End reasons, weighted: foe_decked 44.08% → 41.84%, turn_prizes 13.35% → 14.56%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 44.08% → 41.84%, turn_prizes 13.35% → 14.56%.

−Level Ball moves -1.34 pp against the list entering this step, -2.38 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.34 pp (-2.38 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.34 pp (-2.38 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +5.25 pp (contribution +0.29 pp), Worlds 2026 Hedrick Dragapult +4.13 pp (contribution +0.21 pp), Celebi Mill +3.00 pp (contribution +0.16 pp).
Largest losses: Kecleon -8.25 pp (contribution -0.57 pp), Set D Standard 60 (Charm Ogerpon) -4.87 pp (contribution -0.52 pp), Carpet Set G (Clefairy / Ledian 60) -4.25 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.64 per game. It found Darkness Energy 0.00 → 0.64. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.26 → 2.37, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.05. Junk Hunt 5.00 → 5.78. Darkness attached to Sableye 1.23 → 1.31. Dig 0.18 → 0.21. Dig heads 0.09 → 0.11. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 41.84% → 42.11%.
End reasons, weighted: empty 14.80% → 16.21%, foe_decked 44.08% → 42.90%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.80% → 16.21%, foe_decked 44.08% → 42.90%.

−Life Dew moves -1.86 pp against the list entering this step, -3.30 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -1.86 pp (-3.30 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.86 pp (-3.30 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +1.50 pp (contribution +0.08 pp), Unlimited 60 (Ambipom Hand Fling) +2.37 pp (contribution +0.07 pp), Set S Standard 60 (Floragato hunter) +1.88 pp (contribution +0.06 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.37 pp (contribution -0.47 pp), Set M Standard 60 (Mew ex / Spiky Energy) -8.25 pp (contribution -0.47 pp), Kecleon -6.50 pp (contribution -0.45 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.64 per game. It found Darkness Energy 0.00 → 0.64. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.26 → 2.38, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.05. Junk Hunt 5.00 → 5.89. Darkness attached to Sableye 1.23 → 1.35. Dig 0.18 → 0.17. Dig heads 0.09 → 0.09. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 41.84% → 42.00%.
End reasons, weighted: prizes 5.23% → 7.95%, foe_decked 44.08% → 42.34%, turn_hp 3.06% → 2.01%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.23% → 7.95%, foe_decked 44.08% → 42.34%, turn_hp 3.06% → 2.01%.

−Lillie's Determination moves -2.15 pp against the list entering this step, -3.85 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -2.15 pp (-3.85 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.15 pp (-3.85 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +4.25 pp (contribution +0.23 pp), Doll +2.63 pp (contribution +0.19 pp), Unlimited 60 (Ambipom Hand Fling) +1.87 pp (contribution +0.06 pp).
Largest losses: Kecleon -11.25 pp (contribution -0.78 pp), Set D Standard 60 (Charm Ogerpon) -4.75 pp (contribution -0.51 pp), Mega Starmie -4.00 pp (contribution -0.35 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.60 per game. It found Darkness Energy 0.00 → 0.60. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.26 → 2.31, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.05. Junk Hunt 5.00 → 5.65. Darkness attached to Sableye 1.23 → 1.29. Dig 0.18 → 0.19. Dig heads 0.09 → 0.10. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 41.84% → 41.72%.
End reasons, weighted: empty 14.80% → 17.22%, foe_decked 44.08% → 41.86%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.80% → 17.22%, foe_decked 44.08% → 41.86%.

−Lillie's Poké Doll moves -1.44 pp against the list entering this step, -2.56 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.44 pp (-2.56 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.44 pp (-2.56 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +5.12 pp (contribution +0.27 pp), 二森林 +2.38 pp (contribution +0.13 pp), Unlimited 60 (Ambipom Hand Fling) +3.25 pp (contribution +0.10 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -6.87 pp (contribution -0.74 pp), Kecleon -5.25 pp (contribution -0.36 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.00 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.66 per game. It found Darkness Energy 0.00 → 0.66. Arven took Energy Search 0.00 → 0.04. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.26 → 2.39, of which Arven 0.00 → 0.07 and Petrel 0.00 → 0.05. Junk Hunt 5.00 → 6.22. Darkness attached to Sableye 1.23 → 1.36. Dig 0.18 → 0.17. Dig heads 0.09 → 0.08. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 41.84% → 42.89%.
End reasons, weighted: prizes 5.23% → 5.91%, empty 14.80% → 16.28%, foe_decked 44.08% → 42.77%, turn_prizes 13.35% → 12.85%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.23% → 5.91%, empty 14.80% → 16.28%, foe_decked 44.08% → 42.77%, turn_prizes 13.35% → 12.85%.

−Manaphy moves -1.91 pp against the list entering this step, -3.43 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -1.91 pp (-3.43 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.91 pp (-3.43 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +6.25 pp (contribution +0.34 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.25 pp (contribution +0.24 pp), Worlds 2026 Hedrick Dragapult +3.50 pp (contribution +0.18 pp).
Largest losses: Mega Starmie -23.75 pp (contribution -2.05 pp), Kecleon -5.50 pp (contribution -0.38 pp), Mill -1.50 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.65 per game. It found Darkness Energy 0.00 → 0.65. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.26 → 2.39, of which Arven 0.00 → 0.07 and Petrel 0.00 → 0.06. Junk Hunt 5.00 → 6.68. Darkness attached to Sableye 1.23 → 1.42. Dig 0.18 → 0.19. Dig heads 0.09 → 0.09. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 41.84% → 43.05%.
End reasons, weighted: empty 14.80% → 18.12%, foe_decked 44.08% → 42.57%, turn_prizes 13.35% → 12.43%, turn_hp 3.06% → 2.32%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.80% → 18.12%, foe_decked 44.08% → 42.57%, turn_prizes 13.35% → 12.43%, turn_hp 3.06% → 2.32%.

−Mime Jr. moves -0.99 pp against the list entering this step, -1.74 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -0.99 pp (-1.74 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.99 pp (-1.74 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +5.12 pp (contribution +0.27 pp), 二森林 +3.12 pp (contribution +0.17 pp), Set D Standard 60 (Charm Ogerpon) +1.38 pp (contribution +0.15 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -9.38 pp (contribution -0.53 pp), Kecleon -7.50 pp (contribution -0.52 pp), Carpet Set G (Clefairy / Ledian 60) -4.13 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.65 per game. It found Darkness Energy 0.00 → 0.65. Arven took Energy Search 0.00 → 0.04. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.26 → 2.40, of which Arven 0.00 → 0.08 and Petrel 0.00 → 0.05. Junk Hunt 5.00 → 6.04. Darkness attached to Sableye 1.23 → 1.41. Dig 0.18 → 0.22. Dig heads 0.09 → 0.11. Darkness attached to Nincada 0.08 → 0.10. Games with a Darkness Energy prized 41.84% → 42.55%.
End reasons, weighted: prizes 5.23% → 4.41%, empty 14.80% → 16.68%, foe_decked 44.08% → 42.97%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.23% → 4.41%, empty 14.80% → 16.68%, foe_decked 44.08% → 42.97%.

−Puzzle of Time moves -1.54 pp against the list entering this step, -2.74 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -1.54 pp (-2.74 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.54 pp (-2.74 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +2.00 pp (contribution +0.11 pp), Celebi Mill +1.62 pp (contribution +0.09 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.87 pp (contribution -0.52 pp), Kecleon -6.87 pp (contribution -0.48 pp), Carpet Set G (Clefairy / Ledian 60) -3.25 pp (contribution -0.17 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.63 per game. It found Darkness Energy 0.00 → 0.63. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.26 → 2.64, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.04. Junk Hunt 5.00 → 5.69. Darkness attached to Sableye 1.23 → 1.33. Dig 0.18 → 0.20. Dig heads 0.09 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 41.84% → 42.52%.
End reasons, weighted: prizes 5.23% → 5.98%, foe_decked 44.08% → 42.42%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.23% → 5.98%, foe_decked 44.08% → 42.42%.

−Robo Substitute Team Flare Gear moves -1.31 pp against the list entering this step, -2.33 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.31 pp (-2.33 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.31 pp (-2.33 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +3.88 pp (contribution +0.21 pp), Unlimited 60 (Ambipom Hand Fling) +4.12 pp (contribution +0.13 pp), Doll +1.00 pp (contribution +0.07 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.12 pp (contribution -0.44 pp), Set M Standard 60 (Mew ex / Spiky Energy) -7.50 pp (contribution -0.42 pp), Kecleon -4.63 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.65 per game. It found Darkness Energy 0.00 → 0.65. Arven took Energy Search 0.00 → 0.04. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.26 → 2.38, of which Arven 0.00 → 0.07 and Petrel 0.00 → 0.05. Junk Hunt 5.00 → 6.09. Darkness attached to Sableye 1.23 → 1.35. Dig 0.18 → 0.18. Dig heads 0.09 → 0.09. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 41.84% → 43.05%.
End reasons, weighted: prizes 5.23% → 6.02%, empty 14.80% → 16.37%, foe_decked 44.08% → 42.75%, turn_prizes 13.35% → 12.41%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.23% → 6.02%, empty 14.80% → 16.37%, foe_decked 44.08% → 42.75%, turn_prizes 13.35% → 12.41%.

−Sableye moves -2.63 pp against the list entering this step, -4.71 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -2.63 pp (-4.71 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.63 pp (-4.71 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +1.50 pp (contribution +0.08 pp), Mill +0.38 pp (contribution +0.05 pp), Unlimited 60 (Ambipom Hand Fling) +1.12 pp (contribution +0.03 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -8.62 pp (contribution -0.92 pp), Kecleon -7.62 pp (contribution -0.53 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.45 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.56 per game. It found Darkness Energy 0.00 → 0.56. Arven took Energy Search 0.00 → 0.02. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.26 → 2.17, of which Arven 0.00 → 0.04 and Petrel 0.00 → 0.03. Junk Hunt 5.00 → 4.39. Darkness attached to Sableye 1.23 → 0.93. Dig 0.18 → 0.23. Dig heads 0.09 → 0.12. Darkness attached to Nincada 0.08 → 0.10. Games with a Darkness Energy prized 41.84% → 42.43%.
End reasons, weighted: prizes 5.23% → 3.58%, empty 14.80% → 19.02%, foe_decked 44.08% → 41.36%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.23% → 3.58%, empty 14.80% → 19.02%, foe_decked 44.08% → 41.36%.

−Shedinja moves -0.91 pp against the list entering this step, -1.61 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless]: Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves -0.91 pp (-1.61 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.91 pp (-1.61 combined standard errors, gap SE 0.57%).
Largest gains: Worlds 2026 Hedrick Dragapult +5.50 pp (contribution +0.28 pp), Doll +1.87 pp (contribution +0.13 pp), Unlimited 60 (Ambipom Hand Fling) +4.12 pp (contribution +0.13 pp).
Largest losses: Kecleon -7.37 pp (contribution -0.51 pp), Mega Starmie -5.00 pp (contribution -0.43 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.87 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.65 per game. It found Darkness Energy 0.00 → 0.65. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.26 → 2.35, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.05. Junk Hunt 5.00 → 5.72. Darkness attached to Sableye 1.23 → 1.32. Dig 0.18 → 0.35. Dig heads 0.09 → 0.18. Darkness attached to Nincada 0.08 → 0.11. Games with a Darkness Energy prized 41.84% → 41.88%.
End reasons, weighted: prizes 5.23% → 7.05%, empty 14.80% → 14.22%, foe_decked 44.08% → 43.19%, turn_hp 3.06% → 2.46%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.23% → 7.05%, empty 14.80% → 14.22%, foe_decked 44.08% → 43.19%, turn_hp 3.06% → 2.46%.

−Team Rocket's Handiwork moves -2.74 pp against the list entering this step, -4.90 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -2.74 pp (-4.90 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.74 pp (-4.90 combined standard errors, gap SE 0.56%).
Largest gains: Worlds 2026 Hedrick Dragapult +1.62 pp (contribution +0.08 pp), 二森林 +1.00 pp (contribution +0.06 pp).
Largest losses: Kecleon -10.75 pp (contribution -0.74 pp), Set D Standard 60 (Charm Ogerpon) -5.88 pp (contribution -0.63 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.87 pp (contribution -0.41 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.64 per game. It found Darkness Energy 0.00 → 0.64. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.26 → 2.22, of which Arven 0.00 → 0.07 and Petrel 0.00 → 0.05. Junk Hunt 5.00 → 5.94. Darkness attached to Sableye 1.23 → 1.36. Dig 0.18 → 0.21. Dig heads 0.09 → 0.11. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 41.84% → 41.39%.
End reasons, weighted: prizes 5.23% → 6.00%, foe_decked 44.08% → 41.26%, turn_prizes 13.35% → 15.17%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.23% → 6.00%, foe_decked 44.08% → 41.26%, turn_prizes 13.35% → 15.17%.

−VS Seeker moves -1.65 pp against the list entering this step, -2.94 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -1.65 pp (-2.94 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.65 pp (-2.94 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +4.13 pp (contribution +0.23 pp), Celebi Mill +3.37 pp (contribution +0.18 pp), Worlds 2026 Hedrick Dragapult +3.00 pp (contribution +0.15 pp).
Largest losses: Kecleon -7.37 pp (contribution -0.51 pp), Set D Standard 60 (Charm Ogerpon) -4.62 pp (contribution -0.49 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.62 pp (contribution -0.49 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.63 per game. It found Darkness Energy 0.00 → 0.63. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.26 → 1.95, of which Arven 0.00 → 0.05 and Petrel 0.00 → 0.04. Junk Hunt 5.00 → 5.96. Darkness attached to Sableye 1.23 → 1.36. Dig 0.18 → 0.18. Dig heads 0.09 → 0.09. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 41.84% → 41.53%.
End reasons, weighted: prizes 5.23% → 5.95%, empty 14.80% → 15.30%, foe_decked 44.08% → 42.37%, turn_prizes 13.35% → 14.20%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.23% → 5.95%, empty 14.80% → 15.30%, foe_decked 44.08% → 42.37%, turn_prizes 13.35% → 14.20%.

## Step 2

List entering this step: weighted 45.96% ± 0.40%. Each row replaces one copy of that card with Energy Search.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Search | Arven | Petrel | Junk Hunt | On Sableye | Dig | Heads |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Snorlax Doll | 2 | 45.73% | 0.41% | 61.03% | Mill 5.12% | -0.23 pp | 1.16 | 0.04 | 0.03 | 6.50 | 1.43 | 0.20 | 0.10 |
| Field Blower | 1 | 45.63% | 0.41% | 60.90% | Mill 4.50% | -0.34 pp | 1.17 | 0.04 | 0.03 | 6.51 | 1.43 | 0.19 | 0.09 |
| Switch | 1 | 45.33% | 0.41% | 60.64% | Mill 5.25% | -0.63 pp | 1.18 | 0.04 | 0.03 | 6.12 | 1.43 | 0.23 | 0.11 |
| Slumbering Forest | 1 | 45.25% | 0.40% | 60.64% | Mill 3.88% | -0.72 pp | 1.17 | 0.04 | 0.03 | 6.47 | 1.43 | 0.21 | 0.10 |
| Igglybuff | 3 | 45.00% | 0.40% | 60.28% | Mill 3.50% | -0.96 pp | 1.16 | 0.04 | 0.03 | 6.48 | 1.43 | 0.19 | 0.09 |
| Darkness Energy | 5 | 44.99% | 0.40% | 60.43% | Mill 5.75% | -0.97 pp | 1.11 | 0.05 | 0.03 | 6.26 | 1.36 | 0.17 | 0.09 |
| Battle Cage | 3 | 44.98% | 0.40% | 60.28% | Mill 4.25% | -0.98 pp | 1.16 | 0.04 | 0.03 | 6.55 | 1.43 | 0.20 | 0.10 |
| Mime Jr. | 2 | 44.94% | 0.41% | 60.10% | Mill 4.25% | -1.02 pp | 1.17 | 0.04 | 0.03 | 6.61 | 1.47 | 0.26 | 0.13 |
| Level Ball | 2 | 44.86% | 0.41% | 60.17% | Mill 4.62% | -1.11 pp | 1.16 | 0.04 | 0.03 | 6.29 | 1.38 | 0.23 | 0.11 |
| Team Rocket's Petrel | 1 | 44.73% | 0.41% | 60.09% | Mill 5.62% | -1.24 pp | 1.13 | 0.04 | 0.00 | 6.39 | 1.40 | 0.21 | 0.10 |
| Arven | 1 | 44.33% | 0.41% | 59.58% | Mill 4.88% | -1.63 pp | 1.15 | 0.00 | 0.04 | 6.42 | 1.41 | 0.20 | 0.10 |
| Shedinja | 1 | 44.25% | 0.40% | 59.66% | Mill 3.75% | -1.71 pp | 1.17 | 0.04 | 0.03 | 6.23 | 1.41 | 0.35 | 0.18 |
| Rescue Carrier | 2 | 44.19% | 0.40% | 59.87% | Mill 4.38% | -1.77 pp | 1.15 | 0.03 | 0.03 | 6.24 | 1.32 | 0.19 | 0.10 |
| Nincada | 1 | 44.13% | 0.40% | 59.67% | Mill 4.50% | -1.83 pp | 1.17 | 0.04 | 0.03 | 6.67 | 1.47 | 0.01 | 0.01 |
| Manaphy | 1 | 44.06% | 0.40% | 59.94% | Mill 4.88% | -1.90 pp | 1.18 | 0.04 | 0.03 | 7.31 | 1.50 | 0.21 | 0.10 |
| Life Dew | 1 | 43.84% | 0.40% | 59.35% | Mill 5.62% | -2.12 pp | 1.16 | 0.04 | 0.03 | 6.39 | 1.40 | 0.19 | 0.09 |
| Robo Substitute Team Flare Gear | 4 | 43.78% | 0.39% | 59.70% | Mill 3.00% | -2.19 pp | 1.16 | 0.04 | 0.03 | 6.68 | 1.44 | 0.19 | 0.09 |
| Buddy-Buddy Poffin | 2 | 43.66% | 0.40% | 59.35% | Mill 5.00% | -2.30 pp | 1.14 | 0.03 | 0.02 | 5.94 | 1.33 | 0.22 | 0.10 |
| Lillie's Poké Doll | 4 | 43.57% | 0.39% | 59.51% | Mill 4.12% | -2.40 pp | 1.16 | 0.04 | 0.03 | 6.54 | 1.40 | 0.20 | 0.10 |
| VS Seeker | 4 | 43.36% | 0.40% | 59.10% | Mill 3.62% | -2.60 pp | 1.16 | 0.03 | 0.03 | 6.41 | 1.42 | 0.21 | 0.10 |
| Puzzle of Time | 4 | 43.34% | 0.40% | 58.99% | Mill 4.25% | -2.62 pp | 1.17 | 0.04 | 0.03 | 6.20 | 1.41 | 0.23 | 0.11 |
| Cursed Shovel | 3 | 43.31% | 0.39% | 59.28% | Mill 3.50% | -2.65 pp | 1.17 | 0.04 | 0.03 | 6.34 | 1.43 | 0.21 | 0.11 |
| Lillie's Determination | 4 | 43.19% | 0.40% | 58.80% | Mill 3.00% | -2.77 pp | 1.12 | 0.04 | 0.03 | 6.22 | 1.37 | 0.21 | 0.10 |
| Team Rocket's Handiwork | 4 | 42.87% | 0.40% | 58.44% | Mill 4.75% | -3.09 pp | 1.19 | 0.04 | 0.03 | 6.43 | 1.44 | 0.21 | 0.10 |
| Sableye | 2 | 42.41% | 0.39% | 58.49% | Mill 4.62% | -3.55 pp | 1.04 | 0.02 | 0.02 | 4.60 | 0.94 | 0.26 | 0.12 |

Kept −Snorlax Doll for Energy Search at 45.73% (-0.23 pp against the previous count, -0.41 combined standard errors).

Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +0.58 pp (1.02 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.23 pp (-0.41 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.37 pp (contribution +0.25 pp), Mill +1.12 pp (contribution +0.15 pp), Unlimited 60 (Ambipom Hand Fling) +3.50 pp (contribution +0.11 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.25 pp (contribution -0.35 pp), Worlds 2026 Hedrick Dragapult -4.88 pp (contribution -0.25 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.12 pp (contribution -0.18 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.46, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 6.50. Darkness attached to Sableye 1.36 → 1.43. Dig 0.20 → 0.20. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 43.10% → 42.95%.
End reasons, weighted: empty 14.21% → 15.66%, turn_prizes 12.93% → 12.00%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved up against the start, and it did not move by a combined standard error against the previous count. The end reasons that moved are: empty 14.21% → 15.66%, turn_prizes 12.93% → 12.00%.

−Arven moves -1.63 pp against the list entering this step, -2.88 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.82 pp (-1.44 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.63 pp (-2.88 combined standard errors, gap SE 0.57%).
Largest gains: Mill +0.88 pp (contribution +0.12 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.75 pp (contribution +0.08 pp), Unlimited 60 (Ambipom Hand Fling) +0.12 pp (contribution +0.00 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -9.38 pp (contribution -0.53 pp), Worlds 2026 Hedrick Dragapult -6.00 pp (contribution -0.31 pp), Set D Standard 60 (Charm Ogerpon) -2.25 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.15 per game. It found Darkness Energy 0.65 → 1.15. Arven took Energy Search 0.03 → 0.00. Petrel took Energy Search 0.03 → 0.04. VS Seeker 2.39 → 2.47, of which Arven 0.06 → 0.00 and Petrel 0.06 → 0.08. Junk Hunt 5.93 → 6.42. Darkness attached to Sableye 1.36 → 1.41. Dig 0.20 → 0.20. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.00%.
End reasons, weighted: prizes 6.13% → 6.73%, empty 14.21% → 15.31%, foe_decked 44.78% → 43.45%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.13% → 6.73%, empty 14.21% → 15.31%, foe_decked 44.78% → 43.45%.

−Battle Cage moves -0.98 pp against the list entering this step, -1.73 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves -0.17 pp (-0.30 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.98 pp (-1.73 combined standard errors, gap SE 0.57%).
Largest gains: 二森林 +2.88 pp (contribution +0.16 pp), Kecleon +1.87 pp (contribution +0.13 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.50 pp (contribution +0.05 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -6.50 pp (contribution -0.33 pp), Carpet Set G (Clefairy / Ledian 60) -3.75 pp (contribution -0.20 pp), Doll -2.75 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.48, of which Arven 0.06 → 0.07 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 6.55. Darkness attached to Sableye 1.36 → 1.43. Dig 0.20 → 0.20. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.78%.
End reasons, weighted: empty 14.21% → 14.85%, foe_decked 44.78% → 43.89%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 14.21% → 14.85%, foe_decked 44.78% → 43.89%.

−Buddy-Buddy Poffin moves -2.30 pp against the list entering this step, -4.09 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -1.49 pp (-2.64 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.30 pp (-4.09 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.00 pp (contribution +0.13 pp), Unlimited 60 (Ambipom Hand Fling) +1.12 pp (contribution +0.03 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -5.13 pp (contribution -0.55 pp), Worlds 2026 Hedrick Dragapult -8.38 pp (contribution -0.43 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.63 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.14 per game. It found Darkness Energy 0.65 → 1.14. Arven took Energy Search 0.03 → 0.03. Petrel took Energy Search 0.03 → 0.02. VS Seeker 2.39 → 2.36, of which Arven 0.06 → 0.07 and Petrel 0.06 → 0.05. Junk Hunt 5.93 → 5.94. Darkness attached to Sableye 1.36 → 1.33. Dig 0.20 → 0.22. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.04%.
End reasons, weighted: prizes 6.13% → 5.23%, empty 14.21% → 17.01%, foe_decked 44.78% → 42.55%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.13% → 5.23%, empty 14.21% → 17.01%, foe_decked 44.78% → 42.55%.

−Cursed Shovel moves -2.65 pp against the list entering this step, -4.75 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -1.84 pp (-3.29 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.65 pp (-4.75 combined standard errors, gap SE 0.56%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +2.50 pp (contribution +0.08 pp), Kecleon +0.25 pp (contribution +0.02 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -7.38 pp (contribution -0.79 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.75 pp (contribution -0.40 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.13 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.17 per game. It found Darkness Energy 0.65 → 1.17. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.44, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 6.34. Darkness attached to Sableye 1.36 → 1.43. Dig 0.20 → 0.21. Dig heads 0.10 → 0.11. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.38%.
End reasons, weighted: empty 14.21% → 14.88%, foe_decked 44.78% → 42.45%, turn_prizes 12.93% → 13.99%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.21% → 14.88%, foe_decked 44.78% → 42.45%, turn_prizes 12.93% → 13.99%.

−Darkness Energy moves -0.97 pp against the list entering this step, -1.72 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves -0.16 pp (-0.29 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.97 pp (-1.72 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.75 pp (contribution +0.23 pp), Kecleon +1.75 pp (contribution +0.12 pp), Mega Starmie +1.12 pp (contribution +0.10 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.50 pp (contribution -0.48 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.88 pp (contribution -0.31 pp), Doll -3.00 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.11 per game. It found Darkness Energy 0.65 → 1.11. Arven took Energy Search 0.03 → 0.05. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.44, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.07. Junk Hunt 5.93 → 6.26. Darkness attached to Sableye 1.36 → 1.36. Dig 0.20 → 0.17. Dig heads 0.10 → 0.09. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 43.10% → 36.19%.
End reasons, weighted: empty 14.21% → 14.89%, foe_decked 44.78% → 44.08%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 14.21% → 14.89%, foe_decked 44.78% → 44.08%.

−Igglybuff moves -0.96 pp against the list entering this step, -1.71 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves -0.15 pp (-0.27 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.96 pp (-1.71 combined standard errors, gap SE 0.57%).
Largest gains: Kecleon +2.62 pp (contribution +0.18 pp), 二森林 +3.12 pp (contribution +0.17 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.12 pp (contribution +0.12 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.75 pp (contribution -0.38 pp), Set D Standard 60 (Charm Ogerpon) -2.13 pp (contribution -0.23 pp), Celebi Mill -3.88 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.42, of which Arven 0.06 → 0.07 and Petrel 0.06 → 0.05. Junk Hunt 5.93 → 6.48. Darkness attached to Sableye 1.36 → 1.43. Dig 0.20 → 0.19. Dig heads 0.10 → 0.09. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.15%.
End reasons, weighted: empty 14.21% → 15.77%, foe_decked 44.78% → 44.06%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 14.21% → 15.77%, foe_decked 44.78% → 44.06%.

−Level Ball moves -1.11 pp against the list entering this step, -1.95 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.30 pp (-0.52 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.11 pp (-1.95 combined standard errors, gap SE 0.57%).
Largest gains: Kecleon +1.87 pp (contribution +0.13 pp), Set S Standard 60 (Floragato hunter) +2.75 pp (contribution +0.09 pp), Mill +0.62 pp (contribution +0.08 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -8.75 pp (contribution -0.49 pp), Worlds 2026 Hedrick Dragapult -5.63 pp (contribution -0.29 pp), Set D Standard 60 (Charm Ogerpon) -1.88 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.42, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.05. Junk Hunt 5.93 → 6.29. Darkness attached to Sableye 1.36 → 1.38. Dig 0.20 → 0.23. Dig heads 0.10 → 0.11. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 43.37%.
End reasons, weighted: empty 14.21% → 15.64%, foe_decked 44.78% → 43.87%, turn_prizes 12.93% → 12.41%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 14.21% → 15.64%, foe_decked 44.78% → 43.87%, turn_prizes 12.93% → 12.41%.

−Life Dew moves -2.12 pp against the list entering this step, -3.75 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -1.31 pp (-2.31 combined standard errors, gap SE 0.57%). Against the previous count it moves -2.12 pp (-3.75 combined standard errors, gap SE 0.57%).
Largest gains: Mill +1.62 pp (contribution +0.22 pp), Unlimited 60 (Ambipom Hand Fling) +2.12 pp (contribution +0.07 pp), 二森林 +1.12 pp (contribution +0.06 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -11.75 pp (contribution -0.66 pp), Set D Standard 60 (Charm Ogerpon) -3.75 pp (contribution -0.40 pp), Mega Starmie -3.75 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.43, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.05. Junk Hunt 5.93 → 6.39. Darkness attached to Sableye 1.36 → 1.40. Dig 0.20 → 0.19. Dig heads 0.10 → 0.09. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.08%.
End reasons, weighted: prizes 6.13% → 8.32%, empty 14.21% → 14.71%, foe_decked 44.78% → 42.88%, turn_hp 2.71% → 2.04%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.13% → 8.32%, empty 14.21% → 14.71%, foe_decked 44.78% → 42.88%, turn_hp 2.71% → 2.04%.

−Lillie's Determination moves -2.77 pp against the list entering this step, -4.93 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -1.96 pp (-3.48 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.77 pp (-4.93 combined standard errors, gap SE 0.56%).
Largest gains: Doll +2.00 pp (contribution +0.14 pp), 二森林 +0.62 pp (contribution +0.03 pp), Unlimited 60 (Ambipom Hand Fling) +0.12 pp (contribution +0.00 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -12.25 pp (contribution -0.69 pp), Mega Starmie -4.75 pp (contribution -0.41 pp), Worlds 2026 Hedrick Dragapult -8.00 pp (contribution -0.41 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.12 per game. It found Darkness Energy 0.65 → 1.12. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.40, of which Arven 0.06 → 0.07 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 6.22. Darkness attached to Sableye 1.36 → 1.37. Dig 0.20 → 0.21. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 41.36%.
End reasons, weighted: empty 14.21% → 17.36%, foe_decked 44.78% → 42.23%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.21% → 17.36%, foe_decked 44.78% → 42.23%.

−Lillie's Poké Doll moves -2.40 pp against the list entering this step, -4.29 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.59 pp (-2.83 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.40 pp (-4.29 combined standard errors, gap SE 0.56%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +2.12 pp (contribution +0.07 pp), Mill +0.13 pp (contribution +0.02 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -8.25 pp (contribution -0.88 pp), Set M Standard 60 (Mew ex / Spiky Energy) -7.87 pp (contribution -0.44 pp), Mega Starmie -5.13 pp (contribution -0.44 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.44, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 6.54. Darkness attached to Sableye 1.36 → 1.40. Dig 0.20 → 0.20. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 41.60%.
End reasons, weighted: empty 14.21% → 17.26%, foe_decked 44.78% → 42.65%, turn_prizes 12.93% → 11.76%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.21% → 17.26%, foe_decked 44.78% → 42.65%, turn_prizes 12.93% → 11.76%.

−Manaphy moves -1.90 pp against the list entering this step, -3.39 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -1.09 pp (-1.94 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.90 pp (-3.39 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.50 pp (contribution +0.27 pp), Doll +3.38 pp (contribution +0.24 pp), Unlimited 60 (Ambipom Hand Fling) +6.00 pp (contribution +0.19 pp).
Largest losses: Mega Starmie -21.50 pp (contribution -1.86 pp), Set M Standard 60 (Mew ex / Spiky Energy) -7.37 pp (contribution -0.42 pp), Worlds 2026 Hedrick Dragapult -4.25 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.18 per game. It found Darkness Energy 0.65 → 1.18. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.49, of which Arven 0.06 → 0.09 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 7.31. Darkness attached to Sableye 1.36 → 1.50. Dig 0.20 → 0.21. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.10. Games with a Darkness Energy prized 43.10% → 42.37%.
End reasons, weighted: prizes 6.13% → 5.50%, empty 14.21% → 18.01%, foe_decked 44.78% → 43.28%, turn_prizes 12.93% → 12.05%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.13% → 5.50%, empty 14.21% → 18.01%, foe_decked 44.78% → 43.28%, turn_prizes 12.93% → 12.05%.

−Mime Jr. moves -1.02 pp against the list entering this step, -1.80 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -0.21 pp (-0.38 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.02 pp (-1.80 combined standard errors, gap SE 0.57%).
Largest gains: 二森林 +1.38 pp (contribution +0.08 pp), Mega Starmie +0.87 pp (contribution +0.08 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.37 pp (contribution -0.30 pp), Carpet Set G (Clefairy / Ledian 60) -5.38 pp (contribution -0.29 pp), Worlds 2026 Hedrick Dragapult -4.00 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.17 per game. It found Darkness Energy 0.65 → 1.17. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.46, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 6.61. Darkness attached to Sableye 1.36 → 1.47. Dig 0.20 → 0.26. Dig heads 0.10 → 0.13. Darkness attached to Nincada 0.08 → 0.11. Games with a Darkness Energy prized 43.10% → 42.65%.
End reasons, weighted: prizes 6.13% → 4.68%, empty 14.21% → 16.29%, foe_decked 44.78% → 43.77%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 6.13% → 4.68%, empty 14.21% → 16.29%, foe_decked 44.78% → 43.77%.

−Nincada moves -1.83 pp against the list entering this step, -3.24 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Nincada: Dig [Colorless] 10: Flip a coin. If heads, prevent all effects of attacks, including damage, done to this Pokémon during your opponent's next turn.
Against the start the weighted rate moves -1.02 pp (-1.80 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.83 pp (-3.24 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +1.25 pp (contribution +0.07 pp), Mill +0.50 pp (contribution +0.07 pp), Unlimited 60 (Ambipom Hand Fling) +1.88 pp (contribution +0.06 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -9.38 pp (contribution -0.53 pp), Set D Standard 60 (Charm Ogerpon) -4.00 pp (contribution -0.43 pp), Worlds 2026 Hedrick Dragapult -5.63 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.17 per game. It found Darkness Energy 0.65 → 1.17. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.47, of which Arven 0.06 → 0.07 and Petrel 0.06 → 0.05. Junk Hunt 5.93 → 6.67. Darkness attached to Sableye 1.36 → 1.47. Dig 0.20 → 0.01. Dig heads 0.10 → 0.01. Darkness attached to Nincada 0.08 → 0.01. Games with a Darkness Energy prized 43.10% → 42.95%.
End reasons, weighted: prizes 6.13% → 7.45%, empty 14.21% → 14.87%, foe_decked 44.78% → 43.50%, turn_hp 2.71% → 2.09%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.13% → 7.45%, empty 14.21% → 14.87%, foe_decked 44.78% → 43.50%, turn_hp 2.71% → 2.09%.

−Puzzle of Time moves -2.62 pp against the list entering this step, -4.66 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -1.81 pp (-3.21 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.62 pp (-4.66 combined standard errors, gap SE 0.56%).
Largest gains: Mill +0.25 pp (contribution +0.03 pp), Mega Starmie +0.25 pp (contribution +0.02 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -5.63 pp (contribution -0.60 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.88 pp (contribution -0.41 pp), Worlds 2026 Hedrick Dragapult -7.87 pp (contribution -0.40 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.17 per game. It found Darkness Energy 0.65 → 1.17. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.73, of which Arven 0.06 → 0.07 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 6.20. Darkness attached to Sableye 1.36 → 1.41. Dig 0.20 → 0.23. Dig heads 0.10 → 0.11. Darkness attached to Nincada 0.08 → 0.10. Games with a Darkness Energy prized 43.10% → 42.47%.
End reasons, weighted: empty 14.21% → 15.22%, foe_decked 44.78% → 42.38%, turn_prizes 12.93% → 13.61%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.21% → 15.22%, foe_decked 44.78% → 42.38%, turn_prizes 12.93% → 13.61%.

−Rescue Carrier moves -1.77 pp against the list entering this step, -3.15 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -0.96 pp (-1.71 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.77 pp (-3.15 combined standard errors, gap SE 0.56%).
Largest gains: Kecleon +3.38 pp (contribution +0.23 pp), Mega Starmie +2.25 pp (contribution +0.19 pp), Mill +0.37 pp (contribution +0.05 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -6.25 pp (contribution -0.67 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.50 pp (contribution -0.37 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.87 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.15 per game. It found Darkness Energy 0.65 → 1.15. Arven took Energy Search 0.03 → 0.03. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.42, of which Arven 0.06 → 0.06 and Petrel 0.06 → 0.05. Junk Hunt 5.93 → 6.24. Darkness attached to Sableye 1.36 → 1.32. Dig 0.20 → 0.19. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.92%.
End reasons, weighted: prizes 6.13% → 4.47%, empty 14.21% → 17.25%, foe_decked 44.78% → 43.10%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.13% → 4.47%, empty 14.21% → 17.25%, foe_decked 44.78% → 43.10%.

−Robo Substitute Team Flare Gear moves -2.19 pp against the list entering this step, -3.93 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.38 pp (-2.47 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.19 pp (-3.93 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +2.37 pp (contribution +0.13 pp), Kecleon +0.12 pp (contribution +0.01 pp), Set S Standard 60 (Floragato hunter) +0.25 pp (contribution +0.01 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -8.13 pp (contribution -0.87 pp), Set M Standard 60 (Mew ex / Spiky Energy) -9.62 pp (contribution -0.54 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.62 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.44, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.05. Junk Hunt 5.93 → 6.68. Darkness attached to Sableye 1.36 → 1.44. Dig 0.20 → 0.19. Dig heads 0.10 → 0.09. Darkness attached to Nincada 0.08 → 0.08. Games with a Darkness Energy prized 43.10% → 42.51%.
End reasons, weighted: empty 14.21% → 16.65%, foe_decked 44.78% → 42.68%, turn_prizes 12.93% → 12.16%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.21% → 16.65%, foe_decked 44.78% → 42.68%, turn_prizes 12.93% → 12.16%.

−Sableye moves -3.55 pp against the list entering this step, -6.37 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -2.74 pp (-4.91 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.55 pp (-6.37 combined standard errors, gap SE 0.56%).
Largest gains: Kecleon +1.37 pp (contribution +0.10 pp), Mill +0.62 pp (contribution +0.08 pp), Set S Standard 60 (Floragato hunter) +0.12 pp (contribution +0.00 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -8.13 pp (contribution -0.87 pp), Doll -9.00 pp (contribution -0.64 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.63 pp (contribution -0.60 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.04 per game. It found Darkness Energy 0.65 → 1.04. Arven took Energy Search 0.03 → 0.02. Petrel took Energy Search 0.03 → 0.02. VS Seeker 2.39 → 2.15, of which Arven 0.06 → 0.04 and Petrel 0.06 → 0.03. Junk Hunt 5.93 → 4.60. Darkness attached to Sableye 1.36 → 0.94. Dig 0.20 → 0.26. Dig heads 0.10 → 0.12. Darkness attached to Nincada 0.08 → 0.11. Games with a Darkness Energy prized 43.10% → 41.82%.
End reasons, weighted: prizes 6.13% → 4.21%, empty 14.21% → 18.81%, decked 18.87% → 19.96%, foe_decked 44.78% → 41.49%, turn_prizes 12.93% → 12.26%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.13% → 4.21%, empty 14.21% → 18.81%, decked 18.87% → 19.96%, foe_decked 44.78% → 41.49%, turn_prizes 12.93% → 12.26%.

−Shedinja moves -1.71 pp against the list entering this step, -3.03 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless]: Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves -0.90 pp (-1.60 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.71 pp (-3.03 combined standard errors, gap SE 0.57%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +1.00 pp (contribution +0.03 pp).
Largest losses: Celebi Mill -6.75 pp (contribution -0.36 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.37 pp (contribution -0.36 pp), Worlds 2026 Hedrick Dragapult -6.63 pp (contribution -0.34 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.17 per game. It found Darkness Energy 0.65 → 1.17. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.41, of which Arven 0.06 → 0.07 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 6.23. Darkness attached to Sableye 1.36 → 1.41. Dig 0.20 → 0.35. Dig heads 0.10 → 0.18. Darkness attached to Nincada 0.08 → 0.11. Games with a Darkness Energy prized 43.10% → 43.20%.
End reasons, weighted: prizes 6.13% → 7.45%, decked 18.87% → 19.57%, foe_decked 44.78% → 43.05%, turn_hp 2.71% → 2.16%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 6.13% → 7.45%, decked 18.87% → 19.57%, foe_decked 44.78% → 43.05%, turn_hp 2.71% → 2.16%.

−Slumbering Forest moves -0.72 pp against the list entering this step, -1.27 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves +0.09 pp (0.16 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.72 pp (-1.27 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +2.00 pp (contribution +0.17 pp), 二森林 +1.50 pp (contribution +0.08 pp), Kecleon +0.62 pp (contribution +0.04 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -2.75 pp (contribution -0.29 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.37 pp (contribution -0.25 pp), Worlds 2026 Hedrick Dragapult -3.12 pp (contribution -0.16 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.17 per game. It found Darkness Energy 0.65 → 1.17. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.49, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 6.47. Darkness attached to Sableye 1.36 → 1.43. Dig 0.20 → 0.21. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.79%.
End reasons, weighted: empty 14.21% → 14.84%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 14.21% → 14.84%.

−Switch moves -0.63 pp against the list entering this step, -1.11 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves +0.18 pp (0.32 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.63 pp (-1.11 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.87 pp (contribution +0.20 pp), Kecleon +2.75 pp (contribution +0.19 pp), Mill +1.25 pp (contribution +0.17 pp).
Largest losses: Doll -4.38 pp (contribution -0.31 pp), Set D Standard 60 (Charm Ogerpon) -2.88 pp (contribution -0.31 pp), 二森林 -3.87 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.18 per game. It found Darkness Energy 0.65 → 1.18. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.42, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.05. Junk Hunt 5.93 → 6.12. Darkness attached to Sableye 1.36 → 1.43. Dig 0.20 → 0.23. Dig heads 0.10 → 0.11. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.92%.
End reasons, weighted: empty 14.21% → 14.92%, decked 18.87% → 19.38%, foe_decked 44.78% → 44.18%, turn_prizes 12.93% → 12.41%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 14.21% → 14.92%, decked 18.87% → 19.38%, foe_decked 44.78% → 44.18%, turn_prizes 12.93% → 12.41%.

−Team Rocket's Handiwork moves -3.09 pp against the list entering this step, -5.50 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -2.28 pp (-4.05 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.09 pp (-5.50 combined standard errors, gap SE 0.56%).
Largest gains: Mill +0.75 pp (contribution +0.10 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -5.88 pp (contribution -0.63 pp), Doll -5.37 pp (contribution -0.39 pp), Celebi Mill -5.75 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.19 per game. It found Darkness Energy 0.65 → 1.19. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.30, of which Arven 0.06 → 0.07 and Petrel 0.06 → 0.06. Junk Hunt 5.93 → 6.43. Darkness attached to Sableye 1.36 → 1.44. Dig 0.20 → 0.21. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 43.08%.
End reasons, weighted: decked 18.87% → 19.37%, foe_decked 44.78% → 41.67%, turn_prizes 12.93% → 14.55%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: decked 18.87% → 19.37%, foe_decked 44.78% → 41.67%, turn_prizes 12.93% → 14.55%.

−Team Rocket's Petrel moves -1.24 pp against the list entering this step, -2.18 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.43 pp (-0.75 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.24 pp (-2.18 combined standard errors, gap SE 0.57%).
Largest gains: Mill +1.62 pp (contribution +0.22 pp), Kecleon +1.62 pp (contribution +0.11 pp), Doll +1.25 pp (contribution +0.09 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -9.00 pp (contribution -0.51 pp), Set D Standard 60 (Charm Ogerpon) -2.75 pp (contribution -0.29 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.50 pp (contribution -0.27 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.13 per game. It found Darkness Energy 0.65 → 1.13. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.03 → 0.00. VS Seeker 2.39 → 2.45, of which Arven 0.06 → 0.08 and Petrel 0.06 → 0.00. Junk Hunt 5.93 → 6.39. Darkness attached to Sableye 1.36 → 1.40. Dig 0.20 → 0.21. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.42%.
End reasons, weighted: empty 14.21% → 15.97%, foe_decked 44.78% → 43.64%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 14.21% → 15.97%, foe_decked 44.78% → 43.64%.

−VS Seeker moves -2.60 pp against the list entering this step, -4.64 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -1.79 pp (-3.19 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.60 pp (-4.64 combined standard errors, gap SE 0.56%).
Largest gains: Kecleon +2.00 pp (contribution +0.14 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.38 pp (contribution -0.57 pp), Doll -6.25 pp (contribution -0.45 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.13 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.03. Petrel took Energy Search 0.03 → 0.03. VS Seeker 2.39 → 2.02, of which Arven 0.06 → 0.06 and Petrel 0.06 → 0.04. Junk Hunt 5.93 → 6.41. Darkness attached to Sableye 1.36 → 1.42. Dig 0.20 → 0.21. Dig heads 0.10 → 0.10. Darkness attached to Nincada 0.08 → 0.09. Games with a Darkness Energy prized 43.10% → 42.73%.
End reasons, weighted: decked 18.87% → 19.76%, foe_decked 44.78% → 42.44%, turn_prizes 12.93% → 13.78%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: decked 18.87% → 19.76%, foe_decked 44.78% → 42.44%, turn_prizes 12.93% → 13.78%.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Mill | 16/400 | 16/400 | 4.00% | -0.50 pp | 13.35% |
| Set D Standard 60 (Charm Ogerpon) | 92/400 | 94/400 | 23.25% | -0.25 pp | 10.70% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 102/400 | 106/400 | 26.00% | +2.50 pp | 10.70% |
| Mega Starmie | 154/400 | 154/400 | 38.50% | +0.38 pp | 8.65% |
| Doll | 207/400 | 181/400 | 48.50% | -0.25 pp | 7.17% |
| Kecleon | 178/400 | 176/400 | 44.25% | -6.25 pp | 6.92% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 251/400 | 241/400 | 61.50% | +1.88 pp | 5.65% |
| 二森林 | 254/400 | 263/400 | 64.62% | +4.00 pp | 5.51% |
| Celebi Mill | 271/400 | 269/400 | 67.50% | +5.75 pp | 5.35% |
| Carpet Set G (Clefairy / Ledian 60) | 242/400 | 244/400 | 60.75% | -1.00 pp | 5.35% |
| Worlds 2026 Hedrick Dragapult | 276/400 | 281/400 | 69.62% | +6.25 pp | 5.12% |
| Set S Standard 60 (Floragato hunter) | 326/400 | 306/400 | 79.00% | +2.88 pp | 3.34% |
| Unlimited 60 (Ambipom Hand Fling) | 322/400 | 316/400 | 79.75% | +1.87 pp | 3.09% |
| Set C Standard 60 (Clefairy / Mewtwo) | 317/400 | 310/400 | 78.38% | 0.00 pp | 3.02% |
| Set T Standard 60 (Dragapult ex) | 335/400 | 344/400 | 84.88% | 0.00 pp | 2.12% |
| Chris Brewer Lucario Hariyama | 343/400 | 361/400 | 88.00% | 0.00 pp | 1.68% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 358/400 | 358/400 | 89.50% | 0.00 pp | 1.47% |
| Iron Thorns | 379/400 | 374/400 | 94.12% | 0.00 pp | 0.82% |
