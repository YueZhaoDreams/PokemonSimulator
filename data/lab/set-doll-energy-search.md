# Doll Energy Search, up to two

The start is the locked `SET_DOLL_NAMES`. Cleffa, Smoochum, and Crushing Hammer are already gone. Darkness Energy is five. Energy Search is zero.

Each step removes one copy and appends one Energy Search. Every other name still in the list is tried as that cut. The printed sentence searches the deck for a Basic Energy card, reveals it, puts it into the hand, and shuffles. On this list the only Basic Energy is Darkness Energy, which pays Sableye's Junk Hunt. When that attack is unpaid and the Darkness Energy is still in the deck, Arven's Item and Petrel take Energy Search, and VS Seeker takes Arven or Petrel from the discard ahead of Handiwork. The search records counts 1 and 2.

The script records the sample. It does not assign `SET_DOLL_NAMES` and it does not change the lock.

- **Seed**: `20261208`
- **Games per seat**: 400
- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.
- **Weights**: frozen from this five-Darkness start, before any Energy Search. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.
- **0-copy field**: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- **Active set** (91.06% of the weight): mill, d60, h, starmie, kecleon, doll, m60, g, two-forest, celebi, t-meta, g30, c60
- **Parked**: s60, t60, l60, t-unl, thorns
- **Archived, no row**: a, b, c, d, e, f, s
- **Archived, not a list**: spare (Spare Cards, 4 cards)
- **Not 60 cards, no row**: t (30)
- **Elapsed**: 27024.2s
- **Complete**: True

Parked foes keep the locked list's win rate below. They are not replayed.

| Foe | Weight | Win rate | Seat A | Seat B |
| :--- | ---: | ---: | ---: | ---: |
| Set S Standard 60 (Floragato hunter) | 2.58% | 81.38% | 317/400 | 334/400 |
| Set T Standard 60 (Dragapult ex) | 2.49% | 82.00% | 329/400 | 327/400 |
| Chris Brewer Lucario Hariyama | 1.47% | 89.38% | 354/400 | 361/400 |
| Unlimited Dragapult (Pidgeot / Rotom V) | 1.35% | 90.25% | 363/400 | 359/400 |
| Iron Thorns | 1.04% | 92.50% | 375/400 | 365/400 |

## Start weights

| Foe | Win rate | Weight |
| :--- | ---: | ---: |
| Mill | 3.25% | 13.41% |
| Set D Standard 60 (Charm Ogerpon) | 19.62% | 11.14% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 23.75% | 10.57% |
| Mega Starmie | 37.25% | 8.70% |
| Kecleon | 46.88% | 7.36% |
| Doll | 48.12% | 7.19% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 59.38% | 5.63% |
| Carpet Set G (Clefairy / Ledian 60) | 61.00% | 5.40% |
| 二森林 | 61.62% | 5.32% |
| Celebi Mill | 62.25% | 5.23% |
| Worlds 2026 Hedrick Dragapult | 65.38% | 4.80% |
| Unlimited 60 (Ambipom Hand Fling) | 75.38% | 3.41% |
| Set C Standard 60 (Clefairy / Mewtwo) | 79.00% | 2.91% |
| Set S Standard 60 (Floragato hunter) | 81.38% | 2.58% |
| Set T Standard 60 (Dragapult ex) | 82.00% | 2.49% |
| Chris Brewer Lucario Hariyama | 89.38% | 1.47% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 90.25% | 1.35% |
| Iron Thorns | 92.50% | 1.04% |

Unweighted mean of the locked start: 59.91%. Worst foe: Mill 3.25%.

## Path

The step keeps the best cut on this seed, so the path sits a little high. A later count is built on the list that just added a copy, including when that count is below the one before it.

| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | Search | Arven | Petrel | Junk Hunt | On Sableye |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | — | 44.10% | 0.40% | 59.91% | Mill 3.25% | +0.00 pp | — | 0.00 | 0.00 | 0.00 | 5.16 | 1.24 |
| 1 | Nincada | 45.69% | 0.41% | 61.16% | Mill 5.38% | +1.59 pp | +1.59 pp | 0.65 | 0.03 | 0.02 | 6.17 | 1.39 |
| 2 | Snorlax Doll | 45.17% | 0.41% | 60.57% | Mill 5.12% | +1.07 pp | -0.52 pp | 1.15 | 0.04 | 0.03 | 6.72 | 1.47 |

## Decision

Kept 1 Energy Search. Weighted 45.69% against the locked start at 44.10% (+1.59 pp). The path took the best cut at each count on this seed, so that gain sits a little high. Count 1 resolved Energy Search 0.65 times per game, Arven took it 0.03 times, Petrel took it 0.02 times, and it found Darkness Energy 0.65 times. Junk Hunt resolved 6.17 times per game and Darkness attached to Sableye 1.39 times. The locked start resolved Junk Hunt 5.16 times per game and attached Darkness to Sableye 1.24 times.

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
- Slumbering Forest ×2
- Snorlax Doll ×2
- Arven ×1
- Energy Search ×1
- Field Blower ×1
- Life Dew ×1
- Manaphy ×1
- Shedinja ×1
- Switch ×1
- Team Rocket's Petrel ×1

## Step 1

