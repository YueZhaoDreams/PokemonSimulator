# Doll Swablu, up to four

The start is the locked Doll 60. Darkness Energy is four. Energy Search is one. Slumbering Forest is two. Battle Cage is three. Team Rocket's Petrel is one. Swablu is zero. Cleffa, Smoochum, and Crushing Hammer are already gone.

Each step removes one copy and appends one Swablu, Platinum 97, retreat zero. Every other name still in the list is tried as that cut. The printed Sing sentence: The Defending Pokémon is now Asleep.
The engine parses that sentence as Asleep on the opponent's Active Pokémon. Asleep stops attacks only. Against a list whose attacks mill, damage the Bench, or ignore effects on the Active, or that plays Boss's Orders, Sing is the attack. A Trainer mill such as Handiwork does not turn that line on. The setup is one Swablu, one Darkness Energy on it, and Slumbering Forest in play. Swablu stays in hand until the turn it can come Active and sing. Level Ball is the ball that finds it. When the opponent wakes, Sing is used again. If Mime Jr. is Asleep in front, Switch brings Swablu up, or Igglybuff's Sleepy Voice flips. While the opponent is Asleep, an awake Mime Jr. uses Sleepy Lost. With no awake Mime Jr., Swablu waits behind a doll, Lillie's Poké Doll first. Against Bench damage or Demolish, Forest is played only while Swablu can pay Sing. Otherwise Battle Cage stays. The printed weakness is Lightning +10. The engine only applies a ×2 weakness, so that +10 is not in these games. The search records totals of one, two, three, and four Swablu.

The script records the sample. It does not assign `SET_DOLL_NAMES`.

- **Seed**: `20261211`
- **Games per seat**: 400
- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.
- **Weights**: frozen from this locked start, before any added Swablu. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum. Later counts do not recompute it.
- **0-copy field**: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- **Active set** (90.70% of the weight): mill, d60, h, starmie, doll, kecleon, m60, g, two-forest, celebi, t-meta, s60, g30
- **Parked**: t60, c60, l60, t-unl, thorns
- **Archived, no row**: a, b, c, d, e, f, s
- **Archived, not a list**: spare (Spare Cards, 4 cards)
- **Not 60 cards, no row**: t (30)
- **Elapsed**: 11117.1s
- **Complete**: True

Parked foes keep the locked list's win rate below. They are not replayed.

| Foe | Weight | Win rate | Seat A | Seat B |
| :--- | ---: | ---: | ---: | ---: |
| Set T Standard 60 (Dragapult ex) | 2.81% | 79.12% | 313/400 | 320/400 |
| Set C Standard 60 (Clefairy / Mewtwo) | 2.68% | 80.12% | 322/400 | 319/400 |
| Chris Brewer Lucario Hariyama | 1.75% | 87.00% | 347/400 | 349/400 |
| Unlimited Dragapult (Pidgeot / Rotom V) | 1.21% | 91.00% | 365/400 | 363/400 |
| Iron Thorns | 0.84% | 93.75% | 373/400 | 377/400 |

## Start weights

| Foe | Win rate | Weight |
| :--- | ---: | ---: |
| Mill | 3.00% | 13.07% |
| Set D Standard 60 (Charm Ogerpon) | 18.38% | 11.00% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 18.62% | 10.97% |
| Mega Starmie | 37.62% | 8.41% |
| Doll | 47.75% | 7.04% |
| Kecleon | 48.25% | 6.97% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 55.75% | 5.96% |
| Carpet Set G (Clefairy / Ledian 60) | 61.12% | 5.24% |
| 二森林 | 61.62% | 5.17% |
| Celebi Mill | 61.88% | 5.14% |
| Worlds 2026 Hedrick Dragapult | 62.00% | 5.12% |
| Set S Standard 60 (Floragato hunter) | 73.88% | 3.52% |
| Unlimited 60 (Ambipom Hand Fling) | 77.12% | 3.08% |
| Set T Standard 60 (Dragapult ex) | 79.12% | 2.81% |
| Set C Standard 60 (Clefairy / Mewtwo) | 80.12% | 2.68% |
| Chris Brewer Lucario Hariyama | 87.00% | 1.75% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 91.00% | 1.21% |
| Iron Thorns | 93.75% | 0.84% |

Unweighted mean of the locked start: 58.78%. Worst foe: Mill 3.00%.

## Path

The step keeps the best cut on this seed, so the path sits a little high. A later count is built on the list that just added a copy, including when that count is below the one before it.

| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | Sing | Sleepy Lost | Forest |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | — | 43.18% | 0.39% | 58.78% | Mill 3.00% | +0.00 pp | — | 0.00 | 2.16 | 4.44 |
| 1 | Team Rocket's Petrel | 41.88% | 0.40% | 57.45% | Mill 9.12% | -1.31 pp | -1.31 pp | 1.32 | 2.58 | 8.80 |
| 2 | Energy Search | 41.95% | 0.40% | 57.27% | Mill 9.62% | -1.23 pp | +0.07 pp | 1.50 | 2.73 | 9.31 |
| 3 | Field Blower | 41.07% | 0.40% | 56.83% | Mill 9.75% | -2.12 pp | -0.89 pp | 1.75 | 2.71 | 10.25 |
| 4 | Battle Cage | 40.47% | 0.40% | 56.01% | Mill 8.50% | -2.71 pp | -0.59 pp | 1.92 | 2.67 | 10.66 |

## Decision

Kept the starting list, 0 Swablu. Weighted 43.18%. Every added Swablu count was lower under the locked list's weights. The path took the best cut at each count on this seed, so those counts sit a little high. Count 2 gained -1.23 pp over the start, more than count 1's -1.31 pp. Count 2 used Sing 1.50 times per game and Sleepy Lost 2.73 times per game. The locked start used Sing 0.00 times per game and Sleepy Lost 2.16 times per game. The kept list is the start, so there is no reverse cut. That is not a 悖论提升.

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

## Step 1

List entering this step: weighted 43.18% ± 0.39%. Each row replaces one copy of that card with Swablu.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sing | Sleepy Lost | Forest |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Team Rocket's Petrel | 1 | 41.88% | 0.40% | 57.45% | Mill 9.12% | -1.31 pp | 1.32 | 2.58 | 8.80 |
| Snorlax Doll | 2 | 41.87% | 0.40% | 57.60% | Mill 8.88% | -1.31 pp | 1.38 | 2.57 | 10.02 |
| Slumbering Forest | 2 | 41.77% | 0.40% | 57.28% | Mill 8.25% | -1.42 pp | 1.39 | 2.60 | 7.62 |
| Energy Search | 1 | 41.72% | 0.39% | 57.60% | Mill 5.88% | -1.46 pp | 1.15 | 2.65 | 9.24 |
| Darkness Energy | 4 | 41.62% | 0.39% | 57.35% | Mill 7.25% | -1.57 pp | 1.20 | 2.62 | 9.50 |
| Level Ball | 2 | 41.52% | 0.40% | 57.13% | Mill 8.62% | -1.66 pp | 1.05 | 2.56 | 8.86 |
| Field Blower | 1 | 41.40% | 0.39% | 57.18% | Mill 8.50% | -1.78 pp | 1.45 | 2.58 | 10.18 |
| Rescue Carrier | 2 | 41.40% | 0.40% | 56.92% | Mill 7.50% | -1.78 pp | 1.33 | 2.43 | 9.53 |
| Arven | 1 | 41.34% | 0.40% | 57.03% | Mill 9.12% | -1.85 pp | 1.28 | 2.54 | 9.61 |
| Nincada | 1 | 41.33% | 0.39% | 57.04% | Mill 7.88% | -1.86 pp | 1.48 | 2.59 | 9.92 |
| Battle Cage | 3 | 41.32% | 0.39% | 57.11% | Mill 6.38% | -1.87 pp | 1.43 | 2.51 | 10.07 |
| Sableye | 2 | 41.22% | 0.40% | 56.88% | Mill 10.38% | -1.96 pp | 1.45 | 2.84 | 10.40 |
| Manaphy | 1 | 41.20% | 0.39% | 57.21% | Mill 7.88% | -1.98 pp | 1.43 | 2.59 | 9.93 |
| Shedinja | 1 | 41.16% | 0.39% | 56.92% | Mill 7.50% | -2.03 pp | 1.39 | 2.52 | 9.81 |
| Switch | 1 | 41.14% | 0.39% | 56.95% | Mill 8.00% | -2.05 pp | 1.39 | 2.49 | 10.02 |
| Lillie's Poké Doll | 4 | 41.00% | 0.39% | 56.86% | Mill 7.75% | -2.18 pp | 1.41 | 2.53 | 9.89 |
| Cursed Shovel | 3 | 40.88% | 0.39% | 56.69% | Mill 8.00% | -2.30 pp | 1.42 | 2.54 | 9.93 |
| Igglybuff | 3 | 40.72% | 0.39% | 56.77% | Mill 6.50% | -2.46 pp | 1.35 | 2.52 | 9.58 |
| Robo Substitute Team Flare Gear | 4 | 40.65% | 0.39% | 56.61% | Mill 6.75% | -2.54 pp | 1.41 | 2.53 | 9.85 |
| Life Dew | 1 | 40.51% | 0.39% | 56.32% | Mill 9.00% | -2.68 pp | 1.42 | 2.54 | 9.96 |
| Puzzle of Time | 4 | 40.47% | 0.39% | 56.33% | Mill 7.50% | -2.71 pp | 1.42 | 2.61 | 9.65 |
| Buddy-Buddy Poffin | 2 | 40.30% | 0.39% | 56.02% | Mill 9.25% | -2.89 pp | 1.38 | 2.38 | 9.46 |
| VS Seeker | 4 | 40.18% | 0.39% | 55.99% | Mill 6.12% | -3.00 pp | 1.41 | 2.56 | 9.94 |
| Lillie's Determination | 4 | 39.90% | 0.39% | 55.85% | Mill 7.75% | -3.28 pp | 1.39 | 2.49 | 9.49 |
| Mime Jr. | 2 | 39.90% | 0.39% | 55.72% | Mill 8.50% | -3.28 pp | 1.44 | 1.82 | 8.97 |
| Team Rocket's Handiwork | 4 | 38.59% | 0.38% | 54.74% | Mill 4.88% | -4.59 pp | 1.43 | 2.60 | 10.07 |

