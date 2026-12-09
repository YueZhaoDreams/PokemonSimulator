# Doll Darkness Energy greedy

Each step removes one copy and appends one basic Darkness Energy. Every other name still in the list is tried as that cut. The lock starts with one. The search records counts 2 through 6. Basic Energy has no 4-of cap. A seventh Darkness Energy would still be a legal list. This sample does not play it.

Darkness Energy is a basic Darkness Energy. It has no effect sentence. Sableye's Junk Hunt costs one Darkness: Put 2 Item cards from your discard pile into your hand. Doll attaches a Darkness Energy from hand to a Sableye that cannot yet pay Junk Hunt. A Sableye that can already pay it does not take another one.

The script records the sample. It does not assign `SET_DOLL_NAMES` and it does not change the lock.

- **Seed**: `20261207`
- **Games per seat**: 400
- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.
- **Weights**: frozen from the locked list, which already has 1 Darkness Energy. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.
- **Lock field**: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- **Active set** (90.46% of the weight): mill, h, d60, celebi, two-forest, starmie, doll, kecleon, m60, g, g30, t-meta
- **Parked**: s60, c60, t60, l60, t-unl, thorns
- **Archived, no row**: a, b, c, d, e, f, s
- **Not 60 cards, no row**: t (30)
- **Elapsed**: 36669.9s
- **Complete**: True

Parked foes keep the lock's win rate below. They are not replayed.

| Foe | Weight | Win rate | Seat A | Seat B |
| :--- | ---: | ---: | ---: | ---: |
| Set S Standard 60 (Floragato hunter) | 3.48% | 73.25% | 307/400 | 279/400 |
| Set C Standard 60 (Clefairy / Mewtwo) | 1.84% | 85.88% | 350/400 | 337/400 |
| Set T Standard 60 (Dragapult ex) | 1.61% | 87.62% | 354/400 | 347/400 |
| Chris Brewer Lucario Hariyama | 1.09% | 91.62% | 369/400 | 364/400 |
| Unlimited Dragapult (Pidgeot / Rotom V) | 0.90% | 93.12% | 374/400 | 371/400 |
| Iron Thorns | 0.62% | 95.25% | 380/400 | 382/400 |

## Lock weights

| Foe | Win rate | Weight |
| :--- | ---: | ---: |
| Mill | 4.00% | 12.50% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 10.00% | 11.72% |
| Set D Standard 60 (Charm Ogerpon) | 25.37% | 9.72% |
| Celebi Mill | 36.50% | 8.27% |
| 二森林 | 40.88% | 7.70% |
| Mega Starmie | 41.88% | 7.57% |
| Doll | 43.75% | 7.33% |
| Kecleon | 43.75% | 7.33% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 58.88% | 5.36% |
| Carpet Set G (Clefairy / Ledian 60) | 60.50% | 5.14% |
| Unlimited 60 (Ambipom Hand Fling) | 69.75% | 3.94% |
| Worlds 2026 Hedrick Dragapult | 70.25% | 3.87% |
| Set S Standard 60 (Floragato hunter) | 73.25% | 3.48% |
| Set C Standard 60 (Clefairy / Mewtwo) | 85.88% | 1.84% |
| Set T Standard 60 (Dragapult ex) | 87.62% | 1.61% |
| Chris Brewer Lucario Hariyama | 91.62% | 1.09% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 93.12% | 0.90% |
| Iron Thorns | 95.25% | 0.62% |

Unweighted mean of the lock field: 57.35%. Worst foe: Mill 4.00%.

## Path

The step keeps the best cut on this seed, so the path sits a little high. A later count is built on the list that just added a copy, including when that count is below the one before it.

| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | On Sableye | Junk Hunt | Prized games | Prized copies |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | — | 39.59% | 0.40% | 57.35% | Mill 4.00% | +0.00 pp | — | 0.46 | 2.27 | 9.79% | 0.10 |
| 2 | Smoochum | 43.75% | 0.42% | 60.45% | Mill 3.75% | +4.16 pp | +4.16 pp | 0.74 | 3.80 | 18.37% | 0.19 |
| 3 | Crushing Hammer | 44.18% | 0.42% | 60.39% | Mill 4.00% | +4.59 pp | +0.44 pp | 0.94 | 4.49 | 26.20% | 0.28 |
| 4 | Crushing Hammer | 45.34% | 0.42% | 61.35% | Mill 3.75% | +5.75 pp | +1.16 pp | 1.09 | 5.17 | 32.59% | 0.37 |
| 5 | Cleffa | 46.49% | 0.41% | 62.12% | Mill 4.25% | +6.89 pp | +1.14 pp | 1.18 | 5.59 | 38.96% | 0.46 |
| 6 | Slumbering Forest | 46.39% | 0.42% | 61.81% | Mill 7.62% | +6.80 pp | -0.10 pp | 1.27 | 6.02 | 45.45% | 0.56 |

## Decision

Kept 5 Darkness Energy. Weighted 46.49% against the lock at 39.59% (+6.89 pp). The path took the best cut at each count on this seed, so that gain sits a little high. Count 5 gained +6.89 pp over the lock, more than count 2's +4.16 pp, count 3's +4.59 pp, count 4's +5.75 pp. The step from 3 to 4 gained +1.16 pp, more than the step from 2 to 3 (+0.44 pp). The step from 4 to 5 gained +1.14 pp, more than the step from 2 to 3 (+0.44 pp). Count 6 is -0.10 pp against count 5 (-0.17 combined standard errors), so it does not replace count 5. Count 5 attached Darkness Energy to Sableye 1.18 times per game and resolved Junk Hunt 5.59 times per game. Games with a Darkness Energy prized: 38.96%, against 9.79% on the lock. Prized copies per game: 0.46, against 0.10 on the lock.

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
- Field Blower ×1
- Life Dew ×1
- Manaphy ×1
- Nincada ×1
- Shedinja ×1
- Switch ×1
- Team Rocket's Petrel ×1

## Step 2

List entering this step has 1 Darkness Energy, weighted 39.59% ± 0.40%. Each row replaces one copy of that card with Darkness Energy.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | On Sableye | Junk Hunt | Prized games |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Smoochum | 1 | 43.75% | 0.42% | 60.45% | Mill 3.75% | +4.16 pp | 0.74 | 3.80 | 18.37% |
| Cleffa | 1 | 42.53% | 0.42% | 59.17% | Mill 7.50% | +2.94 pp | 0.69 | 3.40 | 18.16% |
| Rescue Carrier | 2 | 41.81% | 0.41% | 58.90% | Mill 5.38% | +2.22 pp | 0.71 | 3.54 | 17.75% |
| Nincada | 1 | 41.79% | 0.42% | 58.73% | Mill 5.50% | +2.20 pp | 0.74 | 3.71 | 18.21% |
| Snorlax Doll | 2 | 41.69% | 0.42% | 58.60% | Mill 5.50% | +2.10 pp | 0.73 | 3.68 | 18.07% |
| Arven | 1 | 41.59% | 0.42% | 58.56% | Mill 6.12% | +2.00 pp | 0.73 | 3.63 | 18.13% |
| Battle Cage | 3 | 41.48% | 0.42% | 58.43% | Mill 6.00% | +1.89 pp | 0.72 | 3.57 | 18.77% |
| Crushing Hammer | 2 | 41.43% | 0.41% | 58.58% | Mill 4.25% | +1.84 pp | 0.72 | 3.52 | 17.58% |
| Switch | 1 | 41.35% | 0.42% | 58.28% | Mill 5.12% | +1.75 pp | 0.73 | 3.46 | 18.48% |
| Field Blower | 1 | 41.33% | 0.42% | 58.46% | Mill 5.88% | +1.74 pp | 0.74 | 3.59 | 18.69% |
| Igglybuff | 3 | 41.28% | 0.42% | 58.34% | Mill 5.25% | +1.69 pp | 0.73 | 3.58 | 18.33% |
| Shedinja | 1 | 41.15% | 0.42% | 58.27% | Mill 6.00% | +1.56 pp | 0.72 | 3.57 | 17.66% |
| Lillie's Poké Doll | 4 | 41.09% | 0.42% | 58.13% | Mill 6.75% | +1.50 pp | 0.74 | 3.82 | 18.11% |
| Robo Substitute Team Flare Gear | 4 | 41.04% | 0.41% | 58.19% | Mill 5.00% | +1.45 pp | 0.74 | 3.86 | 18.50% |
| Level Ball | 2 | 40.99% | 0.42% | 58.07% | Mill 6.25% | +1.40 pp | 0.70 | 3.52 | 18.99% |
| Slumbering Forest | 2 | 40.95% | 0.41% | 58.24% | Mill 6.12% | +1.36 pp | 0.72 | 3.60 | 17.94% |
| Team Rocket's Petrel | 1 | 40.84% | 0.41% | 58.09% | Mill 5.50% | +1.25 pp | 0.74 | 3.66 | 18.70% |
| Buddy-Buddy Poffin | 2 | 40.68% | 0.42% | 57.73% | Mill 5.75% | +1.09 pp | 0.69 | 3.44 | 18.21% |
| Mime Jr. | 2 | 40.66% | 0.41% | 57.86% | Mill 6.00% | +1.07 pp | 0.75 | 3.66 | 18.29% |
| Manaphy | 1 | 40.60% | 0.41% | 57.90% | Mill 7.50% | +1.01 pp | 0.80 | 4.11 | 18.29% |
| Lillie's Determination | 4 | 40.44% | 0.41% | 57.74% | Mill 6.12% | +0.85 pp | 0.70 | 3.49 | 17.84% |
| Puzzle of Time | 4 | 40.36% | 0.41% | 57.65% | Mill 5.88% | +0.77 pp | 0.73 | 3.66 | 17.80% |
| Cursed Shovel | 3 | 39.89% | 0.41% | 57.42% | Mill 5.25% | +0.30 pp | 0.73 | 3.53 | 18.26% |
| Sableye | 2 | 39.80% | 0.41% | 57.52% | Mill 4.50% | +0.21 pp | 0.55 | 2.75 | 17.87% |
| Life Dew | 1 | 39.25% | 0.41% | 56.66% | Mill 5.50% | -0.34 pp | 0.72 | 3.63 | 18.97% |
| VS Seeker | 4 | 39.16% | 0.40% | 56.90% | Mill 5.12% | -0.43 pp | 0.73 | 3.55 | 18.15% |
| Team Rocket's Handiwork | 4 | 38.32% | 0.40% | 56.26% | Mill 6.50% | -1.27 pp | 0.73 | 3.65 | 18.52% |