List entering this step: weighted 44.10% ± 0.40%. Each row replaces one copy of that card with Energy Search.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Search | Arven | Petrel | Junk Hunt | On Sableye |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nincada | 1 | 45.69% | 0.41% | 61.16% | Mill 5.38% | +1.59 pp | 0.65 | 0.03 | 0.02 | 6.17 | 1.39 |
| Igglybuff | 3 | 44.94% | 0.41% | 60.49% | Mill 4.25% | +0.83 pp | 0.64 | 0.03 | 0.02 | 5.83 | 1.36 |
| Slumbering Forest | 2 | 44.70% | 0.40% | 60.47% | Mill 3.62% | +0.60 pp | 0.65 | 0.03 | 0.03 | 5.81 | 1.35 |
| Darkness Energy | 5 | 44.67% | 0.40% | 60.44% | Mill 3.88% | +0.56 pp | 0.62 | 0.04 | 0.03 | 5.64 | 1.28 |
| Field Blower | 1 | 44.40% | 0.40% | 60.08% | Mill 3.62% | +0.30 pp | 0.63 | 0.03 | 0.02 | 5.87 | 1.36 |
| Team Rocket's Petrel | 1 | 44.36% | 0.40% | 59.99% | Mill 4.12% | +0.26 pp | 0.62 | 0.04 | 0.00 | 6.12 | 1.36 |
| Rescue Carrier | 2 | 44.33% | 0.41% | 60.05% | Mill 5.62% | +0.23 pp | 0.63 | 0.03 | 0.02 | 5.83 | 1.27 |
| Shedinja | 1 | 44.33% | 0.41% | 59.96% | Mill 5.00% | +0.23 pp | 0.64 | 0.04 | 0.02 | 5.86 | 1.35 |
| Battle Cage | 3 | 44.29% | 0.40% | 60.15% | Mill 3.38% | +0.19 pp | 0.63 | 0.03 | 0.02 | 5.92 | 1.36 |
| Level Ball | 2 | 44.10% | 0.41% | 59.64% | Mill 6.00% | -0.00 pp | 0.64 | 0.03 | 0.03 | 5.76 | 1.33 |
| Mime Jr. | 2 | 44.06% | 0.41% | 59.51% | Mill 4.25% | -0.04 pp | 0.63 | 0.03 | 0.02 | 6.06 | 1.41 |
| Arven | 1 | 43.96% | 0.41% | 59.69% | Mill 5.62% | -0.15 pp | 0.61 | 0.00 | 0.03 | 6.13 | 1.36 |
| Switch | 1 | 43.93% | 0.40% | 59.69% | Mill 3.38% | -0.17 pp | 0.62 | 0.03 | 0.03 | 5.64 | 1.37 |
| Snorlax Doll | 2 | 43.87% | 0.41% | 59.57% | Mill 4.75% | -0.24 pp | 0.63 | 0.03 | 0.02 | 6.00 | 1.37 |
| VS Seeker | 4 | 43.85% | 0.40% | 59.67% | Mill 4.12% | -0.25 pp | 0.63 | 0.03 | 0.02 | 5.89 | 1.36 |
| Manaphy | 1 | 43.66% | 0.40% | 59.78% | Mill 5.12% | -0.45 pp | 0.65 | 0.04 | 0.03 | 6.85 | 1.45 |
| Life Dew | 1 | 43.52% | 0.40% | 59.19% | Mill 4.00% | -0.58 pp | 0.63 | 0.03 | 0.03 | 5.86 | 1.36 |
| Lillie's Determination | 4 | 43.48% | 0.40% | 59.21% | Mill 5.50% | -0.62 pp | 0.61 | 0.03 | 0.02 | 5.81 | 1.33 |
| Lillie's Poké Doll | 4 | 43.45% | 0.40% | 59.49% | Mill 4.88% | -0.65 pp | 0.64 | 0.03 | 0.03 | 6.16 | 1.38 |
| Puzzle of Time | 4 | 43.24% | 0.40% | 59.12% | Mill 4.38% | -0.87 pp | 0.63 | 0.03 | 0.02 | 5.78 | 1.36 |
| Cursed Shovel | 3 | 43.11% | 0.40% | 59.32% | Mill 4.75% | -0.99 pp | 0.63 | 0.03 | 0.03 | 5.83 | 1.35 |
| Robo Substitute Team Flare Gear | 4 | 43.06% | 0.40% | 58.92% | Mill 4.75% | -1.04 pp | 0.63 | 0.03 | 0.03 | 6.08 | 1.37 |
| Sableye | 2 | 42.81% | 0.40% | 59.00% | Mill 5.38% | -1.29 pp | 0.56 | 0.02 | 0.02 | 4.37 | 0.92 |
| Buddy-Buddy Poffin | 2 | 42.35% | 0.40% | 58.34% | Mill 4.25% | -1.76 pp | 0.61 | 0.03 | 0.02 | 5.47 | 1.28 |
| Team Rocket's Handiwork | 4 | 42.03% | 0.40% | 58.22% | Mill 4.88% | -2.07 pp | 0.65 | 0.03 | 0.03 | 6.00 | 1.38 |