Kept −Team Rocket's Petrel for Swablu at 41.88% (-1.31 pp against the previous count, -2.36 combined standard errors).

Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.31 pp (-2.36 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.31 pp (-2.36 combined standard errors, gap SE 0.55%).
Largest gains: Mill +6.12 pp (contribution +0.80 pp), Doll +4.50 pp (contribution +0.32 pp), 二森林 +1.12 pp (contribution +0.06 pp).
Largest losses: Mega Starmie -7.25 pp (contribution -0.61 pp), Kecleon -6.25 pp (contribution -0.44 pp), Carpet Set G (Clefairy / Ledian 60) -7.25 pp (contribution -0.38 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.32 per game. Sleepy Lost 2.16 → 2.58 per game. Slumbering Forest checks 4.44 → 8.80 per game. The sample has no separate counter for −Team Rocket's Petrel.
End reasons, weighted: prizes 5.70% → 7.54%, empty 15.69% → 14.98%, decked 18.96% → 17.40%, foe_decked 42.28% → 40.63%, turn_prizes 14.03% → 15.21%, turn_hp 2.91% → 3.79%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.54%, empty 15.69% → 14.98%, decked 18.96% → 17.40%, foe_decked 42.28% → 40.63%, turn_prizes 14.03% → 15.21%, turn_hp 2.91% → 3.79%.

−Arven moves -1.85 pp against the list entering this step, -3.35 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.85 pp (-3.35 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.85 pp (-3.35 combined standard errors, gap SE 0.55%).
Largest gains: Mill +6.12 pp (contribution +0.80 pp), Doll +5.38 pp (contribution +0.38 pp), Celebi Mill +3.37 pp (contribution +0.17 pp).
Largest losses: Mega Starmie -10.00 pp (contribution -0.84 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.62 pp (contribution -0.62 pp), Carpet Set G (Clefairy / Ledian 60) -11.25 pp (contribution -0.59 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.28 per game. Sleepy Lost 2.16 → 2.54 per game. Slumbering Forest checks 4.44 → 9.61 per game. The sample has no separate counter for −Arven.
End reasons, weighted: prizes 5.70% → 7.51%, decked 18.96% → 17.01%, foe_decked 42.28% → 39.82%, turn_prizes 14.03% → 15.09%, turn_hp 2.91% → 4.18%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.51%, decked 18.96% → 17.01%, foe_decked 42.28% → 39.82%, turn_prizes 14.03% → 15.09%, turn_hp 2.91% → 4.18%.

−Battle Cage moves -1.87 pp against the list entering this step, -3.42 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves -1.87 pp (-3.42 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.87 pp (-3.42 combined standard errors, gap SE 0.55%).
Largest gains: Mill +3.38 pp (contribution +0.44 pp), Celebi Mill +1.50 pp (contribution +0.08 pp), 二森林 +1.38 pp (contribution +0.07 pp).
Largest losses: Mega Starmie -9.25 pp (contribution -0.78 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.88 pp (contribution -0.64 pp), Carpet Set G (Clefairy / Ledian 60) -8.88 pp (contribution -0.46 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.43 per game. Sleepy Lost 2.16 → 2.51 per game. Slumbering Forest checks 4.44 → 10.07 per game. The sample has no separate counter for −Battle Cage.
End reasons, weighted: prizes 5.70% → 7.24%, empty 15.69% → 13.97%, decked 18.96% → 17.95%, foe_decked 42.28% → 39.95%, turn_prizes 14.03% → 16.03%, turn_hp 2.91% → 4.37%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.24%, empty 15.69% → 13.97%, decked 18.96% → 17.95%, foe_decked 42.28% → 39.95%, turn_prizes 14.03% → 16.03%, turn_hp 2.91% → 4.37%.

−Buddy-Buddy Poffin moves -2.89 pp against the list entering this step, -5.25 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -2.89 pp (-5.25 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.89 pp (-5.25 combined standard errors, gap SE 0.55%).
Largest gains: Mill +6.25 pp (contribution +0.82 pp).
Largest losses: Mega Starmie -9.87 pp (contribution -0.83 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.50 pp (contribution -0.82 pp), Kecleon -8.50 pp (contribution -0.59 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.38 per game. Sleepy Lost 2.16 → 2.38 per game. Slumbering Forest checks 4.44 → 9.46 per game. The sample has no separate counter for −Buddy-Buddy Poffin.
End reasons, weighted: empty 15.69% → 16.21%, decked 18.96% → 17.62%, foe_decked 42.28% → 38.93%, turn_prizes 14.03% → 16.14%, turn_hp 2.91% → 4.71%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.69% → 16.21%, decked 18.96% → 17.62%, foe_decked 42.28% → 38.93%, turn_prizes 14.03% → 16.14%, turn_hp 2.91% → 4.71%.

−Cursed Shovel moves -2.30 pp against the list entering this step, -4.19 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -2.30 pp (-4.19 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.30 pp (-4.19 combined standard errors, gap SE 0.55%).
Largest gains: Mill +5.00 pp (contribution +0.65 pp), 二森林 +1.88 pp (contribution +0.10 pp), Celebi Mill +1.00 pp (contribution +0.05 pp).
Largest losses: Mega Starmie -11.12 pp (contribution -0.94 pp), Kecleon -6.87 pp (contribution -0.48 pp), Carpet Set G (Clefairy / Ledian 60) -8.75 pp (contribution -0.46 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.42 per game. Sleepy Lost 2.16 → 2.54 per game. Slumbering Forest checks 4.44 → 9.93 per game. The sample has no separate counter for −Cursed Shovel.
End reasons, weighted: prizes 5.70% → 7.43%, empty 15.69% → 14.23%, decked 18.96% → 17.82%, foe_decked 42.28% → 39.53%, turn_prizes 14.03% → 16.29%, turn_hp 2.91% → 4.19%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.43%, empty 15.69% → 14.23%, decked 18.96% → 17.82%, foe_decked 42.28% → 39.53%, turn_prizes 14.03% → 16.29%, turn_hp 2.91% → 4.19%.

−Darkness Energy moves -1.57 pp against the list entering this step, -2.85 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves -1.57 pp (-2.85 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.57 pp (-2.85 combined standard errors, gap SE 0.55%).
Largest gains: Mill +4.25 pp (contribution +0.56 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.75 pp (contribution +0.10 pp), Celebi Mill +0.87 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -7.37 pp (contribution -0.62 pp), Carpet Set G (Clefairy / Ledian 60) -7.25 pp (contribution -0.38 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.25 pp (contribution -0.36 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.20 per game. Sleepy Lost 2.16 → 2.62 per game. Slumbering Forest checks 4.44 → 9.50 per game. The sample has no separate counter for −Darkness Energy.
End reasons, weighted: prizes 5.70% → 6.76%, empty 15.69% → 14.83%, decked 18.96% → 18.17%, foe_decked 42.28% → 40.20%, turn_prizes 14.03% → 15.40%, turn_hp 2.91% → 4.02%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 6.76%, empty 15.69% → 14.83%, decked 18.96% → 18.17%, foe_decked 42.28% → 40.20%, turn_prizes 14.03% → 15.40%, turn_hp 2.91% → 4.02%.

−Energy Search moves -1.46 pp against the list entering this step, -2.67 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.46 pp (-2.67 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.46 pp (-2.67 combined standard errors, gap SE 0.55%).
Largest gains: Mill +2.88 pp (contribution +0.38 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.38 pp (contribution +0.02 pp), Doll +0.13 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -7.50 pp (contribution -0.63 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.75 pp (contribution -0.52 pp), Carpet Set G (Clefairy / Ledian 60) -6.75 pp (contribution -0.35 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.15 per game. Sleepy Lost 2.16 → 2.65 per game. Slumbering Forest checks 4.44 → 9.24 per game. The sample has no separate counter for −Energy Search.
End reasons, weighted: prizes 5.70% → 6.73%, empty 15.69% → 15.02%, decked 18.96% → 17.78%, foe_decked 42.28% → 40.51%, turn_prizes 14.03% → 15.14%, turn_hp 2.91% → 4.33%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 6.73%, empty 15.69% → 15.02%, decked 18.96% → 17.78%, foe_decked 42.28% → 40.51%, turn_prizes 14.03% → 15.14%, turn_hp 2.91% → 4.33%.

−Field Blower moves -1.78 pp against the list entering this step, -3.25 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves -1.78 pp (-3.25 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.78 pp (-3.25 combined standard errors, gap SE 0.55%).
Largest gains: Mill +5.50 pp (contribution +0.72 pp), Doll +0.38 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -8.38 pp (contribution -0.70 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.88 pp (contribution -0.64 pp), Carpet Set G (Clefairy / Ledian 60) -6.75 pp (contribution -0.35 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.45 per game. Sleepy Lost 2.16 → 2.58 per game. Slumbering Forest checks 4.44 → 10.18 per game. The sample has no separate counter for −Field Blower.
End reasons, weighted: prizes 5.70% → 7.00%, empty 15.69% → 14.15%, decked 18.96% → 17.74%, foe_decked 42.28% → 40.16%, turn_prizes 14.03% → 15.93%, turn_hp 2.91% → 4.49%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.00%, empty 15.69% → 14.15%, decked 18.96% → 17.74%, foe_decked 42.28% → 40.16%, turn_prizes 14.03% → 15.93%, turn_hp 2.91% → 4.49%.

−Igglybuff moves -2.46 pp against the list entering this step, -4.52 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves -2.46 pp (-4.52 combined standard errors, gap SE 0.54%). Against the previous count it moves -2.46 pp (-4.52 combined standard errors, gap SE 0.54%).
Largest gains: Mill +3.50 pp (contribution +0.46 pp).
Largest losses: Mega Starmie -9.25 pp (contribution -0.78 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.12 pp (contribution -0.56 pp), Set D Standard 60 (Charm Ogerpon) -4.37 pp (contribution -0.48 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.35 per game. Sleepy Lost 2.16 → 2.52 per game. Slumbering Forest checks 4.44 → 9.58 per game. The sample has no separate counter for −Igglybuff.
End reasons, weighted: prizes 5.70% → 6.63%, decked 18.96% → 18.16%, foe_decked 42.28% → 39.65%, turn_prizes 14.03% → 15.20%, turn_hp 2.91% → 3.93%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 6.63%, decked 18.96% → 18.16%, foe_decked 42.28% → 39.65%, turn_prizes 14.03% → 15.20%, turn_hp 2.91% → 3.93%.

−Level Ball moves -1.66 pp against the list entering this step, -3.01 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.66 pp (-3.01 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.66 pp (-3.01 combined standard errors, gap SE 0.55%).
Largest gains: Mill +5.62 pp (contribution +0.74 pp).
Largest losses: Mega Starmie -8.88 pp (contribution -0.75 pp), Kecleon -5.12 pp (contribution -0.36 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.12 pp (contribution -0.23 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.05 per game. Sleepy Lost 2.16 → 2.56 per game. Slumbering Forest checks 4.44 → 8.86 per game. The sample has no separate counter for −Level Ball.
End reasons, weighted: prizes 5.70% → 6.44%, decked 18.96% → 18.14%, foe_decked 42.28% → 40.12%, turn_prizes 14.03% → 14.88%, turn_hp 2.91% → 4.20%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 6.44%, decked 18.96% → 18.14%, foe_decked 42.28% → 40.12%, turn_prizes 14.03% → 14.88%, turn_hp 2.91% → 4.20%.

−Life Dew moves -2.68 pp against the list entering this step, -4.88 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -2.68 pp (-4.88 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.68 pp (-4.88 combined standard errors, gap SE 0.55%).
Largest gains: Mill +6.00 pp (contribution +0.78 pp), Doll +2.75 pp (contribution +0.19 pp), 二森林 +0.13 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -12.37 pp (contribution -1.04 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.12 pp (contribution -0.56 pp), Carpet Set G (Clefairy / Ledian 60) -9.88 pp (contribution -0.52 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.42 per game. Sleepy Lost 2.16 → 2.54 per game. Slumbering Forest checks 4.44 → 9.96 per game. The sample has no separate counter for −Life Dew.
End reasons, weighted: prizes 5.70% → 9.91%, empty 15.69% → 13.04%, decked 18.96% → 17.56%, foe_decked 42.28% → 39.16%, turn_prizes 14.03% → 15.93%, turn_hp 2.91% → 3.90%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 9.91%, empty 15.69% → 13.04%, decked 18.96% → 17.56%, foe_decked 42.28% → 39.16%, turn_prizes 14.03% → 15.93%, turn_hp 2.91% → 3.90%.

−Lillie's Determination moves -3.28 pp against the list entering this step, -6.01 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -3.28 pp (-6.01 combined standard errors, gap SE 0.55%). Against the previous count it moves -3.28 pp (-6.01 combined standard errors, gap SE 0.55%).
Largest gains: Mill +4.75 pp (contribution +0.62 pp), Doll +3.63 pp (contribution +0.26 pp).
Largest losses: Mega Starmie -11.37 pp (contribution -0.96 pp), Carpet Set G (Clefairy / Ledian 60) -13.37 pp (contribution -0.70 pp), Kecleon -9.25 pp (contribution -0.65 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.39 per game. Sleepy Lost 2.16 → 2.49 per game. Slumbering Forest checks 4.44 → 9.49 per game. The sample has no separate counter for −Lillie's Determination.
End reasons, weighted: prizes 5.70% → 7.16%, empty 15.69% → 16.72%, decked 18.96% → 17.66%, foe_decked 42.28% → 38.59%, turn_prizes 14.03% → 15.23%, turn_hp 2.91% → 4.19%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.16%, empty 15.69% → 16.72%, decked 18.96% → 17.66%, foe_decked 42.28% → 38.59%, turn_prizes 14.03% → 15.23%, turn_hp 2.91% → 4.19%.

−Lillie's Poké Doll moves -2.18 pp against the list entering this step, -3.98 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -2.18 pp (-3.98 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.18 pp (-3.98 combined standard errors, gap SE 0.55%).
Largest gains: Mill +4.75 pp (contribution +0.62 pp), 二森林 +4.13 pp (contribution +0.21 pp), Doll +2.13 pp (contribution +0.15 pp).
Largest losses: Mega Starmie -9.50 pp (contribution -0.80 pp), Set M Standard 60 (Mew ex / Spiky Energy) -8.62 pp (contribution -0.51 pp), Set D Standard 60 (Charm Ogerpon) -4.13 pp (contribution -0.45 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.41 per game. Sleepy Lost 2.16 → 2.53 per game. Slumbering Forest checks 4.44 → 9.89 per game. The sample has no separate counter for −Lillie's Poké Doll.
End reasons, weighted: prizes 5.70% → 7.50%, decked 18.96% → 17.66%, foe_decked 42.28% → 39.49%, turn_hp 2.91% → 4.32%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.50%, decked 18.96% → 17.66%, foe_decked 42.28% → 39.49%, turn_hp 2.91% → 4.32%.

−Manaphy moves -1.98 pp against the list entering this step, -3.63 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -1.98 pp (-3.63 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.98 pp (-3.63 combined standard errors, gap SE 0.55%).
Largest gains: Mill +4.88 pp (contribution +0.64 pp), Unlimited 60 (Ambipom Hand Fling) +5.63 pp (contribution +0.17 pp), Set D Standard 60 (Charm Ogerpon) +1.38 pp (contribution +0.15 pp).
Largest losses: Mega Starmie -19.75 pp (contribution -1.66 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.87 pp (contribution -0.53 pp), Carpet Set G (Clefairy / Ledian 60) -6.00 pp (contribution -0.31 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.43 per game. Sleepy Lost 2.16 → 2.59 per game. Slumbering Forest checks 4.44 → 9.93 per game. The sample has no separate counter for −Manaphy.
End reasons, weighted: empty 15.69% → 16.96%, decked 18.96% → 17.78%, foe_decked 42.28% → 40.30%, turn_prizes 14.03% → 15.05%, turn_hp 2.91% → 3.90%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.69% → 16.96%, decked 18.96% → 17.78%, foe_decked 42.28% → 40.30%, turn_prizes 14.03% → 15.05%, turn_hp 2.91% → 3.90%.

−Mime Jr. moves -3.28 pp against the list entering this step, -6.01 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -3.28 pp (-6.01 combined standard errors, gap SE 0.55%). Against the previous count it moves -3.28 pp (-6.01 combined standard errors, gap SE 0.55%).
Largest gains: Mill +5.50 pp (contribution +0.72 pp).
Largest losses: Mega Starmie -9.75 pp (contribution -0.82 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.38 pp (contribution -0.81 pp), Kecleon -7.87 pp (contribution -0.55 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.44 per game. Sleepy Lost 2.16 → 1.82 per game. Slumbering Forest checks 4.44 → 8.97 per game. The sample has no separate counter for −Mime Jr..
End reasons, weighted: empty 15.69% → 16.56%, decked 18.96% → 17.91%, foe_decked 42.28% → 38.56%, turn_prizes 14.03% → 16.41%, turn_hp 2.91% → 4.47%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.69% → 16.56%, decked 18.96% → 17.91%, foe_decked 42.28% → 38.56%, turn_prizes 14.03% → 16.41%, turn_hp 2.91% → 4.47%.

−Nincada moves -1.86 pp against the list entering this step, -3.38 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Nincada: Dig [Colorless] 10: Flip a coin. If heads, prevent all effects of attacks, including damage, done to this Pokémon during your opponent's next turn.
Against the start the weighted rate moves -1.86 pp (-3.38 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.86 pp (-3.38 combined standard errors, gap SE 0.55%).
Largest gains: Mill +4.88 pp (contribution +0.64 pp), Celebi Mill +2.87 pp (contribution +0.15 pp), Doll +0.88 pp (contribution +0.06 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.37 pp (contribution -0.59 pp), Mega Starmie -6.75 pp (contribution -0.57 pp), Set M Standard 60 (Mew ex / Spiky Energy) -7.87 pp (contribution -0.47 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.48 per game. Sleepy Lost 2.16 → 2.59 per game. Slumbering Forest checks 4.44 → 9.92 per game. The sample has no separate counter for −Nincada.
End reasons, weighted: prizes 5.70% → 7.58%, empty 15.69% → 13.82%, decked 18.96% → 17.71%, foe_decked 42.28% → 40.24%, turn_prizes 14.03% → 16.15%, turn_hp 2.91% → 4.08%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.58%, empty 15.69% → 13.82%, decked 18.96% → 17.71%, foe_decked 42.28% → 40.24%, turn_prizes 14.03% → 16.15%, turn_hp 2.91% → 4.08%.

−Puzzle of Time moves -2.71 pp against the list entering this step, -4.96 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -2.71 pp (-4.96 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.71 pp (-4.96 combined standard errors, gap SE 0.55%).
Largest gains: Mill +4.50 pp (contribution +0.59 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.38 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -9.62 pp (contribution -0.81 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.00 pp (contribution -0.77 pp), Carpet Set G (Clefairy / Ledian 60) -9.38 pp (contribution -0.49 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.42 per game. Sleepy Lost 2.16 → 2.61 per game. Slumbering Forest checks 4.44 → 9.65 per game. The sample has no separate counter for −Puzzle of Time.
End reasons, weighted: prizes 5.70% → 7.35%, empty 15.69% → 14.41%, decked 18.96% → 17.92%, foe_decked 42.28% → 39.24%, turn_prizes 14.03% → 16.19%, turn_hp 2.91% → 4.28%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.35%, empty 15.69% → 14.41%, decked 18.96% → 17.92%, foe_decked 42.28% → 39.24%, turn_prizes 14.03% → 16.19%, turn_hp 2.91% → 4.28%.

−Rescue Carrier moves -1.78 pp against the list entering this step, -3.23 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -1.78 pp (-3.23 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.78 pp (-3.23 combined standard errors, gap SE 0.55%).
Largest gains: Mill +4.50 pp (contribution +0.59 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -8.62 pp (contribution -0.45 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.63 pp (contribution -0.40 pp), Mega Starmie -4.62 pp (contribution -0.39 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.33 per game. Sleepy Lost 2.16 → 2.43 per game. Slumbering Forest checks 4.44 → 9.53 per game. The sample has no separate counter for −Rescue Carrier.
End reasons, weighted: decked 18.96% → 18.22%, foe_decked 42.28% → 40.30%, turn_prizes 14.03% → 15.45%, turn_hp 2.91% → 4.00%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: decked 18.96% → 18.22%, foe_decked 42.28% → 40.30%, turn_prizes 14.03% → 15.45%, turn_hp 2.91% → 4.00%.

−Robo Substitute Team Flare Gear moves -2.54 pp against the list entering this step, -4.65 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -2.54 pp (-4.65 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.54 pp (-4.65 combined standard errors, gap SE 0.55%).
Largest gains: Mill +3.75 pp (contribution +0.49 pp).
Largest losses: Mega Starmie -10.00 pp (contribution -0.84 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.50 pp (contribution -0.49 pp), Carpet Set G (Clefairy / Ledian 60) -8.00 pp (contribution -0.42 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.41 per game. Sleepy Lost 2.16 → 2.53 per game. Slumbering Forest checks 4.44 → 9.85 per game. The sample has no separate counter for −Robo Substitute Team Flare Gear.
End reasons, weighted: prizes 5.70% → 7.45%, decked 18.96% → 18.08%, foe_decked 42.28% → 39.36%, turn_hp 2.91% → 4.59%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.45%, decked 18.96% → 18.08%, foe_decked 42.28% → 39.36%, turn_hp 2.91% → 4.59%.

−Sableye moves -1.96 pp against the list entering this step, -3.56 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -1.96 pp (-3.56 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.96 pp (-3.56 combined standard errors, gap SE 0.55%).
Largest gains: Mill +7.38 pp (contribution +0.96 pp), Worlds 2026 Hedrick Dragapult +0.38 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.75 pp (contribution -0.74 pp), Mega Starmie -8.62 pp (contribution -0.73 pp), Doll -4.62 pp (contribution -0.33 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.45 per game. Sleepy Lost 2.16 → 2.84 per game. Slumbering Forest checks 4.44 → 10.40 per game. The sample has no separate counter for −Sableye.
End reasons, weighted: empty 15.69% → 16.54%, decked 18.96% → 17.87%, foe_decked 42.28% → 40.08%, turn_prizes 14.03% → 15.17%, turn_hp 2.91% → 4.51%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 15.69% → 16.54%, decked 18.96% → 17.87%, foe_decked 42.28% → 40.08%, turn_prizes 14.03% → 15.17%, turn_hp 2.91% → 4.51%.

−Shedinja moves -2.03 pp against the list entering this step, -3.69 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless]: Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves -2.03 pp (-3.69 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.03 pp (-3.69 combined standard errors, gap SE 0.55%).
Largest gains: Mill +4.50 pp (contribution +0.59 pp), Set D Standard 60 (Charm Ogerpon) +0.38 pp (contribution +0.04 pp), Unlimited 60 (Ambipom Hand Fling) +1.25 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -10.00 pp (contribution -0.84 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.25 pp (contribution -0.58 pp), Carpet Set G (Clefairy / Ledian 60) -7.12 pp (contribution -0.37 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.39 per game. Sleepy Lost 2.16 → 2.52 per game. Slumbering Forest checks 4.44 → 9.81 per game. The sample has no separate counter for −Shedinja.
End reasons, weighted: prizes 5.70% → 8.58%, empty 15.69% → 13.58%, decked 18.96% → 17.83%, foe_decked 42.28% → 39.77%, turn_prizes 14.03% → 15.74%, turn_hp 2.91% → 4.12%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 8.58%, empty 15.69% → 13.58%, decked 18.96% → 17.83%, foe_decked 42.28% → 39.77%, turn_prizes 14.03% → 15.74%, turn_hp 2.91% → 4.12%.

−Slumbering Forest moves -1.42 pp against the list entering this step, -2.56 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves -1.42 pp (-2.56 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.42 pp (-2.56 combined standard errors, gap SE 0.55%).
Largest gains: Mill +5.25 pp (contribution +0.69 pp), Set D Standard 60 (Charm Ogerpon) +2.00 pp (contribution +0.22 pp), Doll +0.75 pp (contribution +0.05 pp).
Largest losses: Mega Starmie -6.25 pp (contribution -0.53 pp), Kecleon -7.12 pp (contribution -0.50 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.47 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.39 per game. Sleepy Lost 2.16 → 2.60 per game. Slumbering Forest checks 4.44 → 7.62 per game. The sample has no separate counter for −Slumbering Forest.
End reasons, weighted: prizes 5.70% → 7.58%, empty 15.69% → 14.56%, decked 18.96% → 17.74%, foe_decked 42.28% → 40.57%, turn_prizes 14.03% → 15.38%, turn_hp 2.91% → 3.64%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.58%, empty 15.69% → 14.56%, decked 18.96% → 17.74%, foe_decked 42.28% → 40.57%, turn_prizes 14.03% → 15.38%, turn_hp 2.91% → 3.64%.

−Snorlax Doll moves -1.31 pp against the list entering this step, -2.38 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.31 pp (-2.38 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.31 pp (-2.38 combined standard errors, gap SE 0.55%).
Largest gains: Mill +5.88 pp (contribution +0.77 pp), Doll +1.00 pp (contribution +0.07 pp), Celebi Mill +1.25 pp (contribution +0.06 pp).
Largest losses: Mega Starmie -10.50 pp (contribution -0.88 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.25 pp (contribution -0.36 pp), Carpet Set G (Clefairy / Ledian 60) -6.62 pp (contribution -0.35 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.38 per game. Sleepy Lost 2.16 → 2.57 per game. Slumbering Forest checks 4.44 → 10.02 per game. The sample has no separate counter for −Snorlax Doll.
End reasons, weighted: prizes 5.70% → 7.42%, empty 15.69% → 14.01%, decked 18.96% → 17.62%, foe_decked 42.28% → 40.58%, turn_prizes 14.03% → 15.27%, turn_hp 2.91% → 4.50%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.42%, empty 15.69% → 14.01%, decked 18.96% → 17.62%, foe_decked 42.28% → 40.58%, turn_prizes 14.03% → 15.27%, turn_hp 2.91% → 4.50%.

−Switch moves -2.05 pp against the list entering this step, -3.73 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves -2.05 pp (-3.73 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.05 pp (-3.73 combined standard errors, gap SE 0.55%).
Largest gains: Mill +5.00 pp (contribution +0.65 pp), Celebi Mill +1.50 pp (contribution +0.08 pp).
Largest losses: Mega Starmie -12.00 pp (contribution -1.01 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.87 pp (contribution -0.53 pp), Carpet Set G (Clefairy / Ledian 60) -7.37 pp (contribution -0.39 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.39 per game. Sleepy Lost 2.16 → 2.49 per game. Slumbering Forest checks 4.44 → 10.02 per game. The sample has no separate counter for −Switch.
End reasons, weighted: prizes 5.70% → 6.84%, empty 15.69% → 14.55%, decked 18.96% → 17.96%, foe_decked 42.28% → 39.85%, turn_prizes 14.03% → 15.96%, turn_hp 2.91% → 4.38%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 6.84%, empty 15.69% → 14.55%, decked 18.96% → 17.96%, foe_decked 42.28% → 39.85%, turn_prizes 14.03% → 15.96%, turn_hp 2.91% → 4.38%.

−Team Rocket's Handiwork moves -4.59 pp against the list entering this step, -8.50 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -4.59 pp (-8.50 combined standard errors, gap SE 0.54%). Against the previous count it moves -4.59 pp (-8.50 combined standard errors, gap SE 0.54%).
Largest gains: Mill +1.88 pp (contribution +0.25 pp).
Largest losses: Mega Starmie -11.62 pp (contribution -0.98 pp), Kecleon -11.87 pp (contribution -0.83 pp), Carpet Set G (Clefairy / Ledian 60) -12.12 pp (contribution -0.64 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.43 per game. Sleepy Lost 2.16 → 2.60 per game. Slumbering Forest checks 4.44 → 10.07 per game. The sample has no separate counter for −Team Rocket's Handiwork.
End reasons, weighted: prizes 5.70% → 7.67%, empty 15.69% → 13.83%, foe_decked 42.28% → 36.91%, turn_prizes 14.03% → 17.33%, turn_hp 2.91% → 5.14%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.67%, empty 15.69% → 13.83%, foe_decked 42.28% → 36.91%, turn_prizes 14.03% → 17.33%, turn_hp 2.91% → 5.14%.

−VS Seeker moves -3.00 pp against the list entering this step, -5.51 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -3.00 pp (-5.51 combined standard errors, gap SE 0.55%). Against the previous count it moves -3.00 pp (-5.51 combined standard errors, gap SE 0.55%).
Largest gains: Mill +3.12 pp (contribution +0.41 pp), Set M Standard 60 (Mew ex / Spiky Energy) +3.25 pp (contribution +0.19 pp).
Largest losses: Mega Starmie -11.62 pp (contribution -0.98 pp), Carpet Set G (Clefairy / Ledian 60) -10.12 pp (contribution -0.53 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.50 pp (contribution -0.49 pp).
The unweighted mean would keep −Energy Search at 57.60%.
Sing 0.00 → 1.41 per game. Sleepy Lost 2.16 → 2.56 per game. Slumbering Forest checks 4.44 → 9.94 per game. The sample has no separate counter for −VS Seeker.
End reasons, weighted: prizes 5.70% → 7.72%, empty 15.69% → 14.00%, decked 18.96% → 18.22%, foe_decked 42.28% → 38.57%, turn_prizes 14.03% → 16.35%, turn_hp 2.91% → 4.54%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 5.70% → 7.72%, empty 15.69% → 14.00%, decked 18.96% → 18.22%, foe_decked 42.28% → 38.57%, turn_prizes 14.03% → 16.35%, turn_hp 2.91% → 4.54%.

## Step 2

List entering this step: weighted 41.88% ± 0.40%. Each row replaces one copy of that card with Swablu.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sing | Sleepy Lost | Forest |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Energy Search | 1 | 41.95% | 0.40% | 57.27% | Mill 9.62% | +0.07 pp | 1.50 | 2.73 | 9.31 |
| Field Blower | 1 | 41.35% | 0.40% | 56.99% | Mill 8.38% | -0.53 pp | 1.83 | 2.58 | 10.28 |
| Igglybuff | 3 | 41.34% | 0.40% | 56.60% | Mill 10.88% | -0.54 pp | 1.85 | 2.52 | 9.90 |
| Rescue Carrier | 2 | 41.17% | 0.39% | 56.86% | Mill 8.88% | -0.71 pp | 1.80 | 2.45 | 9.58 |
| Nincada | 1 | 41.08% | 0.39% | 56.76% | Mill 8.00% | -0.80 pp | 1.88 | 2.61 | 10.16 |
| Manaphy | 1 | 41.05% | 0.39% | 57.01% | Mill 10.12% | -0.83 pp | 1.85 | 2.69 | 10.11 |
| Snorlax Doll | 2 | 41.01% | 0.40% | 56.63% | Mill 8.88% | -0.87 pp | 1.81 | 2.59 | 9.83 |
| Shedinja | 1 | 40.88% | 0.39% | 56.67% | Mill 7.00% | -0.99 pp | 1.80 | 2.60 | 9.89 |
| Robo Substitute Team Flare Gear | 4 | 40.84% | 0.39% | 56.62% | Mill 9.38% | -1.04 pp | 1.82 | 2.61 | 9.92 |
| Darkness Energy | 4 | 40.77% | 0.40% | 56.42% | Mill 9.50% | -1.11 pp | 1.57 | 2.67 | 9.66 |
| Battle Cage | 3 | 40.69% | 0.40% | 56.23% | Mill 8.62% | -1.19 pp | 1.83 | 2.59 | 9.99 |
| Arven | 1 | 40.67% | 0.39% | 56.40% | Mill 9.62% | -1.21 pp | 1.64 | 2.64 | 9.45 |
| Level Ball | 2 | 40.60% | 0.39% | 56.48% | Mill 8.12% | -1.28 pp | 1.51 | 2.55 | 9.21 |
| Cursed Shovel | 3 | 40.44% | 0.39% | 56.16% | Mill 7.75% | -1.44 pp | 1.80 | 2.61 | 10.07 |
| Slumbering Forest | 2 | 40.42% | 0.39% | 56.34% | Mill 7.62% | -1.46 pp | 1.84 | 2.62 | 6.95 |
| Lillie's Poké Doll | 4 | 40.41% | 0.39% | 56.26% | Mill 9.88% | -1.47 pp | 1.85 | 2.62 | 9.97 |
| Sableye | 2 | 40.29% | 0.39% | 56.10% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 9.50% | -1.59 pp | 1.95 | 2.78 | 10.49 |
| Puzzle of Time | 4 | 39.96% | 0.39% | 55.74% | Mill 9.12% | -1.92 pp | 1.81 | 2.63 | 9.87 |
| Switch | 1 | 39.88% | 0.39% | 55.70% | Mill 8.50% | -2.00 pp | 1.76 | 2.51 | 9.94 |
| Mime Jr. | 2 | 39.76% | 0.39% | 55.32% | Mill 9.38% | -2.11 pp | 1.89 | 1.87 | 9.13 |
| Life Dew | 1 | 39.70% | 0.39% | 55.57% | Mill 9.62% | -2.18 pp | 1.83 | 2.59 | 10.02 |
| Lillie's Determination | 4 | 39.39% | 0.39% | 55.20% | Mill 10.12% | -2.49 pp | 1.77 | 2.54 | 9.42 |
| VS Seeker | 4 | 39.13% | 0.38% | 55.07% | Mill 7.25% | -2.75 pp | 1.86 | 2.61 | 10.10 |
| Buddy-Buddy Poffin | 2 | 38.76% | 0.39% | 54.68% | Mill 8.00% | -3.12 pp | 1.87 | 2.47 | 9.69 |
| Team Rocket's Handiwork | 4 | 38.09% | 0.38% | 54.22% | Mill 6.38% | -3.79 pp | 1.85 | 2.67 | 10.20 |

Kept −Energy Search for Swablu at 41.95% (+0.07 pp against the previous count, 0.13 combined standard errors).

Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Energy Search: Search your deck for a Basic Energy card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.23 pp (-2.22 combined standard errors, gap SE 0.56%). Against the previous count it moves +0.07 pp (0.13 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +4.13 pp (contribution +0.45 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.37 pp (contribution +0.14 pp), Mega Starmie +1.50 pp (contribution +0.13 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.12 pp (contribution -0.23 pp), Doll -2.37 pp (contribution -0.17 pp), Carpet Set G (Clefairy / Ledian 60) -2.75 pp (contribution -0.14 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.50 per game. Sleepy Lost 2.58 → 2.73 per game. Slumbering Forest checks 8.80 → 9.31 per game. The sample has no separate counter for −Energy Search.
End reasons, weighted: turn_hp 3.79% → 4.34%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start, and it did not move by a combined standard error against the previous count. The end reasons that moved are: turn_hp 3.79% → 4.34%.

−Arven moves -1.21 pp against the list entering this step, -2.18 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -2.51 pp (-4.58 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.21 pp (-2.18 combined standard errors, gap SE 0.55%).
Largest gains: Doll +3.50 pp (contribution +0.25 pp), Celebi Mill +3.00 pp (contribution +0.15 pp), Mill +0.50 pp (contribution +0.07 pp).
Largest losses: Carpet Set G (Clefairy / Ledian 60) -6.12 pp (contribution -0.32 pp), Mega Starmie -3.63 pp (contribution -0.30 pp), Kecleon -4.13 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.64 per game. Sleepy Lost 2.58 → 2.64 per game. Slumbering Forest checks 8.80 → 9.45 per game. The sample has no separate counter for −Arven.
End reasons, weighted: prizes 7.54% → 8.24%, decked 17.40% → 16.88%, foe_decked 40.63% → 39.39%, turn_hp 3.79% → 4.33%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.24%, decked 17.40% → 16.88%, foe_decked 40.63% → 39.39%, turn_hp 3.79% → 4.33%.

−Battle Cage moves -1.19 pp against the list entering this step, -2.14 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves -2.50 pp (-4.51 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.19 pp (-2.14 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +5.37 pp (contribution +0.59 pp), Kecleon +0.38 pp (contribution +0.03 pp), Unlimited 60 (Ambipom Hand Fling) +0.12 pp (contribution +0.00 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.12 pp (contribution -0.34 pp), Worlds 2026 Hedrick Dragapult -6.13 pp (contribution -0.31 pp), Doll -4.25 pp (contribution -0.30 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.83 per game. Sleepy Lost 2.58 → 2.59 per game. Slumbering Forest checks 8.80 → 9.99 per game. The sample has no separate counter for −Battle Cage.
End reasons, weighted: prizes 7.54% → 8.35%, empty 14.98% → 13.62%, foe_decked 40.63% → 39.47%, turn_prizes 15.21% → 16.22%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.35%, empty 14.98% → 13.62%, foe_decked 40.63% → 39.47%, turn_prizes 15.21% → 16.22%.

−Buddy-Buddy Poffin moves -3.12 pp against the list entering this step, -5.68 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -4.42 pp (-8.12 combined standard errors, gap SE 0.54%). Against the previous count it moves -3.12 pp (-5.68 combined standard errors, gap SE 0.55%).
Largest gains: none.
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.75 pp (contribution -0.41 pp), Carpet Set G (Clefairy / Ledian 60) -7.75 pp (contribution -0.41 pp), Kecleon -4.75 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.87 per game. Sleepy Lost 2.58 → 2.47 per game. Slumbering Forest checks 8.80 → 9.69 per game. The sample has no separate counter for −Buddy-Buddy Poffin.
End reasons, weighted: prizes 7.54% → 6.36%, empty 14.98% → 16.83%, foe_decked 40.63% → 37.61%, turn_prizes 15.21% → 16.69%, turn_hp 3.79% → 4.53%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 6.36%, empty 14.98% → 16.83%, foe_decked 40.63% → 37.61%, turn_prizes 15.21% → 16.69%, turn_hp 3.79% → 4.53%.

−Cursed Shovel moves -1.44 pp against the list entering this step, -2.61 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -2.74 pp (-5.01 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.44 pp (-2.61 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.00 pp (contribution +0.33 pp), Celebi Mill +1.38 pp (contribution +0.07 pp), Worlds 2026 Hedrick Dragapult +0.75 pp (contribution +0.04 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.62 pp (contribution -0.51 pp), Mega Starmie -4.50 pp (contribution -0.38 pp), Carpet Set G (Clefairy / Ledian 60) -6.12 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.80 per game. Sleepy Lost 2.58 → 2.61 per game. Slumbering Forest checks 8.80 → 10.07 per game. The sample has no separate counter for −Cursed Shovel.
End reasons, weighted: prizes 7.54% → 8.33%, empty 14.98% → 13.60%, foe_decked 40.63% → 39.17%, turn_prizes 15.21% → 16.52%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.33%, empty 14.98% → 13.60%, foe_decked 40.63% → 39.17%, turn_prizes 15.21% → 16.52%.

−Darkness Energy moves -1.11 pp against the list entering this step, -2.01 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves -2.42 pp (-4.39 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.11 pp (-2.01 combined standard errors, gap SE 0.55%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +5.00 pp (contribution +0.30 pp), Mill +0.38 pp (contribution +0.05 pp), Set S Standard 60 (Floragato hunter) +1.13 pp (contribution +0.04 pp).
Largest losses: 二森林 -6.25 pp (contribution -0.32 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.62 pp (contribution -0.29 pp), Mega Starmie -2.25 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.57 per game. Sleepy Lost 2.58 → 2.67 per game. Slumbering Forest checks 8.80 → 9.66 per game. The sample has no separate counter for −Darkness Energy.
End reasons, weighted: foe_decked 40.63% → 39.47%, turn_prizes 15.21% → 16.02%, turn_hp 3.79% → 4.35%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 40.63% → 39.47%, turn_prizes 15.21% → 16.02%, turn_hp 3.79% → 4.35%.

−Level Ball moves -1.28 pp against the list entering this step, -2.32 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -2.59 pp (-4.72 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.28 pp (-2.32 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +2.50 pp (contribution +0.13 pp), Set S Standard 60 (Floragato hunter) +0.50 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -4.50 pp (contribution -0.38 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.63 pp (contribution -0.22 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.62 pp (contribution -0.18 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.51 per game. Sleepy Lost 2.58 → 2.55 per game. Slumbering Forest checks 8.80 → 9.21 per game. The sample has no separate counter for −Level Ball.
End reasons, weighted: empty 14.98% → 15.65%, foe_decked 40.63% → 39.35%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.98% → 15.65%, foe_decked 40.63% → 39.35%.

−Life Dew moves -2.18 pp against the list entering this step, -3.96 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -3.48 pp (-6.38 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.18 pp (-3.96 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +3.12 pp (contribution +0.16 pp), Kecleon +1.87 pp (contribution +0.13 pp), Mill +0.50 pp (contribution +0.07 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.00 pp (contribution -0.55 pp), Mega Starmie -6.13 pp (contribution -0.51 pp), Carpet Set G (Clefairy / Ledian 60) -8.50 pp (contribution -0.45 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.83 per game. Sleepy Lost 2.58 → 2.59 per game. Slumbering Forest checks 8.80 → 10.02 per game. The sample has no separate counter for −Life Dew.
End reasons, weighted: prizes 7.54% → 10.66%, empty 14.98% → 13.00%, foe_decked 40.63% → 38.49%, turn_prizes 15.21% → 16.10%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 10.66%, empty 14.98% → 13.00%, foe_decked 40.63% → 38.49%, turn_prizes 15.21% → 16.10%.

−Lillie's Determination moves -2.49 pp against the list entering this step, -4.50 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -3.79 pp (-6.92 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.49 pp (-4.50 combined standard errors, gap SE 0.55%).
Largest gains: Mill +1.00 pp (contribution +0.13 pp), Celebi Mill +1.75 pp (contribution +0.09 pp).
Largest losses: Mega Starmie -6.25 pp (contribution -0.53 pp), Carpet Set G (Clefairy / Ledian 60) -8.37 pp (contribution -0.44 pp), Worlds 2026 Hedrick Dragapult -8.50 pp (contribution -0.44 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.77 per game. Sleepy Lost 2.58 → 2.54 per game. Slumbering Forest checks 8.80 → 9.42 per game. The sample has no separate counter for −Lillie's Determination.
End reasons, weighted: prizes 7.54% → 8.19%, empty 14.98% → 16.36%, decked 17.40% → 16.89%, foe_decked 40.63% → 37.98%, turn_hp 3.79% → 4.59%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.19%, empty 14.98% → 16.36%, decked 17.40% → 16.89%, foe_decked 40.63% → 37.98%, turn_hp 3.79% → 4.59%.

−Lillie's Poké Doll moves -1.47 pp against the list entering this step, -2.66 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -2.77 pp (-5.06 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.47 pp (-2.66 combined standard errors, gap SE 0.55%).
Largest gains: Mill +0.75 pp (contribution +0.10 pp), Doll +1.38 pp (contribution +0.10 pp), Kecleon +0.63 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -4.50 pp (contribution -0.38 pp), Set D Standard 60 (Charm Ogerpon) -3.00 pp (contribution -0.33 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.88 pp (contribution -0.29 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.85 per game. Sleepy Lost 2.58 → 2.62 per game. Slumbering Forest checks 8.80 → 9.97 per game. The sample has no separate counter for −Lillie's Poké Doll.
End reasons, weighted: prizes 7.54% → 8.34%, foe_decked 40.63% → 38.99%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.34%, foe_decked 40.63% → 38.99%.

−Manaphy moves -0.83 pp against the list entering this step, -1.50 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -2.14 pp (-3.89 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.83 pp (-1.50 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.75 pp (contribution +0.41 pp), Set S Standard 60 (Floragato hunter) +4.13 pp (contribution +0.15 pp), Mill +1.00 pp (contribution +0.13 pp).
Largest losses: Mega Starmie -12.63 pp (contribution -1.06 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.00 pp (contribution -0.33 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.25 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.85 per game. Sleepy Lost 2.58 → 2.69 per game. Slumbering Forest checks 8.80 → 10.11 per game. The sample has no separate counter for −Manaphy.
End reasons, weighted: prizes 7.54% → 6.75%, empty 14.98% → 15.98%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 6.75%, empty 14.98% → 15.98%.

−Mime Jr. moves -2.11 pp against the list entering this step, -3.82 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -3.42 pp (-6.22 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.11 pp (-3.82 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.00 pp (contribution +0.33 pp), Celebi Mill +0.75 pp (contribution +0.04 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.47 pp), Carpet Set G (Clefairy / Ledian 60) -8.37 pp (contribution -0.44 pp), Mega Starmie -4.63 pp (contribution -0.39 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.89 per game. Sleepy Lost 2.58 → 1.87 per game. Slumbering Forest checks 8.80 → 9.13 per game. The sample has no separate counter for −Mime Jr..
End reasons, weighted: prizes 7.54% → 6.72%, empty 14.98% → 15.75%, decked 17.40% → 16.88%, foe_decked 40.63% → 38.22%, turn_prizes 15.21% → 16.78%, turn_hp 3.79% → 5.07%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 6.72%, empty 14.98% → 15.75%, decked 17.40% → 16.88%, foe_decked 40.63% → 38.22%, turn_prizes 15.21% → 16.78%, turn_hp 3.79% → 5.07%.

−Nincada moves -0.80 pp against the list entering this step, -1.45 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Nincada: Dig [Colorless] 10: Flip a coin. If heads, prevent all effects of attacks, including damage, done to this Pokémon during your opponent's next turn.
Against the start the weighted rate moves -2.11 pp (-3.83 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.80 pp (-1.45 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.88 pp (contribution +0.32 pp), Kecleon +2.75 pp (contribution +0.19 pp), Worlds 2026 Hedrick Dragapult +2.88 pp (contribution +0.15 pp).
Largest losses: Mega Starmie -4.00 pp (contribution -0.34 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.88 pp (contribution -0.32 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.00 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.88 per game. Sleepy Lost 2.58 → 2.61 per game. Slumbering Forest checks 8.80 → 10.16 per game. The sample has no separate counter for −Nincada.
End reasons, weighted: prizes 7.54% → 8.15%, empty 14.98% → 13.73%, foe_decked 40.63% → 39.89%, turn_prizes 15.21% → 16.07%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.15%, empty 14.98% → 13.73%, foe_decked 40.63% → 39.89%, turn_prizes 15.21% → 16.07%.

−Puzzle of Time moves -1.92 pp against the list entering this step, -3.49 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -3.23 pp (-5.91 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.92 pp (-3.49 combined standard errors, gap SE 0.55%).
Largest gains: Doll +1.88 pp (contribution +0.13 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.62 pp (contribution -0.51 pp), Mega Starmie -5.25 pp (contribution -0.44 pp), Worlds 2026 Hedrick Dragapult -5.87 pp (contribution -0.30 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.81 per game. Sleepy Lost 2.58 → 2.63 per game. Slumbering Forest checks 8.80 → 9.87 per game. The sample has no separate counter for −Puzzle of Time.
End reasons, weighted: prizes 7.54% → 8.32%, empty 14.98% → 14.03%, foe_decked 40.63% → 38.39%, turn_prizes 15.21% → 17.04%, turn_hp 3.79% → 4.80%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.32%, empty 14.98% → 14.03%, foe_decked 40.63% → 38.39%, turn_prizes 15.21% → 17.04%, turn_hp 3.79% → 4.80%.

−Rescue Carrier moves -0.71 pp against the list entering this step, -1.28 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -2.01 pp (-3.67 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.71 pp (-1.28 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +0.50 pp (contribution +0.06 pp), Celebi Mill +1.00 pp (contribution +0.05 pp), Doll +0.25 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.25 pp (contribution -0.36 pp), Set S Standard 60 (Floragato hunter) -3.50 pp (contribution -0.12 pp), Carpet Set G (Clefairy / Ledian 60) -2.12 pp (contribution -0.11 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.80 per game. Sleepy Lost 2.58 → 2.45 per game. Slumbering Forest checks 8.80 → 9.58 per game. The sample has no separate counter for −Rescue Carrier.
End reasons, weighted: prizes 7.54% → 6.38%, empty 14.98% → 16.22%, foe_decked 40.63% → 39.86%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 6.38%, empty 14.98% → 16.22%, foe_decked 40.63% → 39.86%.

−Robo Substitute Team Flare Gear moves -1.04 pp against the list entering this step, -1.88 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -2.35 pp (-4.27 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.04 pp (-1.88 combined standard errors, gap SE 0.55%).
Largest gains: Kecleon +1.00 pp (contribution +0.07 pp), Mill +0.25 pp (contribution +0.03 pp), Celebi Mill +0.62 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -6.00 pp (contribution -0.50 pp), Carpet Set G (Clefairy / Ledian 60) -3.75 pp (contribution -0.20 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.13 pp (contribution -0.12 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.82 per game. Sleepy Lost 2.58 → 2.61 per game. Slumbering Forest checks 8.80 → 9.92 per game. The sample has no separate counter for −Robo Substitute Team Flare Gear.
End reasons, weighted: prizes 7.54% → 8.69%, foe_decked 40.63% → 39.51%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.69%, foe_decked 40.63% → 39.51%.

−Sableye moves -1.59 pp against the list entering this step, -2.87 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -2.90 pp (-5.27 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.59 pp (-2.87 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.25 pp (contribution +0.25 pp), Mill +1.62 pp (contribution +0.21 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.88 pp (contribution -0.64 pp), Mega Starmie -4.63 pp (contribution -0.39 pp), Doll -3.87 pp (contribution -0.27 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.95 per game. Sleepy Lost 2.58 → 2.78 per game. Slumbering Forest checks 8.80 → 10.49 per game. The sample has no separate counter for −Sableye.
End reasons, weighted: prizes 7.54% → 6.42%, empty 14.98% → 16.49%, foe_decked 40.63% → 38.80%, turn_prizes 15.21% → 15.90%, turn_hp 3.79% → 4.46%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 6.42%, empty 14.98% → 16.49%, foe_decked 40.63% → 38.80%, turn_prizes 15.21% → 15.90%, turn_hp 3.79% → 4.46%.

−Shedinja moves -0.99 pp against the list entering this step, -1.80 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless]: Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves -2.30 pp (-4.20 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.99 pp (-1.80 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +1.87 pp (contribution +0.21 pp), Doll +0.63 pp (contribution +0.04 pp), Unlimited 60 (Ambipom Hand Fling) +0.12 pp (contribution +0.00 pp).
Largest losses: Mill -2.12 pp (contribution -0.28 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.12 pp (contribution -0.23 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.75 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.80 per game. Sleepy Lost 2.58 → 2.60 per game. Slumbering Forest checks 8.80 → 9.89 per game. The sample has no separate counter for −Shedinja.
End reasons, weighted: prizes 7.54% → 9.15%, empty 14.98% → 13.32%, foe_decked 40.63% → 39.43%, turn_prizes 15.21% → 16.07%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 9.15%, empty 14.98% → 13.32%, foe_decked 40.63% → 39.43%, turn_prizes 15.21% → 16.07%.

−Slumbering Forest moves -1.46 pp against the list entering this step, -2.66 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves -2.77 pp (-5.08 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.46 pp (-2.66 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.00 pp (contribution +0.22 pp), Celebi Mill +3.37 pp (contribution +0.17 pp), 二森林 +1.25 pp (contribution +0.06 pp).
Largest losses: Mega Starmie -5.75 pp (contribution -0.48 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.12 pp (contribution -0.45 pp), Carpet Set G (Clefairy / Ledian 60) -5.25 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.84 per game. Sleepy Lost 2.58 → 2.62 per game. Slumbering Forest checks 8.80 → 6.95 per game. The sample has no separate counter for −Slumbering Forest.
End reasons, weighted: prizes 7.54% → 9.19%, empty 14.98% → 14.34%, foe_decked 40.63% → 39.17%, turn_prizes 15.21% → 15.74%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 9.19%, empty 14.98% → 14.34%, foe_decked 40.63% → 39.17%, turn_prizes 15.21% → 15.74%.

−Snorlax Doll moves -0.87 pp against the list entering this step, -1.57 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -2.18 pp (-3.96 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.87 pp (-1.57 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.38 pp (contribution +0.37 pp), Worlds 2026 Hedrick Dragapult +2.88 pp (contribution +0.15 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.50 pp (contribution +0.03 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.12 pp (contribution -0.34 pp), Carpet Set G (Clefairy / Ledian 60) -6.12 pp (contribution -0.32 pp), Mega Starmie -3.75 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.81 per game. Sleepy Lost 2.58 → 2.59 per game. Slumbering Forest checks 8.80 → 9.83 per game. The sample has no separate counter for −Snorlax Doll.
End reasons, weighted: prizes 7.54% → 8.25%, empty 14.98% → 14.12%, foe_decked 40.63% → 39.92%, turn_prizes 15.21% → 15.79%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.25%, empty 14.98% → 14.12%, foe_decked 40.63% → 39.92%, turn_prizes 15.21% → 15.79%.

−Switch moves -2.00 pp against the list entering this step, -3.63 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves -3.30 pp (-6.04 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.00 pp (-3.63 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +1.25 pp (contribution +0.14 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.00 pp (contribution -0.66 pp), 二森林 -6.00 pp (contribution -0.31 pp), Doll -3.25 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.76 per game. Sleepy Lost 2.58 → 2.51 per game. Slumbering Forest checks 8.80 → 9.94 per game. The sample has no separate counter for −Switch.
End reasons, weighted: prizes 7.54% → 8.34%, empty 14.98% → 14.02%, foe_decked 40.63% → 38.41%, turn_prizes 15.21% → 16.07%, turn_hp 3.79% → 4.84%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.34%, empty 14.98% → 14.02%, foe_decked 40.63% → 38.41%, turn_prizes 15.21% → 16.07%, turn_hp 3.79% → 4.84%.

−Team Rocket's Handiwork moves -3.79 pp against the list entering this step, -6.98 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -5.10 pp (-9.46 combined standard errors, gap SE 0.54%). Against the previous count it moves -3.79 pp (-6.98 combined standard errors, gap SE 0.54%).
Largest gains: none.
Largest losses: Mega Starmie -8.38 pp (contribution -0.70 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.00 pp (contribution -0.66 pp), Kecleon -5.75 pp (contribution -0.40 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.85 per game. Sleepy Lost 2.58 → 2.67 per game. Slumbering Forest checks 8.80 → 10.20 per game. The sample has no separate counter for −Team Rocket's Handiwork.
End reasons, weighted: prizes 7.54% → 8.69%, empty 14.98% → 13.57%, foe_decked 40.63% → 36.69%, turn_prizes 15.21% → 18.04%, turn_hp 3.79% → 4.69%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.69%, empty 14.98% → 13.57%, foe_decked 40.63% → 36.69%, turn_prizes 15.21% → 18.04%, turn_hp 3.79% → 4.69%.

−VS Seeker moves -2.75 pp against the list entering this step, -5.02 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -4.05 pp (-7.47 combined standard errors, gap SE 0.54%). Against the previous count it moves -2.75 pp (-5.02 combined standard errors, gap SE 0.55%).
Largest gains: none.
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.12 pp (contribution -0.56 pp), Kecleon -6.37 pp (contribution -0.44 pp), Carpet Set G (Clefairy / Ledian 60) -6.00 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Sing 1.32 → 1.86 per game. Sleepy Lost 2.58 → 2.61 per game. Slumbering Forest checks 8.80 → 10.10 per game. The sample has no separate counter for −VS Seeker.
End reasons, weighted: prizes 7.54% → 8.13%, empty 14.98% → 13.89%, foe_decked 40.63% → 37.67%, turn_prizes 15.21% → 17.49%, turn_hp 3.79% → 4.61%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.54% → 8.13%, empty 14.98% → 13.89%, foe_decked 40.63% → 37.67%, turn_prizes 15.21% → 17.49%, turn_hp 3.79% → 4.61%.

## Step 3

List entering this step: weighted 41.95% ± 0.40%. Each row replaces one copy of that card with Swablu.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sing | Sleepy Lost | Forest |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Field Blower | 1 | 41.07% | 0.40% | 56.83% | Mill 9.75% | -0.89 pp | 1.75 | 2.71 | 10.25 |
| Level Ball | 2 | 41.02% | 0.40% | 56.61% | Mill 9.88% | -0.93 pp | 1.54 | 2.71 | 9.36 |
| Snorlax Doll | 2 | 41.02% | 0.40% | 56.62% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 10.38% | -0.93 pp | 1.72 | 2.70 | 10.12 |
| Battle Cage | 3 | 40.85% | 0.39% | 56.58% | Mill 8.75% | -1.10 pp | 1.78 | 2.70 | 10.05 |
| Nincada | 1 | 40.82% | 0.39% | 56.55% | Mill 10.00% | -1.14 pp | 1.83 | 2.73 | 10.15 |
| Cursed Shovel | 3 | 40.67% | 0.40% | 56.35% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 11.50% | -1.28 pp | 1.79 | 2.71 | 9.96 |
| Igglybuff | 3 | 40.47% | 0.39% | 56.15% | Mill 9.00% | -1.48 pp | 1.80 | 2.66 | 9.87 |
| Manaphy | 1 | 40.45% | 0.39% | 56.44% | Mill 10.38% | -1.50 pp | 1.75 | 2.82 | 9.96 |
| Shedinja | 1 | 40.43% | 0.39% | 56.20% | Mill 9.12% | -1.52 pp | 1.75 | 2.69 | 9.90 |
| Arven | 1 | 40.21% | 0.39% | 55.97% | Mill 9.00% | -1.74 pp | 1.67 | 2.73 | 9.89 |
| Darkness Energy | 4 | 40.10% | 0.39% | 56.07% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 8.38% | -1.85 pp | 1.44 | 2.78 | 9.47 |
| Rescue Carrier | 2 | 40.06% | 0.39% | 55.94% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 9.12% | -1.89 pp | 1.71 | 2.61 | 9.74 |
| Slumbering Forest | 2 | 40.02% | 0.39% | 55.90% | Mill 7.12% | -1.93 pp | 1.77 | 2.69 | 6.92 |
| Switch | 1 | 39.94% | 0.39% | 55.67% | Mill 8.75% | -2.01 pp | 1.72 | 2.63 | 10.01 |
| Sableye | 2 | 39.77% | 0.40% | 55.35% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 8.75% | -2.18 pp | 1.85 | 2.88 | 10.40 |
| Robo Substitute Team Flare Gear | 4 | 39.77% | 0.39% | 55.50% | Mill 10.12% | -2.18 pp | 1.73 | 2.66 | 9.93 |
| Mime Jr. | 2 | 39.74% | 0.40% | 55.06% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 11.12% | -2.21 pp | 1.82 | 1.97 | 9.18 |
| Life Dew | 1 | 39.68% | 0.39% | 55.59% | Mill 6.88% | -2.27 pp | 1.76 | 2.70 | 9.89 |
| Lillie's Poké Doll | 4 | 39.35% | 0.38% | 55.40% | Mill 8.50% | -2.60 pp | 1.79 | 2.69 | 9.92 |
| Puzzle of Time | 4 | 39.22% | 0.39% | 55.12% | Mill 8.62% | -2.73 pp | 1.72 | 2.69 | 9.82 |
| Buddy-Buddy Poffin | 2 | 39.21% | 0.39% | 55.03% | Mill 8.00% | -2.74 pp | 1.80 | 2.55 | 9.73 |
| Lillie's Determination | 4 | 38.77% | 0.39% | 54.69% | Mill 9.00% | -3.18 pp | 1.70 | 2.69 | 9.72 |
| VS Seeker | 4 | 38.38% | 0.38% | 54.44% | Mill 7.00% | -3.58 pp | 1.79 | 2.72 | 10.11 |
| Team Rocket's Handiwork | 4 | 36.96% | 0.37% | 53.31% | Mill 7.12% | -4.99 pp | 1.79 | 2.67 | 9.98 |

Kept −Field Blower for Swablu at 41.07% (-0.89 pp against the previous count, -1.59 combined standard errors).

Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves -2.12 pp (-3.84 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.89 pp (-1.59 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set G (Clefairy / Ledian 60) +3.12 pp (contribution +0.16 pp), Unlimited 60 (Ambipom Hand Fling) +5.13 pp (contribution +0.16 pp), Mill +0.13 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -3.75 pp (contribution -0.32 pp), Set D Standard 60 (Charm Ogerpon) -2.25 pp (contribution -0.25 pp), Doll -3.25 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.75 per game. Sleepy Lost 2.73 → 2.71 per game. Slumbering Forest checks 9.31 → 10.25 per game. The sample has no separate counter for −Field Blower.
End reasons, weighted: foe_decked 40.43% → 39.56%, turn_prizes 15.48% → 16.28%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: foe_decked 40.43% → 39.56%, turn_prizes 15.48% → 16.28%.

−Arven moves -1.74 pp against the list entering this step, -3.14 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -2.97 pp (-5.43 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.74 pp (-3.14 combined standard errors, gap SE 0.56%).
Largest gains: Doll +5.63 pp (contribution +0.40 pp), Unlimited 60 (Ambipom Hand Fling) +1.87 pp (contribution +0.06 pp), Celebi Mill +0.50 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -5.75 pp (contribution -0.48 pp), Set D Standard 60 (Charm Ogerpon) -3.88 pp (contribution -0.43 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.87 pp (contribution -0.35 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.67 per game. Sleepy Lost 2.73 → 2.73 per game. Slumbering Forest checks 9.31 → 9.89 per game. The sample has no separate counter for −Arven.
End reasons, weighted: prizes 7.51% → 8.12%, empty 14.55% → 15.17%, foe_decked 40.43% → 38.83%, turn_prizes 15.48% → 16.03%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 8.12%, empty 14.55% → 15.17%, foe_decked 40.43% → 38.83%, turn_prizes 15.48% → 16.03%.

−Battle Cage moves -1.10 pp against the list entering this step, -1.98 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves -2.33 pp (-4.25 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.10 pp (-1.98 combined standard errors, gap SE 0.56%).
Largest gains: Doll +2.50 pp (contribution +0.18 pp), Carpet Set G (Clefairy / Ledian 60) +1.75 pp (contribution +0.09 pp), Unlimited 60 (Ambipom Hand Fling) +2.37 pp (contribution +0.07 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.00 pp (contribution -0.33 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.50 pp (contribution -0.27 pp), Mega Starmie -3.00 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.78 per game. Sleepy Lost 2.73 → 2.70 per game. Slumbering Forest checks 9.31 → 10.05 per game. The sample has no separate counter for −Battle Cage.
End reasons, weighted: empty 14.55% → 13.76%, foe_decked 40.43% → 39.39%, turn_prizes 15.48% → 16.76%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.55% → 13.76%, foe_decked 40.43% → 39.39%, turn_prizes 15.48% → 16.76%.

−Buddy-Buddy Poffin moves -2.74 pp against the list entering this step, -4.96 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -3.98 pp (-7.29 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.74 pp (-4.96 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +2.50 pp (contribution +0.13 pp), 二森林 +1.87 pp (contribution +0.10 pp).
Largest losses: Mega Starmie -6.50 pp (contribution -0.55 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.63 pp (contribution -0.40 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.62 pp (contribution -0.34 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.80 per game. Sleepy Lost 2.73 → 2.55 per game. Slumbering Forest checks 9.31 → 9.73 per game. The sample has no separate counter for −Buddy-Buddy Poffin.
End reasons, weighted: prizes 7.51% → 6.58%, empty 14.55% → 16.40%, foe_decked 40.43% → 37.90%, turn_prizes 15.48% → 16.66%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 6.58%, empty 14.55% → 16.40%, foe_decked 40.43% → 37.90%, turn_prizes 15.48% → 16.66%.

−Cursed Shovel moves -1.28 pp against the list entering this step, -2.29 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -2.51 pp (-4.56 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.28 pp (-2.29 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.25 pp (contribution +0.29 pp), Unlimited 60 (Ambipom Hand Fling) +3.63 pp (contribution +0.11 pp), Celebi Mill +0.37 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -6.37 pp (contribution -0.54 pp), Set D Standard 60 (Charm Ogerpon) -3.88 pp (contribution -0.43 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.75 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.79 per game. Sleepy Lost 2.73 → 2.71 per game. Slumbering Forest checks 9.31 → 9.96 per game. The sample has no separate counter for −Cursed Shovel.
End reasons, weighted: empty 14.55% → 13.95%, foe_decked 40.43% → 39.07%, turn_prizes 15.48% → 16.93%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.55% → 13.95%, foe_decked 40.43% → 39.07%, turn_prizes 15.48% → 16.93%.

−Darkness Energy moves -1.85 pp against the list entering this step, -3.35 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves -3.08 pp (-5.65 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.85 pp (-3.35 combined standard errors, gap SE 0.55%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +2.62 pp (contribution +0.08 pp), Celebi Mill +1.50 pp (contribution +0.08 pp), Kecleon +0.75 pp (contribution +0.05 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.88 pp (contribution -0.53 pp), Mega Starmie -4.75 pp (contribution -0.40 pp), Set D Standard 60 (Charm Ogerpon) -3.50 pp (contribution -0.39 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.44 per game. Sleepy Lost 2.73 → 2.78 per game. Slumbering Forest checks 9.31 → 9.47 per game. The sample has no separate counter for −Darkness Energy.
End reasons, weighted: prizes 7.51% → 6.98%, empty 14.55% → 15.51%, foe_decked 40.43% → 38.69%, turn_prizes 15.48% → 16.27%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 6.98%, empty 14.55% → 15.51%, foe_decked 40.43% → 38.69%, turn_prizes 15.48% → 16.27%.

−Igglybuff moves -1.48 pp against the list entering this step, -2.66 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves -2.71 pp (-4.93 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.48 pp (-2.66 combined standard errors, gap SE 0.56%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +1.25 pp (contribution +0.04 pp), Doll +0.50 pp (contribution +0.04 pp), Kecleon +0.13 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -4.75 pp (contribution -0.40 pp), 二森林 -5.50 pp (contribution -0.28 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.50 pp (contribution -0.27 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.80 per game. Sleepy Lost 2.73 → 2.66 per game. Slumbering Forest checks 9.31 → 9.87 per game. The sample has no separate counter for −Igglybuff.
End reasons, weighted: prizes 7.51% → 6.89%, empty 14.55% → 15.42%, foe_decked 40.43% → 38.85%, turn_prizes 15.48% → 15.99%, turn_hp 4.34% → 4.85%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 6.89%, empty 14.55% → 15.42%, foe_decked 40.43% → 38.85%, turn_prizes 15.48% → 15.99%, turn_hp 4.34% → 4.85%.

−Level Ball moves -0.93 pp against the list entering this step, -1.67 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -2.16 pp (-3.93 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.93 pp (-1.67 combined standard errors, gap SE 0.56%).
Largest gains: Kecleon +2.12 pp (contribution +0.15 pp), Doll +2.00 pp (contribution +0.14 pp), Worlds 2026 Hedrick Dragapult +1.50 pp (contribution +0.08 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.38 pp (contribution -0.48 pp), Mega Starmie -3.00 pp (contribution -0.25 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.87 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.54 per game. Sleepy Lost 2.73 → 2.71 per game. Slumbering Forest checks 9.31 → 9.36 per game. The sample has no separate counter for −Level Ball.
End reasons, weighted: prizes 7.51% → 6.93%, empty 14.55% → 15.34%, foe_decked 40.43% → 39.60%, turn_prizes 15.48% → 16.08%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 6.93%, empty 14.55% → 15.34%, foe_decked 40.43% → 39.60%, turn_prizes 15.48% → 16.08%.

−Life Dew moves -2.27 pp against the list entering this step, -4.11 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -3.50 pp (-6.43 combined standard errors, gap SE 0.54%). Against the previous count it moves -2.27 pp (-4.11 combined standard errors, gap SE 0.55%).
Largest gains: Doll +2.00 pp (contribution +0.14 pp), Unlimited 60 (Ambipom Hand Fling) +3.12 pp (contribution +0.10 pp), Celebi Mill +1.62 pp (contribution +0.08 pp).
Largest losses: Mega Starmie -6.62 pp (contribution -0.56 pp), Set M Standard 60 (Mew ex / Spiky Energy) -8.12 pp (contribution -0.48 pp), Mill -2.75 pp (contribution -0.36 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.76 per game. Sleepy Lost 2.73 → 2.70 per game. Slumbering Forest checks 9.31 → 9.89 per game. The sample has no separate counter for −Life Dew.
End reasons, weighted: prizes 7.51% → 9.87%, empty 14.55% → 13.29%, foe_decked 40.43% → 38.50%, turn_prizes 15.48% → 16.52%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 9.87%, empty 14.55% → 13.29%, foe_decked 40.43% → 38.50%, turn_prizes 15.48% → 16.52%.

−Lillie's Determination moves -3.18 pp against the list entering this step, -5.75 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -4.41 pp (-8.08 combined standard errors, gap SE 0.55%). Against the previous count it moves -3.18 pp (-5.75 combined standard errors, gap SE 0.55%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +2.75 pp (contribution +0.08 pp).
Largest losses: Kecleon -7.50 pp (contribution -0.52 pp), Mega Starmie -6.00 pp (contribution -0.50 pp), Set D Standard 60 (Charm Ogerpon) -3.88 pp (contribution -0.43 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.70 per game. Sleepy Lost 2.73 → 2.69 per game. Slumbering Forest checks 9.31 → 9.72 per game. The sample has no separate counter for −Lillie's Determination.
End reasons, weighted: empty 14.55% → 15.97%, foe_decked 40.43% → 37.17%, turn_prizes 15.48% → 16.52%, turn_hp 4.34% → 4.98%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.55% → 15.97%, foe_decked 40.43% → 37.17%, turn_prizes 15.48% → 16.52%, turn_hp 4.34% → 4.98%.

−Lillie's Poké Doll moves -2.60 pp against the list entering this step, -4.73 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -3.83 pp (-7.06 combined standard errors, gap SE 0.54%). Against the previous count it moves -2.60 pp (-4.73 combined standard errors, gap SE 0.55%).
Largest gains: Doll +1.75 pp (contribution +0.12 pp), Celebi Mill +1.75 pp (contribution +0.09 pp), Unlimited 60 (Ambipom Hand Fling) +2.25 pp (contribution +0.07 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -7.13 pp (contribution -0.78 pp), Mega Starmie -6.50 pp (contribution -0.55 pp), Set M Standard 60 (Mew ex / Spiky Energy) -8.87 pp (contribution -0.53 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.79 per game. Sleepy Lost 2.73 → 2.69 per game. Slumbering Forest checks 9.31 → 9.92 per game. The sample has no separate counter for −Lillie's Poké Doll.
End reasons, weighted: prizes 7.51% → 8.32%, empty 14.55% → 15.82%, foe_decked 40.43% → 37.86%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 8.32%, empty 14.55% → 15.82%, foe_decked 40.43% → 37.86%.

−Manaphy moves -1.50 pp against the list entering this step, -2.72 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -2.73 pp (-5.01 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.50 pp (-2.72 combined standard errors, gap SE 0.55%).
Largest gains: Doll +3.37 pp (contribution +0.24 pp), Carpet Set G (Clefairy / Ledian 60) +3.00 pp (contribution +0.16 pp), Unlimited 60 (Ambipom Hand Fling) +4.00 pp (contribution +0.12 pp).
Largest losses: Mega Starmie -13.37 pp (contribution -1.12 pp), Set D Standard 60 (Charm Ogerpon) -3.00 pp (contribution -0.33 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.75 pp (contribution -0.30 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.75 per game. Sleepy Lost 2.73 → 2.82 per game. Slumbering Forest checks 9.31 → 9.96 per game. The sample has no separate counter for −Manaphy.
End reasons, weighted: prizes 7.51% → 6.31%, empty 14.55% → 16.61%, foe_decked 40.43% → 39.35%, turn_prizes 15.48% → 16.09%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 6.31%, empty 14.55% → 16.61%, foe_decked 40.43% → 39.35%, turn_prizes 15.48% → 16.09%.

−Mime Jr. moves -2.21 pp against the list entering this step, -3.94 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -3.44 pp (-6.22 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.21 pp (-3.94 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.12 pp (contribution +0.28 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -7.62 pp (contribution -0.45 pp), Kecleon -5.50 pp (contribution -0.38 pp), Set S Standard 60 (Floragato hunter) -10.88 pp (contribution -0.38 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.82 per game. Sleepy Lost 2.73 → 1.97 per game. Slumbering Forest checks 9.31 → 9.18 per game. The sample has no separate counter for −Mime Jr..
End reasons, weighted: prizes 7.51% → 6.33%, empty 14.55% → 15.91%, foe_decked 40.43% → 37.94%, turn_prizes 15.48% → 17.00%, turn_hp 4.34% → 5.23%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 6.33%, empty 14.55% → 15.91%, foe_decked 40.43% → 37.94%, turn_prizes 15.48% → 17.00%, turn_hp 4.34% → 5.23%.

−Nincada moves -1.14 pp against the list entering this step, -2.04 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Nincada: Dig [Colorless] 10: Flip a coin. If heads, prevent all effects of attacks, including damage, done to this Pokémon during your opponent's next turn.
Against the start the weighted rate moves -2.37 pp (-4.31 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.14 pp (-2.04 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +3.37 pp (contribution +0.17 pp), Kecleon +1.62 pp (contribution +0.11 pp), Unlimited 60 (Ambipom Hand Fling) +2.00 pp (contribution +0.06 pp).
Largest losses: Mega Starmie -5.50 pp (contribution -0.46 pp), Set D Standard 60 (Charm Ogerpon) -3.00 pp (contribution -0.33 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.75 pp (contribution -0.28 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.83 per game. Sleepy Lost 2.73 → 2.73 per game. Slumbering Forest checks 9.31 → 10.15 per game. The sample has no separate counter for −Nincada.
End reasons, weighted: prizes 7.51% → 8.22%, empty 14.55% → 13.84%, foe_decked 40.43% → 39.57%, turn_prizes 15.48% → 16.33%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 8.22%, empty 14.55% → 13.84%, foe_decked 40.43% → 39.57%, turn_prizes 15.48% → 16.33%.

−Puzzle of Time moves -2.73 pp against the list entering this step, -4.93 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -3.96 pp (-7.26 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.73 pp (-4.93 combined standard errors, gap SE 0.55%).
Largest gains: Worlds 2026 Hedrick Dragapult +0.25 pp (contribution +0.01 pp), Unlimited 60 (Ambipom Hand Fling) +0.25 pp (contribution +0.01 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -7.25 pp (contribution -0.43 pp), Mega Starmie -5.00 pp (contribution -0.42 pp), Set D Standard 60 (Charm Ogerpon) -3.38 pp (contribution -0.37 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.72 per game. Sleepy Lost 2.73 → 2.69 per game. Slumbering Forest checks 9.31 → 9.82 per game. The sample has no separate counter for −Puzzle of Time.
End reasons, weighted: prizes 7.51% → 8.03%, foe_decked 40.43% → 37.89%, turn_prizes 15.48% → 17.07%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 8.03%, foe_decked 40.43% → 37.89%, turn_prizes 15.48% → 17.07%.

−Rescue Carrier moves -1.89 pp against the list entering this step, -3.42 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -3.13 pp (-5.72 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.89 pp (-3.42 combined standard errors, gap SE 0.55%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +4.75 pp (contribution +0.15 pp), 二森林 +0.12 pp (contribution +0.01 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.38 pp (contribution -0.48 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.13 pp (contribution -0.45 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.12 pp (contribution -0.37 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.71 per game. Sleepy Lost 2.73 → 2.61 per game. Slumbering Forest checks 9.31 → 9.74 per game. The sample has no separate counter for −Rescue Carrier.
End reasons, weighted: prizes 7.51% → 6.56%, empty 14.55% → 15.69%, foe_decked 40.43% → 38.68%, turn_prizes 15.48% → 16.48%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 6.56%, empty 14.55% → 15.69%, foe_decked 40.43% → 38.68%, turn_prizes 15.48% → 16.48%.

−Robo Substitute Team Flare Gear moves -2.18 pp against the list entering this step, -3.92 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -3.41 pp (-6.21 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.18 pp (-3.92 combined standard errors, gap SE 0.56%).
Largest gains: Doll +2.12 pp (contribution +0.15 pp), Unlimited 60 (Ambipom Hand Fling) +3.00 pp (contribution +0.09 pp), Mill +0.50 pp (contribution +0.07 pp).
Largest losses: Mega Starmie -7.00 pp (contribution -0.59 pp), Set M Standard 60 (Mew ex / Spiky Energy) -7.75 pp (contribution -0.46 pp), Set D Standard 60 (Charm Ogerpon) -3.00 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.73 per game. Sleepy Lost 2.73 → 2.66 per game. Slumbering Forest checks 9.31 → 9.93 per game. The sample has no separate counter for −Robo Substitute Team Flare Gear.
End reasons, weighted: prizes 7.51% → 8.26%, empty 14.55% → 15.43%, foe_decked 40.43% → 38.41%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 8.26%, empty 14.55% → 15.43%, foe_decked 40.43% → 38.41%.

−Sableye moves -2.18 pp against the list entering this step, -3.90 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -3.41 pp (-6.19 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.18 pp (-3.90 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.12 pp (contribution +0.15 pp), Unlimited 60 (Ambipom Hand Fling) +0.62 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.50 pp (contribution -0.49 pp), Mega Starmie -4.25 pp (contribution -0.36 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.62 pp (contribution -0.34 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.85 per game. Sleepy Lost 2.73 → 2.88 per game. Slumbering Forest checks 9.31 → 10.40 per game. The sample has no separate counter for −Sableye.
End reasons, weighted: prizes 7.51% → 6.38%, empty 14.55% → 16.35%, foe_decked 40.43% → 38.48%, turn_hp 4.34% → 4.89%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 6.38%, empty 14.55% → 16.35%, foe_decked 40.43% → 38.48%, turn_hp 4.34% → 4.89%.

−Shedinja moves -1.52 pp against the list entering this step, -2.73 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless]: Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves -2.75 pp (-5.01 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.52 pp (-2.73 combined standard errors, gap SE 0.56%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +5.13 pp (contribution +0.16 pp), Kecleon +0.50 pp (contribution +0.03 pp).
Largest losses: Mega Starmie -4.62 pp (contribution -0.39 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.38 pp (contribution -0.37 pp), 二森林 -4.88 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.75 per game. Sleepy Lost 2.73 → 2.69 per game. Slumbering Forest checks 9.31 → 9.90 per game. The sample has no separate counter for −Shedinja.
End reasons, weighted: prizes 7.51% → 8.63%, empty 14.55% → 13.13%, foe_decked 40.43% → 39.00%, turn_prizes 15.48% → 16.85%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 8.63%, empty 14.55% → 13.13%, foe_decked 40.43% → 39.00%, turn_prizes 15.48% → 16.85%.

−Slumbering Forest moves -1.93 pp against the list entering this step, -3.49 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves -3.16 pp (-5.79 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.93 pp (-3.49 combined standard errors, gap SE 0.55%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +3.63 pp (contribution +0.11 pp), Celebi Mill +1.75 pp (contribution +0.09 pp), Doll +0.12 pp (contribution +0.01 pp).
Largest losses: Kecleon -6.75 pp (contribution -0.47 pp), Mega Starmie -4.50 pp (contribution -0.38 pp), Mill -2.50 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.77 per game. Sleepy Lost 2.73 → 2.69 per game. Slumbering Forest checks 9.31 → 6.92 per game. The sample has no separate counter for −Slumbering Forest.
End reasons, weighted: prizes 7.51% → 8.75%, foe_decked 40.43% → 38.88%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 8.75%, foe_decked 40.43% → 38.88%.

−Snorlax Doll moves -0.93 pp against the list entering this step, -1.66 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -2.16 pp (-3.91 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.93 pp (-1.66 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.75 pp (contribution +0.36 pp), Unlimited 60 (Ambipom Hand Fling) +4.25 pp (contribution +0.13 pp).
Largest losses: Mega Starmie -4.87 pp (contribution -0.41 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.88 pp (contribution -0.32 pp), Set D Standard 60 (Charm Ogerpon) -1.88 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.72 per game. Sleepy Lost 2.73 → 2.70 per game. Slumbering Forest checks 9.31 → 10.12 per game. The sample has no separate counter for −Snorlax Doll.
End reasons, weighted: empty 14.55% → 13.91%, foe_decked 40.43% → 39.76%, turn_prizes 15.48% → 16.54%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.55% → 13.91%, foe_decked 40.43% → 39.76%, turn_prizes 15.48% → 16.54%.

−Switch moves -2.01 pp against the list entering this step, -3.63 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves -3.24 pp (-5.92 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.01 pp (-3.63 combined standard errors, gap SE 0.55%).
Largest gains: Doll +0.37 pp (contribution +0.03 pp), Kecleon +0.13 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -7.75 pp (contribution -0.65 pp), Set D Standard 60 (Charm Ogerpon) -2.88 pp (contribution -0.32 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.75 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.72 per game. Sleepy Lost 2.73 → 2.63 per game. Slumbering Forest checks 9.31 → 10.01 per game. The sample has no separate counter for −Switch.
End reasons, weighted: prizes 7.51% → 8.06%, foe_decked 40.43% → 38.30%, turn_prizes 15.48% → 16.84%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 8.06%, foe_decked 40.43% → 38.30%, turn_prizes 15.48% → 16.84%.

−Team Rocket's Handiwork moves -4.99 pp against the list entering this step, -9.19 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -6.22 pp (-11.62 combined standard errors, gap SE 0.54%). Against the previous count it moves -4.99 pp (-9.19 combined standard errors, gap SE 0.54%).
Largest gains: none.
Largest losses: Mega Starmie -10.75 pp (contribution -0.90 pp), Set D Standard 60 (Charm Ogerpon) -6.38 pp (contribution -0.70 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.12 pp (contribution -0.56 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.79 per game. Sleepy Lost 2.73 → 2.67 per game. Slumbering Forest checks 9.31 → 9.98 per game. The sample has no separate counter for −Team Rocket's Handiwork.
End reasons, weighted: decked 17.15% → 18.24%, foe_decked 40.43% → 35.34%, turn_prizes 15.48% → 18.59%, turn_hp 4.34% → 5.23%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: decked 17.15% → 18.24%, foe_decked 40.43% → 35.34%, turn_prizes 15.48% → 18.59%, turn_hp 4.34% → 5.23%.

−VS Seeker moves -3.58 pp against the list entering this step, -6.53 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -4.81 pp (-8.90 combined standard errors, gap SE 0.54%). Against the previous count it moves -3.58 pp (-6.53 combined standard errors, gap SE 0.55%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +1.62 pp (contribution +0.05 pp), Doll +0.12 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -8.12 pp (contribution -0.68 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.88 pp (contribution -0.53 pp), Kecleon -6.12 pp (contribution -0.43 pp).
The unweighted mean keeps the same cut.
Sing 1.50 → 1.79 per game. Sleepy Lost 2.73 → 2.72 per game. Slumbering Forest checks 9.31 → 10.11 per game. The sample has no separate counter for −VS Seeker.
End reasons, weighted: prizes 7.51% → 8.07%, empty 14.55% → 13.78%, decked 17.15% → 17.67%, foe_decked 40.43% → 36.88%, turn_prizes 15.48% → 18.11%, turn_hp 4.34% → 4.97%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.51% → 8.07%, empty 14.55% → 13.78%, decked 17.15% → 17.67%, foe_decked 40.43% → 36.88%, turn_prizes 15.48% → 18.11%, turn_hp 4.34% → 4.97%.

## Step 4

List entering this step: weighted 41.07% ± 0.40%. Each row replaces one copy of that card with Swablu.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sing | Sleepy Lost | Forest |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Battle Cage | 3 | 40.47% | 0.40% | 56.01% | Mill 8.50% | -0.59 pp | 1.92 | 2.67 | 10.66 |
| Nincada | 1 | 40.41% | 0.40% | 55.94% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 8.75% | -0.66 pp | 2.03 | 2.72 | 10.74 |
| Rescue Carrier | 2 | 40.27% | 0.39% | 56.03% | Mill 8.88% | -0.79 pp | 1.92 | 2.58 | 10.44 |
| Igglybuff | 3 | 40.25% | 0.39% | 55.95% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 7.88% | -0.82 pp | 1.93 | 2.65 | 10.56 |
| Shedinja | 1 | 40.12% | 0.39% | 55.90% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 9.62% | -0.94 pp | 1.95 | 2.68 | 10.50 |
| Level Ball | 2 | 40.10% | 0.39% | 55.88% | Mill 9.75% | -0.97 pp | 1.78 | 2.67 | 10.27 |
| Arven | 1 | 40.08% | 0.40% | 55.71% | Mill 11.12% | -0.99 pp | 1.84 | 2.70 | 10.34 |
| Manaphy | 1 | 39.98% | 0.39% | 56.00% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 9.38% | -1.08 pp | 1.92 | 2.79 | 10.95 |
| Sableye | 2 | 39.89% | 0.40% | 55.69% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 10.75% | -1.18 pp | 2.06 | 2.87 | 11.06 |
| Switch | 1 | 39.74% | 0.39% | 55.46% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 8.62% | -1.33 pp | 1.92 | 2.60 | 10.42 |
| Darkness Energy | 4 | 39.70% | 0.39% | 55.65% | Mill 7.00% | -1.36 pp | 1.56 | 2.78 | 9.89 |
| Puzzle of Time | 4 | 39.68% | 0.39% | 55.65% | Mill 9.00% | -1.38 pp | 1.94 | 2.74 | 10.71 |
| Slumbering Forest | 2 | 39.57% | 0.39% | 55.68% | Mill 8.88% | -1.50 pp | 1.98 | 2.73 | 7.65 |
| Snorlax Doll | 2 | 39.56% | 0.39% | 55.45% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 5.25% | -1.51 pp | 1.97 | 2.67 | 10.59 |
| Robo Substitute Team Flare Gear | 4 | 39.41% | 0.39% | 55.51% | Mill 9.50% | -1.65 pp | 1.91 | 2.68 | 10.52 |
| Cursed Shovel | 3 | 39.41% | 0.39% | 55.31% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 9.00% | -1.66 pp | 1.92 | 2.70 | 10.63 |
| Life Dew | 1 | 39.25% | 0.39% | 55.15% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 8.00% | -1.81 pp | 1.90 | 2.67 | 10.69 |
| Lillie's Poké Doll | 4 | 39.24% | 0.39% | 55.11% | Mill 10.12% | -1.82 pp | 1.93 | 2.72 | 10.51 |
| Mime Jr. | 2 | 38.87% | 0.39% | 54.49% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 8.75% | -2.20 pp | 2.05 | 1.93 | 9.91 |
| Lillie's Determination | 4 | 38.84% | 0.39% | 54.51% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 8.88% | -2.23 pp | 1.87 | 2.66 | 10.10 |
| Buddy-Buddy Poffin | 2 | 38.68% | 0.39% | 54.35% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 9.38% | -2.39 pp | 1.99 | 2.49 | 10.24 |
| VS Seeker | 4 | 38.16% | 0.38% | 54.28% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 8.75% | -2.91 pp | 1.98 | 2.72 | 10.86 |
| Team Rocket's Handiwork | 4 | 36.95% | 0.37% | 53.06% | Mill 6.12% | -4.12 pp | 1.96 | 2.75 | 10.86 |

Kept −Battle Cage for Swablu at 40.47% (-0.59 pp against the previous count, -1.07 combined standard errors).

Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves -2.71 pp (-4.92 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.59 pp (-1.07 combined standard errors, gap SE 0.55%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.00 pp (contribution +0.22 pp), Doll +3.00 pp (contribution +0.21 pp), Kecleon +1.62 pp (contribution +0.11 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -6.00 pp (contribution -0.31 pp), Mill -1.25 pp (contribution -0.16 pp), Unlimited 60 (Ambipom Hand Fling) -5.13 pp (contribution -0.16 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.92 per game. Sleepy Lost 2.71 → 2.67 per game. Slumbering Forest checks 10.25 → 10.66 per game. The sample has no separate counter for −Battle Cage.
End reasons, weighted: empty 14.18% → 13.38%, foe_decked 39.56% → 39.04%, turn_prizes 16.28% → 16.79%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.18% → 13.38%, foe_decked 39.56% → 39.04%, turn_prizes 16.28% → 16.79%.

−Arven moves -0.99 pp against the list entering this step, -1.78 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -3.11 pp (-5.63 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.99 pp (-1.78 combined standard errors, gap SE 0.55%).
Largest gains: Doll +3.88 pp (contribution +0.27 pp), Mill +1.37 pp (contribution +0.18 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.00 pp (contribution +0.11 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.75 pp (contribution -0.40 pp), Mega Starmie -4.38 pp (contribution -0.37 pp), Carpet Set G (Clefairy / Ledian 60) -3.87 pp (contribution -0.20 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.84 per game. Sleepy Lost 2.71 → 2.70 per game. Slumbering Forest checks 10.25 → 10.34 per game. The sample has no separate counter for −Arven.
End reasons, weighted: prizes 7.44% → 8.44%, empty 14.18% → 14.77%, foe_decked 39.56% → 38.57%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 8.44%, empty 14.18% → 14.77%, foe_decked 39.56% → 38.57%.

−Buddy-Buddy Poffin moves -2.39 pp against the list entering this step, -4.33 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -4.50 pp (-8.21 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.39 pp (-4.33 combined standard errors, gap SE 0.55%).
Largest gains: Doll +2.75 pp (contribution +0.19 pp), Mill +1.00 pp (contribution +0.13 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -7.87 pp (contribution -0.47 pp), Carpet Set G (Clefairy / Ledian 60) -8.50 pp (contribution -0.45 pp), Mega Starmie -4.75 pp (contribution -0.40 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.99 per game. Sleepy Lost 2.71 → 2.49 per game. Slumbering Forest checks 10.25 → 10.24 per game. The sample has no separate counter for −Buddy-Buddy Poffin.
End reasons, weighted: prizes 7.44% → 6.64%, empty 14.18% → 16.32%, foe_decked 39.56% → 37.25%, turn_prizes 16.28% → 17.19%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 6.64%, empty 14.18% → 16.32%, foe_decked 39.56% → 37.25%, turn_prizes 16.28% → 17.19%.

−Cursed Shovel moves -1.66 pp against the list entering this step, -3.02 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -3.78 pp (-6.91 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.66 pp (-3.02 combined standard errors, gap SE 0.55%).
Largest gains: Doll +1.87 pp (contribution +0.13 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.75 pp (contribution -0.30 pp), Kecleon -3.88 pp (contribution -0.27 pp), Carpet Set G (Clefairy / Ledian 60) -5.00 pp (contribution -0.26 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.92 per game. Sleepy Lost 2.71 → 2.70 per game. Slumbering Forest checks 10.25 → 10.63 per game. The sample has no separate counter for −Cursed Shovel.
End reasons, weighted: prizes 7.44% → 7.97%, foe_decked 39.56% → 37.94%, turn_prizes 16.28% → 17.53%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 7.97%, foe_decked 39.56% → 37.94%, turn_prizes 16.28% → 17.53%.

−Darkness Energy moves -1.36 pp against the list entering this step, -2.50 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves -3.48 pp (-6.41 combined standard errors, gap SE 0.54%). Against the previous count it moves -1.36 pp (-2.50 combined standard errors, gap SE 0.55%).
Largest gains: Doll +1.75 pp (contribution +0.12 pp), Kecleon +0.37 pp (contribution +0.03 pp).
Largest losses: Mill -2.75 pp (contribution -0.36 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.25 pp (contribution -0.25 pp), Set D Standard 60 (Charm Ogerpon) -1.62 pp (contribution -0.18 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.56 per game. Sleepy Lost 2.71 → 2.78 per game. Slumbering Forest checks 10.25 → 9.89 per game. The sample has no separate counter for −Darkness Energy.
End reasons, weighted: decked 17.11% → 17.91%, foe_decked 39.56% → 38.38%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: decked 17.11% → 17.91%, foe_decked 39.56% → 38.38%.

−Igglybuff moves -0.82 pp against the list entering this step, -1.48 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Igglybuff: Sleepy Voice: Once during your turn (before your attack), you may flip a coin. If heads, your opponent's Active Pokémon is now Asleep. If you use this Ability, your turn ends.
Against the start the weighted rate moves -2.93 pp (-5.35 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.82 pp (-1.48 combined standard errors, gap SE 0.55%).
Largest gains: Doll +3.38 pp (contribution +0.24 pp), Mill +0.87 pp (contribution +0.11 pp), Mega Starmie +1.12 pp (contribution +0.09 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.87 pp (contribution -0.42 pp), Carpet Set G (Clefairy / Ledian 60) -5.37 pp (contribution -0.28 pp), Worlds 2026 Hedrick Dragapult -4.75 pp (contribution -0.24 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.93 per game. Sleepy Lost 2.71 → 2.65 per game. Slumbering Forest checks 10.25 → 10.56 per game. The sample has no separate counter for −Igglybuff.
End reasons, weighted: empty 14.18% → 15.03%, foe_decked 39.56% → 38.85%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.18% → 15.03%, foe_decked 39.56% → 38.85%.

−Level Ball moves -0.97 pp against the list entering this step, -1.76 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -3.09 pp (-5.62 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.97 pp (-1.76 combined standard errors, gap SE 0.55%).
Largest gains: Doll +3.62 pp (contribution +0.26 pp), Set D Standard 60 (Charm Ogerpon) +0.13 pp (contribution +0.01 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -4.13 pp (contribution -0.25 pp), Carpet Set G (Clefairy / Ledian 60) -3.63 pp (contribution -0.19 pp), Mega Starmie -2.00 pp (contribution -0.17 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.78 per game. Sleepy Lost 2.71 → 2.67 per game. Slumbering Forest checks 10.25 → 10.27 per game. The sample has no separate counter for −Level Ball.
End reasons, weighted: empty 14.18% → 14.77%, foe_decked 39.56% → 38.49%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.18% → 14.77%, foe_decked 39.56% → 38.49%.

−Life Dew moves -1.81 pp against the list entering this step, -3.31 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -3.93 pp (-7.20 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.81 pp (-3.31 combined standard errors, gap SE 0.55%).
Largest gains: Doll +2.88 pp (contribution +0.20 pp), Mill +0.62 pp (contribution +0.08 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -7.00 pp (contribution -0.42 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.75 pp (contribution -0.41 pp), Mega Starmie -2.50 pp (contribution -0.21 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.90 per game. Sleepy Lost 2.71 → 2.67 per game. Slumbering Forest checks 10.25 → 10.69 per game. The sample has no separate counter for −Life Dew.
End reasons, weighted: prizes 7.44% → 10.19%, empty 14.18% → 12.85%, foe_decked 39.56% → 37.79%, turn_prizes 16.28% → 17.23%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 10.19%, empty 14.18% → 12.85%, foe_decked 39.56% → 37.79%, turn_prizes 16.28% → 17.23%.

−Lillie's Determination moves -2.23 pp against the list entering this step, -4.04 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -4.34 pp (-7.93 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.23 pp (-4.04 combined standard errors, gap SE 0.55%).
Largest gains: Doll +6.62 pp (contribution +0.47 pp), Mill +2.37 pp (contribution +0.31 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -9.00 pp (contribution -0.54 pp), Carpet Set G (Clefairy / Ledian 60) -9.25 pp (contribution -0.48 pp), Worlds 2026 Hedrick Dragapult -8.75 pp (contribution -0.45 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.87 per game. Sleepy Lost 2.71 → 2.66 per game. Slumbering Forest checks 10.25 → 10.10 per game. The sample has no separate counter for −Lillie's Determination.
End reasons, weighted: empty 14.18% → 16.07%, foe_decked 39.56% → 37.29%, turn_prizes 16.28% → 16.95%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: empty 14.18% → 16.07%, foe_decked 39.56% → 37.29%, turn_prizes 16.28% → 16.95%.

−Lillie's Poké Doll moves -1.82 pp against the list entering this step, -3.32 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -3.94 pp (-7.21 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.82 pp (-3.32 combined standard errors, gap SE 0.55%).
Largest gains: Doll +4.00 pp (contribution +0.28 pp), Mill +0.38 pp (contribution +0.05 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -7.50 pp (contribution -0.45 pp), Set D Standard 60 (Charm Ogerpon) -3.75 pp (contribution -0.41 pp), Kecleon -4.13 pp (contribution -0.29 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.93 per game. Sleepy Lost 2.71 → 2.72 per game. Slumbering Forest checks 10.25 → 10.51 per game. The sample has no separate counter for −Lillie's Poké Doll.
End reasons, weighted: prizes 7.44% → 8.37%, empty 14.18% → 14.95%, foe_decked 39.56% → 38.01%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 8.37%, empty 14.18% → 14.95%, foe_decked 39.56% → 38.01%.

−Manaphy moves -1.08 pp against the list entering this step, -1.97 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -3.20 pp (-5.86 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.08 pp (-1.97 combined standard errors, gap SE 0.55%).
Largest gains: Doll +6.00 pp (contribution +0.42 pp), Mill +2.25 pp (contribution +0.29 pp), Carpet Set G (Clefairy / Ledian 60) +1.25 pp (contribution +0.07 pp).
Largest losses: Mega Starmie -13.88 pp (contribution -1.17 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.63 pp (contribution -0.28 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.37 pp (contribution -0.26 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.92 per game. Sleepy Lost 2.71 → 2.79 per game. Slumbering Forest checks 10.25 → 10.95 per game. The sample has no separate counter for −Manaphy.
End reasons, weighted: prizes 7.44% → 6.48%, empty 14.18% → 16.32%, foe_decked 39.56% → 38.92%, turn_prizes 16.28% → 16.89%, turn_hp 4.66% → 4.14%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 6.48%, empty 14.18% → 16.32%, foe_decked 39.56% → 38.92%, turn_prizes 16.28% → 16.89%, turn_hp 4.66% → 4.14%.

−Mime Jr. moves -2.20 pp against the list entering this step, -3.99 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Mime Jr.: Sweet Sleeping Face: As long as Mime Jr. is Asleep, prevent all damage done to Mime Jr. by attacks. Sleepy Lost: Put the top card of your opponent's deck in the Lost Zone. Mime Jr. is now Asleep.
Against the start the weighted rate moves -4.31 pp (-7.87 combined standard errors, gap SE 0.55%). Against the previous count it moves -2.20 pp (-3.99 combined standard errors, gap SE 0.55%).
Largest gains: Mega Starmie +2.12 pp (contribution +0.18 pp), Doll +2.00 pp (contribution +0.14 pp), Set D Standard 60 (Charm Ogerpon) +0.25 pp (contribution +0.03 pp).
Largest losses: Kecleon -7.13 pp (contribution -0.50 pp), Carpet Set G (Clefairy / Ledian 60) -8.75 pp (contribution -0.46 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.63 pp (contribution -0.34 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 2.05 per game. Sleepy Lost 2.71 → 1.93 per game. Slumbering Forest checks 10.25 → 9.91 per game. The sample has no separate counter for −Mime Jr..
End reasons, weighted: prizes 7.44% → 6.43%, empty 14.18% → 15.26%, foe_decked 39.56% → 37.38%, turn_prizes 16.28% → 18.14%, turn_hp 4.66% → 5.21%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 6.43%, empty 14.18% → 15.26%, foe_decked 39.56% → 37.38%, turn_prizes 16.28% → 18.14%, turn_hp 4.66% → 5.21%.

−Nincada moves -0.66 pp against the list entering this step, -1.18 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Nincada: Dig [Colorless] 10: Flip a coin. If heads, prevent all effects of attacks, including damage, done to this Pokémon during your opponent's next turn.
Against the start the weighted rate moves -2.78 pp (-5.02 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.66 pp (-1.18 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.00 pp (contribution +0.26 pp), Set D Standard 60 (Charm Ogerpon) +2.00 pp (contribution +0.22 pp), Doll +3.00 pp (contribution +0.21 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -7.00 pp (contribution -0.42 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.00 pp (contribution -0.33 pp), Worlds 2026 Hedrick Dragapult -3.50 pp (contribution -0.18 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 2.03 per game. Sleepy Lost 2.71 → 2.72 per game. Slumbering Forest checks 10.25 → 10.74 per game. The sample has no separate counter for −Nincada.
End reasons, weighted: prizes 7.44% → 8.61%, empty 14.18% → 12.82%, turn_prizes 16.28% → 17.44%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 8.61%, empty 14.18% → 12.82%, turn_prizes 16.28% → 17.44%.

−Puzzle of Time moves -1.38 pp against the list entering this step, -2.53 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -3.50 pp (-6.44 combined standard errors, gap SE 0.54%). Against the previous count it moves -1.38 pp (-2.53 combined standard errors, gap SE 0.55%).
Largest gains: Doll +3.88 pp (contribution +0.27 pp), Worlds 2026 Hedrick Dragapult +2.75 pp (contribution +0.14 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.00 pp (contribution +0.06 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.50 pp (contribution -0.39 pp), Mega Starmie -3.25 pp (contribution -0.27 pp), Carpet Set G (Clefairy / Ledian 60) -5.00 pp (contribution -0.26 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.94 per game. Sleepy Lost 2.71 → 2.74 per game. Slumbering Forest checks 10.25 → 10.71 per game. The sample has no separate counter for −Puzzle of Time.
End reasons, weighted: prizes 7.44% → 8.03%, empty 14.18% → 13.44%, foe_decked 39.56% → 38.18%, turn_prizes 16.28% → 17.84%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 8.03%, empty 14.18% → 13.44%, foe_decked 39.56% → 38.18%, turn_prizes 16.28% → 17.84%.

−Rescue Carrier moves -0.79 pp against the list entering this step, -1.44 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -2.91 pp (-5.30 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.79 pp (-1.44 combined standard errors, gap SE 0.55%).
Largest gains: Mega Starmie +2.75 pp (contribution +0.23 pp), Set D Standard 60 (Charm Ogerpon) +0.25 pp (contribution +0.03 pp), Set S Standard 60 (Floragato hunter) +0.62 pp (contribution +0.02 pp).
Largest losses: 二森林 -4.38 pp (contribution -0.23 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.87 pp (contribution -0.21 pp), Mill -0.88 pp (contribution -0.11 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.92 per game. Sleepy Lost 2.71 → 2.58 per game. Slumbering Forest checks 10.25 → 10.44 per game. The sample has no separate counter for −Rescue Carrier.
End reasons, weighted: prizes 7.44% → 6.34%, empty 14.18% → 15.05%, foe_decked 39.56% → 38.91%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 6.34%, empty 14.18% → 15.05%, foe_decked 39.56% → 38.91%.

−Robo Substitute Team Flare Gear moves -1.65 pp against the list entering this step, -3.03 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -3.77 pp (-6.94 combined standard errors, gap SE 0.54%). Against the previous count it moves -1.65 pp (-3.03 combined standard errors, gap SE 0.55%).
Largest gains: Doll +3.25 pp (contribution +0.23 pp).
Largest losses: Mega Starmie -5.37 pp (contribution -0.45 pp), Set D Standard 60 (Charm Ogerpon) -4.00 pp (contribution -0.44 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.00 pp (contribution -0.24 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.91 per game. Sleepy Lost 2.71 → 2.68 per game. Slumbering Forest checks 10.25 → 10.52 per game. The sample has no separate counter for −Robo Substitute Team Flare Gear.
End reasons, weighted: prizes 7.44% → 8.38%, empty 14.18% → 15.03%, foe_decked 39.56% → 37.91%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 8.38%, empty 14.18% → 15.03%, foe_decked 39.56% → 37.91%.

−Sableye moves -1.18 pp against the list entering this step, -2.14 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Sableye: Junk Hunt [Darkness]: Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -3.30 pp (-5.99 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.18 pp (-2.14 combined standard errors, gap SE 0.55%).
Largest gains: Mill +1.25 pp (contribution +0.16 pp), Mega Starmie +0.62 pp (contribution +0.05 pp), Set S Standard 60 (Floragato hunter) +0.37 pp (contribution +0.01 pp).
Largest losses: 二森林 -4.87 pp (contribution -0.25 pp), Set D Standard 60 (Charm Ogerpon) -2.00 pp (contribution -0.22 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.38 pp (contribution -0.20 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 2.06 per game. Sleepy Lost 2.71 → 2.87 per game. Slumbering Forest checks 10.25 → 11.06 per game. The sample has no separate counter for −Sableye.
End reasons, weighted: prizes 7.44% → 6.18%, empty 14.18% → 16.42%, foe_decked 39.56% → 38.14%, turn_hp 4.66% → 5.29%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 6.18%, empty 14.18% → 16.42%, foe_decked 39.56% → 38.14%, turn_hp 4.66% → 5.29%.

−Shedinja moves -0.94 pp against the list entering this step, -1.71 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless]: Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves -3.06 pp (-5.57 combined standard errors, gap SE 0.55%). Against the previous count it moves -0.94 pp (-1.71 combined standard errors, gap SE 0.55%).
Largest gains: Mill +1.12 pp (contribution +0.15 pp), Doll +1.12 pp (contribution +0.08 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.12 pp (contribution -0.23 pp), 二森林 -3.88 pp (contribution -0.20 pp), Set D Standard 60 (Charm Ogerpon) -1.37 pp (contribution -0.15 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.95 per game. Sleepy Lost 2.71 → 2.68 per game. Slumbering Forest checks 10.25 → 10.50 per game. The sample has no separate counter for −Shedinja.
End reasons, weighted: prizes 7.44% → 8.92%, empty 14.18% → 12.62%, foe_decked 39.56% → 38.86%, turn_prizes 16.28% → 17.24%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 8.92%, empty 14.18% → 12.62%, foe_decked 39.56% → 38.86%, turn_prizes 16.28% → 17.24%.

−Slumbering Forest moves -1.50 pp against the list entering this step, -2.74 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves -3.62 pp (-6.65 combined standard errors, gap SE 0.54%). Against the previous count it moves -1.50 pp (-2.74 combined standard errors, gap SE 0.55%).
Largest gains: Doll +3.62 pp (contribution +0.26 pp), Unlimited 60 (Ambipom Hand Fling) +1.00 pp (contribution +0.03 pp), Worlds 2026 Hedrick Dragapult +0.12 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -5.62 pp (contribution -0.47 pp), Kecleon -5.00 pp (contribution -0.35 pp), Carpet Set G (Clefairy / Ledian 60) -6.00 pp (contribution -0.31 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.98 per game. Sleepy Lost 2.71 → 2.73 per game. Slumbering Forest checks 10.25 → 7.65 per game. The sample has no separate counter for −Slumbering Forest.
End reasons, weighted: prizes 7.44% → 9.54%, foe_decked 39.56% → 38.35%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 9.54%, foe_decked 39.56% → 38.35%.

−Snorlax Doll moves -1.51 pp against the list entering this step, -2.75 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -3.63 pp (-6.65 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.51 pp (-2.75 combined standard errors, gap SE 0.55%).
Largest gains: Mill +0.75 pp (contribution +0.10 pp), Doll +1.12 pp (contribution +0.08 pp), Kecleon +0.62 pp (contribution +0.04 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.50 pp (contribution -0.71 pp), Carpet Set G (Clefairy / Ledian 60) -7.75 pp (contribution -0.41 pp), Celebi Mill -4.00 pp (contribution -0.21 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.97 per game. Sleepy Lost 2.71 → 2.67 per game. Slumbering Forest checks 10.25 → 10.59 per game. The sample has no separate counter for −Snorlax Doll.
End reasons, weighted: prizes 7.44% → 8.11%, empty 14.18% → 13.65%, foe_decked 39.56% → 38.38%, turn_prizes 16.28% → 17.24%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 8.11%, empty 14.18% → 13.65%, foe_decked 39.56% → 38.38%, turn_prizes 16.28% → 17.24%.

−Switch moves -1.33 pp against the list entering this step, -2.41 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves -3.45 pp (-6.29 combined standard errors, gap SE 0.55%). Against the previous count it moves -1.33 pp (-2.41 combined standard errors, gap SE 0.55%).
Largest gains: Doll +4.50 pp (contribution +0.32 pp), Mill +0.75 pp (contribution +0.10 pp), Kecleon +0.62 pp (contribution +0.04 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.12 pp (contribution -0.34 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.00 pp (contribution -0.24 pp), 二森林 -4.13 pp (contribution -0.21 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.92 per game. Sleepy Lost 2.71 → 2.60 per game. Slumbering Forest checks 10.25 → 10.42 per game. The sample has no separate counter for −Switch.
End reasons, weighted: prizes 7.44% → 8.31%, foe_decked 39.56% → 38.32%, turn_prizes 16.28% → 17.07%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 8.31%, foe_decked 39.56% → 38.32%, turn_prizes 16.28% → 17.07%.

−Team Rocket's Handiwork moves -4.12 pp against the list entering this step, -7.65 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -6.24 pp (-11.65 combined standard errors, gap SE 0.54%). Against the previous count it moves -4.12 pp (-7.65 combined standard errors, gap SE 0.54%).
Largest gains: Doll +1.37 pp (contribution +0.10 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -5.12 pp (contribution -0.56 pp), Carpet Set G (Clefairy / Ledian 60) -10.00 pp (contribution -0.52 pp), Mill -3.63 pp (contribution -0.47 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.96 per game. Sleepy Lost 2.71 → 2.75 per game. Slumbering Forest checks 10.25 → 10.86 per game. The sample has no separate counter for −Team Rocket's Handiwork.
End reasons, weighted: prizes 7.44% → 8.16%, decked 17.11% → 17.92%, foe_decked 39.56% → 35.23%, turn_prizes 16.28% → 18.82%, turn_hp 4.66% → 5.62%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 8.16%, decked 17.11% → 17.92%, foe_decked 39.56% → 35.23%, turn_prizes 16.28% → 18.82%, turn_hp 4.66% → 5.62%.

−VS Seeker moves -2.91 pp against the list entering this step, -5.37 combined standard errors. Swablu, Sing: The Defending Pokémon is now Asleep.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -5.03 pp (-9.33 combined standard errors, gap SE 0.54%). Against the previous count it moves -2.91 pp (-5.37 combined standard errors, gap SE 0.54%).
Largest gains: Doll +6.38 pp (contribution +0.45 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -6.25 pp (contribution -0.69 pp), Carpet Set G (Clefairy / Ledian 60) -8.75 pp (contribution -0.46 pp), Mega Starmie -5.37 pp (contribution -0.45 pp).
The unweighted mean would keep −Rescue Carrier at 56.03%.
Sing 1.75 → 1.98 per game. Sleepy Lost 2.71 → 2.72 per game. Slumbering Forest checks 10.25 → 10.86 per game. The sample has no separate counter for −VS Seeker.
End reasons, weighted: prizes 7.44% → 8.42%, empty 14.18% → 13.24%, foe_decked 39.56% → 36.62%, turn_prizes 16.28% → 18.93%.
Sing puts the opponent's Active Pokémon to sleep, and Sleepy Lost mills one card while it stays Asleep. The weighted rate moved down against the start and down against the previous count. The end reasons that moved are: prizes 7.44% → 8.42%, empty 14.18% → 13.24%, foe_decked 39.56% → 36.62%, turn_prizes 16.28% → 18.93%.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Mill | 12/400 | 12/400 | 3.00% | 0.00 pp | 13.07% |
| Set D Standard 60 (Charm Ogerpon) | 68/400 | 79/400 | 18.38% | 0.00 pp | 11.00% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 72/400 | 77/400 | 18.62% | 0.00 pp | 10.97% |
| Mega Starmie | 147/400 | 154/400 | 37.62% | 0.00 pp | 8.41% |
| Doll | 161/400 | 221/400 | 47.75% | 0.00 pp | 7.04% |
| Kecleon | 201/400 | 185/400 | 48.25% | 0.00 pp | 6.97% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 228/400 | 218/400 | 55.75% | 0.00 pp | 5.96% |
| Carpet Set G (Clefairy / Ledian 60) | 242/400 | 247/400 | 61.12% | 0.00 pp | 5.24% |
| 二森林 | 239/400 | 254/400 | 61.62% | 0.00 pp | 5.17% |
| Celebi Mill | 251/400 | 244/400 | 61.88% | 0.00 pp | 5.14% |
| Worlds 2026 Hedrick Dragapult | 249/400 | 247/400 | 62.00% | 0.00 pp | 5.12% |
| Set S Standard 60 (Floragato hunter) | 302/400 | 289/400 | 73.88% | 0.00 pp | 3.52% |
| Unlimited 60 (Ambipom Hand Fling) | 310/400 | 307/400 | 77.12% | 0.00 pp | 3.08% |
| Set T Standard 60 (Dragapult ex) | 313/400 | 320/400 | 79.12% | 0.00 pp | 2.81% |
| Set C Standard 60 (Clefairy / Mewtwo) | 322/400 | 319/400 | 80.12% | 0.00 pp | 2.68% |
| Chris Brewer Lucario Hariyama | 347/400 | 349/400 | 87.00% | 0.00 pp | 1.75% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 365/400 | 363/400 | 91.00% | 0.00 pp | 1.21% |
| Iron Thorns | 373/400 | 377/400 | 93.75% | 0.00 pp | 0.84% |