Kept −Smoochum for Darkness Energy at 43.75% (+4.16 pp against the previous count, 7.28 combined standard errors).

Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Smoochum: Sweet Sleeping Face: As long as Smoochum is Asleep, prevent all damage done to Smoochum by attacks. Energy Antics [] : Move an Energy card attached to 1 of your opponent's Pokémon to another of your opponent's Pokémon. Smoochum is now Asleep.
Against the start the weighted rate moves +4.16 pp (7.28 combined standard errors, gap SE 0.57%). Against the previous count it moves +4.16 pp (7.28 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +13.38 pp (contribution +1.11 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +6.12 pp (contribution +0.72 pp), 二森林 +8.12 pp (contribution +0.63 pp).
Largest losses: Mill -0.25 pp (contribution -0.03 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.74 per game. Junk Hunt 2.27 → 3.80 per game. Games with at least one Darkness Energy prized 9.79% → 18.37%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: empty 8.57% → 9.11%, decked 22.58% → 21.13%, foe_decked 37.91% → 42.12%, turn_prizes 18.01% → 15.89%, turn_hp 5.61% → 4.70%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: empty 8.57% → 9.11%, decked 22.58% → 21.13%, foe_decked 37.91% → 42.12%, turn_prizes 18.01% → 15.89%, turn_hp 5.61% → 4.70%.

−Arven moves +2.00 pp against the list entering this step, 3.50 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +2.00 pp (3.50 combined standard errors, gap SE 0.57%). Against the previous count it moves +2.00 pp (3.50 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +8.12 pp (contribution +0.67 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.75 pp (contribution +0.56 pp), Doll +7.00 pp (contribution +0.51 pp).
Largest losses: Kecleon -3.75 pp (contribution -0.27 pp), Carpet Set G (Clefairy / Ledian 60) -1.87 pp (contribution -0.10 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.75 pp (contribution -0.09 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.73 per game. Junk Hunt 2.27 → 3.63 per game. Games with at least one Darkness Energy prized 9.79% → 18.13%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: prizes 6.27% → 7.29%, decked 22.58% → 21.14%, foe_decked 37.91% → 39.77%, turn_prizes 18.01% → 17.35%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 7.29%, decked 22.58% → 21.14%, foe_decked 37.91% → 39.77%, turn_prizes 18.01% → 17.35%.

−Battle Cage moves +1.89 pp against the list entering this step, 3.31 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves +1.89 pp (3.31 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.89 pp (3.31 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +10.00 pp (contribution +0.83 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.88 pp (contribution +0.34 pp), Set D Standard 60 (Charm Ogerpon) +3.00 pp (contribution +0.29 pp).
Largest losses: Mega Starmie -2.12 pp (contribution -0.16 pp), Worlds 2026 Hedrick Dragapult -3.63 pp (contribution -0.14 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.62 pp (contribution -0.09 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.72 per game. Junk Hunt 2.27 → 3.57 per game. Games with at least one Darkness Energy prized 9.79% → 18.77%. Prized Darkness Energy copies 0.10 → 0.20 per game.
End reasons, weighted: prizes 6.27% → 6.86%, decked 22.58% → 21.61%, foe_decked 37.91% → 39.78%, turn_prizes 18.01% → 17.41%, turn_hp 5.61% → 5.09%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 6.86%, decked 22.58% → 21.61%, foe_decked 37.91% → 39.78%, turn_prizes 18.01% → 17.41%, turn_hp 5.61% → 5.09%.

−Buddy-Buddy Poffin moves +1.09 pp against the list entering this step, 1.91 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves +1.09 pp (1.91 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.09 pp (1.91 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +6.63 pp (contribution +0.55 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.25 pp (contribution +0.50 pp), Doll +4.88 pp (contribution +0.36 pp).
Largest losses: Kecleon -4.50 pp (contribution -0.33 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.37 pp (contribution -0.29 pp), Worlds 2026 Hedrick Dragapult -4.38 pp (contribution -0.17 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.69 per game. Junk Hunt 2.27 → 3.44 per game. Games with at least one Darkness Energy prized 9.79% → 18.21%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: empty 8.57% → 10.16%, decked 22.58% → 21.47%, foe_decked 37.91% → 38.99%, turn_prizes 18.01% → 17.12%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: empty 8.57% → 10.16%, decked 22.58% → 21.47%, foe_decked 37.91% → 38.99%, turn_prizes 18.01% → 17.12%.

−Cleffa moves +2.94 pp against the list entering this step, 5.11 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Cleffa: Grasping Draw [] : Draw cards until you have 7 cards in your hand.
Against the start the weighted rate moves +2.94 pp (5.11 combined standard errors, gap SE 0.57%). Against the previous count it moves +2.94 pp (5.11 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +12.00 pp (contribution +0.99 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +6.62 pp (contribution +0.78 pp), Doll +9.75 pp (contribution +0.71 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -2.62 pp (contribution -0.26 pp), Worlds 2026 Hedrick Dragapult -5.37 pp (contribution -0.21 pp), Carpet Set G (Clefairy / Ledian 60) -1.00 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.69 per game. Junk Hunt 2.27 → 3.40 per game. Games with at least one Darkness Energy prized 9.79% → 18.16%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: prizes 6.27% → 4.73%, empty 8.57% → 11.92%, decked 22.58% → 20.93%, foe_decked 37.91% → 40.90%, turn_prizes 18.01% → 15.29%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 4.73%, empty 8.57% → 11.92%, decked 22.58% → 20.93%, foe_decked 37.91% → 40.90%, turn_prizes 18.01% → 15.29%.

−Crushing Hammer moves +1.84 pp against the list entering this step, 3.24 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Crushing Hammer: Flip a coin. If heads, discard an Energy from 1 of your opponent's Pokémon.
Against the start the weighted rate moves +1.84 pp (3.24 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.84 pp (3.24 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +10.88 pp (contribution +0.90 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.62 pp (contribution +0.54 pp), Doll +6.00 pp (contribution +0.44 pp).
Largest losses: Mega Starmie -5.00 pp (contribution -0.38 pp), Carpet Set G (Clefairy / Ledian 60) -1.50 pp (contribution -0.08 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.38 pp (contribution -0.07 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.72 per game. Junk Hunt 2.27 → 3.52 per game. Games with at least one Darkness Energy prized 9.79% → 17.58%. Prized Darkness Energy copies 0.10 → 0.18 per game.
End reasons, weighted: prizes 6.27% → 6.90%, decked 22.58% → 21.37%, foe_decked 37.91% → 39.82%, turn_prizes 18.01% → 17.23%, turn_hp 5.61% → 4.96%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 6.90%, decked 22.58% → 21.37%, foe_decked 37.91% → 39.82%, turn_prizes 18.01% → 17.23%, turn_hp 5.61% → 4.96%.

−Field Blower moves +1.74 pp against the list entering this step, 3.05 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves +1.74 pp (3.05 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.74 pp (3.05 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +7.00 pp (contribution +0.58 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.37 pp (contribution +0.51 pp), Doll +5.13 pp (contribution +0.38 pp).
Largest losses: Mega Starmie -4.00 pp (contribution -0.30 pp), Kecleon -1.50 pp (contribution -0.11 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.38 pp (contribution -0.07 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.74 per game. Junk Hunt 2.27 → 3.59 per game. Games with at least one Darkness Energy prized 9.79% → 18.69%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: prizes 6.27% → 6.99%, empty 8.57% → 7.97%, decked 22.58% → 21.73%, foe_decked 37.91% → 39.61%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 6.99%, empty 8.57% → 7.97%, decked 22.58% → 21.73%, foe_decked 37.91% → 39.61%.

−Igglybuff moves +1.69 pp against the list entering this step, 2.95 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Igglybuff: Bouncy Circle [] : This attack does 30 damage for each of your Benched Pokémon that has a maximum HP of 30.
Against the start the weighted rate moves +1.69 pp (2.95 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.69 pp (2.95 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +6.25 pp (contribution +0.52 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.75 pp (contribution +0.44 pp), Set D Standard 60 (Charm Ogerpon) +4.13 pp (contribution +0.40 pp).
Largest losses: 二森林 -1.75 pp (contribution -0.13 pp), Carpet Set G (Clefairy / Ledian 60) -2.00 pp (contribution -0.10 pp), Worlds 2026 Hedrick Dragapult -1.38 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.73 per game. Junk Hunt 2.27 → 3.58 per game. Games with at least one Darkness Energy prized 9.79% → 18.33%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: foe_decked 37.91% → 39.68%, turn_prizes 18.01% → 17.35%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: foe_decked 37.91% → 39.68%, turn_prizes 18.01% → 17.35%.

−Level Ball moves +1.40 pp against the list entering this step, 2.44 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +1.40 pp (2.44 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.40 pp (2.44 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +5.88 pp (contribution +0.69 pp), Doll +6.37 pp (contribution +0.47 pp), Celebi Mill +4.25 pp (contribution +0.35 pp).
Largest losses: Mega Starmie -4.38 pp (contribution -0.33 pp), Kecleon -2.62 pp (contribution -0.19 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.25 pp (contribution -0.12 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.70 per game. Junk Hunt 2.27 → 3.52 per game. Games with at least one Darkness Energy prized 9.79% → 18.99%. Prized Darkness Energy copies 0.10 → 0.20 per game.
End reasons, weighted: empty 8.57% → 9.29%, decked 22.58% → 21.70%, foe_decked 37.91% → 39.41%, turn_prizes 18.01% → 17.14%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: empty 8.57% → 9.29%, decked 22.58% → 21.70%, foe_decked 37.91% → 39.41%, turn_prizes 18.01% → 17.14%.

−Lillie's Determination moves +0.85 pp against the list entering this step, 1.49 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves +0.85 pp (1.49 combined standard errors, gap SE 0.57%). Against the previous count it moves +0.85 pp (1.49 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.12 pp (contribution +0.48 pp), Celebi Mill +4.88 pp (contribution +0.40 pp), Mill +2.12 pp (contribution +0.27 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -4.75 pp (contribution -0.24 pp), Kecleon -3.12 pp (contribution -0.23 pp), Mega Starmie -2.50 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.70 per game. Junk Hunt 2.27 → 3.49 per game. Games with at least one Darkness Energy prized 9.79% → 17.84%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: empty 8.57% → 10.10%, decked 22.58% → 21.43%, foe_decked 37.91% → 38.78%, turn_prizes 18.01% → 16.96%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: empty 8.57% → 10.10%, decked 22.58% → 21.43%, foe_decked 37.91% → 38.78%, turn_prizes 18.01% → 16.96%.

−Lillie's Poké Doll moves +1.50 pp against the list entering this step, 2.61 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +1.50 pp (2.61 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.50 pp (2.61 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.62 pp (contribution +0.54 pp), Celebi Mill +6.38 pp (contribution +0.53 pp), Doll +5.13 pp (contribution +0.38 pp).
Largest losses: Kecleon -4.00 pp (contribution -0.29 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.25 pp (contribution -0.12 pp), Worlds 2026 Hedrick Dragapult -2.62 pp (contribution -0.10 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.74 per game. Junk Hunt 2.27 → 3.82 per game. Games with at least one Darkness Energy prized 9.79% → 18.11%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: prizes 6.27% → 7.48%, decked 22.58% → 21.71%, foe_decked 37.91% → 39.49%, turn_prizes 18.01% → 16.58%, turn_hp 5.61% → 4.83%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 7.48%, decked 22.58% → 21.71%, foe_decked 37.91% → 39.49%, turn_prizes 18.01% → 16.58%, turn_hp 5.61% → 4.83%.

−Manaphy moves +1.01 pp against the list entering this step, 1.77 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves +1.01 pp (1.77 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.01 pp (1.77 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +7.87 pp (contribution +0.65 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.37 pp (contribution +0.51 pp), Mill +3.50 pp (contribution +0.44 pp).
Largest losses: Mega Starmie -19.25 pp (contribution -1.46 pp), 二森林 -0.37 pp (contribution -0.03 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.80 per game. Junk Hunt 2.27 → 4.11 per game. Games with at least one Darkness Energy prized 9.79% → 18.29%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: prizes 6.27% → 7.11%, empty 8.57% → 9.27%, decked 22.58% → 21.85%, foe_decked 37.91% → 39.46%, turn_prizes 18.01% → 16.98%, turn_hp 5.61% → 4.60%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 7.11%, empty 8.57% → 9.27%, decked 22.58% → 21.85%, foe_decked 37.91% → 39.46%, turn_prizes 18.01% → 16.98%, turn_hp 5.61% → 4.60%.

−Mime Jr. moves +1.07 pp against the list entering this step, 1.87 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Mime Jr.: Mimed Games [] : Your opponent chooses an attack from 1 of their Pokémon in play. Use the chosen attack as this attack.
Against the start the weighted rate moves +1.07 pp (1.87 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.07 pp (1.87 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +5.88 pp (contribution +0.49 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.62 pp (contribution +0.31 pp), Mill +2.00 pp (contribution +0.25 pp).
Largest losses: Kecleon -3.38 pp (contribution -0.25 pp), Carpet Set G (Clefairy / Ledian 60) -3.00 pp (contribution -0.15 pp), Worlds 2026 Hedrick Dragapult -3.38 pp (contribution -0.13 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.75 per game. Junk Hunt 2.27 → 3.66 per game. Games with at least one Darkness Energy prized 9.79% → 18.29%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: prizes 6.27% → 5.75%, empty 8.57% → 9.08%, decked 22.58% → 22.03%, foe_decked 37.91% → 39.06%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 5.75%, empty 8.57% → 9.08%, decked 22.58% → 22.03%, foe_decked 37.91% → 39.06%.

−Nincada moves +2.20 pp against the list entering this step, 3.84 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Nincada: Fury Swipes [Colorless] 10: Flip 3 coins. This attack does 10 damage for each heads.
Against the start the weighted rate moves +2.20 pp (3.84 combined standard errors, gap SE 0.57%). Against the previous count it moves +2.20 pp (3.84 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.87 pp (contribution +0.57 pp), Doll +7.13 pp (contribution +0.52 pp), Set D Standard 60 (Charm Ogerpon) +4.63 pp (contribution +0.45 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -2.00 pp (contribution -0.10 pp), Kecleon -1.37 pp (contribution -0.10 pp), Set M Standard 60 (Mew ex / Spiky Energy) -0.75 pp (contribution -0.04 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.74 per game. Junk Hunt 2.27 → 3.71 per game. Games with at least one Darkness Energy prized 9.79% → 18.21%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: prizes 6.27% → 7.35%, empty 8.57% → 7.62%, foe_decked 37.91% → 40.20%, turn_prizes 18.01% → 17.24%, turn_hp 5.61% → 4.80%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 7.35%, empty 8.57% → 7.62%, foe_decked 37.91% → 40.20%, turn_prizes 18.01% → 17.24%, turn_hp 5.61% → 4.80%.

−Puzzle of Time moves +0.77 pp against the list entering this step, 1.34 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves +0.77 pp (1.34 combined standard errors, gap SE 0.57%). Against the previous count it moves +0.77 pp (1.34 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.75 pp (contribution +0.44 pp), Celebi Mill +3.38 pp (contribution +0.28 pp), Set D Standard 60 (Charm Ogerpon) +2.63 pp (contribution +0.26 pp).
Largest losses: Kecleon -4.75 pp (contribution -0.35 pp), Carpet Set G (Clefairy / Ledian 60) -6.25 pp (contribution -0.32 pp), Mega Starmie -3.12 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.73 per game. Junk Hunt 2.27 → 3.66 per game. Games with at least one Darkness Energy prized 9.79% → 17.80%. Prized Darkness Energy copies 0.10 → 0.18 per game.
End reasons, weighted: prizes 6.27% → 6.84%, decked 22.58% → 21.68%, foe_decked 37.91% → 38.77%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 6.84%, decked 22.58% → 21.68%, foe_decked 37.91% → 38.77%.

−Rescue Carrier moves +2.22 pp against the list entering this step, 3.90 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves +2.22 pp (3.90 combined standard errors, gap SE 0.57%). Against the previous count it moves +2.22 pp (3.90 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +6.25 pp (contribution +0.52 pp), Doll +6.37 pp (contribution +0.47 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.38 pp (contribution +0.40 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -1.88 pp (contribution -0.07 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.71 per game. Junk Hunt 2.27 → 3.54 per game. Games with at least one Darkness Energy prized 9.79% → 17.75%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: prizes 6.27% → 5.16%, empty 8.57% → 9.46%, decked 22.58% → 21.91%, foe_decked 37.91% → 40.26%, turn_prizes 18.01% → 17.49%, turn_hp 5.61% → 5.01%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 5.16%, empty 8.57% → 9.46%, decked 22.58% → 21.91%, foe_decked 37.91% → 40.26%, turn_prizes 18.01% → 17.49%, turn_hp 5.61% → 5.01%.

−Robo Substitute Team Flare Gear moves +1.45 pp against the list entering this step, 2.54 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +1.45 pp (2.54 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.45 pp (2.54 combined standard errors, gap SE 0.57%).
Largest gains: Doll +8.75 pp (contribution +0.64 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +5.25 pp (contribution +0.62 pp), Celebi Mill +6.88 pp (contribution +0.57 pp).
Largest losses: Kecleon -2.50 pp (contribution -0.18 pp), Carpet Set G (Clefairy / Ledian 60) -2.62 pp (contribution -0.14 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.50 pp (contribution -0.13 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.74 per game. Junk Hunt 2.27 → 3.86 per game. Games with at least one Darkness Energy prized 9.79% → 18.50%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: prizes 6.27% → 7.09%, empty 8.57% → 9.28%, decked 22.58% → 22.02%, foe_decked 37.91% → 39.27%, turn_prizes 18.01% → 16.62%, turn_hp 5.61% → 5.08%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 7.09%, empty 8.57% → 9.28%, decked 22.58% → 22.02%, foe_decked 37.91% → 39.27%, turn_prizes 18.01% → 16.62%, turn_hp 5.61% → 5.08%.

−Shedinja moves +1.56 pp against the list entering this step, 2.73 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless] : Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves +1.56 pp (2.73 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.56 pp (2.73 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +7.50 pp (contribution +0.62 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.87 pp (contribution +0.57 pp), Doll +6.13 pp (contribution +0.45 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.75 pp (contribution -0.31 pp), Kecleon -2.88 pp (contribution -0.21 pp), 二森林 -1.25 pp (contribution -0.10 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.72 per game. Junk Hunt 2.27 → 3.57 per game. Games with at least one Darkness Energy prized 9.79% → 17.66%. Prized Darkness Energy copies 0.10 → 0.18 per game.
End reasons, weighted: prizes 6.27% → 7.30%, empty 8.57% → 7.92%, decked 22.58% → 21.86%, foe_decked 37.91% → 39.38%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 7.30%, empty 8.57% → 7.92%, decked 22.58% → 21.86%, foe_decked 37.91% → 39.38%.

−Slumbering Forest moves +1.36 pp against the list entering this step, 2.40 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves +1.36 pp (2.40 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.36 pp (2.40 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +7.75 pp (contribution +0.64 pp), 二森林 +4.00 pp (contribution +0.31 pp), Mill +2.12 pp (contribution +0.27 pp).
Largest losses: Kecleon -2.62 pp (contribution -0.19 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.00 pp (contribution -0.16 pp), Set D Standard 60 (Charm Ogerpon) -0.62 pp (contribution -0.06 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.72 per game. Junk Hunt 2.27 → 3.60 per game. Games with at least one Darkness Energy prized 9.79% → 17.94%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: prizes 6.27% → 7.15%, decked 22.58% → 21.40%, foe_decked 37.91% → 39.48%, turn_prizes 18.01% → 17.33%, turn_hp 5.61% → 5.07%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 7.15%, decked 22.58% → 21.40%, foe_decked 37.91% → 39.48%, turn_prizes 18.01% → 17.33%, turn_hp 5.61% → 5.07%.

−Snorlax Doll moves +2.10 pp against the list entering this step, 3.66 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +2.10 pp (3.66 combined standard errors, gap SE 0.57%). Against the previous count it moves +2.10 pp (3.66 combined standard errors, gap SE 0.57%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +6.00 pp (contribution +0.70 pp), Celebi Mill +6.63 pp (contribution +0.55 pp), Doll +4.75 pp (contribution +0.35 pp).
Largest losses: Kecleon -2.25 pp (contribution -0.16 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.62 pp (contribution -0.14 pp), Worlds 2026 Hedrick Dragapult -1.38 pp (contribution -0.05 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.73 per game. Junk Hunt 2.27 → 3.68 per game. Games with at least one Darkness Energy prized 9.79% → 18.07%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: decked 22.58% → 21.74%, foe_decked 37.91% → 40.22%, turn_prizes 18.01% → 17.24%, turn_hp 5.61% → 5.02%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: decked 22.58% → 21.74%, foe_decked 37.91% → 40.22%, turn_prizes 18.01% → 17.24%, turn_hp 5.61% → 5.02%.

−Switch moves +1.75 pp against the list entering this step, 3.07 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves +1.75 pp (3.07 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.75 pp (3.07 combined standard errors, gap SE 0.57%).
Largest gains: Celebi Mill +9.38 pp (contribution +0.78 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +6.12 pp (contribution +0.72 pp), Doll +5.88 pp (contribution +0.43 pp).
Largest losses: 二森林 -1.75 pp (contribution -0.13 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.50 pp (contribution -0.13 pp), Carpet Set G (Clefairy / Ledian 60) -2.50 pp (contribution -0.13 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.73 per game. Junk Hunt 2.27 → 3.46 per game. Games with at least one Darkness Energy prized 9.79% → 18.48%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: decked 22.58% → 21.87%, foe_decked 37.91% → 39.64%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: decked 22.58% → 21.87%, foe_decked 37.91% → 39.64%.

−Team Rocket's Handiwork moves -1.27 pp against the list entering this step, -2.26 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -1.27 pp (-2.26 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.27 pp (-2.26 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.50 pp (contribution +0.31 pp), Unlimited 60 (Ambipom Hand Fling) +1.00 pp (contribution +0.04 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.13 pp (contribution +0.01 pp).
Largest losses: Kecleon -6.13 pp (contribution -0.45 pp), Set D Standard 60 (Charm Ogerpon) -4.25 pp (contribution -0.41 pp), 二森林 -3.88 pp (contribution -0.30 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.73 per game. Junk Hunt 2.27 → 3.65 per game. Games with at least one Darkness Energy prized 9.79% → 18.52%. Prized Darkness Energy copies 0.10 → 0.19 per game.
End reasons, weighted: foe_decked 37.91% → 36.58%, turn_prizes 18.01% → 19.38%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: foe_decked 37.91% → 36.58%, turn_prizes 18.01% → 19.38%.

−Team Rocket's Petrel moves +1.25 pp against the list entering this step, 2.20 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +1.25 pp (2.20 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.25 pp (2.20 combined standard errors, gap SE 0.57%).
Largest gains: Doll +5.63 pp (contribution +0.41 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.50 pp (contribution +0.41 pp), Celebi Mill +3.25 pp (contribution +0.27 pp).
Largest losses: Kecleon -3.38 pp (contribution -0.25 pp), Worlds 2026 Hedrick Dragapult -4.38 pp (contribution -0.17 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.25 pp (contribution -0.12 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.46 → 0.74 per game. Junk Hunt 2.27 → 3.66 per game. Games with at least one Darkness Energy prized 9.79% → 18.70%. Prized Darkness Energy copies 0.10 → 0.20 per game.
End reasons, weighted: prizes 6.27% → 6.92%, decked 22.58% → 22.05%, foe_decked 37.91% → 39.23%, turn_hp 5.61% → 4.99%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.27% → 6.92%, decked 22.58% → 22.05%, foe_decked 37.91% → 39.23%, turn_hp 5.61% → 4.99%.

## Step 3

List entering this step has 2 Darkness Energy, weighted 43.75% ± 0.42%. Each row replaces one copy of that card with Darkness Energy.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | On Sableye | Junk Hunt | Prized games |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crushing Hammer | 2 | 44.18% | 0.42% | 60.39% | Mill 4.00% | +0.44 pp | 0.94 | 4.49 | 26.20% |
| Cleffa | 1 | 44.15% | 0.42% | 60.49% | Mill 5.12% | +0.41 pp | 0.92 | 4.54 | 25.65% |
| Team Rocket's Petrel | 1 | 44.14% | 0.42% | 60.28% | Mill 5.88% | +0.39 pp | 0.96 | 4.81 | 26.20% |
| Slumbering Forest | 2 | 44.09% | 0.42% | 60.55% | Mill 4.88% | +0.34 pp | 0.95 | 4.63 | 26.49% |
| Battle Cage | 3 | 43.96% | 0.42% | 60.28% | Mill 4.88% | +0.21 pp | 0.93 | 4.58 | 26.62% |
| Shedinja | 1 | 43.91% | 0.42% | 60.16% | Mill 4.75% | +0.16 pp | 0.93 | 4.51 | 25.94% |
| Snorlax Doll | 2 | 43.89% | 0.42% | 60.28% | Mill 4.75% | +0.14 pp | 0.95 | 4.75 | 26.17% |
| Switch | 1 | 43.76% | 0.42% | 60.15% | Mill 4.88% | +0.01 pp | 0.95 | 4.44 | 25.70% |
| Rescue Carrier | 2 | 43.64% | 0.42% | 60.16% | Mill 5.25% | -0.11 pp | 0.91 | 4.52 | 26.16% |
| Field Blower | 1 | 43.61% | 0.42% | 60.17% | Mill 4.50% | -0.14 pp | 0.92 | 4.49 | 25.54% |
| Nincada | 1 | 43.55% | 0.42% | 60.08% | Mill 5.50% | -0.19 pp | 0.96 | 4.73 | 25.90% |
| Manaphy | 1 | 43.27% | 0.42% | 59.83% | Mill 5.12% | -0.48 pp | 1.01 | 5.29 | 26.14% |
| Arven | 1 | 43.25% | 0.42% | 59.72% | Mill 5.00% | -0.49 pp | 0.94 | 4.75 | 26.08% |
| Robo Substitute Team Flare Gear | 4 | 43.24% | 0.42% | 59.82% | Mill 5.38% | -0.51 pp | 0.96 | 4.82 | 25.56% |
| Igglybuff | 3 | 43.22% | 0.42% | 59.67% | Mill 4.75% | -0.52 pp | 0.95 | 4.60 | 25.46% |
| Lillie's Poké Doll | 4 | 42.86% | 0.42% | 59.55% | Mill 5.50% | -0.89 pp | 0.96 | 4.77 | 26.49% |
| Buddy-Buddy Poffin | 2 | 42.82% | 0.42% | 59.37% | Mill 5.50% | -0.93 pp | 0.89 | 4.34 | 25.97% |
| Level Ball | 2 | 42.81% | 0.42% | 59.39% | Mill 5.25% | -0.93 pp | 0.92 | 4.48 | 26.43% |
| Mime Jr. | 2 | 42.74% | 0.42% | 59.35% | Mill 4.88% | -1.01 pp | 0.99 | 4.77 | 26.28% |
| Cursed Shovel | 3 | 42.58% | 0.42% | 59.36% | Mill 5.75% | -1.17 pp | 0.94 | 4.55 | 25.72% |
| Sableye | 2 | 42.56% | 0.41% | 59.42% | Mill 3.88% | -1.19 pp | 0.67 | 3.50 | 25.79% |
| Puzzle of Time | 4 | 42.47% | 0.42% | 59.12% | Mill 4.00% | -1.27 pp | 0.94 | 4.50 | 25.94% |
| VS Seeker | 4 | 41.92% | 0.41% | 59.15% | Mill 4.75% | -1.82 pp | 0.95 | 4.56 | 25.46% |
| Lillie's Determination | 4 | 41.87% | 0.41% | 58.73% | Mill 4.88% | -1.88 pp | 0.89 | 4.31 | 25.63% |
| Life Dew | 1 | 41.71% | 0.41% | 58.52% | Mill 4.50% | -2.04 pp | 0.93 | 4.56 | 25.69% |
| Team Rocket's Handiwork | 4 | 40.58% | 0.41% | 57.75% | Mill 5.12% | -3.17 pp | 0.94 | 4.49 | 25.17% |

Kept −Crushing Hammer for Darkness Energy at 44.18% (+0.44 pp against the previous count, 0.75 combined standard errors).

Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Crushing Hammer: Flip a coin. If heads, discard an Energy from 1 of your opponent's Pokémon.
Against the start the weighted rate moves +4.59 pp (8.00 combined standard errors, gap SE 0.57%). Against the previous count it moves +0.44 pp (0.75 combined standard errors, gap SE 0.58%).
Largest gains: Celebi Mill +7.37 pp (contribution +0.61 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.00 pp (contribution +0.35 pp), Doll +3.50 pp (contribution +0.26 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -6.25 pp (contribution -0.32 pp), Set D Standard 60 (Charm Ogerpon) -2.75 pp (contribution -0.27 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.25 pp (contribution -0.12 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.94 per game. Junk Hunt 3.80 → 4.49 per game. Games with at least one Darkness Energy prized 18.37% → 26.20%. Prized Darkness Energy copies 0.19 → 0.28 per game.
End reasons, weighted: decked 21.13% → 20.36%, foe_decked 42.12% → 42.72%.
The energy counters moved, and the weighted rate did not move by a combined standard error.

−Buddy-Buddy Poffin moves -0.93 pp against the list entering this step, -1.58 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves +3.23 pp (5.61 combined standard errors, gap SE 0.58%). Against the previous count it moves -0.93 pp (-1.58 combined standard errors, gap SE 0.58%).
Largest gains: Doll +4.75 pp (contribution +0.35 pp), Mill +1.75 pp (contribution +0.22 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.75 pp (contribution +0.09 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -7.25 pp (contribution -0.37 pp), Mega Starmie -4.13 pp (contribution -0.31 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.00 pp (contribution -0.27 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.89 per game. Junk Hunt 3.80 → 4.34 per game. Games with at least one Darkness Energy prized 18.37% → 25.97%. Prized Darkness Energy copies 0.19 → 0.28 per game.
End reasons, weighted: prizes 6.13% → 5.40%, empty 9.11% → 10.46%, foe_decked 42.12% → 41.21%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.13% → 5.40%, empty 9.11% → 10.46%, foe_decked 42.12% → 41.21%.

−Cursed Shovel moves -1.17 pp against the list entering this step, -2.01 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves +2.99 pp (5.22 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.17 pp (-2.01 combined standard errors, gap SE 0.58%).
Largest gains: Doll +4.13 pp (contribution +0.30 pp), Mill +2.00 pp (contribution +0.25 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -5.25 pp (contribution -0.51 pp), 二森林 -4.63 pp (contribution -0.36 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.63 pp (contribution -0.25 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.94 per game. Junk Hunt 3.80 → 4.55 per game. Games with at least one Darkness Energy prized 18.37% → 25.72%. Prized Darkness Energy copies 0.19 → 0.28 per game.
End reasons, weighted: foe_decked 42.12% → 41.03%, turn_prizes 15.89% → 17.41%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: foe_decked 42.12% → 41.03%, turn_prizes 15.89% → 17.41%.

−Level Ball moves -0.93 pp against the list entering this step, -1.60 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +3.22 pp (5.59 combined standard errors, gap SE 0.58%). Against the previous count it moves -0.93 pp (-1.60 combined standard errors, gap SE 0.59%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +4.50 pp (contribution +0.53 pp), Doll +6.50 pp (contribution +0.48 pp), Mill +1.50 pp (contribution +0.19 pp).
Largest losses: 二森林 -5.75 pp (contribution -0.44 pp), Set D Standard 60 (Charm Ogerpon) -3.75 pp (contribution -0.36 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.63 pp (contribution -0.35 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.92 per game. Junk Hunt 3.80 → 4.48 per game. Games with at least one Darkness Energy prized 18.37% → 26.43%. Prized Darkness Energy copies 0.19 → 0.29 per game.
End reasons, weighted: empty 9.11% → 10.38%, foe_decked 42.12% → 41.18%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 9.11% → 10.38%, foe_decked 42.12% → 41.18%.

−Life Dew moves -2.04 pp against the list entering this step, -3.52 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves +2.11 pp (3.71 combined standard errors, gap SE 0.57%). Against the previous count it moves -2.04 pp (-3.52 combined standard errors, gap SE 0.58%).
Largest gains: Doll +7.63 pp (contribution +0.56 pp), Mill +0.75 pp (contribution +0.09 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -11.50 pp (contribution -0.62 pp), Carpet Set G (Clefairy / Ledian 60) -9.63 pp (contribution -0.50 pp), Mega Starmie -6.37 pp (contribution -0.48 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.93 per game. Junk Hunt 3.80 → 4.56 per game. Games with at least one Darkness Energy prized 18.37% → 25.69%. Prized Darkness Energy copies 0.19 → 0.28 per game.
End reasons, weighted: prizes 6.13% → 9.15%, empty 9.11% → 8.48%, foe_decked 42.12% → 40.21%, turn_hp 4.70% → 4.00%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.13% → 9.15%, empty 9.11% → 8.48%, foe_decked 42.12% → 40.21%, turn_hp 4.70% → 4.00%.

−Lillie's Determination moves -1.88 pp against the list entering this step, -3.24 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves +2.28 pp (4.01 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.88 pp (-3.24 combined standard errors, gap SE 0.58%).
Largest gains: Doll +6.00 pp (contribution +0.44 pp), Mill +1.13 pp (contribution +0.14 pp), Unlimited 60 (Ambipom Hand Fling) +0.50 pp (contribution +0.02 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.88 pp (contribution -0.47 pp), Worlds 2026 Hedrick Dragapult -9.50 pp (contribution -0.37 pp), 二森林 -4.63 pp (contribution -0.36 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.89 per game. Junk Hunt 3.80 → 4.31 per game. Games with at least one Darkness Energy prized 18.37% → 25.63%. Prized Darkness Energy copies 0.19 → 0.28 per game.
End reasons, weighted: empty 9.11% → 10.87%, foe_decked 42.12% → 40.11%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 9.11% → 10.87%, foe_decked 42.12% → 40.11%.

−Lillie's Poké Doll moves -0.89 pp against the list entering this step, -1.53 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +3.27 pp (5.69 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.89 pp (-1.53 combined standard errors, gap SE 0.58%).
Largest gains: Doll +4.63 pp (contribution +0.34 pp), Mill +1.75 pp (contribution +0.22 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.62 pp (contribution +0.19 pp).
Largest losses: Mega Starmie -4.38 pp (contribution -0.33 pp), Kecleon -4.50 pp (contribution -0.33 pp), Set D Standard 60 (Charm Ogerpon) -3.12 pp (contribution -0.30 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.96 per game. Junk Hunt 3.80 → 4.77 per game. Games with at least one Darkness Energy prized 18.37% → 26.49%. Prized Darkness Energy copies 0.19 → 0.29 per game.
End reasons, weighted: prizes 6.13% → 6.71%, empty 9.11% → 10.33%, foe_decked 42.12% → 41.48%, turn_prizes 15.89% → 15.34%, turn_hp 4.70% → 4.17%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.13% → 6.71%, empty 9.11% → 10.33%, foe_decked 42.12% → 41.48%, turn_prizes 15.89% → 15.34%, turn_hp 4.70% → 4.17%.

−Mime Jr. moves -1.01 pp against the list entering this step, -1.74 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Mime Jr.: Mimed Games [] : Your opponent chooses an attack from 1 of their Pokémon in play. Use the chosen attack as this attack.
Against the start the weighted rate moves +3.14 pp (5.48 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.01 pp (-1.74 combined standard errors, gap SE 0.58%).
Largest gains: Doll +2.38 pp (contribution +0.17 pp), Mill +1.13 pp (contribution +0.14 pp), Kecleon +1.12 pp (contribution +0.08 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -8.38 pp (contribution -0.43 pp), 二森林 -2.75 pp (contribution -0.21 pp), Unlimited 60 (Ambipom Hand Fling) -4.63 pp (contribution -0.18 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.99 per game. Junk Hunt 3.80 → 4.77 per game. Games with at least one Darkness Energy prized 18.37% → 26.28%. Prized Darkness Energy copies 0.19 → 0.29 per game.
End reasons, weighted: prizes 6.13% → 4.90%, empty 9.11% → 10.27%, foe_decked 42.12% → 41.12%, turn_prizes 15.89% → 17.01%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.13% → 4.90%, empty 9.11% → 10.27%, foe_decked 42.12% → 41.12%, turn_prizes 15.89% → 17.01%.

−Puzzle of Time moves -1.27 pp against the list entering this step, -2.19 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves +2.88 pp (5.04 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.27 pp (-2.19 combined standard errors, gap SE 0.58%).
Largest gains: Doll +3.63 pp (contribution +0.27 pp), Mega Starmie +1.00 pp (contribution +0.08 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -8.75 pp (contribution -0.45 pp), 二森林 -5.50 pp (contribution -0.42 pp), Worlds 2026 Hedrick Dragapult -5.62 pp (contribution -0.22 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.94 per game. Junk Hunt 3.80 → 4.50 per game. Games with at least one Darkness Energy prized 18.37% → 25.94%. Prized Darkness Energy copies 0.19 → 0.28 per game.
End reasons, weighted: foe_decked 42.12% → 40.98%, turn_prizes 15.89% → 16.64%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: foe_decked 42.12% → 40.98%, turn_prizes 15.89% → 16.64%.

−Sableye moves -1.19 pp against the list entering this step, -2.05 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness] : Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves +2.97 pp (5.20 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.19 pp (-2.05 combined standard errors, gap SE 0.58%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.37 pp (contribution +0.16 pp), Kecleon +1.87 pp (contribution +0.14 pp), Doll +0.88 pp (contribution +0.06 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.50 pp (contribution -0.44 pp), Celebi Mill -3.75 pp (contribution -0.31 pp), 二森林 -2.88 pp (contribution -0.22 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.67 per game. Junk Hunt 3.80 → 3.50 per game. Games with at least one Darkness Energy prized 18.37% → 25.79%. Prized Darkness Energy copies 0.19 → 0.28 per game.
End reasons, weighted: prizes 6.13% → 4.52%, empty 9.11% → 11.66%, foe_decked 42.12% → 41.27%.
The sample does not show Darkness Energy attaching to Sableye more often, and it does not show Junk Hunt resolving more often.

−Team Rocket's Handiwork moves -3.17 pp against the list entering this step, -5.50 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves +0.99 pp (1.74 combined standard errors, gap SE 0.57%). Against the previous count it moves -3.17 pp (-5.50 combined standard errors, gap SE 0.58%).
Largest gains: Mill +1.37 pp (contribution +0.17 pp), Doll +1.62 pp (contribution +0.12 pp).
Largest losses: Mega Starmie -6.75 pp (contribution -0.51 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.50 pp), Kecleon -5.50 pp (contribution -0.40 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.94 per game. Junk Hunt 3.80 → 4.49 per game. Games with at least one Darkness Energy prized 18.37% → 25.17%. Prized Darkness Energy copies 0.19 → 0.28 per game.
End reasons, weighted: foe_decked 42.12% → 38.84%, turn_prizes 15.89% → 18.04%, turn_hp 4.70% → 5.40%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: foe_decked 42.12% → 38.84%, turn_prizes 15.89% → 18.04%, turn_hp 4.70% → 5.40%.

−VS Seeker moves -1.82 pp against the list entering this step, -3.16 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves +2.33 pp (4.12 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.82 pp (-3.16 combined standard errors, gap SE 0.58%).
Largest gains: Doll +2.12 pp (contribution +0.16 pp), Mill +1.00 pp (contribution +0.13 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.38 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.13 pp (contribution -0.48 pp), Celebi Mill -4.13 pp (contribution -0.34 pp), Mega Starmie -3.75 pp (contribution -0.28 pp).
The unweighted mean would keep −Slumbering Forest at 60.55%.
Darkness attached to Sableye 0.74 → 0.95 per game. Junk Hunt 3.80 → 4.56 per game. Games with at least one Darkness Energy prized 18.37% → 25.46%. Prized Darkness Energy copies 0.19 → 0.28 per game.
End reasons, weighted: foe_decked 42.12% → 40.37%, turn_prizes 15.89% → 17.71%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: foe_decked 42.12% → 40.37%, turn_prizes 15.89% → 17.71%.

## Step 4

List entering this step has 3 Darkness Energy, weighted 44.18% ± 0.42%. Each row replaces one copy of that card with Darkness Energy.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | On Sableye | Junk Hunt | Prized games |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Crushing Hammer | 1 | 45.34% | 0.42% | 61.35% | Mill 3.75% | +1.16 pp | 1.09 | 5.17 | 32.59% |
| Cleffa | 1 | 45.10% | 0.42% | 61.17% | Mill 4.25% | +0.91 pp | 1.08 | 5.22 | 32.62% |
| Nincada | 1 | 45.02% | 0.42% | 60.99% | Mill 4.00% | +0.84 pp | 1.11 | 5.35 | 32.44% |
| Slumbering Forest | 2 | 45.00% | 0.42% | 61.04% | Mill 4.38% | +0.81 pp | 1.09 | 5.21 | 33.30% |
| Rescue Carrier | 2 | 44.95% | 0.42% | 60.92% | Mill 6.50% | +0.77 pp | 1.03 | 5.10 | 32.87% |
| Snorlax Doll | 2 | 44.83% | 0.42% | 60.87% | Mill 4.62% | +0.64 pp | 1.09 | 5.30 | 32.90% |
| Field Blower | 1 | 44.61% | 0.42% | 60.74% | Mill 5.12% | +0.43 pp | 1.08 | 5.24 | 32.86% |
| Team Rocket's Petrel | 1 | 44.41% | 0.42% | 60.57% | Mill 4.38% | +0.23 pp | 1.09 | 5.17 | 32.63% |
| Igglybuff | 3 | 44.07% | 0.42% | 60.42% | Mill 4.12% | -0.12 pp | 1.07 | 5.19 | 32.96% |
| Battle Cage | 3 | 43.99% | 0.42% | 60.12% | Mill 4.50% | -0.19 pp | 1.08 | 5.17 | 32.78% |
| Robo Substitute Team Flare Gear | 4 | 43.83% | 0.42% | 60.11% | Mill 4.25% | -0.35 pp | 1.08 | 5.29 | 32.67% |
| Level Ball | 2 | 43.81% | 0.42% | 60.17% | Mill 5.12% | -0.37 pp | 1.07 | 5.04 | 32.52% |
| Lillie's Determination | 4 | 43.75% | 0.42% | 59.93% | Mill 6.00% | -0.43 pp | 1.03 | 4.92 | 32.76% |
| Cursed Shovel | 3 | 43.66% | 0.42% | 60.12% | Mill 5.25% | -0.53 pp | 1.08 | 5.08 | 32.27% |
| Manaphy | 1 | 43.57% | 0.42% | 59.94% | Mill 4.88% | -0.61 pp | 1.17 | 6.00 | 32.89% |
| Shedinja | 1 | 43.55% | 0.42% | 59.85% | Mill 4.88% | -0.64 pp | 1.07 | 5.11 | 33.15% |
| Switch | 1 | 43.54% | 0.42% | 60.08% | Mill 3.62% | -0.64 pp | 1.08 | 4.93 | 33.48% |
| Lillie's Poké Doll | 4 | 43.48% | 0.42% | 60.00% | Mill 4.88% | -0.70 pp | 1.10 | 5.32 | 32.92% |
| Life Dew | 1 | 43.41% | 0.42% | 59.65% | Mill 5.38% | -0.77 pp | 1.08 | 5.14 | 32.70% |
| Puzzle of Time | 4 | 43.38% | 0.41% | 59.97% | Mill 3.88% | -0.80 pp | 1.09 | 5.01 | 32.26% |
| Arven | 1 | 43.22% | 0.42% | 59.60% | Mill 4.62% | -0.96 pp | 1.08 | 5.20 | 32.77% |
| Mime Jr. | 2 | 43.18% | 0.42% | 59.65% | Mill 3.25% | -1.01 pp | 1.12 | 5.18 | 32.81% |
| Buddy-Buddy Poffin | 2 | 42.30% | 0.41% | 58.97% | Mill 3.88% | -1.88 pp | 1.00 | 4.78 | 33.39% |
| Sableye | 2 | 41.81% | 0.41% | 58.78% | Mill 3.50% | -2.37 pp | 0.75 | 3.93 | 33.54% |
| VS Seeker | 4 | 41.81% | 0.41% | 58.89% | Mill 3.88% | -2.37 pp | 1.09 | 5.10 | 32.29% |
| Team Rocket's Handiwork | 4 | 40.50% | 0.41% | 57.60% | Mill 4.38% | -3.68 pp | 1.10 | 5.18 | 32.12% |

Kept −Crushing Hammer for Darkness Energy at 45.34% (+1.16 pp against the previous count, 1.98 combined standard errors).

Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Crushing Hammer: Flip a coin. If heads, discard an Energy from 1 of your opponent's Pokémon.
Against the start the weighted rate moves +5.75 pp (10.02 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.16 pp (1.98 combined standard errors, gap SE 0.59%).
Largest gains: 二森林 +5.00 pp (contribution +0.39 pp), Doll +3.50 pp (contribution +0.26 pp), Set D Standard 60 (Charm Ogerpon) +2.37 pp (contribution +0.23 pp).
Largest losses: Kecleon -4.00 pp (contribution -0.29 pp), Mega Starmie -2.50 pp (contribution -0.19 pp), Mill -0.25 pp (contribution -0.03 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.09 per game. Junk Hunt 4.49 → 5.17 per game. Games with at least one Darkness Energy prized 26.20% → 32.59%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: decked 20.36% → 19.73%, foe_decked 42.72% → 44.01%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: decked 20.36% → 19.73%, foe_decked 42.72% → 44.01%.

−Arven moves -0.96 pp against the list entering this step, -1.63 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +3.63 pp (6.33 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.96 pp (-1.63 combined standard errors, gap SE 0.59%).
Largest gains: Doll +3.63 pp (contribution +0.27 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.37 pp (contribution +0.16 pp), Mill +0.62 pp (contribution +0.08 pp).
Largest losses: Celebi Mill -4.87 pp (contribution -0.40 pp), Mega Starmie -4.13 pp (contribution -0.31 pp), Set D Standard 60 (Charm Ogerpon) -2.62 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.08 per game. Junk Hunt 4.49 → 5.20 per game. Games with at least one Darkness Energy prized 26.20% → 32.77%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: prizes 6.45% → 7.02%, empty 8.99% → 9.78%, foe_decked 42.72% → 41.86%, turn_hp 4.64% → 4.14%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.45% → 7.02%, empty 8.99% → 9.78%, foe_decked 42.72% → 41.86%, turn_hp 4.64% → 4.14%.

−Buddy-Buddy Poffin moves -1.88 pp against the list entering this step, -3.23 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves +2.71 pp (4.75 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.88 pp (-3.23 combined standard errors, gap SE 0.58%).
Largest gains: Doll +1.50 pp (contribution +0.11 pp), Unlimited 60 (Ambipom Hand Fling) +0.50 pp (contribution +0.02 pp).
Largest losses: Celebi Mill -6.13 pp (contribution -0.51 pp), Mega Starmie -6.00 pp (contribution -0.45 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.25 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.00 per game. Junk Hunt 4.49 → 4.78 per game. Games with at least one Darkness Energy prized 26.20% → 33.39%. Prized Darkness Energy copies 0.28 → 0.38 per game.
End reasons, weighted: prizes 6.45% → 5.90%, empty 8.99% → 11.71%, foe_decked 42.72% → 40.96%, turn_prizes 16.29% → 15.72%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.45% → 5.90%, empty 8.99% → 11.71%, foe_decked 42.72% → 40.96%, turn_prizes 16.29% → 15.72%.

−Cleffa moves +0.91 pp against the list entering this step, 1.56 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Cleffa: Grasping Draw [] : Draw cards until you have 7 cards in your hand.
Against the start the weighted rate moves +5.51 pp (9.60 combined standard errors, gap SE 0.57%). Against the previous count it moves +0.91 pp (1.56 combined standard errors, gap SE 0.59%).
Largest gains: Doll +7.62 pp (contribution +0.56 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.38 pp (contribution +0.40 pp), Unlimited 60 (Ambipom Hand Fling) +3.63 pp (contribution +0.14 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.62 pp (contribution -0.45 pp), Carpet Set G (Clefairy / Ledian 60) -1.13 pp (contribution -0.06 pp), Mega Starmie -0.50 pp (contribution -0.04 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.08 per game. Junk Hunt 4.49 → 5.22 per game. Games with at least one Darkness Energy prized 26.20% → 32.62%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: prizes 6.45% → 4.10%, empty 8.99% → 13.25%, foe_decked 42.72% → 43.53%, turn_prizes 16.29% → 14.31%, turn_hp 4.64% → 4.06%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.45% → 4.10%, empty 8.99% → 13.25%, foe_decked 42.72% → 43.53%, turn_prizes 16.29% → 14.31%, turn_hp 4.64% → 4.06%.

−Life Dew moves -0.77 pp against the list entering this step, -1.31 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves +3.82 pp (6.63 combined standard errors, gap SE 0.58%). Against the previous count it moves -0.77 pp (-1.31 combined standard errors, gap SE 0.59%).
Largest gains: Doll +4.00 pp (contribution +0.29 pp), 二森林 +2.88 pp (contribution +0.22 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.62 pp (contribution +0.19 pp).
Largest losses: Celebi Mill -6.25 pp (contribution -0.52 pp), Mega Starmie -6.25 pp (contribution -0.47 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.38 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.08 per game. Junk Hunt 4.49 → 5.14 per game. Games with at least one Darkness Energy prized 26.20% → 32.70%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: prizes 6.45% → 9.65%, empty 8.99% → 8.31%, foe_decked 42.72% → 41.95%, turn_prizes 16.29% → 15.27%, turn_hp 4.64% → 3.82%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.45% → 9.65%, empty 8.99% → 8.31%, foe_decked 42.72% → 41.95%, turn_prizes 16.29% → 15.27%, turn_hp 4.64% → 3.82%.

−Lillie's Poké Doll moves -0.70 pp against the list entering this step, -1.20 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +3.89 pp (6.81 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.70 pp (-1.20 combined standard errors, gap SE 0.58%).
Largest gains: Doll +4.37 pp (contribution +0.32 pp), Unlimited 60 (Ambipom Hand Fling) +5.50 pp (contribution +0.22 pp), Mill +0.88 pp (contribution +0.11 pp).
Largest losses: Celebi Mill -5.75 pp (contribution -0.48 pp), Mega Starmie -5.63 pp (contribution -0.43 pp), Set D Standard 60 (Charm Ogerpon) -1.87 pp (contribution -0.18 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.10 per game. Junk Hunt 4.49 → 5.32 per game. Games with at least one Darkness Energy prized 26.20% → 32.92%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: prizes 6.45% → 7.20%, empty 8.99% → 10.54%, foe_decked 42.72% → 41.95%, turn_prizes 16.29% → 15.02%, turn_hp 4.64% → 3.97%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.45% → 7.20%, empty 8.99% → 10.54%, foe_decked 42.72% → 41.95%, turn_prizes 16.29% → 15.02%, turn_hp 4.64% → 3.97%.

−Manaphy moves -0.61 pp against the list entering this step, -1.05 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves +3.98 pp (6.96 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.61 pp (-1.05 combined standard errors, gap SE 0.58%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +7.75 pp (contribution +0.31 pp), Doll +4.13 pp (contribution +0.30 pp), 二森林 +3.63 pp (contribution +0.28 pp).
Largest losses: Mega Starmie -21.13 pp (contribution -1.60 pp), Kecleon -2.75 pp (contribution -0.20 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.12 pp (contribution -0.11 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.17 per game. Junk Hunt 4.49 → 6.00 per game. Games with at least one Darkness Energy prized 26.20% → 32.89%. Prized Darkness Energy copies 0.28 → 0.38 per game.
End reasons, weighted: empty 8.99% → 11.28%, turn_prizes 16.29% → 15.49%, turn_hp 4.64% → 3.54%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 8.99% → 11.28%, turn_prizes 16.29% → 15.49%, turn_hp 4.64% → 3.54%.

−Mime Jr. moves -1.01 pp against the list entering this step, -1.72 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Mime Jr.: Mimed Games [] : Your opponent chooses an attack from 1 of their Pokémon in play. Use the chosen attack as this attack.
Against the start the weighted rate moves +3.59 pp (6.27 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.01 pp (-1.72 combined standard errors, gap SE 0.58%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.75 pp (contribution +0.36 pp), 二森林 +2.75 pp (contribution +0.21 pp).
Largest losses: Celebi Mill -7.13 pp (contribution -0.59 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.37 pp (contribution -0.28 pp), Mega Starmie -3.12 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.12 per game. Junk Hunt 4.49 → 5.18 per game. Games with at least one Darkness Energy prized 26.20% → 32.81%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: prizes 6.45% → 5.20%, empty 8.99% → 10.09%, foe_decked 42.72% → 41.63%, turn_prizes 16.29% → 17.07%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.45% → 5.20%, empty 8.99% → 10.09%, foe_decked 42.72% → 41.63%, turn_prizes 16.29% → 17.07%.

−Nincada moves +0.84 pp against the list entering this step, 1.43 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Nincada: Fury Swipes [Colorless] 10: Flip 3 coins. This attack does 10 damage for each heads.
Against the start the weighted rate moves +5.43 pp (9.42 combined standard errors, gap SE 0.58%). Against the previous count it moves +0.84 pp (1.43 combined standard errors, gap SE 0.59%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +5.25 pp (contribution +0.51 pp), Unlimited 60 (Ambipom Hand Fling) +6.25 pp (contribution +0.25 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.37 pp (contribution +0.16 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.38 pp (contribution -0.29 pp), Mega Starmie -1.87 pp (contribution -0.14 pp), Celebi Mill -0.88 pp (contribution -0.07 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.11 per game. Junk Hunt 4.49 → 5.35 per game. Games with at least one Darkness Energy prized 26.20% → 32.44%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: prizes 6.45% → 7.27%, foe_decked 42.72% → 43.80%, turn_prizes 16.29% → 15.31%, turn_hp 4.64% → 3.70%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.45% → 7.27%, foe_decked 42.72% → 43.80%, turn_prizes 16.29% → 15.31%, turn_hp 4.64% → 3.70%.

−Puzzle of Time moves -0.80 pp against the list entering this step, -1.37 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves +3.79 pp (6.65 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.80 pp (-1.37 combined standard errors, gap SE 0.58%).
Largest gains: Carpet Set G (Clefairy / Ledian 60) +3.12 pp (contribution +0.16 pp), 二森林 +1.50 pp (contribution +0.12 pp), Unlimited 60 (Ambipom Hand Fling) +2.62 pp (contribution +0.10 pp).
Largest losses: Mega Starmie -6.75 pp (contribution -0.51 pp), Kecleon -3.50 pp (contribution -0.26 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.63 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.09 per game. Junk Hunt 4.49 → 5.01 per game. Games with at least one Darkness Energy prized 26.20% → 32.26%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: foe_decked 42.72% → 41.90%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: foe_decked 42.72% → 41.90%.

−Rescue Carrier moves +0.77 pp against the list entering this step, 1.30 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves +5.36 pp (9.27 combined standard errors, gap SE 0.58%). Against the previous count it moves +0.77 pp (1.30 combined standard errors, gap SE 0.59%).
Largest gains: Mill +2.50 pp (contribution +0.31 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.87 pp (contribution +0.22 pp), Unlimited 60 (Ambipom Hand Fling) +4.75 pp (contribution +0.19 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -2.50 pp (contribution -0.24 pp), Worlds 2026 Hedrick Dragapult -2.75 pp (contribution -0.11 pp), Celebi Mill -1.00 pp (contribution -0.08 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.03 per game. Junk Hunt 4.49 → 5.10 per game. Games with at least one Darkness Energy prized 26.20% → 32.87%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: prizes 6.45% → 5.38%, empty 8.99% → 11.00%, foe_decked 42.72% → 43.63%, turn_prizes 16.29% → 15.29%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.45% → 5.38%, empty 8.99% → 11.00%, foe_decked 42.72% → 43.63%, turn_prizes 16.29% → 15.29%.

−Sableye moves -2.37 pp against the list entering this step, -4.09 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness] : Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves +2.22 pp (3.92 combined standard errors, gap SE 0.57%). Against the previous count it moves -2.37 pp (-4.09 combined standard errors, gap SE 0.58%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +1.12 pp (contribution +0.06 pp), 二森林 +0.75 pp (contribution +0.06 pp), Unlimited 60 (Ambipom Hand Fling) +0.62 pp (contribution +0.02 pp).
Largest losses: Celebi Mill -8.75 pp (contribution -0.72 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.50 pp (contribution -0.53 pp), Doll -7.13 pp (contribution -0.52 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 0.75 per game. Junk Hunt 4.49 → 3.93 per game. Games with at least one Darkness Energy prized 26.20% → 33.54%. Prized Darkness Energy copies 0.28 → 0.38 per game.
End reasons, weighted: prizes 6.45% → 4.48%, empty 8.99% → 11.97%, decked 20.36% → 21.30%, foe_decked 42.72% → 40.55%.
The sample does not show Darkness Energy attaching to Sableye more often, and it does not show Junk Hunt resolving more often.

−Shedinja moves -0.64 pp against the list entering this step, -1.08 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless] : Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves +3.96 pp (6.88 combined standard errors, gap SE 0.58%). Against the previous count it moves -0.64 pp (-1.08 combined standard errors, gap SE 0.59%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.00 pp (contribution +0.19 pp), Doll +2.25 pp (contribution +0.16 pp), Mill +0.88 pp (contribution +0.11 pp).
Largest losses: Celebi Mill -5.63 pp (contribution -0.47 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.87 pp (contribution -0.31 pp), Mega Starmie -3.00 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.07 per game. Junk Hunt 4.49 → 5.11 per game. Games with at least one Darkness Energy prized 26.20% → 33.15%. Prized Darkness Energy copies 0.28 → 0.38 per game.
End reasons, weighted: prizes 6.45% → 8.09%, foe_decked 42.72% → 42.12%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.45% → 8.09%, foe_decked 42.72% → 42.12%.

−Slumbering Forest moves +0.81 pp against the list entering this step, 1.39 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves +5.41 pp (9.39 combined standard errors, gap SE 0.58%). Against the previous count it moves +0.81 pp (1.39 combined standard errors, gap SE 0.59%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.87 pp (contribution +0.22 pp), Doll +2.62 pp (contribution +0.19 pp), 二森林 +2.38 pp (contribution +0.18 pp).
Largest losses: Celebi Mill -1.50 pp (contribution -0.12 pp), Set D Standard 60 (Charm Ogerpon) -0.87 pp (contribution -0.09 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.09 per game. Junk Hunt 4.49 → 5.21 per game. Games with at least one Darkness Energy prized 26.20% → 33.30%. Prized Darkness Energy copies 0.28 → 0.38 per game.
End reasons, weighted: empty 8.99% → 9.53%, foe_decked 42.72% → 43.68%, turn_prizes 16.29% → 14.99%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: empty 8.99% → 9.53%, foe_decked 42.72% → 43.68%, turn_prizes 16.29% → 14.99%.

−Snorlax Doll moves +0.64 pp against the list entering this step, 1.09 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +5.24 pp (9.10 combined standard errors, gap SE 0.58%). Against the previous count it moves +0.64 pp (1.09 combined standard errors, gap SE 0.59%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.62 pp (contribution +0.26 pp), Doll +2.25 pp (contribution +0.16 pp), Celebi Mill +1.25 pp (contribution +0.10 pp).
Largest losses: Kecleon -1.88 pp (contribution -0.14 pp), Mega Starmie -1.75 pp (contribution -0.13 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.09 per game. Junk Hunt 4.49 → 5.30 per game. Games with at least one Darkness Energy prized 26.20% → 32.90%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: empty 8.99% → 9.78%, foe_decked 42.72% → 43.55%, turn_prizes 16.29% → 15.35%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: empty 8.99% → 9.78%, foe_decked 42.72% → 43.55%, turn_prizes 16.29% → 15.35%.

−Switch moves -0.64 pp against the list entering this step, -1.10 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves +3.95 pp (6.92 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.64 pp (-1.10 combined standard errors, gap SE 0.58%).
Largest gains: Mega Starmie +1.75 pp (contribution +0.13 pp), Set D Standard 60 (Charm Ogerpon) +0.88 pp (contribution +0.09 pp), Unlimited 60 (Ambipom Hand Fling) +2.00 pp (contribution +0.08 pp).
Largest losses: Celebi Mill -6.25 pp (contribution -0.52 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.88 pp (contribution -0.34 pp), Kecleon -2.63 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.08 per game. Junk Hunt 4.49 → 4.93 per game. Games with at least one Darkness Energy prized 26.20% → 33.48%. Prized Darkness Energy copies 0.28 → 0.38 per game.
End reasons, weighted: foe_decked 42.72% → 42.09%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: foe_decked 42.72% → 42.09%.

−Team Rocket's Handiwork moves -3.68 pp against the list entering this step, -6.36 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves +0.91 pp (1.60 combined standard errors, gap SE 0.57%). Against the previous count it moves -3.68 pp (-6.36 combined standard errors, gap SE 0.58%).
Largest gains: Mill +0.37 pp (contribution +0.05 pp).
Largest losses: Celebi Mill -8.62 pp (contribution -0.71 pp), Set D Standard 60 (Charm Ogerpon) -7.00 pp (contribution -0.68 pp), Kecleon -7.50 pp (contribution -0.55 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.10 per game. Junk Hunt 4.49 → 5.18 per game. Games with at least one Darkness Energy prized 26.20% → 32.12%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: prizes 6.45% → 7.05%, empty 8.99% → 9.50%, decked 20.36% → 21.07%, foe_decked 42.72% → 38.97%, turn_prizes 16.29% → 17.83%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.45% → 7.05%, empty 8.99% → 9.50%, decked 20.36% → 21.07%, foe_decked 42.72% → 38.97%, turn_prizes 16.29% → 17.83%.

−VS Seeker moves -2.37 pp against the list entering this step, -4.09 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves +2.22 pp (3.91 combined standard errors, gap SE 0.57%). Against the previous count it moves -2.37 pp (-4.09 combined standard errors, gap SE 0.58%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +1.62 pp (contribution +0.06 pp), Worlds 2026 Hedrick Dragapult +0.75 pp (contribution +0.03 pp), Carpet Set G (Clefairy / Ledian 60) +0.37 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -7.75 pp (contribution -0.59 pp), Celebi Mill -6.50 pp (contribution -0.54 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.63 pp (contribution -0.42 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 0.94 → 1.09 per game. Junk Hunt 4.49 → 5.10 per game. Games with at least one Darkness Energy prized 26.20% → 32.29%. Prized Darkness Energy copies 0.28 → 0.37 per game.
End reasons, weighted: decked 20.36% → 21.01%, foe_decked 42.72% → 40.22%, turn_prizes 16.29% → 17.14%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: decked 20.36% → 21.01%, foe_decked 42.72% → 40.22%, turn_prizes 16.29% → 17.14%.

## Step 5

List entering this step has 4 Darkness Energy, weighted 45.34% ± 0.42%. Each row replaces one copy of that card with Darkness Energy.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | On Sableye | Junk Hunt | Prized games |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cleffa | 1 | 46.49% | 0.41% | 62.12% | Mill 4.25% | +1.14 pp | 1.18 | 5.59 | 38.96% |
| Rescue Carrier | 2 | 45.71% | 0.42% | 61.67% | Mill 4.00% | +0.37 pp | 1.11 | 5.35 | 39.88% |
| Battle Cage | 3 | 45.69% | 0.42% | 61.22% | Mill 3.25% | +0.35 pp | 1.18 | 5.55 | 38.94% |
| Slumbering Forest | 2 | 45.32% | 0.42% | 61.13% | Mill 3.75% | -0.02 pp | 1.19 | 5.55 | 38.82% |
| Igglybuff | 3 | 45.10% | 0.42% | 60.97% | Mill 4.12% | -0.24 pp | 1.18 | 5.63 | 37.99% |
| Mime Jr. | 2 | 45.00% | 0.42% | 60.79% | Mill 3.00% | -0.35 pp | 1.25 | 5.80 | 39.06% |
| Snorlax Doll | 2 | 44.87% | 0.42% | 60.88% | Mill 3.38% | -0.47 pp | 1.19 | 5.62 | 38.73% |
| Field Blower | 1 | 44.80% | 0.41% | 60.89% | Mill 3.88% | -0.54 pp | 1.17 | 5.56 | 38.73% |
| Lillie's Poké Doll | 4 | 44.73% | 0.42% | 60.68% | Mill 3.62% | -0.61 pp | 1.20 | 5.87 | 39.77% |
| Robo Substitute Team Flare Gear | 4 | 44.65% | 0.42% | 60.57% | Mill 4.25% | -0.69 pp | 1.20 | 5.77 | 39.31% |
| Shedinja | 1 | 44.65% | 0.42% | 60.69% | Mill 3.88% | -0.69 pp | 1.17 | 5.43 | 38.66% |
| Team Rocket's Petrel | 1 | 44.55% | 0.42% | 60.49% | Mill 3.88% | -0.79 pp | 1.18 | 5.61 | 38.78% |
| Nincada | 1 | 44.54% | 0.42% | 60.62% | Mill 2.75% | -0.80 pp | 1.21 | 5.70 | 39.29% |
| Level Ball | 2 | 44.50% | 0.42% | 60.48% | Mill 3.38% | -0.84 pp | 1.15 | 5.38 | 38.98% |
| Manaphy | 1 | 44.49% | 0.41% | 60.62% | Mill 4.62% | -0.85 pp | 1.26 | 6.25 | 38.99% |
| Puzzle of Time | 4 | 44.10% | 0.41% | 60.34% | Mill 3.38% | -1.24 pp | 1.17 | 5.44 | 38.19% |
| Life Dew | 1 | 44.06% | 0.42% | 60.12% | Mill 4.00% | -1.28 pp | 1.16 | 5.41 | 39.49% |
| Switch | 1 | 44.00% | 0.42% | 60.17% | Mill 3.50% | -1.34 pp | 1.20 | 5.29 | 38.21% |
| Arven | 1 | 43.86% | 0.42% | 59.94% | Mill 3.62% | -1.48 pp | 1.18 | 5.66 | 38.94% |
| Lillie's Determination | 4 | 43.72% | 0.42% | 59.78% | Mill 5.25% | -1.62 pp | 1.14 | 5.36 | 38.87% |
| Buddy-Buddy Poffin | 2 | 43.71% | 0.42% | 59.92% | Mill 3.75% | -1.63 pp | 1.10 | 5.18 | 38.90% |
| Cursed Shovel | 3 | 43.58% | 0.41% | 59.85% | Mill 3.25% | -1.76 pp | 1.18 | 5.52 | 38.89% |
| Sableye | 2 | 43.45% | 0.41% | 59.99% | Mill 3.50% | -1.89 pp | 0.80 | 4.04 | 39.16% |
| VS Seeker | 4 | 43.00% | 0.41% | 59.58% | Mill 3.00% | -2.34 pp | 1.18 | 5.48 | 38.57% |
| Team Rocket's Handiwork | 4 | 42.23% | 0.41% | 58.75% | Mill 4.00% | -3.11 pp | 1.18 | 5.61 | 39.28% |

Kept −Cleffa for Darkness Energy at 46.49% (+1.14 pp against the previous count, 1.96 combined standard errors).

Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Cleffa: Grasping Draw [] : Draw cards until you have 7 cards in your hand.
Against the start the weighted rate moves +6.89 pp (12.09 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.14 pp (1.96 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +7.00 pp (contribution +0.54 pp), Celebi Mill +5.63 pp (contribution +0.47 pp), Kecleon +5.63 pp (contribution +0.41 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -7.87 pp (contribution -0.77 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.87 pp (contribution -0.21 pp), Worlds 2026 Hedrick Dragapult -3.87 pp (contribution -0.15 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.18 per game. Junk Hunt 5.17 → 5.59 per game. Games with at least one Darkness Energy prized 32.59% → 38.96%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: prizes 6.64% → 4.53%, empty 8.87% → 13.10%, decked 19.73% → 18.43%, foe_decked 44.01% → 44.83%, turn_prizes 15.99% → 14.37%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved up, and the end reasons that moved are: prizes 6.64% → 4.53%, empty 8.87% → 13.10%, decked 19.73% → 18.43%, foe_decked 44.01% → 44.83%, turn_prizes 15.99% → 14.37%.

−Arven moves -1.48 pp against the list entering this step, -2.53 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +4.27 pp (7.46 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.48 pp (-2.53 combined standard errors, gap SE 0.58%).
Largest gains: Celebi Mill +2.00 pp (contribution +0.17 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.88 pp (contribution +0.10 pp), 二森林 +1.12 pp (contribution +0.09 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -8.75 pp (contribution -0.47 pp), Set D Standard 60 (Charm Ogerpon) -4.00 pp (contribution -0.39 pp), Mega Starmie -4.25 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.18 per game. Junk Hunt 5.17 → 5.66 per game. Games with at least one Darkness Energy prized 32.59% → 38.94%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: prizes 6.64% → 7.99%, empty 8.87% → 9.74%, foe_decked 44.01% → 42.71%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.99%, empty 8.87% → 9.74%, foe_decked 44.01% → 42.71%.

−Buddy-Buddy Poffin moves -1.63 pp against the list entering this step, -2.79 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves +4.12 pp (7.21 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.63 pp (-2.79 combined standard errors, gap SE 0.58%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +1.38 pp (contribution +0.13 pp), 二森林 +1.25 pp (contribution +0.10 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.62 pp (contribution -0.42 pp), Mega Starmie -5.37 pp (contribution -0.41 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.37 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.10 per game. Junk Hunt 5.17 → 5.18 per game. Games with at least one Darkness Energy prized 32.59% → 38.90%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: empty 8.87% → 11.07%, foe_decked 44.01% → 42.30%, turn_hp 4.15% → 4.66%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 8.87% → 11.07%, foe_decked 44.01% → 42.30%, turn_hp 4.15% → 4.66%.

−Cursed Shovel moves -1.76 pp against the list entering this step, -3.02 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves +3.99 pp (7.01 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.76 pp (-3.02 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +4.13 pp (contribution +0.32 pp), Celebi Mill +1.13 pp (contribution +0.09 pp), Kecleon +0.25 pp (contribution +0.02 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -6.25 pp (contribution -0.61 pp), Carpet Set G (Clefairy / Ledian 60) -8.25 pp (contribution -0.42 pp), Doll -4.63 pp (contribution -0.34 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.18 per game. Junk Hunt 5.17 → 5.52 per game. Games with at least one Darkness Energy prized 32.59% → 38.89%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: prizes 6.64% → 7.63%, foe_decked 44.01% → 42.27%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.63%, foe_decked 44.01% → 42.27%.

−Level Ball moves -0.84 pp against the list entering this step, -1.45 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +4.91 pp (8.58 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.84 pp (-1.45 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +3.63 pp (contribution +0.28 pp), Celebi Mill +2.88 pp (contribution +0.24 pp), Kecleon +0.75 pp (contribution +0.05 pp).
Largest losses: Doll -5.25 pp (contribution -0.38 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.75 pp (contribution -0.25 pp), Worlds 2026 Hedrick Dragapult -5.75 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.15 per game. Junk Hunt 5.17 → 5.38 per game. Games with at least one Darkness Energy prized 32.59% → 38.98%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: empty 8.87% → 10.51%, foe_decked 44.01% → 43.21%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 8.87% → 10.51%, foe_decked 44.01% → 43.21%.

−Life Dew moves -1.28 pp against the list entering this step, -2.20 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves +4.47 pp (7.82 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.28 pp (-2.20 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +3.25 pp (contribution +0.25 pp), Celebi Mill +2.75 pp (contribution +0.23 pp), Unlimited 60 (Ambipom Hand Fling) +1.88 pp (contribution +0.07 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -9.12 pp (contribution -0.49 pp), Mega Starmie -6.37 pp (contribution -0.48 pp), Carpet Set G (Clefairy / Ledian 60) -6.00 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.16 per game. Junk Hunt 5.17 → 5.41 per game. Games with at least one Darkness Energy prized 32.59% → 39.49%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: prizes 6.64% → 9.96%, foe_decked 44.01% → 42.72%, turn_prizes 15.99% → 15.00%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 9.96%, foe_decked 44.01% → 42.72%, turn_prizes 15.99% → 15.00%.

−Lillie's Determination moves -1.62 pp against the list entering this step, -2.77 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves +4.13 pp (7.23 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.62 pp (-2.77 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +3.87 pp (contribution +0.30 pp), Celebi Mill +2.38 pp (contribution +0.20 pp), Mill +1.50 pp (contribution +0.19 pp).
Largest losses: Mega Starmie -7.62 pp (contribution -0.58 pp), Set M Standard 60 (Mew ex / Spiky Energy) -7.37 pp (contribution -0.40 pp), Worlds 2026 Hedrick Dragapult -7.87 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.14 per game. Junk Hunt 5.17 → 5.36 per game. Games with at least one Darkness Energy prized 32.59% → 38.87%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: prizes 6.64% → 7.27%, empty 8.87% → 10.91%, decked 19.73% → 18.95%, foe_decked 44.01% → 42.41%, turn_prizes 15.99% → 15.47%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.27%, empty 8.87% → 10.91%, decked 19.73% → 18.95%, foe_decked 44.01% → 42.41%, turn_prizes 15.99% → 15.47%.

−Lillie's Poké Doll moves -0.61 pp against the list entering this step, -1.05 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +5.14 pp (8.94 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.61 pp (-1.05 combined standard errors, gap SE 0.59%).
Largest gains: 二森林 +5.87 pp (contribution +0.45 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.38 pp (contribution +0.40 pp), Kecleon +2.50 pp (contribution +0.18 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -8.00 pp (contribution -0.43 pp), Mega Starmie -5.12 pp (contribution -0.39 pp), Set D Standard 60 (Charm Ogerpon) -3.63 pp (contribution -0.35 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.20 per game. Junk Hunt 5.17 → 5.87 per game. Games with at least one Darkness Energy prized 32.59% → 39.77%. Prized Darkness Energy copies 0.37 → 0.47 per game.
End reasons, weighted: prizes 6.64% → 7.73%, empty 8.87% → 10.19%, turn_prizes 15.99% → 14.38%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.73%, empty 8.87% → 10.19%, turn_prizes 15.99% → 14.38%.

−Manaphy moves -0.85 pp against the list entering this step, -1.46 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves +4.90 pp (8.61 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.85 pp (-1.46 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +4.87 pp (contribution +0.38 pp), Celebi Mill +4.50 pp (contribution +0.37 pp), Unlimited 60 (Ambipom Hand Fling) +4.88 pp (contribution +0.19 pp).
Largest losses: Mega Starmie -21.62 pp (contribution -1.64 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.87 pp (contribution -0.31 pp), Doll -2.38 pp (contribution -0.17 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.26 per game. Junk Hunt 5.17 → 6.25 per game. Games with at least one Darkness Energy prized 32.59% → 38.99%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: empty 8.87% → 11.87%, decked 19.73% → 19.08%, foe_decked 44.01% → 43.42%, turn_prizes 15.99% → 14.78%, turn_hp 4.15% → 3.64%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 8.87% → 11.87%, decked 19.73% → 19.08%, foe_decked 44.01% → 43.42%, turn_prizes 15.99% → 14.78%, turn_hp 4.15% → 3.64%.

−Nincada moves -0.80 pp against the list entering this step, -1.37 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Nincada: Fury Swipes [Colorless] 10: Flip 3 coins. This attack does 10 damage for each heads.
Against the start the weighted rate moves +4.95 pp (8.66 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.80 pp (-1.37 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +3.75 pp (contribution +0.29 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.88 pp (contribution +0.22 pp), Celebi Mill +1.50 pp (contribution +0.12 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -7.37 pp (contribution -0.40 pp), Mega Starmie -4.75 pp (contribution -0.36 pp), Doll -4.00 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.21 per game. Junk Hunt 5.17 → 5.70 per game. Games with at least one Darkness Energy prized 32.59% → 39.29%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: prizes 6.64% → 7.80%, foe_decked 44.01% → 43.48%, turn_prizes 15.99% → 15.40%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.80%, foe_decked 44.01% → 43.48%, turn_prizes 15.99% → 15.40%.

−Puzzle of Time moves -1.24 pp against the list entering this step, -2.13 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves +4.51 pp (7.90 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.24 pp (-2.13 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +2.12 pp (contribution +0.16 pp), Doll +1.25 pp (contribution +0.09 pp), Unlimited 60 (Ambipom Hand Fling) +0.75 pp (contribution +0.03 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.25 pp (contribution -0.28 pp), Set D Standard 60 (Charm Ogerpon) -2.75 pp (contribution -0.27 pp), Kecleon -3.00 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.17 per game. Junk Hunt 5.17 → 5.44 per game. Games with at least one Darkness Energy prized 32.59% → 38.19%. Prized Darkness Energy copies 0.37 → 0.45 per game.
End reasons, weighted: prizes 6.64% → 7.19%, empty 8.87% → 9.80%, foe_decked 44.01% → 42.53%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.19%, empty 8.87% → 9.80%, foe_decked 44.01% → 42.53%.

−Robo Substitute Team Flare Gear moves -0.69 pp against the list entering this step, -1.17 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +5.06 pp (8.83 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.69 pp (-1.17 combined standard errors, gap SE 0.59%).
Largest gains: 二森林 +6.62 pp (contribution +0.51 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.13 pp (contribution +0.13 pp), Doll +1.12 pp (contribution +0.08 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.37 pp (contribution -0.43 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.12 pp (contribution -0.33 pp), Mega Starmie -3.63 pp (contribution -0.27 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.20 per game. Junk Hunt 5.17 → 5.77 per game. Games with at least one Darkness Energy prized 32.59% → 39.31%. Prized Darkness Energy copies 0.37 → 0.47 per game.
End reasons, weighted: prizes 6.64% → 7.33%, empty 8.87% → 10.64%, foe_decked 44.01% → 43.20%, turn_prizes 15.99% → 14.82%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.33%, empty 8.87% → 10.64%, foe_decked 44.01% → 43.20%, turn_prizes 15.99% → 14.82%.

−Sableye moves -1.89 pp against the list entering this step, -3.26 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness] : Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves +3.86 pp (6.81 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.89 pp (-3.26 combined standard errors, gap SE 0.58%).
Largest gains: Kecleon +3.50 pp (contribution +0.26 pp), Mega Starmie +1.62 pp (contribution +0.12 pp), 二森林 +0.50 pp (contribution +0.04 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.50 pp (contribution -0.76 pp), Set D Standard 60 (Charm Ogerpon) -4.50 pp (contribution -0.44 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.25 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 0.80 per game. Junk Hunt 5.17 → 4.04 per game. Games with at least one Darkness Energy prized 32.59% → 39.16%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: prizes 6.64% → 5.21%, empty 8.87% → 11.74%, foe_decked 44.01% → 42.10%.
The sample does not show Darkness Energy attaching to Sableye more often, and it does not show Junk Hunt resolving more often.

−Shedinja moves -0.69 pp against the list entering this step, -1.18 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless] : Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves +5.06 pp (8.85 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.69 pp (-1.18 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +2.62 pp (contribution +0.20 pp), Kecleon +2.50 pp (contribution +0.18 pp), Doll +0.50 pp (contribution +0.04 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -2.62 pp (contribution -0.26 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.63 pp (contribution -0.25 pp), Mega Starmie -3.25 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.17 per game. Junk Hunt 5.17 → 5.43 per game. Games with at least one Darkness Energy prized 32.59% → 38.66%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: prizes 6.64% → 7.94%, foe_decked 44.01% → 43.27%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.94%, foe_decked 44.01% → 43.27%.

−Switch moves -1.34 pp against the list entering this step, -2.30 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves +4.41 pp (7.72 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.34 pp (-2.30 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +0.75 pp (contribution +0.06 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -7.13 pp (contribution -0.28 pp), Mega Starmie -3.63 pp (contribution -0.27 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.00 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.20 per game. Junk Hunt 5.17 → 5.29 per game. Games with at least one Darkness Energy prized 32.59% → 38.21%. Prized Darkness Energy copies 0.37 → 0.45 per game.
End reasons, weighted: empty 8.87% → 9.48%, foe_decked 44.01% → 42.77%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 8.87% → 9.48%, foe_decked 44.01% → 42.77%.

−Team Rocket's Handiwork moves -3.11 pp against the list entering this step, -5.38 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves +2.64 pp (4.66 combined standard errors, gap SE 0.57%). Against the previous count it moves -3.11 pp (-5.38 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +3.00 pp (contribution +0.23 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -7.25 pp (contribution -0.70 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.62 pp (contribution -0.54 pp), Mega Starmie -6.25 pp (contribution -0.47 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.18 per game. Junk Hunt 5.17 → 5.61 per game. Games with at least one Darkness Energy prized 32.59% → 39.28%. Prized Darkness Energy copies 0.37 → 0.47 per game.
End reasons, weighted: prizes 6.64% → 7.72%, empty 8.87% → 9.52%, foe_decked 44.01% → 40.67%, turn_prizes 15.99% → 17.63%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.72%, empty 8.87% → 9.52%, foe_decked 44.01% → 40.67%, turn_prizes 15.99% → 17.63%.

−Team Rocket's Petrel moves -0.79 pp against the list entering this step, -1.35 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +4.96 pp (8.63 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.79 pp (-1.35 combined standard errors, gap SE 0.59%).
Largest gains: Kecleon +3.88 pp (contribution +0.28 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.25 pp (contribution +0.15 pp), Doll +1.87 pp (contribution +0.14 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -6.75 pp (contribution -0.35 pp), Set D Standard 60 (Charm Ogerpon) -3.50 pp (contribution -0.34 pp), Worlds 2026 Hedrick Dragapult -4.63 pp (contribution -0.18 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.18 per game. Junk Hunt 5.17 → 5.61 per game. Games with at least one Darkness Energy prized 32.59% → 38.78%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: prizes 6.64% → 7.27%, empty 8.87% → 9.60%, foe_decked 44.01% → 43.00%, turn_prizes 15.99% → 15.45%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.27%, empty 8.87% → 9.60%, foe_decked 44.01% → 43.00%, turn_prizes 15.99% → 15.45%.

−VS Seeker moves -2.34 pp against the list entering this step, -4.05 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves +3.41 pp (6.04 combined standard errors, gap SE 0.57%). Against the previous count it moves -2.34 pp (-4.05 combined standard errors, gap SE 0.58%).
Largest gains: 二森林 +2.25 pp (contribution +0.17 pp), Celebi Mill +1.75 pp (contribution +0.14 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -8.00 pp (contribution -0.78 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.87 pp (contribution -0.45 pp), Carpet Set G (Clefairy / Ledian 60) -6.62 pp (contribution -0.34 pp).
The unweighted mean keeps the same cut.
Darkness attached to Sableye 1.09 → 1.18 per game. Junk Hunt 5.17 → 5.48 per game. Games with at least one Darkness Energy prized 32.59% → 38.57%. Prized Darkness Energy copies 0.37 → 0.46 per game.
End reasons, weighted: prizes 6.64% → 7.74%, empty 8.87% → 9.47%, foe_decked 44.01% → 41.75%, turn_prizes 15.99% → 16.77%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 6.64% → 7.74%, empty 8.87% → 9.47%, foe_decked 44.01% → 41.75%, turn_prizes 15.99% → 16.77%.

## Step 6

List entering this step has 5 Darkness Energy, weighted 46.49% ± 0.41%. Each row replaces one copy of that card with Darkness Energy.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | On Sableye | Junk Hunt | Prized games |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Slumbering Forest | 2 | 46.39% | 0.42% | 61.81% | Mill 7.62% | -0.10 pp | 1.27 | 6.02 | 45.45% |
| Snorlax Doll | 2 | 46.34% | 0.42% | 61.85% | Mill 5.00% | -0.14 pp | 1.29 | 6.20 | 45.04% |
| Lillie's Poké Doll | 4 | 46.28% | 0.41% | 61.71% | Mill 4.75% | -0.21 pp | 1.28 | 6.15 | 45.00% |
| Field Blower | 1 | 45.90% | 0.42% | 61.40% | Mill 5.38% | -0.58 pp | 1.27 | 5.85 | 45.65% |
| Shedinja | 1 | 45.89% | 0.42% | 61.57% | Mill 5.12% | -0.59 pp | 1.27 | 5.85 | 44.36% |
| Rescue Carrier | 2 | 45.81% | 0.42% | 61.54% | Mill 4.75% | -0.67 pp | 1.18 | 5.80 | 44.51% |
| Igglybuff | 3 | 45.81% | 0.42% | 61.44% | Mill 5.50% | -0.67 pp | 1.26 | 6.00 | 44.91% |
| Nincada | 1 | 45.81% | 0.42% | 61.40% | Mill 5.50% | -0.68 pp | 1.28 | 6.10 | 45.18% |
| Team Rocket's Petrel | 1 | 45.53% | 0.42% | 61.03% | Mill 5.00% | -0.95 pp | 1.29 | 6.11 | 45.07% |
| Switch | 1 | 45.36% | 0.42% | 61.08% | Mill 3.88% | -1.13 pp | 1.27 | 5.64 | 44.48% |
| Battle Cage | 3 | 45.29% | 0.42% | 61.15% | Mill 5.12% | -1.20 pp | 1.26 | 5.90 | 44.06% |
| Robo Substitute Team Flare Gear | 4 | 45.18% | 0.42% | 60.76% | Mill 4.62% | -1.30 pp | 1.28 | 6.04 | 44.63% |
| Puzzle of Time | 4 | 45.12% | 0.42% | 60.92% | Mill 6.12% | -1.36 pp | 1.27 | 5.84 | 45.02% |
| Arven | 1 | 45.01% | 0.41% | 60.91% | Mill 5.00% | -1.48 pp | 1.28 | 6.08 | 44.66% |
| Cursed Shovel | 3 | 44.95% | 0.41% | 60.90% | Mill 4.62% | -1.53 pp | 1.27 | 5.93 | 44.93% |
| Manaphy | 1 | 44.75% | 0.41% | 60.67% | Mill 5.88% | -1.73 pp | 1.34 | 6.54 | 45.44% |
| Life Dew | 1 | 44.54% | 0.41% | 60.47% | Mill 4.88% | -1.95 pp | 1.26 | 5.86 | 44.43% |
| Level Ball | 2 | 44.47% | 0.41% | 60.40% | Mill 5.62% | -2.02 pp | 1.24 | 5.74 | 44.67% |
| Mime Jr. | 2 | 44.41% | 0.41% | 60.26% | Mill 3.12% | -2.08 pp | 1.31 | 6.20 | 44.40% |
| Buddy-Buddy Poffin | 2 | 44.32% | 0.42% | 60.22% | Mill 4.88% | -2.17 pp | 1.20 | 5.66 | 45.40% |
| VS Seeker | 4 | 44.01% | 0.41% | 60.07% | Mill 3.62% | -2.48 pp | 1.26 | 5.87 | 45.03% |
| Lillie's Determination | 4 | 43.46% | 0.41% | 59.50% | Mill 4.50% | -3.03 pp | 1.20 | 5.68 | 44.98% |
| Sableye | 2 | 43.26% | 0.41% | 59.70% | Mill 4.38% | -3.22 pp | 0.86 | 4.45 | 44.94% |
| Team Rocket's Handiwork | 4 | 42.37% | 0.40% | 59.15% | Mill 3.75% | -4.12 pp | 1.30 | 5.91 | 45.75% |

Kept −Slumbering Forest for Darkness Energy at 46.39% (-0.10 pp against the previous count, -0.17 combined standard errors).

Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves +6.80 pp (11.81 combined standard errors, gap SE 0.58%). Against the previous count it moves -0.10 pp (-0.17 combined standard errors, gap SE 0.58%).
Largest gains: Mill +3.37 pp (contribution +0.42 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.88 pp (contribution +0.10 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.75 pp (contribution +0.09 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -4.25 pp (contribution -0.22 pp), Kecleon -2.12 pp (contribution -0.16 pp), Set D Standard 60 (Charm Ogerpon) -1.50 pp (contribution -0.15 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.27 per game. Junk Hunt 5.59 → 6.02 per game. Games with at least one Darkness Energy prized 38.96% → 45.45%. Prized Darkness Energy copies 0.46 → 0.56 per game.
End reasons, weighted: no bucket moved by 0.5 points or more.
The energy counters moved, and the weighted rate did not move by a combined standard error.

−Arven moves -1.48 pp against the list entering this step, -2.56 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +5.42 pp (9.53 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.48 pp (-2.56 combined standard errors, gap SE 0.58%).
Largest gains: Doll +3.12 pp (contribution +0.23 pp), Mill +0.75 pp (contribution +0.09 pp), 二森林 +0.50 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -6.63 pp (contribution -0.50 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.63 pp (contribution -0.25 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.00 pp (contribution -0.23 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.28 per game. Junk Hunt 5.59 → 6.08 per game. Games with at least one Darkness Energy prized 38.96% → 44.66%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: prizes 4.53% → 5.61%, empty 13.10% → 13.61%, foe_decked 44.83% → 43.43%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 5.61%, empty 13.10% → 13.61%, foe_decked 44.83% → 43.43%.

−Battle Cage moves -1.20 pp against the list entering this step, -2.06 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves +5.70 pp (9.98 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.20 pp (-2.06 combined standard errors, gap SE 0.58%).
Largest gains: Mill +0.87 pp (contribution +0.11 pp), Unlimited 60 (Ambipom Hand Fling) +0.37 pp (contribution +0.01 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.13 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -5.25 pp (contribution -0.40 pp), Doll -3.25 pp (contribution -0.24 pp), Set D Standard 60 (Charm Ogerpon) -1.87 pp (contribution -0.18 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.26 per game. Junk Hunt 5.59 → 5.90 per game. Games with at least one Darkness Energy prized 38.96% → 44.06%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: prizes 4.53% → 5.08%, empty 13.10% → 13.60%, foe_decked 44.83% → 44.00%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 5.08%, empty 13.10% → 13.60%, foe_decked 44.83% → 44.00%.

−Buddy-Buddy Poffin moves -2.17 pp against the list entering this step, -3.74 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves +4.73 pp (8.28 combined standard errors, gap SE 0.57%). Against the previous count it moves -2.17 pp (-3.74 combined standard errors, gap SE 0.58%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +0.88 pp (contribution +0.09 pp), Mill +0.62 pp (contribution +0.08 pp).
Largest losses: Kecleon -7.50 pp (contribution -0.55 pp), Mega Starmie -6.50 pp (contribution -0.49 pp), Carpet Set G (Clefairy / Ledian 60) -6.12 pp (contribution -0.32 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.20 per game. Junk Hunt 5.59 → 5.66 per game. Games with at least one Darkness Energy prized 38.96% → 45.40%. Prized Darkness Energy copies 0.46 → 0.56 per game.
End reasons, weighted: empty 13.10% → 15.15%, foe_decked 44.83% → 43.00%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 13.10% → 15.15%, foe_decked 44.83% → 43.00%.

−Cursed Shovel moves -1.53 pp against the list entering this step, -2.65 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves +5.36 pp (9.41 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.53 pp (-2.65 combined standard errors, gap SE 0.58%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.75 pp (contribution +0.09 pp), Mill +0.37 pp (contribution +0.05 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.50 pp (contribution +0.03 pp).
Largest losses: Kecleon -5.00 pp (contribution -0.37 pp), Set D Standard 60 (Charm Ogerpon) -3.63 pp (contribution -0.35 pp), Mega Starmie -4.25 pp (contribution -0.32 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.27 per game. Junk Hunt 5.59 → 5.93 per game. Games with at least one Darkness Energy prized 38.96% → 44.93%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: prizes 4.53% → 5.18%, foe_decked 44.83% → 43.57%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 5.18%, foe_decked 44.83% → 43.57%.

−Field Blower moves -0.58 pp against the list entering this step, -1.00 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves +6.31 pp (11.00 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.58 pp (-1.00 combined standard errors, gap SE 0.58%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +3.00 pp (contribution +0.35 pp), Mill +1.12 pp (contribution +0.14 pp), 二森林 +0.75 pp (contribution +0.06 pp).
Largest losses: Mega Starmie -5.25 pp (contribution -0.40 pp), Kecleon -4.50 pp (contribution -0.33 pp), Set M Standard 60 (Mew ex / Spiky Energy) -2.75 pp (contribution -0.15 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.27 per game. Junk Hunt 5.59 → 5.85 per game. Games with at least one Darkness Energy prized 38.96% → 45.65%. Prized Darkness Energy copies 0.46 → 0.57 per game.
End reasons, weighted: prizes 4.53% → 5.21%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 5.21%.

−Igglybuff moves -0.67 pp against the list entering this step, -1.16 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Igglybuff: Bouncy Circle [] : This attack does 30 damage for each of your Benched Pokémon that has a maximum HP of 30.
Against the start the weighted rate moves +6.22 pp (10.83 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.67 pp (-1.16 combined standard errors, gap SE 0.58%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +2.37 pp (contribution +0.28 pp), Mill +1.25 pp (contribution +0.16 pp), Carpet Set G (Clefairy / Ledian 60) +0.88 pp (contribution +0.05 pp).
Largest losses: Celebi Mill -3.00 pp (contribution -0.25 pp), Mega Starmie -3.25 pp (contribution -0.25 pp), Kecleon -2.75 pp (contribution -0.20 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.26 per game. Junk Hunt 5.59 → 6.00 per game. Games with at least one Darkness Energy prized 38.96% → 44.91%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: empty 13.10% → 14.06%, turn_prizes 14.37% → 13.82%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 13.10% → 14.06%, turn_prizes 14.37% → 13.82%.

−Level Ball moves -2.02 pp against the list entering this step, -3.49 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +4.88 pp (8.54 combined standard errors, gap SE 0.57%). Against the previous count it moves -2.02 pp (-3.49 combined standard errors, gap SE 0.58%).
Largest gains: Mill +1.37 pp (contribution +0.17 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.00 pp (contribution +0.12 pp), Carpet Set G (Clefairy / Ledian 60) +1.00 pp (contribution +0.05 pp).
Largest losses: Kecleon -8.62 pp (contribution -0.63 pp), Mega Starmie -7.87 pp (contribution -0.60 pp), Set D Standard 60 (Charm Ogerpon) -2.75 pp (contribution -0.27 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.24 per game. Junk Hunt 5.59 → 5.74 per game. Games with at least one Darkness Energy prized 38.96% → 44.67%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: empty 13.10% → 15.02%, foe_decked 44.83% → 43.11%, turn_prizes 14.37% → 13.73%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 13.10% → 15.02%, foe_decked 44.83% → 43.11%, turn_prizes 14.37% → 13.73%.

−Life Dew moves -1.95 pp against the list entering this step, -3.38 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves +4.95 pp (8.72 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.95 pp (-3.38 combined standard errors, gap SE 0.58%).
Largest gains: Doll +3.12 pp (contribution +0.23 pp), Mill +0.62 pp (contribution +0.08 pp), Unlimited 60 (Ambipom Hand Fling) +0.12 pp (contribution +0.00 pp).
Largest losses: Kecleon -7.25 pp (contribution -0.53 pp), Mega Starmie -6.50 pp (contribution -0.49 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.87 pp (contribution -0.26 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.26 per game. Junk Hunt 5.59 → 5.86 per game. Games with at least one Darkness Energy prized 38.96% → 44.43%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: prizes 4.53% → 7.16%, foe_decked 44.83% → 43.07%, turn_hp 4.12% → 3.43%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 7.16%, foe_decked 44.83% → 43.07%, turn_hp 4.12% → 3.43%.

−Lillie's Determination moves -3.03 pp against the list entering this step, -5.26 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves +3.87 pp (6.82 combined standard errors, gap SE 0.57%). Against the previous count it moves -3.03 pp (-5.26 combined standard errors, gap SE 0.58%).
Largest gains: Doll +3.12 pp (contribution +0.23 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -10.00 pp (contribution -0.76 pp), Kecleon -10.25 pp (contribution -0.75 pp), Carpet Set G (Clefairy / Ledian 60) -7.87 pp (contribution -0.41 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.20 per game. Junk Hunt 5.59 → 5.68 per game. Games with at least one Darkness Energy prized 38.96% → 44.98%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: prizes 4.53% → 5.21%, empty 13.10% → 15.21%, foe_decked 44.83% → 41.80%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 5.21%, empty 13.10% → 15.21%, foe_decked 44.83% → 41.80%.

−Manaphy moves -1.73 pp against the list entering this step, -3.00 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves +5.16 pp (9.09 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.73 pp (-3.00 combined standard errors, gap SE 0.58%).
Largest gains: Mill +1.62 pp (contribution +0.20 pp), Set D Standard 60 (Charm Ogerpon) +1.88 pp (contribution +0.18 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.50 pp (contribution +0.18 pp).
Largest losses: Mega Starmie -26.12 pp (contribution -1.98 pp), Kecleon -4.13 pp (contribution -0.30 pp), Worlds 2026 Hedrick Dragapult -2.62 pp (contribution -0.10 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.34 per game. Junk Hunt 5.59 → 6.54 per game. Games with at least one Darkness Energy prized 38.96% → 45.44%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: empty 13.10% → 16.26%, foe_decked 44.83% → 43.82%, turn_prizes 14.37% → 13.42%, turn_hp 4.12% → 3.30%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 13.10% → 16.26%, foe_decked 44.83% → 43.82%, turn_prizes 14.37% → 13.42%, turn_hp 4.12% → 3.30%.

−Mime Jr. moves -2.08 pp against the list entering this step, -3.62 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Mime Jr.: Mimed Games [] : Your opponent chooses an attack from 1 of their Pokémon in play. Use the chosen attack as this attack.
Against the start the weighted rate moves +4.82 pp (8.52 combined standard errors, gap SE 0.57%). Against the previous count it moves -2.08 pp (-3.62 combined standard errors, gap SE 0.57%).
Largest gains: 二森林 +3.75 pp (contribution +0.29 pp), Celebi Mill +1.00 pp (contribution +0.08 pp).
Largest losses: Mega Starmie -8.00 pp (contribution -0.61 pp), Kecleon -5.75 pp (contribution -0.42 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.50 pp (contribution -0.35 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.31 per game. Junk Hunt 5.59 → 6.20 per game. Games with at least one Darkness Energy prized 38.96% → 44.40%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: empty 13.10% → 15.63%, foe_decked 44.83% → 42.93%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 13.10% → 15.63%, foe_decked 44.83% → 42.93%.

−Nincada moves -0.68 pp against the list entering this step, -1.17 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Nincada: Fury Swipes [Colorless] 10: Flip 3 coins. This attack does 10 damage for each heads.
Against the start the weighted rate moves +6.22 pp (10.87 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.68 pp (-1.17 combined standard errors, gap SE 0.58%).
Largest gains: Doll +3.87 pp (contribution +0.28 pp), Mill +1.25 pp (contribution +0.16 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.38 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -7.25 pp (contribution -0.55 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.88 pp (contribution -0.21 pp), Carpet Set G (Clefairy / Ledian 60) -3.75 pp (contribution -0.19 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.28 per game. Junk Hunt 5.59 → 6.10 per game. Games with at least one Darkness Energy prized 38.96% → 45.18%. Prized Darkness Energy copies 0.46 → 0.56 per game.
End reasons, weighted: prizes 4.53% → 5.82%, turn_hp 4.12% → 3.47%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 5.82%, turn_hp 4.12% → 3.47%.

−Puzzle of Time moves -1.36 pp against the list entering this step, -2.35 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves +5.53 pp (9.68 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.36 pp (-2.35 combined standard errors, gap SE 0.58%).
Largest gains: Mill +1.87 pp (contribution +0.23 pp), Celebi Mill +1.00 pp (contribution +0.08 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.75 pp (contribution +0.04 pp).
Largest losses: Kecleon -5.00 pp (contribution -0.37 pp), Mega Starmie -4.25 pp (contribution -0.32 pp), Set D Standard 60 (Charm Ogerpon) -3.00 pp (contribution -0.29 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.27 per game. Junk Hunt 5.59 → 5.84 per game. Games with at least one Darkness Energy prized 38.96% → 45.02%. Prized Darkness Energy copies 0.46 → 0.56 per game.
End reasons, weighted: foe_decked 44.83% → 43.57%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: foe_decked 44.83% → 43.57%.

−Rescue Carrier moves -0.67 pp against the list entering this step, -1.16 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves +6.22 pp (10.88 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.67 pp (-1.16 combined standard errors, gap SE 0.58%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.62 pp (contribution +0.19 pp), Doll +1.38 pp (contribution +0.10 pp), Mill +0.50 pp (contribution +0.06 pp).
Largest losses: Mega Starmie -5.50 pp (contribution -0.42 pp), Kecleon -3.25 pp (contribution -0.24 pp), Celebi Mill -1.62 pp (contribution -0.13 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.18 per game. Junk Hunt 5.59 → 5.80 per game. Games with at least one Darkness Energy prized 38.96% → 44.51%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: prizes 4.53% → 3.62%, empty 13.10% → 15.33%, turn_prizes 14.37% → 13.44%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 3.62%, empty 13.10% → 15.33%, turn_prizes 14.37% → 13.44%.

−Robo Substitute Team Flare Gear moves -1.30 pp against the list entering this step, -2.24 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves +5.59 pp (9.75 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.30 pp (-2.24 combined standard errors, gap SE 0.58%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +5.12 pp (contribution +0.60 pp), Mill +0.37 pp (contribution +0.05 pp).
Largest losses: Mega Starmie -9.00 pp (contribution -0.68 pp), Celebi Mill -3.75 pp (contribution -0.31 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.75 pp (contribution -0.25 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.28 per game. Junk Hunt 5.59 → 6.04 per game. Games with at least one Darkness Energy prized 38.96% → 44.63%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: prizes 4.53% → 5.56%, empty 13.10% → 14.52%, decked 18.43% → 19.20%, foe_decked 44.83% → 43.74%, turn_prizes 14.37% → 12.47%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 5.56%, empty 13.10% → 14.52%, decked 18.43% → 19.20%, foe_decked 44.83% → 43.74%, turn_prizes 14.37% → 12.47%.

−Sableye moves -3.22 pp against the list entering this step, -5.61 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Sableye: Junk Hunt [Darkness] : Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves +3.67 pp (6.49 combined standard errors, gap SE 0.57%). Against the previous count it moves -3.22 pp (-5.61 combined standard errors, gap SE 0.57%).
Largest gains: Mill +0.12 pp (contribution +0.02 pp).
Largest losses: Celebi Mill -6.37 pp (contribution -0.53 pp), Set D Standard 60 (Charm Ogerpon) -5.00 pp (contribution -0.49 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.88 pp (contribution -0.45 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 0.86 per game. Junk Hunt 5.59 → 4.45 per game. Games with at least one Darkness Energy prized 38.96% → 44.94%. Prized Darkness Energy copies 0.46 → 0.56 per game.
End reasons, weighted: prizes 4.53% → 3.26%, empty 13.10% → 16.98%, decked 18.43% → 19.30%, foe_decked 44.83% → 41.65%, turn_prizes 14.37% → 13.44%.
The sample does not show Darkness Energy attaching to Sableye more often, and it does not show Junk Hunt resolving more often.

−Shedinja moves -0.59 pp against the list entering this step, -1.02 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless] : Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves +6.30 pp (11.00 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.59 pp (-1.02 combined standard errors, gap SE 0.58%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.13 pp (contribution +0.21 pp), Mill +0.87 pp (contribution +0.11 pp), Doll +1.12 pp (contribution +0.08 pp).
Largest losses: Mega Starmie -4.88 pp (contribution -0.37 pp), 二森林 -2.87 pp (contribution -0.22 pp), Celebi Mill -2.12 pp (contribution -0.18 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.27 per game. Junk Hunt 5.59 → 5.85 per game. Games with at least one Darkness Energy prized 38.96% → 44.36%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: prizes 4.53% → 6.12%, empty 13.10% → 11.73%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 6.12%, empty 13.10% → 11.73%.

−Switch moves -1.13 pp against the list entering this step, -1.94 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves +5.77 pp (10.08 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.13 pp (-1.94 combined standard errors, gap SE 0.58%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +1.63 pp (contribution +0.16 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.25 pp (contribution +0.03 pp).
Largest losses: 二森林 -4.63 pp (contribution -0.36 pp), Mega Starmie -4.25 pp (contribution -0.32 pp), Unlimited 60 (Ambipom Hand Fling) -5.50 pp (contribution -0.22 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.27 per game. Junk Hunt 5.59 → 5.64 per game. Games with at least one Darkness Energy prized 38.96% → 44.48%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: foe_decked 44.83% → 43.64%, turn_hp 4.12% → 4.82%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: foe_decked 44.83% → 43.64%, turn_hp 4.12% → 4.82%.

−Team Rocket's Handiwork moves -4.12 pp against the list entering this step, -7.24 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves +2.78 pp (4.96 combined standard errors, gap SE 0.56%). Against the previous count it moves -4.12 pp (-7.24 combined standard errors, gap SE 0.57%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +1.88 pp (contribution +0.10 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.88 pp (contribution -0.81 pp), Mega Starmie -8.38 pp (contribution -0.63 pp), Kecleon -8.50 pp (contribution -0.62 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.30 per game. Junk Hunt 5.59 → 5.91 per game. Games with at least one Darkness Energy prized 38.96% → 45.75%. Prized Darkness Energy copies 0.46 → 0.56 per game.
End reasons, weighted: prizes 4.53% → 5.37%, decked 18.43% → 19.25%, foe_decked 44.83% → 40.97%, turn_prizes 14.37% → 16.27%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 5.37%, decked 18.43% → 19.25%, foe_decked 44.83% → 40.97%, turn_prizes 14.37% → 16.27%.

−Team Rocket's Petrel moves -0.95 pp against the list entering this step, -1.64 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves +5.94 pp (10.37 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.95 pp (-1.64 combined standard errors, gap SE 0.58%).
Largest gains: Doll +4.87 pp (contribution +0.36 pp), Set D Standard 60 (Charm Ogerpon) +1.38 pp (contribution +0.13 pp), Mill +0.75 pp (contribution +0.09 pp).
Largest losses: Kecleon -4.88 pp (contribution -0.36 pp), Worlds 2026 Hedrick Dragapult -6.75 pp (contribution -0.26 pp), Mega Starmie -3.00 pp (contribution -0.23 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.29 per game. Junk Hunt 5.59 → 6.11 per game. Games with at least one Darkness Energy prized 38.96% → 45.07%. Prized Darkness Energy copies 0.46 → 0.56 per game.
End reasons, weighted: empty 13.10% → 14.40%, foe_decked 44.83% → 44.27%, turn_prizes 14.37% → 13.57%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: empty 13.10% → 14.40%, foe_decked 44.83% → 44.27%, turn_prizes 14.37% → 13.57%.

−VS Seeker moves -2.48 pp against the list entering this step, -4.30 combined standard errors. Darkness Energy: Basic Darkness Energy.
Sableye Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves +4.41 pp (7.76 combined standard errors, gap SE 0.57%). Against the previous count it moves -2.48 pp (-4.30 combined standard errors, gap SE 0.58%).
Largest gains: none.
Largest losses: Kecleon -6.88 pp (contribution -0.50 pp), Mega Starmie -6.63 pp (contribution -0.50 pp), Celebi Mill -3.00 pp (contribution -0.25 pp).
The unweighted mean would keep −Snorlax Doll at 61.85%.
Darkness attached to Sableye 1.18 → 1.26 per game. Junk Hunt 5.59 → 5.87 per game. Games with at least one Darkness Energy prized 38.96% → 45.03%. Prized Darkness Energy copies 0.46 → 0.55 per game.
End reasons, weighted: prizes 4.53% → 5.18%, decked 18.43% → 19.02%, foe_decked 44.83% → 42.35%.
Junk Hunt costs one Darkness and puts 2 Item cards from the discard into the hand. The weighted rate moved down, and the end reasons that moved are: prizes 4.53% → 5.18%, decked 18.43% → 19.02%, foe_decked 44.83% → 42.35%.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Mill | 21/400 | 13/400 | 4.25% | +0.25 pp | 12.50% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 85/400 | 91/400 | 22.00% | +12.00 pp | 11.72% |
| Set D Standard 60 (Charm Ogerpon) | 79/400 | 88/400 | 20.88% | -4.50 pp | 9.72% |
| Celebi Mill | 254/400 | 268/400 | 65.25% | +28.75 pp | 8.27% |
| 二森林 | 251/400 | 254/400 | 63.12% | +22.25 pp | 7.70% |
| Mega Starmie | 167/400 | 168/400 | 41.88% | 0.00 pp | 7.57% |
| Doll | 237/400 | 250/400 | 60.88% | +17.12 pp | 7.33% |
| Kecleon | 194/400 | 193/400 | 48.38% | +4.63 pp | 7.33% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 227/400 | 231/400 | 57.25% | -1.62 pp | 5.36% |
| Carpet Set G (Clefairy / Ledian 60) | 259/400 | 234/400 | 61.62% | +1.12 pp | 5.14% |
| Unlimited 60 (Ambipom Hand Fling) | 306/400 | 326/400 | 79.00% | +9.25 pp | 3.94% |
| Worlds 2026 Hedrick Dragapult | 269/400 | 267/400 | 67.00% | -3.25 pp | 3.87% |
| Set S Standard 60 (Floragato hunter) | 307/400 | 279/400 | 73.25% | 0.00 pp | 3.48% |
| Set C Standard 60 (Clefairy / Mewtwo) | 350/400 | 337/400 | 85.88% | 0.00 pp | 1.84% |
| Set T Standard 60 (Dragapult ex) | 354/400 | 347/400 | 87.62% | 0.00 pp | 1.61% |
| Chris Brewer Lucario Hariyama | 369/400 | 364/400 | 91.62% | 0.00 pp | 1.09% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 374/400 | 371/400 | 93.12% | 0.00 pp | 0.90% |
| Iron Thorns | 380/400 | 382/400 | 95.25% | 0.00 pp | 0.62% |