Kept −Nincada for Energy Search at 45.69% (+1.59 pp against the previous count, 2.80 combined standard errors).

Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Nincada: Fury Swipes [Colorless] 10: Flip 3 coins. This attack does 10 damage for each heads.
Against the start the weighted rate moves +1.59 pp (2.80 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.59 pp (2.80 combined standard errors, gap SE 0.57%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.88 pp (contribution +0.32 pp), Mill +2.12 pp (contribution +0.28 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.62 pp (contribution +0.28 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -1.25 pp (contribution -0.07 pp), Worlds 2026 Hedrick Dragapult -1.25 pp (contribution -0.06 pp), Kecleon -0.62 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.65 per game. It found Darkness Energy 0.00 → 0.65. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.24 → 2.38, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.04. Junk Hunt 5.16 → 6.17. Darkness attached to Sableye 1.24 → 1.39. Games with a Darkness Energy prized 43.60% → 43.00%.
End reasons, weighted: prizes 4.91% → 5.96%, empty 15.99% → 15.12%, decked 19.39% → 18.59%, foe_decked 43.20% → 44.85%, turn_prizes 13.19% → 12.55%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 4.91% → 5.96%, empty 15.99% → 15.12%, decked 19.39% → 18.59%, foe_decked 43.20% → 44.85%, turn_prizes 13.19% → 12.55%.

−Buddy-Buddy Poffin moves -1.76 pp against the list entering this step, -3.13 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -1.76 pp (-3.13 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.76 pp (-3.13 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.38 pp (contribution +0.38 pp), Mill +1.00 pp (contribution +0.13 pp), Celebi Mill +2.50 pp (contribution +0.13 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.12 pp (contribution -0.54 pp), Kecleon -7.12 pp (contribution -0.52 pp), Carpet Set G (Clefairy / Ledian 60) -6.13 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.61 per game. It found Darkness Energy 0.00 → 0.61. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.24 → 2.32, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.04. Junk Hunt 5.16 → 5.47. Darkness attached to Sableye 1.24 → 1.28. Games with a Darkness Energy prized 43.60% → 43.55%.
End reasons, weighted: empty 15.99% → 17.22%, foe_decked 43.20% → 41.52%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.99% → 17.22%, foe_decked 43.20% → 41.52%.

−Cursed Shovel moves -0.99 pp against the list entering this step, -1.78 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -0.99 pp (-1.78 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.99 pp (-1.78 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.50 pp (contribution +0.20 pp), Unlimited 60 (Ambipom Hand Fling) +4.37 pp (contribution +0.15 pp), 二森林 +2.75 pp (contribution +0.15 pp).
Largest losses: Kecleon -6.13 pp (contribution -0.45 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.50 pp (contribution -0.37 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.87 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.63 per game. It found Darkness Energy 0.00 → 0.63. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.24 → 2.35, of which Arven 0.00 → 0.07 and Petrel 0.00 → 0.05. Junk Hunt 5.16 → 5.83. Darkness attached to Sableye 1.24 → 1.35. Games with a Darkness Energy prized 43.60% → 42.35%.
End reasons, weighted: prizes 4.91% → 5.67%, foe_decked 43.20% → 42.13%, turn_prizes 13.19% → 14.22%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 4.91% → 5.67%, foe_decked 43.20% → 42.13%, turn_prizes 13.19% → 14.22%.

−Darkness Energy moves +0.56 pp against the list entering this step, 1.00 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves +0.56 pp (1.00 combined standard errors, gap SE 0.56%). Against the previous count it moves +0.56 pp (1.00 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.12 pp (contribution +0.35 pp), Kecleon +2.00 pp (contribution +0.15 pp), Unlimited 60 (Ambipom Hand Fling) +3.50 pp (contribution +0.12 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.62 pp (contribution -0.17 pp), Carpet Set G (Clefairy / Ledian 60) -1.75 pp (contribution -0.09 pp), 二森林 -1.25 pp (contribution -0.07 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.62 per game. It found Darkness Energy 0.00 → 0.62. Arven took Energy Search 0.00 → 0.04. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.24 → 2.37, of which Arven 0.00 → 0.08 and Petrel 0.00 → 0.06. Junk Hunt 5.16 → 5.64. Darkness attached to Sableye 1.24 → 1.28. Games with a Darkness Energy prized 43.60% → 36.03%.
End reasons, weighted: empty 15.99% → 15.06%, foe_decked 43.20% → 43.73%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: empty 15.99% → 15.06%, foe_decked 43.20% → 43.73%.

−Igglybuff moves +0.83 pp against the list entering this step, 1.47 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves +0.83 pp (1.47 combined standard errors, gap SE 0.57%). Against the previous count it moves +0.83 pp (1.47 combined standard errors, gap SE 0.57%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +4.12 pp (contribution +0.46 pp), Mega Starmie +3.63 pp (contribution +0.32 pp), Celebi Mill +4.75 pp (contribution +0.25 pp).
Largest losses: Kecleon -2.50 pp (contribution -0.18 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.00 pp (contribution -0.17 pp), Doll -1.87 pp (contribution -0.13 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.64 per game. It found Darkness Energy 0.00 → 0.64. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.24 → 2.40, of which Arven 0.00 → 0.07 and Petrel 0.00 → 0.05. Junk Hunt 5.16 → 5.83. Darkness attached to Sableye 1.24 → 1.36. Games with a Darkness Energy prized 43.60% → 42.78%.
End reasons, weighted: decked 19.39% → 18.85%, foe_decked 43.20% → 43.96%, turn_prizes 13.19% → 12.46%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: decked 19.39% → 18.85%, foe_decked 43.20% → 43.96%, turn_prizes 13.19% → 12.46%.

−Life Dew moves -0.58 pp against the list entering this step, -1.04 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -0.58 pp (-1.04 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.58 pp (-1.04 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +4.37 pp (contribution +0.23 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.25 pp (contribution +0.13 pp), Doll +1.75 pp (contribution +0.13 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.25 pp (contribution -0.35 pp), Kecleon -3.50 pp (contribution -0.26 pp), Carpet Set G (Clefairy / Ledian 60) -4.50 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.63 per game. It found Darkness Energy 0.00 → 0.63. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.24 → 2.37, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.05. Junk Hunt 5.16 → 5.86. Darkness attached to Sableye 1.24 → 1.36. Games with a Darkness Energy prized 43.60% → 44.28%.
End reasons, weighted: prizes 4.91% → 8.20%, empty 15.99% → 14.34%, turn_hp 2.94% → 2.24%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 4.91% → 8.20%, empty 15.99% → 14.34%, turn_hp 2.94% → 2.24%.

−Lillie's Determination moves -0.62 pp against the list entering this step, -1.10 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -0.62 pp (-1.10 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.62 pp (-1.10 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.25 pp (contribution +0.30 pp), 二森林 +2.62 pp (contribution +0.14 pp), Unlimited 60 (Ambipom Hand Fling) +3.75 pp (contribution +0.13 pp).
Largest losses: Kecleon -4.38 pp (contribution -0.32 pp), Mega Starmie -3.38 pp (contribution -0.29 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.75 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.61 per game. It found Darkness Energy 0.00 → 0.61. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.24 → 2.33, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.05. Junk Hunt 5.16 → 5.81. Darkness attached to Sableye 1.24 → 1.33. Games with a Darkness Energy prized 43.60% → 43.93%.
End reasons, weighted: prizes 4.91% → 6.07%, empty 15.99% → 16.66%, decked 19.39% → 18.74%, foe_decked 43.20% → 42.46%, turn_prizes 13.19% → 12.56%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 4.91% → 6.07%, empty 15.99% → 16.66%, decked 19.39% → 18.74%, foe_decked 43.20% → 42.46%, turn_prizes 13.19% → 12.56%.

−Lillie's Poké Doll moves -0.65 pp against the list entering this step, -1.16 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.65 pp (-1.16 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.65 pp (-1.16 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.62 pp (contribution +0.22 pp), Mega Starmie +1.37 pp (contribution +0.12 pp), Unlimited 60 (Ambipom Hand Fling) +3.50 pp (contribution +0.12 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.75 pp (contribution -0.42 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.50 pp (contribution -0.37 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.50 pp (contribution -0.16 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.64 per game. It found Darkness Energy 0.00 → 0.64. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.24 → 2.37, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.05. Junk Hunt 5.16 → 6.16. Darkness attached to Sableye 1.24 → 1.38. Games with a Darkness Energy prized 43.60% → 42.86%.
End reasons, weighted: prizes 4.91% → 5.95%, empty 15.99% → 16.58%, foe_decked 43.20% → 42.56%, turn_prizes 13.19% → 12.65%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 4.91% → 5.95%, empty 15.99% → 16.58%, foe_decked 43.20% → 42.56%, turn_prizes 13.19% → 12.65%.

−Puzzle of Time moves -0.87 pp against the list entering this step, -1.55 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -0.87 pp (-1.55 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.87 pp (-1.55 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.12 pp (contribution +0.15 pp), Unlimited 60 (Ambipom Hand Fling) +1.62 pp (contribution +0.06 pp), Doll +0.50 pp (contribution +0.04 pp).
Largest losses: Kecleon -4.00 pp (contribution -0.29 pp), Carpet Set G (Clefairy / Ledian 60) -4.00 pp (contribution -0.22 pp), Mega Starmie -2.00 pp (contribution -0.17 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.63 per game. It found Darkness Energy 0.00 → 0.63. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.24 → 2.61, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.05. Junk Hunt 5.16 → 5.78. Darkness attached to Sableye 1.24 → 1.36. Games with a Darkness Energy prized 43.60% → 43.49%.
End reasons, weighted: prizes 4.91% → 5.81%, foe_decked 43.20% → 42.25%, turn_prizes 13.19% → 13.71%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 4.91% → 5.81%, foe_decked 43.20% → 42.25%, turn_prizes 13.19% → 13.71%.

−Robo Substitute Team Flare Gear moves -1.04 pp against the list entering this step, -1.85 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.04 pp (-1.85 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.04 pp (-1.85 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.50 pp (contribution +0.20 pp), Unlimited 60 (Ambipom Hand Fling) +2.62 pp (contribution +0.09 pp), Celebi Mill +1.00 pp (contribution +0.05 pp).
Largest losses: Mega Starmie -3.50 pp (contribution -0.30 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.37 pp (contribution -0.30 pp), Carpet Set G (Clefairy / Ledian 60) -4.25 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.63 per game. It found Darkness Energy 0.00 → 0.63. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.24 → 2.34, of which Arven 0.00 → 0.07 and Petrel 0.00 → 0.05. Junk Hunt 5.16 → 6.08. Darkness attached to Sableye 1.24 → 1.37. Games with a Darkness Energy prized 43.60% → 42.33%.
End reasons, weighted: prizes 4.91% → 5.83%, empty 15.99% → 17.20%, foe_decked 43.20% → 42.19%, turn_prizes 13.19% → 12.41%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 4.91% → 5.83%, empty 15.99% → 17.20%, foe_decked 43.20% → 42.19%, turn_prizes 13.19% → 12.41%.

−Sableye moves -1.29 pp against the list entering this step, -2.31 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -1.29 pp (-2.31 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.29 pp (-2.31 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.12 pp (contribution +0.28 pp), Celebi Mill +1.50 pp (contribution +0.08 pp), Unlimited 60 (Ambipom Hand Fling) +2.25 pp (contribution +0.08 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.50 pp (contribution -0.50 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.50 pp (contribution -0.37 pp), Kecleon -3.00 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.56 per game. It found Darkness Energy 0.00 → 0.56. Arven took Energy Search 0.00 → 0.02. Petrel took Energy Search 0.00 → 0.02. VS Seeker 2.24 → 2.14, of which Arven 0.00 → 0.04 and Petrel 0.00 → 0.03. Junk Hunt 5.16 → 4.37. Darkness attached to Sableye 1.24 → 0.92. Games with a Darkness Energy prized 43.60% → 42.99%.
End reasons, weighted: prizes 4.91% → 3.63%, empty 15.99% → 19.83%, foe_decked 43.20% → 41.81%, turn_prizes 13.19% → 12.21%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 4.91% → 3.63%, empty 15.99% → 19.83%, foe_decked 43.20% → 41.81%, turn_prizes 13.19% → 12.21%.

−Slumbering Forest moves +0.60 pp against the list entering this step, 1.06 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves +0.60 pp (1.06 combined standard errors, gap SE 0.56%). Against the previous count it moves +0.60 pp (1.06 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +2.75 pp (contribution +0.24 pp), Set D Standard 60 (Charm Ogerpon) +1.62 pp (contribution +0.18 pp), Celebi Mill +3.00 pp (contribution +0.16 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.00 pp (contribution -0.21 pp), Doll -1.37 pp (contribution -0.10 pp), 二森林 -1.50 pp (contribution -0.08 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.65 per game. It found Darkness Energy 0.00 → 0.65. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.24 → 2.36, of which Arven 0.00 → 0.06 and Petrel 0.00 → 0.05. Junk Hunt 5.16 → 5.81. Darkness attached to Sableye 1.24 → 1.35. Games with a Darkness Energy prized 43.60% → 42.84%.
End reasons, weighted: prizes 4.91% → 5.48%, empty 15.99% → 15.11%, foe_decked 43.20% → 43.89%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved up against the start and up against the previous count. The end reasons that moved are: prizes 4.91% → 5.48%, empty 15.99% → 15.11%, foe_decked 43.20% → 43.89%.

−Team Rocket's Handiwork moves -2.07 pp against the list entering this step, -3.71 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -2.07 pp (-3.71 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.07 pp (-3.71 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.62 pp (contribution +0.22 pp), Celebi Mill +1.50 pp (contribution +0.08 pp), 二森林 +0.63 pp (contribution +0.03 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.87 pp (contribution -0.52 pp), Kecleon -6.62 pp (contribution -0.49 pp), Mega Starmie -4.13 pp (contribution -0.36 pp).
The unweighted mean keeps the same cut.
Energy Search 0.00 → 0.65 per game. It found Darkness Energy 0.00 → 0.65. Arven took Energy Search 0.00 → 0.03. Petrel took Energy Search 0.00 → 0.03. VS Seeker 2.24 → 2.21, of which Arven 0.00 → 0.07 and Petrel 0.00 → 0.05. Junk Hunt 5.16 → 6.00. Darkness attached to Sableye 1.24 → 1.38. Games with a Darkness Energy prized 43.60% → 42.67%.
End reasons, weighted: prizes 4.91% → 6.17%, empty 15.99% → 15.18%, foe_decked 43.20% → 40.88%, turn_prizes 13.19% → 14.64%, turn_hp 2.94% → 3.54%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 4.91% → 6.17%, empty 15.99% → 15.18%, foe_decked 43.20% → 40.88%, turn_prizes 13.19% → 14.64%, turn_hp 2.94% → 3.54%.

## Step 2

List entering this step: weighted 45.69% ± 0.41%. Each row replaces one copy of that card with Energy Search.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Search | Arven | Petrel | Junk Hunt | On Sableye |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Snorlax Doll | 2 | 45.17% | 0.41% | 60.57% | Mill 5.12% | -0.52 pp | 1.15 | 0.04 | 0.03 | 6.72 | 1.47 |
| Shedinja | 1 | 45.15% | 0.41% | 60.56% | Mill 5.88% | -0.54 pp | 1.16 | 0.04 | 0.03 | 6.67 | 1.48 |
| Switch | 1 | 44.80% | 0.41% | 60.22% | Mill 5.25% | -0.89 pp | 1.17 | 0.04 | 0.03 | 6.37 | 1.48 |
| Rescue Carrier | 2 | 44.56% | 0.41% | 60.16% | Mill 5.50% | -1.14 pp | 1.15 | 0.04 | 0.02 | 6.50 | 1.36 |
| Igglybuff | 3 | 44.38% | 0.40% | 60.19% | Mill 3.00% | -1.32 pp | 1.15 | 0.04 | 0.03 | 6.57 | 1.46 |
| Darkness Energy | 5 | 44.35% | 0.41% | 59.94% | Mill 4.12% | -1.35 pp | 1.13 | 0.05 | 0.04 | 6.39 | 1.39 |
| Field Blower | 1 | 44.30% | 0.41% | 60.04% | Mill 5.00% | -1.39 pp | 1.18 | 0.04 | 0.03 | 6.49 | 1.46 |
| Mime Jr. | 2 | 44.25% | 0.40% | 59.60% | Mill 3.75% | -1.45 pp | 1.16 | 0.04 | 0.03 | 6.88 | 1.53 |
| Arven | 1 | 44.16% | 0.41% | 59.69% | Mill 5.25% | -1.53 pp | 1.13 | 0.00 | 0.04 | 6.79 | 1.46 |
| Battle Cage | 3 | 44.15% | 0.40% | 60.03% | Mill 3.88% | -1.54 pp | 1.16 | 0.04 | 0.03 | 6.70 | 1.47 |
| Team Rocket's Petrel | 1 | 44.11% | 0.41% | 59.59% | Mill 4.25% | -1.58 pp | 1.14 | 0.04 | 0.00 | 6.64 | 1.45 |
| Lillie's Poké Doll | 4 | 43.74% | 0.40% | 59.52% | Mill 5.62% | -1.96 pp | 1.17 | 0.04 | 0.03 | 6.94 | 1.48 |
| Slumbering Forest | 2 | 43.65% | 0.40% | 59.56% | Mill 3.00% | -2.05 pp | 1.16 | 0.04 | 0.03 | 6.67 | 1.49 |
| Puzzle of Time | 4 | 43.62% | 0.40% | 59.69% | Mill 5.12% | -2.07 pp | 1.13 | 0.04 | 0.03 | 6.52 | 1.45 |
| Level Ball | 2 | 43.58% | 0.40% | 59.38% | Mill 3.38% | -2.12 pp | 1.16 | 0.04 | 0.03 | 6.39 | 1.42 |
| Cursed Shovel | 3 | 43.51% | 0.40% | 59.50% | Mill 4.88% | -2.18 pp | 1.15 | 0.04 | 0.03 | 6.61 | 1.46 |
| Robo Substitute Team Flare Gear | 4 | 43.44% | 0.40% | 59.21% | Mill 3.62% | -2.26 pp | 1.16 | 0.04 | 0.03 | 6.78 | 1.47 |
| Life Dew | 1 | 43.25% | 0.40% | 59.11% | Mill 5.12% | -2.44 pp | 1.15 | 0.04 | 0.03 | 6.53 | 1.46 |
| Buddy-Buddy Poffin | 2 | 43.21% | 0.41% | 58.88% | Mill 4.00% | -2.49 pp | 1.14 | 0.03 | 0.02 | 6.07 | 1.36 |
| Manaphy | 1 | 43.05% | 0.40% | 59.16% | Mill 5.38% | -2.64 pp | 1.20 | 0.04 | 0.03 | 7.58 | 1.56 |
| Lillie's Determination | 4 | 42.83% | 0.40% | 58.78% | Mill 5.50% | -2.87 pp | 1.10 | 0.03 | 0.03 | 6.40 | 1.40 |
| VS Seeker | 4 | 42.80% | 0.40% | 58.79% | Mill 4.25% | -2.90 pp | 1.16 | 0.03 | 0.03 | 6.57 | 1.48 |
| Sableye | 2 | 42.43% | 0.39% | 58.65% | Mill 4.50% | -3.26 pp | 1.03 | 0.02 | 0.02 | 4.86 | 0.99 |
| Team Rocket's Handiwork | 4 | 41.32% | 0.39% | 57.83% | Mill 4.12% | -4.38 pp | 1.17 | 0.04 | 0.03 | 6.64 | 1.48 |

Kept −Snorlax Doll for Energy Search at 45.17% (-0.52 pp against the previous count, -0.91 combined standard errors).

Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +1.07 pp (1.88 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.52 pp (-0.91 combined standard errors, gap SE 0.58%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.37 pp (contribution +0.25 pp), Worlds 2026 Hedrick Dragapult +2.25 pp (contribution +0.11 pp), Set D Standard 60 (Charm Ogerpon) +0.75 pp (contribution +0.08 pp).
Largest losses: Doll -3.00 pp (contribution -0.22 pp), Mega Starmie -2.25 pp (contribution -0.20 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.88 pp (contribution -0.16 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.15 per game. It found Darkness Energy 0.65 → 1.15. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.46, of which Arven 0.06 → 0.07 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.72. Darkness attached to Sableye 1.39 → 1.47. Games with a Darkness Energy prized 43.00% → 42.51%.
End reasons, weighted: prizes 5.96% → 6.61%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved up against the start, and it did not move by a combined standard error against the previous count. The end reasons that moved are: prizes 5.96% → 6.61%.

−Arven moves -1.53 pp against the list entering this step, -2.67 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +0.06 pp (0.11 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.53 pp (-2.67 combined standard errors, gap SE 0.57%).
Largest gains: 二森林 +4.00 pp (contribution +0.21 pp), Doll +2.63 pp (contribution +0.19 pp).
Largest losses: Mega Starmie -6.87 pp (contribution -0.60 pp), Set M Standard 60 (Mew ex / Spiky Energy) -8.63 pp (contribution -0.49 pp), Carpet Set G (Clefairy / Ledian 60) -4.75 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.13 per game. It found Darkness Energy 0.65 → 1.13. Arven took Energy Search 0.03 → 0.00. Petrel took Energy Search 0.02 → 0.04. VS Seeker 2.38 → 2.52, of which Arven 0.06 → 0.00 and Petrel 0.04 → 0.08. Junk Hunt 6.17 → 6.79. Darkness attached to Sableye 1.39 → 1.46. Games with a Darkness Energy prized 43.00% → 43.11%.
End reasons, weighted: prizes 5.96% → 7.81%, foe_decked 44.85% → 43.27%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.96% → 7.81%, foe_decked 44.85% → 43.27%.

−Battle Cage moves -1.54 pp against the list entering this step, -2.71 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves +0.05 pp (0.09 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.54 pp (-2.71 combined standard errors, gap SE 0.57%).
Largest gains: 二森林 +1.50 pp (contribution +0.08 pp), Carpet Set G (Clefairy / Ledian 60) +1.38 pp (contribution +0.07 pp), Celebi Mill +1.38 pp (contribution +0.07 pp).
Largest losses: Mega Starmie -4.75 pp (contribution -0.41 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.37 pp (contribution -0.36 pp), Doll -4.38 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.44, of which Arven 0.06 → 0.08 and Petrel 0.04 → 0.05. Junk Hunt 6.17 → 6.70. Darkness attached to Sableye 1.39 → 1.47. Games with a Darkness Energy prized 43.00% → 42.24%.
End reasons, weighted: prizes 5.96% → 6.72%, decked 18.59% → 19.16%, foe_decked 44.85% → 43.35%, turn_prizes 12.55% → 13.06%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.96% → 6.72%, decked 18.59% → 19.16%, foe_decked 44.85% → 43.35%, turn_prizes 12.55% → 13.06%.

−Buddy-Buddy Poffin moves -2.49 pp against the list entering this step, -4.35 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -0.90 pp (-1.59 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.49 pp (-4.35 combined standard errors, gap SE 0.57%).
Largest gains: Worlds 2026 Hedrick Dragapult +1.50 pp (contribution +0.07 pp), Set D Standard 60 (Charm Ogerpon) +0.63 pp (contribution +0.07 pp), 二森林 +0.25 pp (contribution +0.01 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -8.38 pp (contribution -0.45 pp), Mega Starmie -4.25 pp (contribution -0.37 pp), Doll -4.63 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.14 per game. It found Darkness Energy 0.65 → 1.14. Arven took Energy Search 0.03 → 0.03. Petrel took Energy Search 0.02 → 0.02. VS Seeker 2.38 → 2.36, of which Arven 0.06 → 0.07 and Petrel 0.04 → 0.05. Junk Hunt 6.17 → 6.07. Darkness attached to Sableye 1.39 → 1.36. Games with a Darkness Energy prized 43.00% → 43.51%.
End reasons, weighted: prizes 5.96% → 5.39%, empty 15.12% → 16.76%, decked 18.59% → 19.32%, foe_decked 44.85% → 42.53%, turn_prizes 12.55% → 13.32%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.96% → 5.39%, empty 15.12% → 16.76%, decked 18.59% → 19.32%, foe_decked 44.85% → 42.53%, turn_prizes 12.55% → 13.32%.

−Cursed Shovel moves -2.18 pp against the list entering this step, -3.84 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -0.59 pp (-1.05 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.18 pp (-3.84 combined standard errors, gap SE 0.57%).
Largest gains: Worlds 2026 Hedrick Dragapult +2.25 pp (contribution +0.11 pp), Celebi Mill +0.50 pp (contribution +0.03 pp).
Largest losses: Kecleon -8.63 pp (contribution -0.63 pp), Set D Standard 60 (Charm Ogerpon) -4.00 pp (contribution -0.45 pp), Mega Starmie -4.38 pp (contribution -0.38 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.15 per game. It found Darkness Energy 0.65 → 1.15. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.47, of which Arven 0.06 → 0.07 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.61. Darkness attached to Sableye 1.39 → 1.46. Games with a Darkness Energy prized 43.00% → 43.72%.
End reasons, weighted: prizes 5.96% → 6.87%, foe_decked 44.85% → 42.75%, turn_prizes 12.55% → 13.47%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.96% → 6.87%, foe_decked 44.85% → 42.75%, turn_prizes 12.55% → 13.47%.

−Darkness Energy moves -1.35 pp against the list entering this step, -2.35 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves +0.25 pp (0.43 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.35 pp (-2.35 combined standard errors, gap SE 0.57%).
Largest gains: 二森林 +1.38 pp (contribution +0.07 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.50 pp (contribution +0.05 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -6.37 pp (contribution -0.34 pp), Doll -4.50 pp (contribution -0.32 pp), Mega Starmie -3.25 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.13 per game. It found Darkness Energy 0.65 → 1.13. Arven took Energy Search 0.03 → 0.05. Petrel took Energy Search 0.02 → 0.04. VS Seeker 2.38 → 2.43, of which Arven 0.06 → 0.10 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.39. Darkness attached to Sableye 1.39 → 1.39. Games with a Darkness Energy prized 43.00% → 36.18%.
End reasons, weighted: prizes 5.96% → 6.49%, decked 18.59% → 19.17%, foe_decked 44.85% → 43.56%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.96% → 6.49%, decked 18.59% → 19.17%, foe_decked 44.85% → 43.56%.

−Field Blower moves -1.39 pp against the list entering this step, -2.44 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves +0.20 pp (0.35 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.39 pp (-2.44 combined standard errors, gap SE 0.57%).
Largest gains: Worlds 2026 Hedrick Dragapult +1.25 pp (contribution +0.06 pp), 二森林 +0.88 pp (contribution +0.05 pp).
Largest losses: Mega Starmie -3.63 pp (contribution -0.32 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.88 pp (contribution -0.27 pp), Celebi Mill -4.37 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.18 per game. It found Darkness Energy 0.65 → 1.18. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.46, of which Arven 0.06 → 0.07 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.49. Darkness attached to Sableye 1.39 → 1.46. Games with a Darkness Energy prized 43.00% → 44.02%.
End reasons, weighted: prizes 5.96% → 6.77%, decked 18.59% → 19.13%, foe_decked 44.85% → 43.56%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.96% → 6.77%, decked 18.59% → 19.13%, foe_decked 44.85% → 43.56%.

−Igglybuff moves -1.32 pp against the list entering this step, -2.31 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves +0.27 pp (0.48 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.32 pp (-2.31 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.38 pp (contribution +0.15 pp), Worlds 2026 Hedrick Dragapult +1.12 pp (contribution +0.05 pp), 二森林 +0.63 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -6.25 pp (contribution -0.54 pp), Mill -2.38 pp (contribution -0.32 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.63 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.15 per game. It found Darkness Energy 0.65 → 1.15. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.43, of which Arven 0.06 → 0.08 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.57. Darkness attached to Sableye 1.39 → 1.46. Games with a Darkness Energy prized 43.00% → 43.52%.
End reasons, weighted: empty 15.12% → 16.01%, foe_decked 44.85% → 43.61%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 15.12% → 16.01%, foe_decked 44.85% → 43.61%.

−Level Ball moves -2.12 pp against the list entering this step, -3.72 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.53 pp (-0.94 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.12 pp (-3.72 combined standard errors, gap SE 0.57%).
Largest gains: Worlds 2026 Hedrick Dragapult +0.88 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -3.75 pp (contribution -0.33 pp), Mill -2.00 pp (contribution -0.27 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.50 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.41, of which Arven 0.06 → 0.07 and Petrel 0.04 → 0.05. Junk Hunt 6.17 → 6.39. Darkness attached to Sableye 1.39 → 1.42. Games with a Darkness Energy prized 43.00% → 43.73%.
End reasons, weighted: empty 15.12% → 16.29%, decked 18.59% → 19.17%, foe_decked 44.85% → 42.70%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: empty 15.12% → 16.29%, decked 18.59% → 19.17%, foe_decked 44.85% → 42.70%.

−Life Dew moves -2.44 pp against the list entering this step, -4.29 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -0.85 pp (-1.52 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.44 pp (-4.29 combined standard errors, gap SE 0.57%).
Largest gains: 二森林 +5.50 pp (contribution +0.29 pp), Doll +1.50 pp (contribution +0.11 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -12.00 pp (contribution -0.68 pp), Mega Starmie -7.12 pp (contribution -0.62 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.00 pp (contribution -0.42 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.15 per game. It found Darkness Energy 0.65 → 1.15. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.41, of which Arven 0.06 → 0.07 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.53. Darkness attached to Sableye 1.39 → 1.46. Games with a Darkness Energy prized 43.00% → 42.99%.
End reasons, weighted: prizes 5.96% → 9.50%, empty 15.12% → 13.95%, foe_decked 44.85% → 42.31%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.96% → 9.50%, empty 15.12% → 13.95%, foe_decked 44.85% → 42.31%.

−Lillie's Determination moves -2.87 pp against the list entering this step, -5.04 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -1.27 pp (-2.27 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.87 pp (-5.04 combined standard errors, gap SE 0.57%).
Largest gains: Doll +2.37 pp (contribution +0.17 pp), 二森林 +1.38 pp (contribution +0.07 pp), Mill +0.13 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -7.87 pp (contribution -0.68 pp), Kecleon -6.88 pp (contribution -0.51 pp), Set M Standard 60 (Mew ex / Spiky Energy) -8.00 pp (contribution -0.45 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.10 per game. It found Darkness Energy 0.65 → 1.10. Arven took Energy Search 0.03 → 0.03. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.40, of which Arven 0.06 → 0.07 and Petrel 0.04 → 0.05. Junk Hunt 6.17 → 6.40. Darkness attached to Sableye 1.39 → 1.40. Games with a Darkness Energy prized 43.00% → 42.63%.
End reasons, weighted: prizes 5.96% → 7.15%, empty 15.12% → 17.10%, foe_decked 44.85% → 42.01%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.96% → 7.15%, empty 15.12% → 17.10%, foe_decked 44.85% → 42.01%.

−Lillie's Poké Doll moves -1.96 pp against the list entering this step, -3.44 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.37 pp (-0.65 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.96 pp (-3.44 combined standard errors, gap SE 0.57%).
Largest gains: Doll +3.62 pp (contribution +0.26 pp), Worlds 2026 Hedrick Dragapult +2.00 pp (contribution +0.10 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.25 pp (contribution -0.47 pp), Set M Standard 60 (Mew ex / Spiky Energy) -7.13 pp (contribution -0.40 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.50 pp (contribution -0.37 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.17 per game. It found Darkness Energy 0.65 → 1.17. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.50, of which Arven 0.06 → 0.08 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.94. Darkness attached to Sableye 1.39 → 1.48. Games with a Darkness Energy prized 43.00% → 42.38%.
End reasons, weighted: prizes 5.96% → 7.00%, empty 15.12% → 16.39%, foe_decked 44.85% → 42.82%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.96% → 7.00%, empty 15.12% → 16.39%, foe_decked 44.85% → 42.82%.

−Manaphy moves -2.64 pp against the list entering this step, -4.66 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -1.05 pp (-1.88 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.64 pp (-4.66 combined standard errors, gap SE 0.57%).
Largest gains: Doll +2.37 pp (contribution +0.17 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.00 pp (contribution +0.11 pp), Unlimited 60 (Ambipom Hand Fling) +2.50 pp (contribution +0.09 pp).
Largest losses: Mega Starmie -22.62 pp (contribution -1.97 pp), Set M Standard 60 (Mew ex / Spiky Energy) -8.13 pp (contribution -0.46 pp), Kecleon -4.38 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.20 per game. It found Darkness Energy 0.65 → 1.20. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.49, of which Arven 0.06 → 0.09 and Petrel 0.04 → 0.07. Junk Hunt 6.17 → 7.58. Darkness attached to Sableye 1.39 → 1.56. Games with a Darkness Energy prized 43.00% → 42.28%.
End reasons, weighted: empty 15.12% → 18.03%, foe_decked 44.85% → 42.56%, turn_hp 2.51% → 1.67%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.12% → 18.03%, foe_decked 44.85% → 42.56%, turn_hp 2.51% → 1.67%.

−Mime Jr. moves -1.45 pp against the list entering this step, -2.53 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves +0.15 pp (0.26 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.45 pp (-2.53 combined standard errors, gap SE 0.57%).
Largest gains: Mega Starmie +3.25 pp (contribution +0.28 pp), 二森林 +1.13 pp (contribution +0.06 pp), Doll +0.25 pp (contribution +0.02 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -2.62 pp (contribution -0.29 pp), Set C Standard 60 (Clefairy / Mewtwo) -9.88 pp (contribution -0.29 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.00 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.50, of which Arven 0.06 → 0.08 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.88. Darkness attached to Sableye 1.39 → 1.53. Games with a Darkness Energy prized 43.00% → 43.59%.
End reasons, weighted: prizes 5.96% → 4.89%, empty 15.12% → 16.85%, foe_decked 44.85% → 43.47%, turn_prizes 12.55% → 13.08%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.96% → 4.89%, empty 15.12% → 16.85%, foe_decked 44.85% → 43.47%, turn_prizes 12.55% → 13.08%.

−Puzzle of Time moves -2.07 pp against the list entering this step, -3.65 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -0.48 pp (-0.86 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.07 pp (-3.65 combined standard errors, gap SE 0.57%).
Largest gains: Worlds 2026 Hedrick Dragapult +2.25 pp (contribution +0.11 pp), 二森林 +0.50 pp (contribution +0.03 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.12 pp (contribution +0.01 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.87 pp (contribution -0.52 pp), Set D Standard 60 (Charm Ogerpon) -3.88 pp (contribution -0.43 pp), Mega Starmie -3.25 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.13 per game. It found Darkness Energy 0.65 → 1.13. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.75, of which Arven 0.06 → 0.07 and Petrel 0.04 → 0.05. Junk Hunt 6.17 → 6.52. Darkness attached to Sableye 1.39 → 1.45. Games with a Darkness Energy prized 43.00% → 42.76%.
End reasons, weighted: prizes 5.96% → 6.76%, foe_decked 44.85% → 42.86%, turn_prizes 12.55% → 13.16%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.96% → 6.76%, foe_decked 44.85% → 42.86%, turn_prizes 12.55% → 13.16%.

−Rescue Carrier moves -1.14 pp against the list entering this step, -1.98 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves +0.45 pp (0.80 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.14 pp (-1.98 combined standard errors, gap SE 0.57%).
Largest gains: Kecleon +1.25 pp (contribution +0.09 pp), Unlimited 60 (Ambipom Hand Fling) +0.50 pp (contribution +0.02 pp), Mill +0.13 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -2.88 pp (contribution -0.25 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.87 pp (contribution -0.20 pp), Set D Standard 60 (Charm Ogerpon) -1.63 pp (contribution -0.18 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.15 per game. It found Darkness Energy 0.65 → 1.15. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.02. VS Seeker 2.38 → 2.44, of which Arven 0.06 → 0.07 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.50. Darkness attached to Sableye 1.39 → 1.36. Games with a Darkness Energy prized 43.00% → 43.21%.
End reasons, weighted: prizes 5.96% → 4.91%, empty 15.12% → 17.26%, foe_decked 44.85% → 43.90%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.96% → 4.91%, empty 15.12% → 17.26%, foe_decked 44.85% → 43.90%.

−Robo Substitute Team Flare Gear moves -2.26 pp against the list entering this step, -3.96 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.67 pp (-1.18 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.26 pp (-3.96 combined standard errors, gap SE 0.57%).
Largest gains: 二森林 +1.50 pp (contribution +0.08 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.25 pp (contribution +0.03 pp).
Largest losses: Kecleon -6.88 pp (contribution -0.51 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.88 pp (contribution -0.39 pp), Set D Standard 60 (Charm Ogerpon) -3.12 pp (contribution -0.35 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.46, of which Arven 0.06 → 0.08 and Petrel 0.04 → 0.07. Junk Hunt 6.17 → 6.78. Darkness attached to Sableye 1.39 → 1.47. Games with a Darkness Energy prized 43.00% → 42.98%.
End reasons, weighted: prizes 5.96% → 7.32%, empty 15.12% → 16.54%, decked 18.59% → 19.11%, foe_decked 44.85% → 42.62%, turn_prizes 12.55% → 11.73%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.96% → 7.32%, empty 15.12% → 16.54%, decked 18.59% → 19.11%, foe_decked 44.85% → 42.62%, turn_prizes 12.55% → 11.73%.

−Sableye moves -3.26 pp against the list entering this step, -5.79 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -1.67 pp (-3.01 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.26 pp (-5.79 combined standard errors, gap SE 0.56%).
Largest gains: none.
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -8.62 pp (contribution -0.91 pp), Set D Standard 60 (Charm Ogerpon) -4.63 pp (contribution -0.52 pp), Doll -4.38 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.03 per game. It found Darkness Energy 0.65 → 1.03. Arven took Energy Search 0.03 → 0.02. Petrel took Energy Search 0.02 → 0.02. VS Seeker 2.38 → 2.17, of which Arven 0.06 → 0.04 and Petrel 0.04 → 0.03. Junk Hunt 6.17 → 4.86. Darkness attached to Sableye 1.39 → 0.99. Games with a Darkness Energy prized 43.00% → 42.61%.
End reasons, weighted: prizes 5.96% → 4.37%, empty 15.12% → 18.36%, decked 18.59% → 19.16%, foe_decked 44.85% → 41.54%, turn_prizes 12.55% → 13.28%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.96% → 4.37%, empty 15.12% → 18.36%, decked 18.59% → 19.16%, foe_decked 44.85% → 41.54%, turn_prizes 12.55% → 13.28%.

−Slumbering Forest moves -2.05 pp against the list entering this step, -3.61 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves -0.46 pp (-0.82 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.05 pp (-3.61 combined standard errors, gap SE 0.57%).
Largest gains: Worlds 2026 Hedrick Dragapult +6.37 pp (contribution +0.31 pp), 二森林 +0.50 pp (contribution +0.03 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -8.00 pp (contribution -0.45 pp), Mega Starmie -3.88 pp (contribution -0.34 pp), Mill -2.38 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.45, of which Arven 0.06 → 0.08 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.67. Darkness attached to Sableye 1.39 → 1.49. Games with a Darkness Energy prized 43.00% → 42.32%.
End reasons, weighted: prizes 5.96% → 7.36%, decked 18.59% → 19.42%, foe_decked 44.85% → 42.83%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.96% → 7.36%, decked 18.59% → 19.42%, foe_decked 44.85% → 42.83%.

−Switch moves -0.89 pp against the list entering this step, -1.56 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves +0.70 pp (1.22 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.89 pp (-1.56 combined standard errors, gap SE 0.58%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.12 pp (contribution +0.24 pp), Worlds 2026 Hedrick Dragapult +3.12 pp (contribution +0.15 pp), Kecleon +1.50 pp (contribution +0.11 pp).
Largest losses: Mega Starmie -2.50 pp (contribution -0.22 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.00 pp (contribution -0.21 pp), Unlimited 60 (Ambipom Hand Fling) -5.37 pp (contribution -0.18 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.17 per game. It found Darkness Energy 0.65 → 1.17. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.45, of which Arven 0.06 → 0.07 and Petrel 0.04 → 0.05. Junk Hunt 6.17 → 6.37. Darkness attached to Sableye 1.39 → 1.48. Games with a Darkness Energy prized 43.00% → 43.18%.
End reasons, weighted: prizes 5.96% → 6.69%, empty 15.12% → 14.37%, foe_decked 44.85% → 44.06%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved up against the start and down against the previous count. The end reasons that moved are: prizes 5.96% → 6.69%, empty 15.12% → 14.37%, foe_decked 44.85% → 44.06%.

−Team Rocket's Handiwork moves -4.38 pp against the list entering this step, -7.81 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -2.78 pp (-5.04 combined standard errors, gap SE 0.55%). Against the previous count it moves -4.38 pp (-7.81 combined standard errors, gap SE 0.56%).
Largest gains: none.
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -8.25 pp (contribution -0.87 pp), Mega Starmie -8.62 pp (contribution -0.75 pp), Set D Standard 60 (Charm Ogerpon) -6.38 pp (contribution -0.71 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.17 per game. It found Darkness Energy 0.65 → 1.17. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.25, of which Arven 0.06 → 0.08 and Petrel 0.04 → 0.06. Junk Hunt 6.17 → 6.64. Darkness attached to Sableye 1.39 → 1.48. Games with a Darkness Energy prized 43.00% → 43.07%.
End reasons, weighted: prizes 5.96% → 7.36%, foe_decked 44.85% → 40.46%, turn_prizes 12.55% → 14.69%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.96% → 7.36%, foe_decked 44.85% → 40.46%, turn_prizes 12.55% → 14.69%.

−Team Rocket's Petrel moves -1.58 pp against the list entering this step, -2.76 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +0.01 pp (0.02 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.58 pp (-2.76 combined standard errors, gap SE 0.57%).
Largest gains: Doll +1.63 pp (contribution +0.12 pp), 二森林 +1.50 pp (contribution +0.08 pp), Set D Standard 60 (Charm Ogerpon) +0.38 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -4.87 pp (contribution -0.42 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.13 pp (contribution -0.34 pp), Carpet Set G (Clefairy / Ledian 60) -4.50 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.14 per game. It found Darkness Energy 0.65 → 1.14. Arven took Energy Search 0.03 → 0.04. Petrel took Energy Search 0.02 → 0.00. VS Seeker 2.38 → 2.50, of which Arven 0.06 → 0.08 and Petrel 0.04 → 0.00. Junk Hunt 6.17 → 6.64. Darkness attached to Sableye 1.39 → 1.45. Games with a Darkness Energy prized 43.00% → 42.75%.
End reasons, weighted: prizes 5.96% → 7.06%, empty 15.12% → 15.77%, foe_decked 44.85% → 43.37%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the previous count, and it did not move by a combined standard error against the start. The end reasons that moved are: prizes 5.96% → 7.06%, empty 15.12% → 15.77%, foe_decked 44.85% → 43.37%.

−VS Seeker moves -2.90 pp against the list entering this step, -5.11 combined standard errors. Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Junk Hunt: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -1.31 pp (-2.33 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.90 pp (-5.11 combined standard errors, gap SE 0.57%).
Largest gains: Worlds 2026 Hedrick Dragapult +0.38 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.45 pp), Kecleon -5.25 pp (contribution -0.39 pp), Set D Standard 60 (Charm Ogerpon) -3.25 pp (contribution -0.36 pp).
The unweighted mean keeps the same cut.
Energy Search 0.65 → 1.16 per game. It found Darkness Energy 0.65 → 1.16. Arven took Energy Search 0.03 → 0.03. Petrel took Energy Search 0.02 → 0.03. VS Seeker 2.38 → 2.05, of which Arven 0.06 → 0.06 and Petrel 0.04 → 0.05. Junk Hunt 6.17 → 6.57. Darkness attached to Sableye 1.39 → 1.48. Games with a Darkness Energy prized 43.00% → 43.22%.
End reasons, weighted: prizes 5.96% → 7.17%, empty 15.12% → 14.42%, decked 18.59% → 19.21%, foe_decked 44.85% → 41.99%, turn_prizes 12.55% → 14.20%.
Energy Search puts a Basic Energy from the deck into the hand. On this list that card is Darkness Energy, which pays Junk Hunt. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.96% → 7.17%, empty 15.12% → 14.42%, decked 18.59% → 19.21%, foe_decked 44.85% → 41.99%, turn_prizes 12.55% → 14.20%.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Mill | 17/400 | 26/400 | 5.38% | +2.12 pp | 13.41% |
| Set D Standard 60 (Charm Ogerpon) | 89/400 | 91/400 | 22.50% | +2.88 pp | 11.14% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 109/400 | 102/400 | 26.38% | +2.62 pp | 10.57% |
| Mega Starmie | 145/400 | 166/400 | 38.88% | +1.62 pp | 8.70% |
| Kecleon | 195/400 | 175/400 | 46.25% | -0.62 pp | 7.36% |
| Doll | 215/400 | 183/400 | 49.75% | +1.62 pp | 7.19% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 235/400 | 230/400 | 58.13% | -1.25 pp | 5.63% |
| Carpet Set G (Clefairy / Ledian 60) | 242/400 | 245/400 | 60.88% | -0.12 pp | 5.40% |
| 二森林 | 259/400 | 251/400 | 63.75% | +2.12 pp | 5.32% |
| Celebi Mill | 262/400 | 276/400 | 67.25% | +5.00 pp | 5.23% |
| Worlds 2026 Hedrick Dragapult | 257/400 | 256/400 | 64.12% | -1.25 pp | 4.80% |
| Unlimited 60 (Ambipom Hand Fling) | 328/400 | 328/400 | 82.00% | +6.62 pp | 3.41% |
| Set C Standard 60 (Clefairy / Mewtwo) | 320/400 | 321/400 | 80.12% | +1.12 pp | 2.91% |
| Set S Standard 60 (Floragato hunter) | 317/400 | 334/400 | 81.38% | 0.00 pp | 2.58% |
| Set T Standard 60 (Dragapult ex) | 329/400 | 327/400 | 82.00% | 0.00 pp | 2.49% |
| Chris Brewer Lucario Hariyama | 354/400 | 361/400 | 89.38% | 0.00 pp | 1.47% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 363/400 | 359/400 | 90.25% | 0.00 pp | 1.35% |
| Iron Thorns | 375/400 | 365/400 | 92.50% | 0.00 pp | 1.04% |
