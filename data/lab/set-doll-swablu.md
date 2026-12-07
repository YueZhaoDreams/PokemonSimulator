# Doll Swablu greedy

Each step removes one copy and appends one Platinum 97 Swablu. Every other name still in the list is tried as that cut. Doll plays one Swablu at a time. Another copy stays in the deck until that Swablu leaves play. The lock has one Darkness Energy, and Sing costs one Colorless, so a second Swablu in play cannot pay the attack.

Against a deck that can replace Asleep, ignore effects on the Active, or mill, Doll uses Sing ahead of the Sleepy Voice coin. Sing says: The Defending Pokémon is now Asleep. It does not flip a coin and it does no damage. The Darkness Energy is attached to that Swablu while Sing is still unpaid. Altaria is not added by this search.

The script records the sample. It does not assign `SET_DOLL_NAMES` and it does not change the lock.

- **Seed**: `20261206`
- **Games per seat**: 400
- **Seats**: each list is player A and player B. A foe cell is the mean of those two win rates. Each cell starts a new `random.Random(seed)`. Two lists diverge after the first choice that consumes a different number of draws.
- **Weights**: frozen from this 0-copy Doll lock. A foe's raw weight is `max(1e-6, 1 - win rate)`, then divided by the sum.
- **0-copy field**: g, h, c60, d60, m60, s60, t60, t-meta, t-unl, g30, l60, mill, doll, celebi, two-forest, kecleon, starmie, thorns
- **Active set** (93.57% of the weight): mill, h, d60, two-forest, celebi, starmie, kecleon, doll, m60, g, t-meta, s60, g30
- **Parked**: c60, t60, l60, t-unl, thorns
- **Archived, no row**: a, b, c, d, e, f, s
- **Not 60 cards, no row**: t (30)
- **Elapsed**: 32971.0s
- **Complete**: True

Parked foes keep the 0-copy win rate below. They are not replayed.

| Foe | Weight | Win rate | Seat A | Seat B |
| :--- | ---: | ---: | ---: | ---: |
| Set C Standard 60 (Clefairy / Mewtwo) | 2.01% | 84.50% | 341/400 | 335/400 |
| Set T Standard 60 (Dragapult ex) | 1.73% | 86.62% | 355/400 | 338/400 |
| Chris Brewer Lucario Hariyama | 1.07% | 91.75% | 369/400 | 365/400 |
| Unlimited Dragapult (Pidgeot / Rotom V) | 0.84% | 93.50% | 377/400 | 371/400 |
| Iron Thorns | 0.78% | 94.00% | 375/400 | 377/400 |

## 0-copy weights

| Foe | Win rate | Weight |
| :--- | ---: | ---: |
| Mill | 3.62% | 12.48% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 10.75% | 11.56% |
| Set D Standard 60 (Charm Ogerpon) | 26.25% | 9.55% |
| 二森林 | 36.62% | 8.21% |
| Celebi Mill | 38.25% | 8.00% |
| Mega Starmie | 42.12% | 7.49% |
| Kecleon | 44.38% | 7.20% |
| Doll | 44.88% | 7.14% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 57.75% | 5.47% |
| Carpet Set G (Clefairy / Ledian 60) | 59.62% | 5.23% |
| Worlds 2026 Hedrick Dragapult | 70.25% | 3.85% |
| Set S Standard 60 (Floragato hunter) | 70.88% | 3.77% |
| Unlimited 60 (Ambipom Hand Fling) | 72.00% | 3.63% |
| Set C Standard 60 (Clefairy / Mewtwo) | 84.50% | 2.01% |
| Set T Standard 60 (Dragapult ex) | 86.62% | 1.73% |
| Chris Brewer Lucario Hariyama | 91.75% | 1.07% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 93.50% | 0.84% |
| Iron Thorns | 94.00% | 0.78% |

Unweighted mean of the 0-copy field: 57.10%. Worst foe: Mill 3.62%.

## Path

The step keeps the best cut on this seed, so the path sits a little high. A later count is built on the list that just added a copy, including when that count is below the one before it.

| Count | Cut | Weighted | ± | Mean | Worst | Δ start | Δ previous | Sing | Unpaid | Darkness on Swablu | Prized |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | — | 39.78% | 0.40% | 57.10% | Mill 3.62% | +0.00 pp | — | 0.00 | 0.00 | 0.00 | 10.48% |
| 1 | Cleffa | 39.03% | 0.40% | 56.32% | Mill 5.12% | -0.75 pp | -0.75 pp | 0.83 | 2.70 | 0.29 | 10.20% |
| 2 | Smoochum | 40.12% | 0.40% | 57.16% | Mill 5.38% | +0.34 pp | +1.09 pp | 0.91 | 3.91 | 0.33 | 10.48% |
| 3 | Nincada | 39.60% | 0.40% | 56.85% | Mill 4.75% | -0.18 pp | -0.52 pp | 0.96 | 4.13 | 0.34 | 10.31% |
| 4 | Shedinja | 39.96% | 0.40% | 57.17% | Mill 4.12% | +0.18 pp | +0.36 pp | 1.01 | 4.34 | 0.36 | 10.26% |

## Decision

Kept 2 Swablu. Weighted 40.12% against the lock at 39.78% (+0.34 pp). The path took the best cut at each count on this seed, so that gain sits a little high. Count 2 gained +0.34 pp over the start, more than count 1's -0.75 pp. Count 2 left Swablu unpaid for 3.91 turns per game, attached the Darkness Energy to Swablu 0.33 times per game and to Sableye 0.16 times, and prized that one Darkness Energy in 10.48% of games. Sing resolved 0.91 times per game. The lock prized the Darkness Energy in 10.48% of games.

Counts on the kept list:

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
- Crushing Hammer ×2
- Level Ball ×2
- Mime Jr. ×2
- Rescue Carrier ×2
- Sableye ×2
- Slumbering Forest ×2
- Snorlax Doll ×2
- Swablu ×2
- Arven ×1
- Darkness Energy ×1
- Field Blower ×1
- Life Dew ×1
- Manaphy ×1
- Nincada ×1
- Shedinja ×1
- Switch ×1
- Team Rocket's Petrel ×1

## Step 1

List entering this step: weighted 39.78% ± 0.40%. Each row replaces one copy of that card with Swablu.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sing | Unpaid | On Swablu | Prized |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cleffa | 1 | 39.03% | 0.40% | 56.32% | Mill 5.12% | -0.75 pp | 0.83 | 2.70 | 0.29 | 10.20% |
| Smoochum | 1 | 38.90% | 0.39% | 56.40% | Mill 4.12% | -0.88 pp | 0.92 | 2.70 | 0.32 | 10.37% |
| Slumbering Forest | 2 | 38.01% | 0.40% | 55.38% | Mill 4.88% | -1.78 pp | 0.98 | 2.43 | 0.32 | 10.46% |
| Rescue Carrier | 2 | 37.81% | 0.40% | 55.34% | Mill 6.12% | -1.97 pp | 0.94 | 2.29 | 0.32 | 9.95% |
| Nincada | 1 | 37.78% | 0.39% | 55.18% | Mill 4.25% | -2.00 pp | 0.93 | 2.39 | 0.31 | 10.43% |
| Sableye | 2 | 37.63% | 0.40% | 55.21% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 5.50% | -2.15 pp | 0.94 | 2.26 | 0.32 | 10.77% |
| Snorlax Doll | 2 | 37.61% | 0.39% | 55.21% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 4.12% | -2.17 pp | 0.91 | 2.41 | 0.32 | 10.29% |
| Battle Cage | 3 | 37.57% | 0.39% | 55.06% | Mill 5.12% | -2.21 pp | 0.94 | 2.39 | 0.31 | 9.88% |
| Igglybuff | 3 | 37.57% | 0.39% | 55.04% | Mill 4.12% | -2.22 pp | 0.92 | 2.48 | 0.32 | 10.86% |
| Field Blower | 1 | 37.55% | 0.39% | 55.33% | Mill 4.62% | -2.23 pp | 0.93 | 2.44 | 0.32 | 10.15% |
| Crushing Hammer | 2 | 37.51% | 0.39% | 54.90% | Mill 4.38% | -2.27 pp | 0.92 | 2.42 | 0.31 | 10.40% |
| Darkness Energy | 1 | 37.34% | 0.39% | 55.09% | Mill 3.88% | -2.44 pp | 0.00 | 3.50 | 0.00 | 0.76% |
| Shedinja | 1 | 37.31% | 0.39% | 55.06% | Mill 4.62% | -2.48 pp | 0.89 | 2.41 | 0.31 | 9.82% |
| Switch | 1 | 37.29% | 0.39% | 54.97% | Mill 4.38% | -2.50 pp | 0.89 | 2.50 | 0.32 | 10.34% |
| Level Ball | 2 | 37.15% | 0.39% | 54.72% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 4.88% | -2.63 pp | 0.88 | 2.26 | 0.30 | 10.56% |
| Team Rocket's Petrel | 1 | 37.04% | 0.39% | 54.49% | Mill 4.00% | -2.75 pp | 0.94 | 2.39 | 0.32 | 10.24% |
| Buddy-Buddy Poffin | 2 | 36.97% | 0.39% | 54.60% | Mill 5.00% | -2.82 pp | 0.83 | 2.35 | 0.30 | 10.53% |
| Robo Substitute Team Flare Gear | 4 | 36.85% | 0.39% | 54.53% | Mill 5.38% | -2.93 pp | 0.96 | 2.30 | 0.33 | 10.41% |
| Mime Jr. | 2 | 36.76% | 0.39% | 54.26% | Mill 4.50% | -3.02 pp | 0.95 | 2.58 | 0.32 | 10.21% |
| Lillie's Poké Doll | 4 | 36.70% | 0.39% | 54.59% | Mill 4.50% | -3.08 pp | 0.97 | 2.25 | 0.33 | 9.94% |
| Lillie's Determination | 4 | 36.64% | 0.39% | 54.45% | Mill 5.25% | -3.15 pp | 0.92 | 2.42 | 0.31 | 10.12% |
| Puzzle of Time | 4 | 36.38% | 0.39% | 54.19% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 3.75% | -3.40 pp | 0.90 | 2.44 | 0.31 | 10.83% |
| Arven | 1 | 36.29% | 0.39% | 53.99% | Mill 4.88% | -3.49 pp | 0.91 | 2.39 | 0.31 | 10.09% |
| Manaphy | 1 | 35.81% | 0.39% | 53.78% | Mill 5.38% | -3.98 pp | 0.94 | 2.17 | 0.32 | 9.78% |
| Cursed Shovel | 3 | 35.78% | 0.39% | 53.79% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 5.00% | -4.00 pp | 0.90 | 2.37 | 0.31 | 10.32% |
| VS Seeker | 4 | 35.68% | 0.38% | 53.62% | Mill 3.00% | -4.11 pp | 0.92 | 2.44 | 0.32 | 10.39% |
| Life Dew | 1 | 35.57% | 0.39% | 53.44% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 4.38% | -4.21 pp | 0.92 | 2.43 | 0.32 | 10.91% |
| Team Rocket's Handiwork | 4 | 34.15% | 0.38% | 52.35% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 3.00% | -5.63 pp | 0.95 | 2.45 | 0.32 | 10.19% |

Kept −Cleffa for Swablu at 39.03% (-0.75 pp against the previous count, -1.34 combined standard errors).

Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Cleffa: Grasping Draw [] : Draw cards until you have 7 cards in your hand.
Against the start the weighted rate moves -0.75 pp (-1.34 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.75 pp (-1.34 combined standard errors, gap SE 0.56%).
Largest gains: Doll +5.63 pp (contribution +0.40 pp), Mill +1.50 pp (contribution +0.19 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.50 pp (contribution +0.14 pp).
Largest losses: Mega Starmie -6.38 pp (contribution -0.48 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.00 pp (contribution -0.35 pp), Carpet Set G (Clefairy / Ledian 60) -5.12 pp (contribution -0.27 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.83 per game. Swablu saw play 0.00 → 0.72. Sing left the foe Asleep 0.00 → 0.83. Turns Swablu was in play and could not pay 0.00 → 2.70. Darkness attached to Swablu 0.00 → 0.29, to Sableye 0.45 → 0.19. Games where that Darkness Energy was prized 10.48% → 10.20%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 8.42% → 9.30%, decked 22.80% → 21.77%, foe_decked 38.05% → 36.48%, turn_hp 5.40% → 7.18%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 8.42% → 9.30%, decked 22.80% → 21.77%, foe_decked 38.05% → 36.48%, turn_hp 5.40% → 7.18%.

−Arven moves -3.49 pp against the list entering this step, -6.26 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -3.49 pp (-6.26 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.49 pp (-6.26 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.25 pp (contribution +0.16 pp), Doll +0.25 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -8.38 pp (contribution -0.63 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.00 pp (contribution -0.58 pp), Kecleon -6.62 pp (contribution -0.48 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.91 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.91. Turns Swablu was in play and could not pay 0.00 → 2.39. Darkness attached to Swablu 0.00 → 0.31, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.09%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.54%, empty 8.42% → 7.38%, foe_decked 38.05% → 34.06%, turn_prizes 18.39% → 20.13%, turn_hp 5.40% → 6.97%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.54%, empty 8.42% → 7.38%, foe_decked 38.05% → 34.06%, turn_prizes 18.39% → 20.13%, turn_hp 5.40% → 6.97%.

−Battle Cage moves -2.21 pp against the list entering this step, -3.95 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves -2.21 pp (-3.95 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.21 pp (-3.95 combined standard errors, gap SE 0.56%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +4.63 pp (contribution +0.25 pp), Mill +1.50 pp (contribution +0.19 pp), Doll +1.38 pp (contribution +0.10 pp).
Largest losses: Mega Starmie -8.38 pp (contribution -0.63 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.88 pp (contribution -0.56 pp), Kecleon -5.12 pp (contribution -0.37 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.94 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.94. Turns Swablu was in play and could not pay 0.00 → 2.39. Darkness attached to Swablu 0.00 → 0.31, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 9.88%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.97%, empty 8.42% → 6.74%, foe_decked 38.05% → 35.22%, turn_prizes 18.39% → 19.98%, turn_hp 5.40% → 7.00%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.97%, empty 8.42% → 6.74%, foe_decked 38.05% → 35.22%, turn_prizes 18.39% → 19.98%, turn_hp 5.40% → 7.00%.

−Buddy-Buddy Poffin moves -2.82 pp against the list entering this step, -5.03 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -2.82 pp (-5.03 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.82 pp (-5.03 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.38 pp (contribution +0.17 pp), Celebi Mill +2.00 pp (contribution +0.16 pp), Set S Standard 60 (Floragato hunter) +0.38 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -8.75 pp (contribution -0.66 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.62 pp (contribution -0.53 pp), Carpet Set G (Clefairy / Ledian 60) -9.25 pp (contribution -0.48 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.83 per game. Swablu saw play 0.00 → 0.68. Sing left the foe Asleep 0.00 → 0.83. Turns Swablu was in play and could not pay 0.00 → 2.35. Darkness attached to Swablu 0.00 → 0.30, to Sableye 0.45 → 0.20. Games where that Darkness Energy was prized 10.48% → 10.53%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.43%, foe_decked 38.05% → 34.89%, turn_prizes 18.39% → 19.68%, turn_hp 5.40% → 6.83%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.43%, foe_decked 38.05% → 34.89%, turn_prizes 18.39% → 19.68%, turn_hp 5.40% → 6.83%.

−Crushing Hammer moves -2.27 pp against the list entering this step, -4.05 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Crushing Hammer: Flip a coin. If heads, discard an Energy from 1 of your opponent's Pokémon.
Against the start the weighted rate moves -2.27 pp (-4.05 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.27 pp (-4.05 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +2.37 pp (contribution +0.19 pp), Mill +0.75 pp (contribution +0.09 pp), 二森林 +1.00 pp (contribution +0.08 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.88 pp (contribution -0.56 pp), Mega Starmie -6.88 pp (contribution -0.52 pp), Kecleon -5.50 pp (contribution -0.40 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.92 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.92. Turns Swablu was in play and could not pay 0.00 → 2.42. Darkness attached to Swablu 0.00 → 0.31, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.40%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.88%, empty 8.42% → 7.45%, decked 22.80% → 22.27%, foe_decked 38.05% → 35.40%, turn_prizes 18.39% → 19.90%, turn_hp 5.40% → 6.65%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.88%, empty 8.42% → 7.45%, decked 22.80% → 22.27%, foe_decked 38.05% → 35.40%, turn_prizes 18.39% → 19.90%, turn_hp 5.40% → 6.65%.

−Cursed Shovel moves -4.00 pp against the list entering this step, -7.22 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -4.00 pp (-7.22 combined standard errors, gap SE 0.55%). Against the previous count it moves -4.00 pp (-7.22 combined standard errors, gap SE 0.55%).
Largest gains: Mill +2.00 pp (contribution +0.25 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -8.50 pp (contribution -0.81 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.75 pp (contribution -0.66 pp), Mega Starmie -8.38 pp (contribution -0.63 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.90 per game. Swablu saw play 0.00 → 0.69. Sing left the foe Asleep 0.00 → 0.90. Turns Swablu was in play and could not pay 0.00 → 2.37. Darkness attached to Swablu 0.00 → 0.31, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.32%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.55%, empty 8.42% → 6.99%, foe_decked 38.05% → 33.72%, turn_prizes 18.39% → 20.63%, turn_hp 5.40% → 7.05%, tie 0.78% → 0.25%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.55%, empty 8.42% → 6.99%, foe_decked 38.05% → 33.72%, turn_prizes 18.39% → 20.63%, turn_hp 5.40% → 7.05%, tie 0.78% → 0.25%.

−Darkness Energy moves -2.44 pp against the list entering this step, -4.38 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves -2.44 pp (-4.38 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.44 pp (-4.38 combined standard errors, gap SE 0.56%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +3.00 pp (contribution +0.16 pp), Mill +0.25 pp (contribution +0.03 pp), Set D Standard 60 (Charm Ogerpon) +0.25 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.62 pp (contribution -0.65 pp), 二森林 -4.88 pp (contribution -0.40 pp), Celebi Mill -4.50 pp (contribution -0.36 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.00 per game. Swablu saw play 0.00 → 0.66. Sing left the foe Asleep 0.00 → 0.00. Turns Swablu was in play and could not pay 0.00 → 3.50. Darkness attached to Swablu 0.00 → 0.00, to Sableye 0.45 → 0.05. Games where that Darkness Energy was prized 10.48% → 0.76%. Games whose list had no Darkness Energy 0.00% → 93.49%.
End reasons, weighted: prizes 6.04% → 7.88%, empty 8.42% → 6.98%, foe_decked 38.05% → 35.15%, turn_prizes 18.39% → 19.38%, turn_hp 5.40% → 6.99%.
The sample does not show Sing firing more often, so that sentence does not explain the rate.

−Field Blower moves -2.23 pp against the list entering this step, -4.00 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves -2.23 pp (-4.00 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.23 pp (-4.00 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.00 pp (contribution +0.12 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.38 pp (contribution +0.08 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.88 pp (contribution -0.56 pp), 二森林 -4.75 pp (contribution -0.39 pp), Mega Starmie -5.00 pp (contribution -0.37 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.93 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.93. Turns Swablu was in play and could not pay 0.00 → 2.44. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.15%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.00%, empty 8.42% → 6.95%, foe_decked 38.05% → 35.43%, turn_prizes 18.39% → 19.59%, turn_hp 5.40% → 6.72%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.00%, empty 8.42% → 6.95%, foe_decked 38.05% → 35.43%, turn_prizes 18.39% → 19.59%, turn_hp 5.40% → 6.72%.

−Igglybuff moves -2.22 pp against the list entering this step, -3.95 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Igglybuff: Bouncy Circle [] : This attack does 30 damage for each of your Benched Pokémon that has a maximum HP of 30.
Against the start the weighted rate moves -2.22 pp (-3.95 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.22 pp (-3.95 combined standard errors, gap SE 0.56%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +2.62 pp (contribution +0.14 pp), Mill +0.50 pp (contribution +0.06 pp), Set D Standard 60 (Charm Ogerpon) +0.25 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.38 pp (contribution -0.51 pp), Unlimited 60 (Ambipom Hand Fling) -11.38 pp (contribution -0.41 pp), Mega Starmie -5.00 pp (contribution -0.37 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.92 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.92. Turns Swablu was in play and could not pay 0.00 → 2.48. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.86%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.37%, empty 8.42% → 7.68%, foe_decked 38.05% → 35.33%, turn_prizes 18.39% → 19.61%, turn_hp 5.40% → 7.29%, tie 0.78% → 0.26%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.37%, empty 8.42% → 7.68%, foe_decked 38.05% → 35.33%, turn_prizes 18.39% → 19.61%, turn_hp 5.40% → 7.29%, tie 0.78% → 0.26%.

−Level Ball moves -2.63 pp against the list entering this step, -4.70 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -2.63 pp (-4.70 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.63 pp (-4.70 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.25 pp (contribution +0.16 pp), Set D Standard 60 (Charm Ogerpon) +1.50 pp (contribution +0.14 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.88 pp (contribution -0.68 pp), Mega Starmie -6.50 pp (contribution -0.49 pp), Celebi Mill -4.38 pp (contribution -0.35 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.88 per game. Swablu saw play 0.00 → 0.67. Sing left the foe Asleep 0.00 → 0.88. Turns Swablu was in play and could not pay 0.00 → 2.26. Darkness attached to Swablu 0.00 → 0.30, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.56%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.43%, empty 8.42% → 7.78%, foe_decked 38.05% → 35.14%, turn_prizes 18.39% → 19.90%, turn_hp 5.40% → 6.90%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.43%, empty 8.42% → 7.78%, foe_decked 38.05% → 35.14%, turn_prizes 18.39% → 19.90%, turn_hp 5.40% → 6.90%.

−Life Dew moves -4.21 pp against the list entering this step, -7.58 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -4.21 pp (-7.58 combined standard errors, gap SE 0.56%). Against the previous count it moves -4.21 pp (-7.58 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.25 pp (contribution +0.16 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.38 pp (contribution -0.74 pp), Mega Starmie -9.50 pp (contribution -0.71 pp), Kecleon -6.25 pp (contribution -0.45 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.92 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.92. Turns Swablu was in play and could not pay 0.00 → 2.43. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.20. Games where that Darkness Energy was prized 10.48% → 10.91%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 11.07%, empty 8.42% → 6.28%, foe_decked 38.05% → 33.50%, turn_prizes 18.39% → 19.63%, turn_hp 5.40% → 6.44%, tie 0.78% → 0.22%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 11.07%, empty 8.42% → 6.28%, foe_decked 38.05% → 33.50%, turn_prizes 18.39% → 19.63%, turn_hp 5.40% → 6.44%, tie 0.78% → 0.22%.

−Lillie's Determination moves -3.15 pp against the list entering this step, -5.64 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -3.15 pp (-5.64 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.15 pp (-5.64 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.62 pp (contribution +0.20 pp).
Largest losses: Mega Starmie -9.75 pp (contribution -0.73 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.38 pp (contribution -0.62 pp), Kecleon -5.75 pp (contribution -0.41 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.92 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.92. Turns Swablu was in play and could not pay 0.00 → 2.42. Darkness attached to Swablu 0.00 → 0.31, to Sableye 0.45 → 0.19. Games where that Darkness Energy was prized 10.48% → 10.12%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.28%, foe_decked 38.05% → 34.35%, turn_prizes 18.39% → 19.50%, turn_hp 5.40% → 7.09%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.28%, foe_decked 38.05% → 34.35%, turn_prizes 18.39% → 19.50%, turn_hp 5.40% → 7.09%.

−Lillie's Poké Doll moves -3.08 pp against the list entering this step, -5.54 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -3.08 pp (-5.54 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.08 pp (-5.54 combined standard errors, gap SE 0.56%).
Largest gains: Mill +0.88 pp (contribution +0.11 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.25 pp (contribution +0.01 pp), Carpet Set G (Clefairy / Ledian 60) +0.25 pp (contribution +0.01 pp).
Largest losses: Mega Starmie -11.88 pp (contribution -0.89 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.00 pp (contribution -0.69 pp), 二森林 -4.25 pp (contribution -0.35 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.97 per game. Swablu saw play 0.00 → 0.71. Sing left the foe Asleep 0.00 → 0.97. Turns Swablu was in play and could not pay 0.00 → 2.25. Darkness attached to Swablu 0.00 → 0.33, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 9.94%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.66%, empty 8.42% → 7.58%, foe_decked 38.05% → 34.58%, turn_prizes 18.39% → 18.91%, turn_hp 5.40% → 6.97%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.66%, empty 8.42% → 7.58%, foe_decked 38.05% → 34.58%, turn_prizes 18.39% → 18.91%, turn_hp 5.40% → 6.97%.

−Manaphy moves -3.98 pp against the list entering this step, -7.15 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -3.98 pp (-7.15 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.98 pp (-7.15 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.75 pp (contribution +0.22 pp), Set D Standard 60 (Charm Ogerpon) +0.75 pp (contribution +0.07 pp).
Largest losses: Mega Starmie -26.38 pp (contribution -1.98 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.25 pp (contribution -0.49 pp), 二森林 -3.75 pp (contribution -0.31 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.94 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.93. Turns Swablu was in play and could not pay 0.00 → 2.17. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.22. Games where that Darkness Energy was prized 10.48% → 9.78%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.75%, foe_decked 38.05% → 33.81%, turn_prizes 18.39% → 19.38%, turn_hp 5.40% → 6.41%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.75%, foe_decked 38.05% → 33.81%, turn_prizes 18.39% → 19.38%, turn_hp 5.40% → 6.41%.

−Mime Jr. moves -3.02 pp against the list entering this step, -5.41 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Mime Jr.: Mimed Games [] : Your opponent chooses an attack from 1 of their Pokémon in play. Use the chosen attack as this attack.
Against the start the weighted rate moves -3.02 pp (-5.41 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.02 pp (-5.41 combined standard errors, gap SE 0.56%).
Largest gains: Mill +0.88 pp (contribution +0.11 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.25 pp (contribution +0.01 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.12 pp (contribution -0.71 pp), Unlimited 60 (Ambipom Hand Fling) -14.62 pp (contribution -0.53 pp), Kecleon -5.87 pp (contribution -0.42 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.95 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.95. Turns Swablu was in play and could not pay 0.00 → 2.58. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.21%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.09%, empty 8.42% → 7.45%, foe_decked 38.05% → 34.32%, turn_prizes 18.39% → 20.55%, turn_hp 5.40% → 7.41%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.09%, empty 8.42% → 7.45%, foe_decked 38.05% → 34.32%, turn_prizes 18.39% → 20.55%, turn_hp 5.40% → 7.41%.

−Nincada moves -2.00 pp against the list entering this step, -3.57 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Nincada: Fury Swipes [Colorless] 10: Flip 3 coins. This attack does 10 damage for each heads.
Against the start the weighted rate moves -2.00 pp (-3.57 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.00 pp (-3.57 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +1.37 pp (contribution +0.11 pp), Mill +0.63 pp (contribution +0.08 pp), Doll +0.75 pp (contribution +0.05 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.12 pp (contribution -0.59 pp), Mega Starmie -6.88 pp (contribution -0.52 pp), Unlimited 60 (Ambipom Hand Fling) -12.62 pp (contribution -0.46 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.93 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.93. Turns Swablu was in play and could not pay 0.00 → 2.39. Darkness attached to Swablu 0.00 → 0.31, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.43%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.99%, empty 8.42% → 6.86%, foe_decked 38.05% → 35.62%, turn_prizes 18.39% → 19.97%, turn_hp 5.40% → 6.67%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.99%, empty 8.42% → 6.86%, foe_decked 38.05% → 35.62%, turn_prizes 18.39% → 19.97%, turn_hp 5.40% → 6.67%.

−Puzzle of Time moves -3.40 pp against the list entering this step, -6.12 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -3.40 pp (-6.12 combined standard errors, gap SE 0.55%). Against the previous count it moves -3.40 pp (-6.12 combined standard errors, gap SE 0.55%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +1.25 pp (contribution +0.07 pp), Mill +0.13 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.00 pp (contribution -0.81 pp), Mega Starmie -10.75 pp (contribution -0.81 pp), Celebi Mill -4.50 pp (contribution -0.36 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.90 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.90. Turns Swablu was in play and could not pay 0.00 → 2.44. Darkness attached to Swablu 0.00 → 0.31, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.83%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.19%, empty 8.42% → 7.16%, foe_decked 38.05% → 34.45%, turn_prizes 18.39% → 20.21%, turn_hp 5.40% → 6.71%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.19%, empty 8.42% → 7.16%, foe_decked 38.05% → 34.45%, turn_prizes 18.39% → 20.21%, turn_hp 5.40% → 6.71%.

−Rescue Carrier moves -1.97 pp against the list entering this step, -3.51 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -1.97 pp (-3.51 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.97 pp (-3.51 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.50 pp (contribution +0.31 pp), 二森林 +1.12 pp (contribution +0.09 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.50 pp (contribution +0.08 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.38 pp (contribution -0.51 pp), Mega Starmie -5.25 pp (contribution -0.39 pp), Celebi Mill -4.63 pp (contribution -0.37 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.94 per game. Swablu saw play 0.00 → 0.67. Sing left the foe Asleep 0.00 → 0.94. Turns Swablu was in play and could not pay 0.00 → 2.29. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 9.95%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: decked 22.80% → 22.30%, foe_decked 38.05% → 35.78%, turn_prizes 18.39% → 19.43%, turn_hp 5.40% → 7.29%, tie 0.78% → 0.25%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: decked 22.80% → 22.30%, foe_decked 38.05% → 35.78%, turn_prizes 18.39% → 19.43%, turn_hp 5.40% → 7.29%, tie 0.78% → 0.25%.

−Robo Substitute Team Flare Gear moves -2.93 pp against the list entering this step, -5.22 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -2.93 pp (-5.22 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.93 pp (-5.22 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.75 pp (contribution +0.22 pp).
Largest losses: 二森林 -7.38 pp (contribution -0.61 pp), Mega Starmie -7.00 pp (contribution -0.52 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.00 pp (contribution -0.35 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.96 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.96. Turns Swablu was in play and could not pay 0.00 → 2.30. Darkness attached to Swablu 0.00 → 0.33, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.41%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.55%, empty 8.42% → 7.45%, foe_decked 38.05% → 34.66%, turn_hp 5.40% → 7.05%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.55%, empty 8.42% → 7.45%, foe_decked 38.05% → 34.66%, turn_hp 5.40% → 7.05%.

−Sableye moves -2.15 pp against the list entering this step, -3.84 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Sableye: Junk Hunt [Darkness] : Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -2.15 pp (-3.84 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.15 pp (-3.84 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.25 pp (contribution +0.28 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.50 pp (contribution +0.08 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.25 pp (contribution -0.61 pp), Celebi Mill -5.25 pp (contribution -0.42 pp), Kecleon -4.37 pp (contribution -0.32 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.94 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.94. Turns Swablu was in play and could not pay 0.00 → 2.26. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.16. Games where that Darkness Energy was prized 10.48% → 10.77%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 6.61%, foe_decked 38.05% → 35.46%, turn_prizes 18.39% → 19.29%, turn_hp 5.40% → 7.02%, tie 0.78% → 0.21%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 6.61%, foe_decked 38.05% → 35.46%, turn_prizes 18.39% → 19.29%, turn_hp 5.40% → 7.02%, tie 0.78% → 0.21%.

−Shedinja moves -2.48 pp against the list entering this step, -4.44 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless] : Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves -2.48 pp (-4.44 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.48 pp (-4.44 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.00 pp (contribution +0.12 pp), Doll +1.25 pp (contribution +0.09 pp), Kecleon +0.50 pp (contribution +0.04 pp).
Largest losses: Mega Starmie -8.12 pp (contribution -0.61 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.12 pp (contribution -0.59 pp), Celebi Mill -4.50 pp (contribution -0.36 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.89 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.89. Turns Swablu was in play and could not pay 0.00 → 2.41. Darkness attached to Swablu 0.00 → 0.31, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 9.82%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.73%, empty 8.42% → 6.48%, foe_decked 38.05% → 35.15%, turn_prizes 18.39% → 19.67%, turn_hp 5.40% → 6.46%, tie 0.78% → 0.27%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.73%, empty 8.42% → 6.48%, foe_decked 38.05% → 35.15%, turn_prizes 18.39% → 19.67%, turn_hp 5.40% → 6.46%, tie 0.78% → 0.27%.

−Slumbering Forest moves -1.78 pp against the list entering this step, -3.16 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves -1.78 pp (-3.16 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.78 pp (-3.16 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.25 pp (contribution +0.16 pp), Doll +1.38 pp (contribution +0.10 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.38 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.12 pp (contribution -0.59 pp), Unlimited 60 (Ambipom Hand Fling) -11.62 pp (contribution -0.42 pp), Carpet Set G (Clefairy / Ledian 60) -5.50 pp (contribution -0.29 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.98 per game. Swablu saw play 0.00 → 0.69. Sing left the foe Asleep 0.00 → 0.98. Turns Swablu was in play and could not pay 0.00 → 2.43. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.46%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.40%, empty 8.42% → 6.93%, foe_decked 38.05% → 35.67%, turn_prizes 18.39% → 19.08%, turn_hp 5.40% → 6.73%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.40%, empty 8.42% → 6.93%, foe_decked 38.05% → 35.67%, turn_prizes 18.39% → 19.08%, turn_hp 5.40% → 6.73%.

−Smoochum moves -0.88 pp against the list entering this step, -1.57 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Smoochum: Sweet Sleeping Face: As long as Smoochum is Asleep, prevent all damage done to Smoochum by attacks. Energy Antics [] : Move an Energy card attached to 1 of your opponent's Pokémon to another of your opponent's Pokémon. Smoochum is now Asleep.
Against the start the weighted rate moves -0.88 pp (-1.57 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.88 pp (-1.57 combined standard errors, gap SE 0.56%).
Largest gains: Kecleon +2.75 pp (contribution +0.20 pp), Celebi Mill +1.75 pp (contribution +0.14 pp), Doll +1.38 pp (contribution +0.10 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.38 pp (contribution -0.62 pp), Unlimited 60 (Ambipom Hand Fling) -8.50 pp (contribution -0.31 pp), Mega Starmie -3.88 pp (contribution -0.29 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.92 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.92. Turns Swablu was in play and could not pay 0.00 → 2.70. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.37%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.07%, foe_decked 38.05% → 36.70%, turn_prizes 18.39% → 18.90%, turn_hp 5.40% → 6.33%, tie 0.78% → 0.26%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.07%, foe_decked 38.05% → 36.70%, turn_prizes 18.39% → 18.90%, turn_hp 5.40% → 6.33%, tie 0.78% → 0.26%.

−Snorlax Doll moves -2.17 pp against the list entering this step, -3.87 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -2.17 pp (-3.87 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.17 pp (-3.87 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.88 pp (contribution +0.36 pp), Set D Standard 60 (Charm Ogerpon) +2.00 pp (contribution +0.19 pp), Set S Standard 60 (Floragato hunter) +0.75 pp (contribution +0.03 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.62 pp (contribution -0.77 pp), 二森林 -4.63 pp (contribution -0.38 pp), Mega Starmie -4.38 pp (contribution -0.33 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.91 per game. Swablu saw play 0.00 → 0.71. Sing left the foe Asleep 0.00 → 0.91. Turns Swablu was in play and could not pay 0.00 → 2.41. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.20. Games where that Darkness Energy was prized 10.48% → 10.29%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.73%, empty 8.42% → 7.11%, foe_decked 38.05% → 35.63%, turn_prizes 18.39% → 19.39%, turn_hp 5.40% → 6.68%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.73%, empty 8.42% → 7.11%, foe_decked 38.05% → 35.63%, turn_prizes 18.39% → 19.39%, turn_hp 5.40% → 6.68%.

−Switch moves -2.50 pp against the list entering this step, -4.47 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves -2.50 pp (-4.47 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.50 pp (-4.47 combined standard errors, gap SE 0.56%).
Largest gains: Doll +2.75 pp (contribution +0.20 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.87 pp (contribution +0.10 pp), Mill +0.75 pp (contribution +0.09 pp).
Largest losses: Celebi Mill -7.62 pp (contribution -0.61 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.00 pp (contribution -0.58 pp), Unlimited 60 (Ambipom Hand Fling) -9.62 pp (contribution -0.35 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.89 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.89. Turns Swablu was in play and could not pay 0.00 → 2.50. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.34%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.15%, empty 8.42% → 6.53%, foe_decked 38.05% → 35.06%, turn_prizes 18.39% → 19.92%, turn_hp 5.40% → 7.20%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.15%, empty 8.42% → 6.53%, foe_decked 38.05% → 35.06%, turn_prizes 18.39% → 19.92%, turn_hp 5.40% → 7.20%.

−Team Rocket's Handiwork moves -5.63 pp against the list entering this step, -10.29 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -5.63 pp (-10.29 combined standard errors, gap SE 0.55%). Against the previous count it moves -5.63 pp (-10.29 combined standard errors, gap SE 0.55%).
Largest gains: Doll +1.63 pp (contribution +0.12 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -7.75 pp (contribution -0.90 pp), Set D Standard 60 (Charm Ogerpon) -8.25 pp (contribution -0.79 pp), Kecleon -10.62 pp (contribution -0.77 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.95 per game. Swablu saw play 0.00 → 0.71. Sing left the foe Asleep 0.00 → 0.94. Turns Swablu was in play and could not pay 0.00 → 2.45. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.19%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 8.34%, empty 8.42% → 6.49%, foe_decked 38.05% → 31.67%, turn_prizes 18.39% → 22.22%, turn_hp 5.40% → 7.74%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 8.34%, empty 8.42% → 6.49%, foe_decked 38.05% → 31.67%, turn_prizes 18.39% → 22.22%, turn_hp 5.40% → 7.74%.

−Team Rocket's Petrel moves -2.75 pp against the list entering this step, -4.90 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -2.75 pp (-4.90 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.75 pp (-4.90 combined standard errors, gap SE 0.56%).
Largest gains: Doll +1.25 pp (contribution +0.09 pp), Set D Standard 60 (Charm Ogerpon) +0.87 pp (contribution +0.08 pp), Mill +0.38 pp (contribution +0.05 pp).
Largest losses: Mega Starmie -7.00 pp (contribution -0.52 pp), Unlimited 60 (Ambipom Hand Fling) -13.25 pp (contribution -0.48 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.00 pp (contribution -0.46 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.94 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.94. Turns Swablu was in play and could not pay 0.00 → 2.39. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.24%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.88%, empty 8.42% → 7.19%, foe_decked 38.05% → 34.85%, turn_prizes 18.39% → 19.67%, turn_hp 5.40% → 7.25%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.88%, empty 8.42% → 7.19%, foe_decked 38.05% → 34.85%, turn_prizes 18.39% → 19.67%, turn_hp 5.40% → 7.25%.

−VS Seeker moves -4.11 pp against the list entering this step, -7.44 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -4.11 pp (-7.44 combined standard errors, gap SE 0.55%). Against the previous count it moves -4.11 pp (-7.44 combined standard errors, gap SE 0.55%).
Largest gains: Doll +3.25 pp (contribution +0.23 pp), Set M Standard 60 (Mew ex / Spiky Energy) +2.87 pp (contribution +0.16 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -6.88 pp (contribution -0.79 pp), Celebi Mill -7.62 pp (contribution -0.61 pp), Kecleon -8.25 pp (contribution -0.59 pp).
The unweighted mean would keep −Smoochum at 56.40%.
Sing 0.00 → 0.92 per game. Swablu saw play 0.00 → 0.70. Sing left the foe Asleep 0.00 → 0.92. Turns Swablu was in play and could not pay 0.00 → 2.44. Darkness attached to Swablu 0.00 → 0.32, to Sableye 0.45 → 0.21. Games where that Darkness Energy was prized 10.48% → 10.39%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.04% → 7.90%, empty 8.42% → 6.74%, foe_decked 38.05% → 33.30%, turn_prizes 18.39% → 21.12%, turn_hp 5.40% → 7.41%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.04% → 7.90%, empty 8.42% → 6.74%, foe_decked 38.05% → 33.30%, turn_prizes 18.39% → 21.12%, turn_hp 5.40% → 7.41%.

## Step 2

List entering this step: weighted 39.03% ± 0.40%. Each row replaces one copy of that card with Swablu.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sing | Unpaid | On Swablu | Prized |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Smoochum | 1 | 40.12% | 0.40% | 57.16% | Mill 5.38% | +1.09 pp | 0.91 | 3.91 | 0.33 | 10.48% |
| Rescue Carrier | 2 | 39.03% | 0.40% | 56.18% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 7.00% | +0.00 pp | 0.93 | 3.42 | 0.33 | 10.42% |
| Shedinja | 1 | 38.60% | 0.39% | 56.01% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 5.25% | -0.42 pp | 0.90 | 3.50 | 0.33 | 10.31% |
| Slumbering Forest | 2 | 38.53% | 0.40% | 55.94% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 6.00% | -0.50 pp | 0.95 | 3.47 | 0.33 | 10.41% |
| Igglybuff | 3 | 38.41% | 0.39% | 55.98% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 5.38% | -0.62 pp | 0.93 | 3.46 | 0.33 | 10.25% |
| Level Ball | 2 | 38.34% | 0.40% | 55.65% | Mill 6.38% | -0.69 pp | 0.89 | 3.22 | 0.32 | 10.20% |
| Team Rocket's Petrel | 1 | 38.28% | 0.40% | 55.52% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 5.75% | -0.74 pp | 0.99 | 3.43 | 0.34 | 10.32% |
| Field Blower | 1 | 38.21% | 0.39% | 55.69% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 5.75% | -0.82 pp | 0.96 | 3.43 | 0.34 | 9.86% |
| Nincada | 1 | 38.18% | 0.40% | 55.52% | Mill 6.00% | -0.85 pp | 0.96 | 3.44 | 0.34 | 10.25% |
| Darkness Energy | 1 | 38.16% | 0.40% | 55.62% | Mill 6.00% | -0.87 pp | 0.00 | 4.46 | 0.00 | 0.76% |
| Snorlax Doll | 2 | 38.10% | 0.40% | 55.47% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 5.38% | -0.93 pp | 0.97 | 3.37 | 0.34 | 9.75% |
| Sableye | 2 | 38.10% | 0.40% | 55.44% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 6.75% | -0.93 pp | 1.00 | 3.34 | 0.34 | 10.50% |
| Battle Cage | 3 | 37.78% | 0.40% | 55.19% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 6.62% | -1.25 pp | 0.95 | 3.46 | 0.34 | 9.84% |
| Lillie's Poké Doll | 4 | 37.66% | 0.40% | 55.11% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 6.12% | -1.37 pp | 0.95 | 3.31 | 0.33 | 10.95% |
| Switch | 1 | 37.58% | 0.39% | 54.96% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 4.12% | -1.45 pp | 0.88 | 3.70 | 0.33 | 10.54% |
| Arven | 1 | 37.51% | 0.39% | 55.15% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 4.62% | -1.51 pp | 0.94 | 3.46 | 0.34 | 10.05% |
| Crushing Hammer | 2 | 37.49% | 0.39% | 55.06% | Mill 4.38% | -1.54 pp | 0.94 | 3.37 | 0.33 | 10.20% |
| Life Dew | 1 | 37.46% | 0.39% | 55.05% | Mill 5.38% | -1.57 pp | 0.93 | 3.42 | 0.34 | 10.16% |
| Robo Substitute Team Flare Gear | 4 | 37.26% | 0.39% | 54.91% | Mill 4.62% | -1.77 pp | 0.95 | 3.31 | 0.34 | 9.90% |
| Cursed Shovel | 3 | 37.19% | 0.39% | 54.81% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 4.38% | -1.84 pp | 0.93 | 3.55 | 0.33 | 10.87% |
| Mime Jr. | 2 | 36.91% | 0.40% | 53.99% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 6.00% | -2.11 pp | 0.94 | 3.92 | 0.34 | 9.94% |
| Buddy-Buddy Poffin | 2 | 36.91% | 0.39% | 54.56% | Mill 5.00% | -2.12 pp | 0.88 | 3.33 | 0.32 | 10.36% |
| Puzzle of Time | 4 | 36.76% | 0.39% | 54.49% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 4.12% | -2.27 pp | 0.90 | 3.53 | 0.33 | 9.66% |
| VS Seeker | 4 | 36.69% | 0.39% | 54.35% | Mill 4.88% | -2.34 pp | 0.90 | 3.54 | 0.33 | 10.66% |
| Lillie's Determination | 4 | 36.43% | 0.39% | 54.10% | Mill 5.88% | -2.60 pp | 0.86 | 3.47 | 0.30 | 10.43% |
| Manaphy | 1 | 36.27% | 0.39% | 53.96% | Mill 5.88% | -2.76 pp | 0.96 | 3.06 | 0.33 | 9.79% |
| Team Rocket's Handiwork | 4 | 35.82% | 0.38% | 53.53% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 3.00% | -3.21 pp | 0.96 | 3.46 | 0.34 | 10.10% |

Kept −Smoochum for Swablu at 40.12% (+1.09 pp against the previous count, 1.94 combined standard errors).

Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Smoochum: Sweet Sleeping Face: As long as Smoochum is Asleep, prevent all damage done to Smoochum by attacks. Energy Antics [] : Move an Energy card attached to 1 of your opponent's Pokémon to another of your opponent's Pokémon. Smoochum is now Asleep.
Against the start the weighted rate moves +0.34 pp (0.60 combined standard errors, gap SE 0.57%). Against the previous count it moves +1.09 pp (1.94 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +6.63 pp (contribution +0.54 pp), Celebi Mill +2.75 pp (contribution +0.22 pp), Doll +3.00 pp (contribution +0.21 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -4.00 pp (contribution -0.22 pp), Set D Standard 60 (Charm Ogerpon) -1.87 pp (contribution -0.18 pp), Unlimited 60 (Ambipom Hand Fling) -0.87 pp (contribution -0.03 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.91 per game. Swablu saw play 0.72 → 0.93. Sing left the foe Asleep 0.83 → 0.91. Turns Swablu was in play and could not pay 2.70 → 3.91. Darkness attached to Swablu 0.29 → 0.33, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.48%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 6.82%, empty 9.30% → 9.92%, foe_decked 36.48% → 37.55%, turn_prizes 18.53% → 17.38%, turn_hp 7.18% → 6.59%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved up, and the end reasons that moved are: prizes 6.30% → 6.82%, empty 9.30% → 9.92%, foe_decked 36.48% → 37.55%, turn_prizes 18.53% → 17.38%, turn_hp 7.18% → 6.59%.

−Arven moves -1.51 pp against the list entering this step, -2.73 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -2.27 pp (-4.07 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.51 pp (-2.73 combined standard errors, gap SE 0.56%).
Largest gains: Doll +3.00 pp (contribution +0.21 pp), Celebi Mill +0.62 pp (contribution +0.05 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Kecleon -6.00 pp (contribution -0.43 pp), Set D Standard 60 (Charm Ogerpon) -4.38 pp (contribution -0.42 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.12 pp (contribution -0.36 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.94 per game. Swablu saw play 0.72 → 0.92. Sing left the foe Asleep 0.83 → 0.94. Turns Swablu was in play and could not pay 2.70 → 3.46. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.05%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.40%, empty 9.30% → 8.74%, foe_decked 36.48% → 34.89%, turn_prizes 18.53% → 19.39%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.40%, empty 9.30% → 8.74%, foe_decked 36.48% → 34.89%, turn_prizes 18.53% → 19.39%.

−Battle Cage moves -1.25 pp against the list entering this step, -2.23 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves -2.00 pp (-3.56 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.25 pp (-2.23 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.63 pp (contribution +0.20 pp), Doll +0.50 pp (contribution +0.04 pp), Carpet Set G (Clefairy / Ledian 60) +0.62 pp (contribution +0.03 pp).
Largest losses: 二森林 -5.75 pp (contribution -0.47 pp), Kecleon -4.25 pp (contribution -0.31 pp), Worlds 2026 Hedrick Dragapult -5.63 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.95 per game. Swablu saw play 0.72 → 0.92. Sing left the foe Asleep 0.83 → 0.95. Turns Swablu was in play and could not pay 2.70 → 3.46. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 9.84%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.41%, empty 9.30% → 8.47%, decked 21.77% → 22.38%, foe_decked 36.48% → 35.34%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.41%, empty 9.30% → 8.47%, decked 21.77% → 22.38%, foe_decked 36.48% → 35.34%.

−Buddy-Buddy Poffin moves -2.12 pp against the list entering this step, -3.81 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -2.88 pp (-5.15 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.12 pp (-3.81 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +1.75 pp (contribution +0.14 pp), Carpet Set G (Clefairy / Ledian 60) +0.62 pp (contribution +0.03 pp).
Largest losses: Kecleon -6.13 pp (contribution -0.44 pp), Mega Starmie -4.87 pp (contribution -0.37 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.63 pp (contribution -0.36 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.88 per game. Swablu saw play 0.72 → 0.88. Sing left the foe Asleep 0.83 → 0.88. Turns Swablu was in play and could not pay 2.70 → 3.33. Darkness attached to Swablu 0.29 → 0.32, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.36%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 9.30% → 10.83%, foe_decked 36.48% → 34.64%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 9.30% → 10.83%, foe_decked 36.48% → 34.64%.

−Crushing Hammer moves -1.54 pp against the list entering this step, -2.76 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Crushing Hammer: Flip a coin. If heads, discard an Energy from 1 of your opponent's Pokémon.
Against the start the weighted rate moves -2.29 pp (-4.11 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.54 pp (-2.76 combined standard errors, gap SE 0.56%).
Largest gains: Doll +1.50 pp (contribution +0.11 pp), Set S Standard 60 (Floragato hunter) +1.12 pp (contribution +0.04 pp).
Largest losses: Kecleon -4.63 pp (contribution -0.33 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.63 pp (contribution -0.30 pp), Mega Starmie -2.50 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.94 per game. Swablu saw play 0.72 → 0.91. Sing left the foe Asleep 0.83 → 0.94. Turns Swablu was in play and could not pay 2.70 → 3.37. Darkness attached to Swablu 0.29 → 0.33, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.20%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.60%, decked 21.77% → 22.28%, foe_decked 36.48% → 35.13%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.60%, decked 21.77% → 22.28%, foe_decked 36.48% → 35.13%.

−Cursed Shovel moves -1.84 pp against the list entering this step, -3.32 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -2.60 pp (-4.66 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.84 pp (-3.32 combined standard errors, gap SE 0.56%).
Largest gains: Doll +2.00 pp (contribution +0.14 pp), Mill +0.63 pp (contribution +0.08 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.87 pp (contribution -0.47 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.38 pp (contribution -0.39 pp), Kecleon -4.50 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.93 per game. Swablu saw play 0.72 → 0.92. Sing left the foe Asleep 0.83 → 0.93. Turns Swablu was in play and could not pay 2.70 → 3.55. Darkness attached to Swablu 0.29 → 0.33, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.87%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.07%, empty 9.30% → 8.66%, foe_decked 36.48% → 34.52%, turn_prizes 18.53% → 19.97%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.07%, empty 9.30% → 8.66%, foe_decked 36.48% → 34.52%, turn_prizes 18.53% → 19.97%.

−Darkness Energy moves -0.87 pp against the list entering this step, -1.55 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves -1.62 pp (-2.88 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.87 pp (-1.55 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.37 pp (contribution +0.23 pp), Mill +0.88 pp (contribution +0.11 pp), Doll +0.62 pp (contribution +0.04 pp).
Largest losses: 二森林 -6.00 pp (contribution -0.49 pp), Kecleon -3.12 pp (contribution -0.23 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.50 pp (contribution -0.17 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.00 per game. Swablu saw play 0.72 → 0.84. Sing left the foe Asleep 0.83 → 0.00. Turns Swablu was in play and could not pay 2.70 → 4.46. Darkness attached to Swablu 0.29 → 0.00, to Sableye 0.19 → 0.05. Games where that Darkness Energy was prized 10.20% → 0.76%. Games whose list had no Darkness Energy 0.00% → 93.45%.
End reasons, weighted: prizes 6.30% → 7.20%, empty 9.30% → 8.69%, decked 21.77% → 22.53%, foe_decked 36.48% → 35.61%.
The sample does not show Sing firing more often, so that sentence does not explain the rate.

−Field Blower moves -0.82 pp against the list entering this step, -1.46 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves -1.57 pp (-2.80 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.82 pp (-1.46 combined standard errors, gap SE 0.56%).
Largest gains: Mill +0.75 pp (contribution +0.09 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.50 pp (contribution +0.08 pp), Carpet Set G (Clefairy / Ledian 60) +0.25 pp (contribution +0.01 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.00 pp (contribution -0.23 pp), Set D Standard 60 (Charm Ogerpon) -1.62 pp (contribution -0.16 pp), Mega Starmie -2.00 pp (contribution -0.15 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.96 per game. Swablu saw play 0.72 → 0.92. Sing left the foe Asleep 0.83 → 0.96. Turns Swablu was in play and could not pay 2.70 → 3.43. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 9.86%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 6.94%, empty 9.30% → 8.65%, foe_decked 36.48% → 35.58%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 6.94%, empty 9.30% → 8.65%, foe_decked 36.48% → 35.58%.

−Igglybuff moves -0.62 pp against the list entering this step, -1.11 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Igglybuff: Bouncy Circle [] : This attack does 30 damage for each of your Benched Pokémon that has a maximum HP of 30.
Against the start the weighted rate moves -1.37 pp (-2.45 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.62 pp (-1.11 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set G (Clefairy / Ledian 60) +5.37 pp (contribution +0.28 pp), Celebi Mill +2.25 pp (contribution +0.18 pp), Mill +0.50 pp (contribution +0.06 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.38 pp (contribution -0.27 pp), Set D Standard 60 (Charm Ogerpon) -2.50 pp (contribution -0.24 pp), 二森林 -2.75 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.93 per game. Swablu saw play 0.72 → 0.91. Sing left the foe Asleep 0.83 → 0.93. Turns Swablu was in play and could not pay 2.70 → 3.46. Darkness attached to Swablu 0.29 → 0.33, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.25%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: no bucket moved by 0.5 points or more.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: no end-reason bucket moved by 0.5 points.

−Level Ball moves -0.69 pp against the list entering this step, -1.23 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.45 pp (-2.57 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.69 pp (-1.23 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +2.00 pp (contribution +0.16 pp), Mill +1.25 pp (contribution +0.16 pp), Set S Standard 60 (Floragato hunter) +1.38 pp (contribution +0.05 pp).
Largest losses: Mega Starmie -3.25 pp (contribution -0.24 pp), Kecleon -3.12 pp (contribution -0.23 pp), Doll -2.12 pp (contribution -0.15 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.89 per game. Swablu saw play 0.72 → 0.88. Sing left the foe Asleep 0.83 → 0.89. Turns Swablu was in play and could not pay 2.70 → 3.22. Darkness attached to Swablu 0.29 → 0.32, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.20%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: foe_decked 36.48% → 35.77%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: foe_decked 36.48% → 35.77%.

−Life Dew moves -1.57 pp against the list entering this step, -2.82 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -2.33 pp (-4.16 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.57 pp (-2.82 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +1.25 pp (contribution +0.10 pp), Set S Standard 60 (Floragato hunter) +2.00 pp (contribution +0.08 pp), Mill +0.25 pp (contribution +0.03 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.50 pp (contribution -0.36 pp), Kecleon -3.75 pp (contribution -0.27 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.25 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.93 per game. Swablu saw play 0.72 → 0.91. Sing left the foe Asleep 0.83 → 0.93. Turns Swablu was in play and could not pay 2.70 → 3.42. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.16%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 9.07%, empty 9.30% → 8.21%, foe_decked 36.48% → 35.12%, turn_hp 7.18% → 6.47%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 9.07%, empty 9.30% → 8.21%, foe_decked 36.48% → 35.12%, turn_hp 7.18% → 6.47%.

−Lillie's Determination moves -2.60 pp against the list entering this step, -4.67 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -3.35 pp (-6.01 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.60 pp (-4.67 combined standard errors, gap SE 0.56%).
Largest gains: Mill +0.75 pp (contribution +0.09 pp), Doll +0.62 pp (contribution +0.04 pp), Set S Standard 60 (Floragato hunter) +1.00 pp (contribution +0.04 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -5.88 pp (contribution -0.56 pp), Kecleon -7.75 pp (contribution -0.56 pp), Mega Starmie -5.87 pp (contribution -0.44 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.86 per game. Swablu saw play 0.72 → 0.90. Sing left the foe Asleep 0.83 → 0.85. Turns Swablu was in play and could not pay 2.70 → 3.47. Darkness attached to Swablu 0.29 → 0.30, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.43%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.33%, empty 9.30% → 10.46%, foe_decked 36.48% → 34.09%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.33%, empty 9.30% → 10.46%, foe_decked 36.48% → 34.09%.

−Lillie's Poké Doll moves -1.37 pp against the list entering this step, -2.45 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -2.13 pp (-3.79 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.37 pp (-2.45 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.00 pp (contribution +0.12 pp), Doll +0.88 pp (contribution +0.06 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.50 pp (contribution -0.30 pp), Set D Standard 60 (Charm Ogerpon) -2.62 pp (contribution -0.25 pp), Celebi Mill -3.00 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.95 per game. Swablu saw play 0.72 → 0.91. Sing left the foe Asleep 0.83 → 0.95. Turns Swablu was in play and could not pay 2.70 → 3.31. Darkness attached to Swablu 0.29 → 0.33, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.95%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.96%, decked 21.77% → 22.50%, foe_decked 36.48% → 35.15%, turn_prizes 18.53% → 17.73%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.96%, decked 21.77% → 22.50%, foe_decked 36.48% → 35.15%, turn_prizes 18.53% → 17.73%.

−Manaphy moves -2.76 pp against the list entering this step, -4.95 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -3.51 pp (-6.29 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.76 pp (-4.95 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.62 pp (contribution +0.25 pp), Mill +0.75 pp (contribution +0.09 pp).
Largest losses: Mega Starmie -17.12 pp (contribution -1.28 pp), 二森林 -7.12 pp (contribution -0.58 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.88 pp (contribution -0.38 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.96 per game. Swablu saw play 0.72 → 0.92. Sing left the foe Asleep 0.83 → 0.96. Turns Swablu was in play and could not pay 2.70 → 3.06. Darkness attached to Swablu 0.29 → 0.33, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 9.79%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 6.97%, empty 9.30% → 10.14%, decked 21.77% → 22.73%, foe_decked 36.48% → 34.27%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 6.97%, empty 9.30% → 10.14%, decked 21.77% → 22.73%, foe_decked 36.48% → 34.27%.

−Mime Jr. moves -2.11 pp against the list entering this step, -3.75 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Mime Jr.: Mimed Games [] : Your opponent chooses an attack from 1 of their Pokémon in play. Use the chosen attack as this attack.
Against the start the weighted rate moves -2.87 pp (-5.07 combined standard errors, gap SE 0.57%). Against the previous count it moves -2.11 pp (-3.75 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.63 pp (contribution +0.33 pp), Set D Standard 60 (Charm Ogerpon) +2.62 pp (contribution +0.25 pp).
Largest losses: Kecleon -8.75 pp (contribution -0.63 pp), Set M Standard 60 (Mew ex / Spiky Energy) -9.63 pp (contribution -0.53 pp), 二森林 -4.00 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.94 per game. Swablu saw play 0.72 → 0.94. Sing left the foe Asleep 0.83 → 0.94. Turns Swablu was in play and could not pay 2.70 → 3.92. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 9.94%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 6.91%, empty 9.30% → 9.84%, foe_decked 36.48% → 34.08%, turn_hp 7.18% → 8.15%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 6.91%, empty 9.30% → 9.84%, foe_decked 36.48% → 34.08%, turn_hp 7.18% → 8.15%.

−Nincada moves -0.85 pp against the list entering this step, -1.51 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Nincada: Fury Swipes [Colorless] 10: Flip 3 coins. This attack does 10 damage for each heads.
Against the start the weighted rate moves -1.60 pp (-2.84 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.85 pp (-1.51 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +1.75 pp (contribution +0.17 pp), Carpet Set G (Clefairy / Ledian 60) +2.62 pp (contribution +0.14 pp), Mill +0.88 pp (contribution +0.11 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.25 pp (contribution -0.34 pp), 二森林 -4.00 pp (contribution -0.33 pp), Kecleon -3.12 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.96 per game. Swablu saw play 0.72 → 0.92. Sing left the foe Asleep 0.83 → 0.96. Turns Swablu was in play and could not pay 2.70 → 3.44. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.25%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.22%, empty 9.30% → 8.30%, decked 21.77% → 22.45%, foe_decked 36.48% → 35.72%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.22%, empty 9.30% → 8.30%, decked 21.77% → 22.45%, foe_decked 36.48% → 35.72%.

−Puzzle of Time moves -2.27 pp against the list entering this step, -4.10 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -3.03 pp (-5.44 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.27 pp (-4.10 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +0.62 pp (contribution +0.05 pp), Carpet Set G (Clefairy / Ledian 60) +0.50 pp (contribution +0.03 pp).
Largest losses: Kecleon -5.88 pp (contribution -0.42 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.62 pp (contribution -0.42 pp), 二森林 -4.87 pp (contribution -0.40 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.90 per game. Swablu saw play 0.72 → 0.91. Sing left the foe Asleep 0.83 → 0.90. Turns Swablu was in play and could not pay 2.70 → 3.53. Darkness attached to Swablu 0.29 → 0.33, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 9.66%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.34%, foe_decked 36.48% → 34.20%, turn_prizes 18.53% → 19.41%, turn_hp 7.18% → 7.79%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.34%, foe_decked 36.48% → 34.20%, turn_prizes 18.53% → 19.41%, turn_hp 7.18% → 7.79%.

−Robo Substitute Team Flare Gear moves -1.77 pp against the list entering this step, -3.17 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -2.52 pp (-4.51 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.77 pp (-3.17 combined standard errors, gap SE 0.56%).
Largest gains: Doll +1.50 pp (contribution +0.11 pp).
Largest losses: Kecleon -6.13 pp (contribution -0.44 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.50 pp (contribution -0.30 pp), Mega Starmie -3.00 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.95 per game. Swablu saw play 0.72 → 0.92. Sing left the foe Asleep 0.83 → 0.95. Turns Swablu was in play and could not pay 2.70 → 3.31. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.17. Games where that Darkness Energy was prized 10.20% → 9.90%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.80%, foe_decked 36.48% → 34.61%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.80%, foe_decked 36.48% → 34.61%.

−Sableye moves -0.93 pp against the list entering this step, -1.65 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Sableye: Junk Hunt [Darkness] : Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -1.68 pp (-2.99 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.93 pp (-1.65 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +4.25 pp (contribution +0.34 pp), Mill +2.25 pp (contribution +0.28 pp), Carpet Set G (Clefairy / Ledian 60) +0.37 pp (contribution +0.02 pp).
Largest losses: 二森林 -7.50 pp (contribution -0.62 pp), Kecleon -3.50 pp (contribution -0.25 pp), Set D Standard 60 (Charm Ogerpon) -1.62 pp (contribution -0.16 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 1.00 per game. Swablu saw play 0.72 → 0.93. Sing left the foe Asleep 0.83 → 1.00. Turns Swablu was in play and could not pay 2.70 → 3.34. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.13. Games where that Darkness Energy was prized 10.20% → 10.50%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 9.30% → 10.62%, foe_decked 36.48% → 35.82%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 9.30% → 10.62%, foe_decked 36.48% → 35.82%.

−Snorlax Doll moves -0.93 pp against the list entering this step, -1.65 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.68 pp (-2.98 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.93 pp (-1.65 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.88 pp (contribution +0.27 pp), Mill +1.50 pp (contribution +0.19 pp), Set S Standard 60 (Floragato hunter) +2.12 pp (contribution +0.08 pp).
Largest losses: Kecleon -4.25 pp (contribution -0.31 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.38 pp (contribution -0.27 pp), Doll -3.75 pp (contribution -0.27 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.97 per game. Swablu saw play 0.72 → 0.92. Sing left the foe Asleep 0.83 → 0.97. Turns Swablu was in play and could not pay 2.70 → 3.37. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 9.75%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 6.95%, foe_decked 36.48% → 35.88%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 6.95%, foe_decked 36.48% → 35.88%.

−Switch moves -1.45 pp against the list entering this step, -2.59 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves -2.20 pp (-3.93 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.45 pp (-2.59 combined standard errors, gap SE 0.56%).
Largest gains: Mill +0.88 pp (contribution +0.11 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.25 pp (contribution +0.07 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.62 pp (contribution -0.42 pp), Kecleon -5.13 pp (contribution -0.37 pp), Worlds 2026 Hedrick Dragapult -6.38 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.88 per game. Swablu saw play 0.72 → 0.91. Sing left the foe Asleep 0.83 → 0.88. Turns Swablu was in play and could not pay 2.70 → 3.70. Darkness attached to Swablu 0.29 → 0.33, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.54%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.21%, empty 9.30% → 8.54%, foe_decked 36.48% → 35.15%, turn_prizes 18.53% → 19.31%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.21%, empty 9.30% → 8.54%, foe_decked 36.48% → 35.15%, turn_prizes 18.53% → 19.31%.

−Team Rocket's Handiwork moves -3.21 pp against the list entering this step, -5.81 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -3.96 pp (-7.15 combined standard errors, gap SE 0.55%). Against the previous count it moves -3.21 pp (-5.81 combined standard errors, gap SE 0.55%).
Largest gains: Mill +0.63 pp (contribution +0.08 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.12 pp (contribution +0.01 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -6.62 pp (contribution -0.63 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.75 pp (contribution -0.55 pp), Worlds 2026 Hedrick Dragapult -8.25 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.96 per game. Swablu saw play 0.72 → 0.91. Sing left the foe Asleep 0.83 → 0.96. Turns Swablu was in play and could not pay 2.70 → 3.46. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.10%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.37%, empty 9.30% → 8.30%, foe_decked 36.48% → 33.30%, turn_prizes 18.53% → 20.53%, turn_hp 7.18% → 7.80%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.37%, empty 9.30% → 8.30%, foe_decked 36.48% → 33.30%, turn_prizes 18.53% → 20.53%, turn_hp 7.18% → 7.80%.

−Team Rocket's Petrel moves -0.74 pp against the list entering this step, -1.33 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.50 pp (-2.66 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.74 pp (-1.33 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +2.88 pp (contribution +0.23 pp), Mill +1.25 pp (contribution +0.16 pp), Doll +1.50 pp (contribution +0.11 pp).
Largest losses: Kecleon -3.63 pp (contribution -0.26 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.00 pp (contribution -0.23 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.88 pp (contribution -0.21 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.99 per game. Swablu saw play 0.72 → 0.93. Sing left the foe Asleep 0.83 → 0.99. Turns Swablu was in play and could not pay 2.70 → 3.43. Darkness attached to Swablu 0.29 → 0.34, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.32%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.70%, empty 9.30% → 8.50%, foe_decked 36.48% → 35.63%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.70%, empty 9.30% → 8.50%, foe_decked 36.48% → 35.63%.

−VS Seeker moves -2.34 pp against the list entering this step, -4.21 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -3.09 pp (-5.55 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.34 pp (-4.21 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +0.25 pp (contribution +0.02 pp).
Largest losses: 二森林 -6.62 pp (contribution -0.54 pp), Set D Standard 60 (Charm Ogerpon) -3.88 pp (contribution -0.37 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.63 pp (contribution -0.30 pp).
The unweighted mean keeps the same cut.
Sing 0.83 → 0.90 per game. Swablu saw play 0.72 → 0.92. Sing left the foe Asleep 0.83 → 0.90. Turns Swablu was in play and could not pay 2.70 → 3.54. Darkness attached to Swablu 0.29 → 0.33, to Sableye 0.19 → 0.16. Games where that Darkness Energy was prized 10.20% → 10.66%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.30% → 7.53%, empty 9.30% → 8.20%, decked 21.77% → 22.43%, foe_decked 36.48% → 34.07%, turn_prizes 18.53% → 19.88%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.30% → 7.53%, empty 9.30% → 8.20%, decked 21.77% → 22.43%, foe_decked 36.48% → 34.07%, turn_prizes 18.53% → 19.88%.

## Step 3

List entering this step: weighted 40.12% ± 0.40%. Each row replaces one copy of that card with Swablu.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sing | Unpaid | On Swablu | Prized |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nincada | 1 | 39.60% | 0.40% | 56.85% | Mill 4.75% | -0.52 pp | 0.96 | 4.13 | 0.34 | 10.31% |
| Rescue Carrier | 2 | 39.55% | 0.40% | 56.51% | Mill 5.38% | -0.57 pp | 0.98 | 4.20 | 0.35 | 10.12% |
| Field Blower | 1 | 39.52% | 0.40% | 56.83% | Mill 4.62% | -0.60 pp | 0.96 | 4.21 | 0.35 | 10.64% |
| Darkness Energy | 1 | 39.49% | 0.40% | 56.65% | Mill 3.12% | -0.63 pp | 0.00 | 5.42 | 0.00 | 0.76% |
| Shedinja | 1 | 39.44% | 0.40% | 56.56% | Mill 3.38% | -0.69 pp | 0.95 | 4.21 | 0.35 | 9.86% |
| Slumbering Forest | 2 | 39.43% | 0.40% | 56.61% | Mill 4.75% | -0.69 pp | 1.01 | 4.21 | 0.35 | 9.94% |
| Crushing Hammer | 2 | 39.33% | 0.40% | 56.38% | Mill 5.12% | -0.79 pp | 0.94 | 4.17 | 0.35 | 10.23% |
| Battle Cage | 3 | 39.25% | 0.39% | 56.44% | Mill 3.25% | -0.87 pp | 0.97 | 4.26 | 0.35 | 10.58% |
| Manaphy | 1 | 39.20% | 0.40% | 56.52% | Mill 5.25% | -0.92 pp | 0.95 | 3.75 | 0.34 | 10.36% |
| Snorlax Doll | 2 | 39.15% | 0.40% | 56.36% | Mill 4.62% | -0.98 pp | 0.99 | 4.18 | 0.36 | 10.09% |
| Arven | 1 | 39.05% | 0.40% | 56.07% | Mill 6.00% | -1.08 pp | 0.98 | 4.18 | 0.35 | 9.88% |
| Switch | 1 | 38.98% | 0.40% | 56.06% | Mill 5.00% | -1.14 pp | 0.92 | 4.44 | 0.36 | 10.12% |
| Lillie's Poké Doll | 4 | 38.91% | 0.40% | 56.11% | Mill 4.75% | -1.21 pp | 1.00 | 4.03 | 0.35 | 10.28% |
| Team Rocket's Petrel | 1 | 38.83% | 0.40% | 56.02% | Mill 5.00% | -1.29 pp | 1.00 | 4.08 | 0.35 | 10.73% |
| Sableye | 2 | 38.75% | 0.40% | 55.90% | Mill 5.50% | -1.37 pp | 0.99 | 4.06 | 0.35 | 10.35% |
| Igglybuff | 3 | 38.70% | 0.40% | 56.05% | Mill 5.00% | -1.42 pp | 0.97 | 4.11 | 0.36 | 9.92% |
| Level Ball | 2 | 38.70% | 0.40% | 56.02% | Mill 4.38% | -1.43 pp | 0.95 | 4.07 | 0.35 | 10.00% |
| Cursed Shovel | 3 | 38.41% | 0.39% | 55.81% | Mill 4.75% | -1.71 pp | 0.98 | 4.25 | 0.35 | 10.21% |
| Buddy-Buddy Poffin | 2 | 38.30% | 0.39% | 55.51% | Mill 4.12% | -1.83 pp | 0.92 | 4.15 | 0.34 | 10.28% |
| Robo Substitute Team Flare Gear | 4 | 38.22% | 0.39% | 55.57% | Mill 3.62% | -1.90 pp | 0.99 | 4.05 | 0.35 | 10.21% |
| Puzzle of Time | 4 | 37.82% | 0.39% | 55.05% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 3.75% | -2.30 pp | 0.97 | 4.26 | 0.35 | 10.73% |
| Lillie's Determination | 4 | 37.76% | 0.39% | 55.17% | Mill 3.88% | -2.37 pp | 0.91 | 4.19 | 0.33 | 10.08% |
| Mime Jr. | 2 | 37.50% | 0.40% | 54.58% | Mill 4.75% | -2.62 pp | 0.96 | 4.91 | 0.35 | 9.67% |
| VS Seeker | 4 | 37.44% | 0.39% | 55.22% | Mill 3.88% | -2.68 pp | 0.95 | 4.30 | 0.34 | 10.45% |
| Life Dew | 1 | 37.40% | 0.39% | 54.97% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 4.25% | -2.72 pp | 0.95 | 4.18 | 0.34 | 10.41% |
| Team Rocket's Handiwork | 4 | 35.58% | 0.38% | 53.49% | Mill 3.38% | -4.54 pp | 1.02 | 4.23 | 0.36 | 10.09% |

Kept −Nincada for Swablu at 39.60% (-0.52 pp against the previous count, -0.93 combined standard errors).

Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Nincada: Fury Swipes [Colorless] 10: Flip 3 coins. This attack does 10 damage for each heads.
Against the start the weighted rate moves -0.18 pp (-0.32 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.52 pp (-0.93 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.12 pp (contribution +0.20 pp), Celebi Mill +1.62 pp (contribution +0.13 pp), Doll +1.75 pp (contribution +0.12 pp).
Largest losses: 二森林 -4.38 pp (contribution -0.36 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.50 pp (contribution -0.29 pp), Mega Starmie -2.25 pp (contribution -0.17 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.96 per game. Swablu saw play 0.93 → 1.04. Sing left the foe Asleep 0.91 → 0.96. Turns Swablu was in play and could not pay 3.91 → 4.13. Darkness attached to Swablu 0.33 → 0.34, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.31%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 7.85%, empty 9.92% → 8.70%, turn_prizes 17.38% → 18.05%.
Sing fired more often, and the weighted rate did not move by a combined standard error.

−Arven moves -1.08 pp against the list entering this step, -1.91 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.74 pp (-1.31 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.08 pp (-1.91 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +5.38 pp (contribution +0.43 pp), Doll +2.62 pp (contribution +0.19 pp), Mill +0.62 pp (contribution +0.08 pp).
Largest losses: Kecleon -5.63 pp (contribution -0.41 pp), Mega Starmie -4.00 pp (contribution -0.30 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.63 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.98 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 0.98. Turns Swablu was in play and could not pay 3.91 → 4.18. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 9.88%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 7.90%, decked 21.40% → 20.43%, foe_decked 37.55% → 36.37%, turn_hp 6.59% → 7.15%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 7.90%, decked 21.40% → 20.43%, foe_decked 37.55% → 36.37%, turn_hp 6.59% → 7.15%.

−Battle Cage moves -0.87 pp against the list entering this step, -1.55 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Battle Cage: Prevent all damage counters from being placed on Benched Pokémon (both yours and your opponent's) by effects of attacks and Abilities from the opponent's Pokémon. (Damage from attacks is still taken.)
Against the start the weighted rate moves -0.53 pp (-0.95 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.87 pp (-1.55 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +3.00 pp (contribution +0.24 pp), Set D Standard 60 (Charm Ogerpon) +1.75 pp (contribution +0.17 pp), Mega Starmie +1.00 pp (contribution +0.07 pp).
Largest losses: 二森林 -5.13 pp (contribution -0.42 pp), Worlds 2026 Hedrick Dragapult -7.00 pp (contribution -0.27 pp), Mill -2.12 pp (contribution -0.27 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.97 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 0.97. Turns Swablu was in play and could not pay 3.91 → 4.26. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.16. Games where that Darkness Energy was prized 10.48% → 10.58%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 7.47%, empty 9.92% → 8.77%, foe_decked 37.55% → 36.82%, turn_prizes 17.38% → 18.11%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 7.47%, empty 9.92% → 8.77%, foe_decked 37.55% → 36.82%, turn_prizes 17.38% → 18.11%.

−Buddy-Buddy Poffin moves -1.83 pp against the list entering this step, -3.26 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -1.49 pp (-2.65 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.83 pp (-3.26 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +2.25 pp (contribution +0.21 pp), Celebi Mill +1.37 pp (contribution +0.11 pp), Doll +1.12 pp (contribution +0.08 pp).
Largest losses: Kecleon -6.13 pp (contribution -0.44 pp), 二森林 -4.13 pp (contribution -0.34 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.00 pp (contribution -0.33 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.92 per game. Swablu saw play 0.93 → 1.00. Sing left the foe Asleep 0.91 → 0.92. Turns Swablu was in play and could not pay 3.91 → 4.15. Darkness attached to Swablu 0.33 → 0.34, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.28%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 9.92% → 11.23%, foe_decked 37.55% → 35.85%, turn_hp 6.59% → 7.11%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 9.92% → 11.23%, foe_decked 37.55% → 35.85%, turn_hp 6.59% → 7.11%.

−Crushing Hammer moves -0.79 pp against the list entering this step, -1.40 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Crushing Hammer: Flip a coin. If heads, discard an Energy from 1 of your opponent's Pokémon.
Against the start the weighted rate moves -0.45 pp (-0.80 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.79 pp (-1.40 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +3.88 pp (contribution +0.31 pp), Carpet Set G (Clefairy / Ledian 60) +0.75 pp (contribution +0.04 pp), Set M Standard 60 (Mew ex / Spiky Energy) +0.38 pp (contribution +0.02 pp).
Largest losses: Mega Starmie -3.00 pp (contribution -0.22 pp), Worlds 2026 Hedrick Dragapult -4.13 pp (contribution -0.16 pp), Kecleon -2.00 pp (contribution -0.14 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.94 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 0.94. Turns Swablu was in play and could not pay 3.91 → 4.17. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.23%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 7.56%, foe_decked 37.55% → 36.70%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 7.56%, foe_decked 37.55% → 36.70%.

−Cursed Shovel moves -1.71 pp against the list entering this step, -3.07 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -1.37 pp (-2.46 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.71 pp (-3.07 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +4.75 pp (contribution +0.38 pp), Doll +1.00 pp (contribution +0.07 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.87 pp (contribution -0.45 pp), Mega Starmie -5.38 pp (contribution -0.40 pp), 二森林 -3.75 pp (contribution -0.31 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.98 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 0.98. Turns Swablu was in play and could not pay 3.91 → 4.25. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.16. Games where that Darkness Energy was prized 10.48% → 10.21%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 8.20%, empty 9.92% → 9.03%, foe_decked 37.55% → 35.60%, turn_prizes 17.38% → 18.63%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 8.20%, empty 9.92% → 9.03%, foe_decked 37.55% → 35.60%, turn_prizes 17.38% → 18.63%.

−Darkness Energy moves -0.63 pp against the list entering this step, -1.12 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Darkness Energy: Basic Darkness Energy.
Against the start the weighted rate moves -0.29 pp (-0.51 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.63 pp (-1.12 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +5.87 pp (contribution +0.56 pp), Celebi Mill +5.13 pp (contribution +0.41 pp), Carpet Set G (Clefairy / Ledian 60) +0.87 pp (contribution +0.05 pp).
Largest losses: 二森林 -8.25 pp (contribution -0.68 pp), Mill -2.25 pp (contribution -0.28 pp), Doll -2.12 pp (contribution -0.15 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.00 per game. Swablu saw play 0.93 → 0.93. Sing left the foe Asleep 0.91 → 0.00. Turns Swablu was in play and could not pay 3.91 → 5.42. Darkness attached to Swablu 0.33 → 0.00, to Sableye 0.16 → 0.05. Games where that Darkness Energy was prized 10.48% → 0.76%. Games whose list had no Darkness Energy 0.00% → 93.45%.
End reasons, weighted: prizes 6.82% → 7.39%, decked 21.40% → 22.13%, foe_decked 37.55% → 36.99%.
The sample does not show Sing firing more often, so that sentence does not explain the rate.

−Field Blower moves -0.60 pp against the list entering this step, -1.07 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Field Blower: You may discard up to 2 Pokémon Tool cards or Stadium cards from play, or 1 of each.
Against the start the weighted rate moves -0.26 pp (-0.46 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.60 pp (-1.07 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set G (Clefairy / Ledian 60) +2.87 pp (contribution +0.15 pp), Unlimited 60 (Ambipom Hand Fling) +1.87 pp (contribution +0.07 pp), Celebi Mill +0.50 pp (contribution +0.04 pp).
Largest losses: 二森林 -4.13 pp (contribution -0.34 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.75 pp (contribution -0.21 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.37 pp (contribution -0.16 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.96 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 0.96. Turns Swablu was in play and could not pay 3.91 → 4.21. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.64%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 7.59%, empty 9.92% → 9.20%, foe_decked 37.55% → 36.95%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 7.59%, empty 9.92% → 9.20%, foe_decked 37.55% → 36.95%.

−Igglybuff moves -1.42 pp against the list entering this step, -2.53 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Igglybuff: Bouncy Circle [] : This attack does 30 damage for each of your Benched Pokémon that has a maximum HP of 30.
Against the start the weighted rate moves -1.08 pp (-1.92 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.42 pp (-2.53 combined standard errors, gap SE 0.56%).
Largest gains: Unlimited 60 (Ambipom Hand Fling) +0.75 pp (contribution +0.03 pp).
Largest losses: 二森林 -5.63 pp (contribution -0.46 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.00 pp (contribution -0.23 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.13 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.97 per game. Swablu saw play 0.93 → 1.03. Sing left the foe Asleep 0.91 → 0.97. Turns Swablu was in play and could not pay 3.91 → 4.11. Darkness attached to Swablu 0.33 → 0.36, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 9.92%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 9.92% → 11.14%, decked 21.40% → 21.90%, foe_decked 37.55% → 36.33%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 9.92% → 11.14%, decked 21.40% → 21.90%, foe_decked 37.55% → 36.33%.

−Level Ball moves -1.43 pp against the list entering this step, -2.54 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.09 pp (-1.93 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.43 pp (-2.54 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +2.25 pp (contribution +0.18 pp), Unlimited 60 (Ambipom Hand Fling) +0.25 pp (contribution +0.01 pp).
Largest losses: 二森林 -5.25 pp (contribution -0.43 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.63 pp (contribution -0.31 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.62 pp (contribution -0.19 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.95 per game. Swablu saw play 0.93 → 0.99. Sing left the foe Asleep 0.91 → 0.95. Turns Swablu was in play and could not pay 3.91 → 4.07. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.16. Games where that Darkness Energy was prized 10.48% → 10.00%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 9.92% → 10.42%, foe_decked 37.55% → 36.32%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 9.92% → 10.42%, foe_decked 37.55% → 36.32%.

−Life Dew moves -2.72 pp against the list entering this step, -4.89 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -2.38 pp (-4.28 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.72 pp (-4.89 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +2.12 pp (contribution +0.17 pp), Doll +0.25 pp (contribution +0.02 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.50 pp (contribution -0.52 pp), 二森林 -5.63 pp (contribution -0.46 pp), Mega Starmie -5.38 pp (contribution -0.40 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.95 per game. Swablu saw play 0.93 → 1.01. Sing left the foe Asleep 0.91 → 0.95. Turns Swablu was in play and could not pay 3.91 → 4.18. Darkness attached to Swablu 0.33 → 0.34, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.41%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 9.78%, empty 9.92% → 8.72%, foe_decked 37.55% → 34.99%, turn_prizes 17.38% → 18.16%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 9.78%, empty 9.92% → 8.72%, foe_decked 37.55% → 34.99%, turn_prizes 17.38% → 18.16%.

−Lillie's Determination moves -2.37 pp against the list entering this step, -4.25 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -2.03 pp (-3.64 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.37 pp (-4.25 combined standard errors, gap SE 0.56%).
Largest gains: Doll +4.75 pp (contribution +0.34 pp), Celebi Mill +0.75 pp (contribution +0.06 pp).
Largest losses: Mega Starmie -7.87 pp (contribution -0.59 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -4.12 pp (contribution -0.48 pp), Kecleon -5.88 pp (contribution -0.42 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.91 per game. Swablu saw play 0.93 → 1.01. Sing left the foe Asleep 0.91 → 0.91. Turns Swablu was in play and could not pay 3.91 → 4.19. Darkness attached to Swablu 0.33 → 0.33, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.08%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 8.28%, empty 9.92% → 10.84%, foe_decked 37.55% → 35.10%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 8.28%, empty 9.92% → 10.84%, foe_decked 37.55% → 35.10%.

−Lillie's Poké Doll moves -1.21 pp against the list entering this step, -2.15 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.87 pp (-1.55 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.21 pp (-2.15 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +2.88 pp (contribution +0.23 pp), Doll +2.25 pp (contribution +0.16 pp), Unlimited 60 (Ambipom Hand Fling) +2.12 pp (contribution +0.08 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.50 pp (contribution -0.36 pp), Mega Starmie -3.25 pp (contribution -0.24 pp), 二森林 -2.75 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 1.00 per game. Swablu saw play 0.93 → 1.03. Sing left the foe Asleep 0.91 → 1.00. Turns Swablu was in play and could not pay 3.91 → 4.03. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.28%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 8.56%, foe_decked 37.55% → 36.15%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 8.56%, foe_decked 37.55% → 36.15%.

−Manaphy moves -0.92 pp against the list entering this step, -1.65 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -0.58 pp (-1.04 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.92 pp (-1.65 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +4.00 pp (contribution +0.32 pp), Set D Standard 60 (Charm Ogerpon) +2.25 pp (contribution +0.21 pp), Kecleon +1.87 pp (contribution +0.14 pp).
Largest losses: Mega Starmie -19.00 pp (contribution -1.42 pp), 二森林 -2.37 pp (contribution -0.19 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.75 pp (contribution -0.10 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.95 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 0.95. Turns Swablu was in play and could not pay 3.91 → 3.75. Darkness attached to Swablu 0.33 → 0.34, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.36%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 9.92% → 10.90%, foe_decked 37.55% → 37.00%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 9.92% → 10.90%, foe_decked 37.55% → 37.00%.

−Mime Jr. moves -2.62 pp against the list entering this step, -4.66 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Mime Jr.: Mimed Games [] : Your opponent chooses an attack from 1 of their Pokémon in play. Use the chosen attack as this attack.
Against the start the weighted rate moves -2.28 pp (-4.06 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.62 pp (-4.66 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.63 pp (contribution +0.35 pp), Celebi Mill +3.63 pp (contribution +0.29 pp).
Largest losses: Kecleon -8.00 pp (contribution -0.58 pp), Set M Standard 60 (Mew ex / Spiky Energy) -10.38 pp (contribution -0.57 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.87 pp (contribution -0.45 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.96 per game. Swablu saw play 0.93 → 1.06. Sing left the foe Asleep 0.91 → 0.96. Turns Swablu was in play and could not pay 3.91 → 4.91. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 9.67%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 7.58%, empty 9.92% → 10.97%, foe_decked 37.55% → 34.52%, turn_hp 6.59% → 7.52%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 7.58%, empty 9.92% → 10.97%, foe_decked 37.55% → 34.52%, turn_hp 6.59% → 7.52%.

−Puzzle of Time moves -2.30 pp against the list entering this step, -4.11 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -1.96 pp (-3.50 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.30 pp (-4.11 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.38 pp (contribution +0.32 pp), Celebi Mill +1.12 pp (contribution +0.09 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -5.00 pp (contribution -0.58 pp), Mega Starmie -5.75 pp (contribution -0.43 pp), Doll -5.25 pp (contribution -0.37 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.97 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 0.97. Turns Swablu was in play and could not pay 3.91 → 4.26. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.73%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 7.88%, empty 9.92% → 9.21%, foe_decked 37.55% → 35.36%, turn_prizes 17.38% → 18.56%, turn_hp 6.59% → 7.16%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 7.88%, empty 9.92% → 9.21%, foe_decked 37.55% → 35.36%, turn_prizes 17.38% → 18.56%, turn_hp 6.59% → 7.16%.

−Rescue Carrier moves -0.57 pp against the list entering this step, -1.01 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -0.23 pp (-0.41 combined standard errors, gap SE 0.57%). Against the previous count it moves -0.57 pp (-1.01 combined standard errors, gap SE 0.57%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +4.38 pp (contribution +0.42 pp), Carpet Set G (Clefairy / Ledian 60) +2.00 pp (contribution +0.10 pp), Celebi Mill +1.25 pp (contribution +0.10 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.13 pp (contribution -0.34 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.25 pp (contribution -0.26 pp), 二森林 -2.25 pp (contribution -0.18 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.98 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 0.98. Turns Swablu was in play and could not pay 3.91 → 4.20. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.12%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 6.21%, foe_decked 37.55% → 36.89%, turn_prizes 17.38% → 17.99%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 6.21%, foe_decked 37.55% → 36.89%, turn_prizes 17.38% → 17.99%.

−Robo Substitute Team Flare Gear moves -1.90 pp against the list entering this step, -3.41 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.56 pp (-2.80 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.90 pp (-3.41 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +1.50 pp (contribution +0.12 pp), Doll +0.75 pp (contribution +0.05 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.25 pp (contribution -0.38 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.87 pp (contribution -0.32 pp), 二森林 -3.88 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.99 per game. Swablu saw play 0.93 → 1.03. Sing left the foe Asleep 0.91 → 0.99. Turns Swablu was in play and could not pay 3.91 → 4.05. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.21%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 8.78%, foe_decked 37.55% → 35.50%, turn_prizes 17.38% → 16.55%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 8.78%, foe_decked 37.55% → 35.50%, turn_prizes 17.38% → 16.55%.

−Sableye moves -1.37 pp against the list entering this step, -2.43 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Sableye: Junk Hunt [Darkness] : Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -1.03 pp (-1.83 combined standard errors, gap SE 0.57%). Against the previous count it moves -1.37 pp (-2.43 combined standard errors, gap SE 0.57%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +0.87 pp (contribution +0.08 pp), Celebi Mill +0.38 pp (contribution +0.03 pp), Mill +0.13 pp (contribution +0.02 pp).
Largest losses: 二森林 -5.25 pp (contribution -0.43 pp), Set M Standard 60 (Mew ex / Spiky Energy) -6.75 pp (contribution -0.37 pp), Mega Starmie -2.62 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.99 per game. Swablu saw play 0.93 → 1.03. Sing left the foe Asleep 0.91 → 0.99. Turns Swablu was in play and could not pay 3.91 → 4.06. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.12. Games where that Darkness Energy was prized 10.48% → 10.35%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 9.92% → 11.50%, foe_decked 37.55% → 36.53%, turn_prizes 17.38% → 16.86%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 9.92% → 11.50%, foe_decked 37.55% → 36.53%, turn_prizes 17.38% → 16.86%.

−Shedinja moves -0.69 pp against the list entering this step, -1.22 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless] : Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves -0.35 pp (-0.62 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.69 pp (-1.22 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +4.38 pp (contribution +0.35 pp), Doll +3.12 pp (contribution +0.22 pp), Set D Standard 60 (Charm Ogerpon) +2.12 pp (contribution +0.20 pp).
Largest losses: 二森林 -7.00 pp (contribution -0.57 pp), Mill -2.00 pp (contribution -0.25 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -1.87 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.95 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 0.95. Turns Swablu was in play and could not pay 3.91 → 4.21. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 9.86%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 8.08%, empty 9.92% → 8.37%, foe_decked 37.55% → 36.77%, turn_prizes 17.38% → 18.33%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 8.08%, empty 9.92% → 8.37%, foe_decked 37.55% → 36.77%, turn_prizes 17.38% → 18.33%.

−Slumbering Forest moves -0.69 pp against the list entering this step, -1.23 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Slumbering Forest: If a Pokémon is Asleep, its owner flips 2 coins instead of 1 for that Special Condition between turns. If either of them is tails, that Pokémon is still Asleep.
Against the start the weighted rate moves -0.35 pp (-0.62 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.69 pp (-1.23 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +5.13 pp (contribution +0.41 pp), Set D Standard 60 (Charm Ogerpon) +1.12 pp (contribution +0.11 pp), Worlds 2026 Hedrick Dragapult +1.62 pp (contribution +0.06 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.50 pp (contribution -0.29 pp), Kecleon -3.25 pp (contribution -0.23 pp), Carpet Set G (Clefairy / Ledian 60) -4.13 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 1.01 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 1.01. Turns Swablu was in play and could not pay 3.91 → 4.21. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 9.94%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 8.39%, empty 9.92% → 9.03%, foe_decked 37.55% → 36.91%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 8.39%, empty 9.92% → 9.03%, foe_decked 37.55% → 36.91%.

−Snorlax Doll moves -0.98 pp against the list entering this step, -1.73 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Snorlax Doll: If this card is in your hand when you are setting up to play, you may put it face down in the Active Spot or on your Bench as if it were a 120-HP Basic Colorless Pokémon. (You can do this only when you are setting up to play.) At any time during your turn, you may discard this card from play. This card can't be affected by any Special Conditions and can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -0.64 pp (-1.13 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.98 pp (-1.73 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +1.87 pp (contribution +0.15 pp), Set D Standard 60 (Charm Ogerpon) +1.12 pp (contribution +0.11 pp).
Largest losses: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.62 pp (contribution -0.30 pp), 二森林 -3.12 pp (contribution -0.26 pp), Set M Standard 60 (Mew ex / Spiky Energy) -3.25 pp (contribution -0.18 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.99 per game. Swablu saw play 0.93 → 1.03. Sing left the foe Asleep 0.91 → 0.99. Turns Swablu was in play and could not pay 3.91 → 4.18. Darkness attached to Swablu 0.33 → 0.36, to Sableye 0.16 → 0.16. Games where that Darkness Energy was prized 10.48% → 10.09%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 7.87%, empty 9.92% → 9.07%, foe_decked 37.55% → 36.69%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 7.87%, empty 9.92% → 9.07%, foe_decked 37.55% → 36.69%.

−Switch moves -1.14 pp against the list entering this step, -2.02 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Switch: Switch your Active Pokémon with 1 of your Benched Pokémon.
Against the start the weighted rate moves -0.80 pp (-1.42 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.14 pp (-2.02 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +3.75 pp (contribution +0.36 pp), Doll +1.75 pp (contribution +0.12 pp), Celebi Mill +0.50 pp (contribution +0.04 pp).
Largest losses: 二森林 -5.63 pp (contribution -0.46 pp), Carpet Set G (Clefairy / Ledian 60) -6.75 pp (contribution -0.35 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.25 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.92 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 0.92. Turns Swablu was in play and could not pay 3.91 → 4.44. Darkness attached to Swablu 0.33 → 0.36, to Sableye 0.16 → 0.16. Games where that Darkness Energy was prized 10.48% → 10.12%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 7.62%, empty 9.92% → 8.85%, foe_decked 37.55% → 36.07%, turn_prizes 17.38% → 18.16%, turn_hp 6.59% → 7.37%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 7.62%, empty 9.92% → 8.85%, foe_decked 37.55% → 36.07%, turn_prizes 17.38% → 18.16%, turn_hp 6.59% → 7.37%.

−Team Rocket's Handiwork moves -4.54 pp against the list entering this step, -8.24 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -4.20 pp (-7.62 combined standard errors, gap SE 0.55%). Against the previous count it moves -4.54 pp (-8.24 combined standard errors, gap SE 0.55%).
Largest gains: Celebi Mill +1.12 pp (contribution +0.09 pp).
Largest losses: 二森林 -10.75 pp (contribution -0.88 pp), Kecleon -9.88 pp (contribution -0.71 pp), Set D Standard 60 (Charm Ogerpon) -7.38 pp (contribution -0.70 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 1.02 per game. Swablu saw play 0.93 → 1.04. Sing left the foe Asleep 0.91 → 1.02. Turns Swablu was in play and could not pay 3.91 → 4.23. Darkness attached to Swablu 0.33 → 0.36, to Sableye 0.16 → 0.15. Games where that Darkness Energy was prized 10.48% → 10.09%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 8.36%, empty 9.92% → 8.82%, decked 21.40% → 21.99%, foe_decked 37.55% → 32.85%, turn_prizes 17.38% → 20.25%, turn_hp 6.59% → 7.32%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 8.36%, empty 9.92% → 8.82%, decked 21.40% → 21.99%, foe_decked 37.55% → 32.85%, turn_prizes 17.38% → 20.25%, turn_hp 6.59% → 7.32%.

−Team Rocket's Petrel moves -1.29 pp against the list entering this step, -2.30 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -0.95 pp (-1.70 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.29 pp (-2.30 combined standard errors, gap SE 0.56%).
Largest gains: Kecleon +2.75 pp (contribution +0.20 pp), Celebi Mill +1.62 pp (contribution +0.13 pp), Doll +0.37 pp (contribution +0.03 pp).
Largest losses: 二森林 -4.13 pp (contribution -0.34 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.50 pp (contribution -0.29 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.87 pp (contribution -0.27 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 1.00 per game. Swablu saw play 0.93 → 1.02. Sing left the foe Asleep 0.91 → 1.00. Turns Swablu was in play and could not pay 3.91 → 4.08. Darkness attached to Swablu 0.33 → 0.35, to Sableye 0.16 → 0.16. Games where that Darkness Energy was prized 10.48% → 10.73%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 7.82%, foe_decked 37.55% → 36.26%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 7.82%, foe_decked 37.55% → 36.26%.

−VS Seeker moves -2.68 pp against the list entering this step, -4.83 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -2.34 pp (-4.22 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.68 pp (-4.83 combined standard errors, gap SE 0.56%).
Largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +1.88 pp (contribution +0.10 pp), Celebi Mill +0.13 pp (contribution +0.01 pp).
Largest losses: 二森林 -8.75 pp (contribution -0.72 pp), Set D Standard 60 (Charm Ogerpon) -4.13 pp (contribution -0.39 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -3.37 pp (contribution -0.39 pp).
The unweighted mean keeps the same cut.
Sing 0.91 → 0.95 per game. Swablu saw play 0.93 → 1.03. Sing left the foe Asleep 0.91 → 0.95. Turns Swablu was in play and could not pay 3.91 → 4.30. Darkness attached to Swablu 0.33 → 0.34, to Sableye 0.16 → 0.16. Games where that Darkness Energy was prized 10.48% → 10.45%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 6.82% → 8.08%, empty 9.92% → 8.76%, decked 21.40% → 22.10%, foe_decked 37.55% → 34.79%, turn_prizes 17.38% → 18.71%, turn_hp 6.59% → 7.16%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 6.82% → 8.08%, empty 9.92% → 8.76%, decked 21.40% → 22.10%, foe_decked 37.55% → 34.79%, turn_prizes 17.38% → 18.71%, turn_hp 6.59% → 7.16%.

## Step 4

List entering this step: weighted 39.60% ± 0.40%. Each row replaces one copy of that card with Swablu.

| Cut | Copies before | Weighted | ± | Mean | Worst | Δ previous | Sing | Unpaid | On Swablu | Prized |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shedinja | 1 | 39.96% | 0.40% | 57.17% | Mill 4.12% | +0.36 pp | 1.01 | 4.34 | 0.36 | 10.26% |
| Slumbering Forest | 2 | 39.94% | 0.40% | 56.92% | Mill 5.25% | +0.34 pp | 1.01 | 4.42 | 0.35 | 10.28% |
| Switch | 1 | 39.66% | 0.40% | 56.89% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 4.88% | +0.06 pp | 0.97 | 4.46 | 0.36 | 9.85% |
| Snorlax Doll | 2 | 39.55% | 0.40% | 56.50% | Mill 6.00% | -0.05 pp | 1.07 | 4.28 | 0.37 | 10.24% |
| Darkness Energy | 1 | 39.47% | 0.40% | 56.71% | Mill 3.62% | -0.13 pp | 0.00 | 5.40 | 0.00 | 0.76% |
| Battle Cage | 3 | 39.47% | 0.40% | 56.38% | Mill 3.88% | -0.13 pp | 1.03 | 4.29 | 0.35 | 10.33% |
| Crushing Hammer | 2 | 39.43% | 0.40% | 56.53% | Mill 4.25% | -0.17 pp | 1.03 | 4.42 | 0.36 | 10.19% |
| Field Blower | 1 | 39.12% | 0.40% | 56.26% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 6.00% | -0.48 pp | 1.02 | 4.31 | 0.37 | 10.47% |
| Sableye | 2 | 39.01% | 0.40% | 56.31% | Mill 4.25% | -0.59 pp | 1.08 | 4.21 | 0.37 | 9.72% |
| Manaphy | 1 | 38.77% | 0.39% | 56.26% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 5.62% | -0.83 pp | 1.01 | 3.74 | 0.35 | 10.25% |
| Igglybuff | 3 | 38.66% | 0.40% | 55.83% | Mill 4.25% | -0.94 pp | 1.00 | 4.28 | 0.36 | 9.97% |
| Team Rocket's Petrel | 1 | 38.54% | 0.40% | 55.71% | Mill 5.12% | -1.06 pp | 1.04 | 4.22 | 0.36 | 10.26% |
| Life Dew | 1 | 38.53% | 0.39% | 55.88% | Mill 5.12% | -1.07 pp | 1.00 | 4.27 | 0.35 | 10.11% |
| Arven | 1 | 38.42% | 0.39% | 55.66% | Mill 5.25% | -1.18 pp | 1.00 | 4.35 | 0.35 | 10.15% |
| Level Ball | 2 | 38.35% | 0.40% | 55.53% | Mill 5.62% | -1.25 pp | 0.94 | 4.27 | 0.35 | 10.23% |
| Cursed Shovel | 3 | 38.21% | 0.40% | 55.58% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 6.00% | -1.39 pp | 1.06 | 4.34 | 0.36 | 9.78% |
| Lillie's Poké Doll | 4 | 38.13% | 0.40% | 55.47% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 6.50% | -1.47 pp | 1.02 | 4.18 | 0.37 | 10.22% |
| Rescue Carrier | 2 | 38.03% | 0.40% | 55.28% | Mill 4.38% | -1.57 pp | 1.00 | 4.39 | 0.36 | 10.40% |
| Buddy-Buddy Poffin | 2 | 38.02% | 0.39% | 55.40% | Mill 4.12% | -1.58 pp | 0.98 | 4.31 | 0.35 | 9.99% |
| Robo Substitute Team Flare Gear | 4 | 37.99% | 0.39% | 55.31% | Mill 5.38% | -1.61 pp | 0.99 | 4.19 | 0.37 | 10.15% |
| Lillie's Determination | 4 | 37.63% | 0.39% | 54.72% | Mill 4.62% | -1.98 pp | 0.95 | 4.29 | 0.34 | 10.16% |
| Puzzle of Time | 4 | 37.30% | 0.39% | 54.79% | Carpet Set H (Team Rocket's Zapdos / Pikachu 60) 5.12% | -2.30 pp | 1.01 | 4.38 | 0.36 | 10.22% |
| VS Seeker | 4 | 37.29% | 0.39% | 54.82% | Mill 3.50% | -2.31 pp | 1.05 | 4.38 | 0.36 | 9.79% |
| Mime Jr. | 2 | 36.98% | 0.40% | 54.10% | Mill 5.12% | -2.62 pp | 1.02 | 5.07 | 0.36 | 10.23% |
| Team Rocket's Handiwork | 4 | 36.02% | 0.39% | 53.50% | Mill 4.62% | -3.58 pp | 1.00 | 4.36 | 0.36 | 10.03% |

Kept −Shedinja for Swablu at 39.96% (+0.36 pp against the previous count, 0.65 combined standard errors).

Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Shedinja: Once during your turn (before your attack), you may discard all cards attached to this Pokémon and attach it to 1 of your Pokémon as a Pokémon Tool card. When the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card. Haunt [Colorless] : Put 3 damage counters on your opponent's Active Pokémon.
Against the start the weighted rate moves +0.18 pp (0.32 combined standard errors, gap SE 0.56%). Against the previous count it moves +0.36 pp (0.65 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +3.75 pp (contribution +0.28 pp), Carpet Set G (Clefairy / Ledian 60) +2.38 pp (contribution +0.12 pp), Kecleon +1.62 pp (contribution +0.12 pp).
Largest losses: Worlds 2026 Hedrick Dragapult -2.12 pp (contribution -0.08 pp), Doll -1.12 pp (contribution -0.08 pp), Mill -0.62 pp (contribution -0.08 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.01 per game. Swablu saw play 1.04 → 1.10. Sing left the foe Asleep 0.96 → 1.01. Turns Swablu was in play and could not pay 4.13 → 4.34. Darkness attached to Swablu 0.34 → 0.36, to Sableye 0.15 → 0.14. Games where that Darkness Energy was prized 10.31% → 10.26%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: no bucket moved by 0.5 points or more.
Sing fired more often, and the weighted rate did not move by a combined standard error.

−Arven moves -1.18 pp against the list entering this step, -2.11 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Arven: Search your deck for an Item card and a Pokémon Tool card, reveal them, and put them into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.36 pp (-2.42 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.18 pp (-2.11 combined standard errors, gap SE 0.56%).
Largest gains: Doll +3.38 pp (contribution +0.24 pp), Celebi Mill +2.13 pp (contribution +0.17 pp), Mill +0.50 pp (contribution +0.06 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.75 pp (contribution -0.36 pp), Kecleon -4.75 pp (contribution -0.34 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.87 pp (contribution -0.32 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.00 per game. Swablu saw play 1.04 → 1.09. Sing left the foe Asleep 0.96 → 1.00. Turns Swablu was in play and could not pay 4.13 → 4.35. Darkness attached to Swablu 0.34 → 0.35, to Sableye 0.15 → 0.14. Games where that Darkness Energy was prized 10.31% → 10.15%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 9.18%, decked 21.66% → 21.15%, foe_decked 37.10% → 35.67%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 7.85% → 9.18%, decked 21.66% → 21.15%, foe_decked 37.10% → 35.67%.

−Buddy-Buddy Poffin moves -1.58 pp against the list entering this step, -2.84 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Buddy-Buddy Poffin: Search your deck for up to 2 Basic Pokémon with 70 HP or less and put them onto your Bench. Then, shuffle your deck.
Against the start the weighted rate moves -1.76 pp (-3.15 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.58 pp (-2.84 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set G (Clefairy / Ledian 60) +1.38 pp (contribution +0.07 pp), Celebi Mill +0.88 pp (contribution +0.07 pp), Set D Standard 60 (Charm Ogerpon) +0.25 pp (contribution +0.02 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -6.62 pp (contribution -0.36 pp), 二森林 -3.63 pp (contribution -0.30 pp), Set S Standard 60 (Floragato hunter) -6.37 pp (contribution -0.24 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 0.98 per game. Swablu saw play 1.04 → 1.08. Sing left the foe Asleep 0.96 → 0.98. Turns Swablu was in play and could not pay 4.13 → 4.31. Darkness attached to Swablu 0.34 → 0.35, to Sableye 0.15 → 0.14. Games where that Darkness Energy was prized 10.31% → 9.99%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 8.70% → 10.11%, foe_decked 37.10% → 35.66%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 8.70% → 10.11%, foe_decked 37.10% → 35.66%.

−Cursed Shovel moves -1.39 pp against the list entering this step, -2.50 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Cursed Shovel: If the Pokémon this card is attached to is Knocked Out by damage from an opponent's attack, discard the top 2 cards of your opponent's deck.
Against the start the weighted rate moves -1.58 pp (-2.81 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.39 pp (-2.50 combined standard errors, gap SE 0.56%).
Largest gains: Mill +2.00 pp (contribution +0.25 pp), Carpet Set G (Clefairy / Ledian 60) +1.75 pp (contribution +0.09 pp), Doll +0.25 pp (contribution +0.02 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -5.75 pp (contribution -0.55 pp), Set S Standard 60 (Floragato hunter) -7.00 pp (contribution -0.26 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.75 pp (contribution -0.26 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.06 per game. Swablu saw play 1.04 → 1.09. Sing left the foe Asleep 0.96 → 1.06. Turns Swablu was in play and could not pay 4.13 → 4.34. Darkness attached to Swablu 0.34 → 0.36, to Sableye 0.15 → 0.15. Games where that Darkness Energy was prized 10.31% → 9.78%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 8.55%, foe_decked 37.10% → 35.61%, turn_prizes 18.05% → 19.02%, turn_hp 6.27% → 6.79%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 7.85% → 8.55%, foe_decked 37.10% → 35.61%, turn_prizes 18.05% → 19.02%, turn_hp 6.27% → 6.79%.

−Igglybuff moves -0.94 pp against the list entering this step, -1.69 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Igglybuff: Bouncy Circle [] : This attack does 30 damage for each of your Benched Pokémon that has a maximum HP of 30.
Against the start the weighted rate moves -1.12 pp (-2.00 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.94 pp (-1.69 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.25 pp (contribution +0.14 pp), 二森林 +0.75 pp (contribution +0.06 pp), Set D Standard 60 (Charm Ogerpon) +0.50 pp (contribution +0.05 pp).
Largest losses: Kecleon -4.25 pp (contribution -0.31 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.13 pp (contribution -0.23 pp), Set S Standard 60 (Floragato hunter) -4.75 pp (contribution -0.18 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.00 per game. Swablu saw play 1.04 → 1.10. Sing left the foe Asleep 0.96 → 1.00. Turns Swablu was in play and could not pay 4.13 → 4.28. Darkness attached to Swablu 0.34 → 0.36, to Sableye 0.15 → 0.15. Games where that Darkness Energy was prized 10.31% → 9.97%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 8.70% → 10.02%, foe_decked 37.10% → 36.04%, turn_prizes 18.05% → 17.21%, turn_hp 6.27% → 6.97%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 8.70% → 10.02%, foe_decked 37.10% → 36.04%, turn_prizes 18.05% → 17.21%, turn_hp 6.27% → 6.97%.

−Level Ball moves -1.25 pp against the list entering this step, -2.23 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Level Ball: Search your deck for a Pokémon with 90 HP or less, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.43 pp (-2.54 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.25 pp (-2.23 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +1.12 pp (contribution +0.13 pp), Mill +0.88 pp (contribution +0.11 pp), Celebi Mill +0.75 pp (contribution +0.06 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.62 pp (contribution -0.31 pp), Kecleon -2.88 pp (contribution -0.21 pp), 二森林 -2.12 pp (contribution -0.17 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 0.94 per game. Swablu saw play 1.04 → 1.07. Sing left the foe Asleep 0.96 → 0.94. Turns Swablu was in play and could not pay 4.13 → 4.27. Darkness attached to Swablu 0.34 → 0.35, to Sableye 0.15 → 0.15. Games where that Darkness Energy was prized 10.31% → 10.23%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 8.70% → 10.09%, foe_decked 37.10% → 35.92%, turn_prizes 18.05% → 17.38%.
The sample does not show Sing firing more often, so that sentence does not explain the rate.

−Life Dew moves -1.07 pp against the list entering this step, -1.93 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Life Dew: If the Pokémon this card is attached to is Knocked Out, your opponent takes 1 fewer Prize card.
Against the start the weighted rate moves -1.26 pp (-2.24 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.07 pp (-1.93 combined standard errors, gap SE 0.56%).
Largest gains: Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.87 pp (contribution +0.10 pp), Doll +0.88 pp (contribution +0.06 pp), Mill +0.37 pp (contribution +0.05 pp).
Largest losses: Set D Standard 60 (Charm Ogerpon) -4.88 pp (contribution -0.47 pp), 二森林 -3.50 pp (contribution -0.29 pp), Set S Standard 60 (Floragato hunter) -5.25 pp (contribution -0.20 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.00 per game. Swablu saw play 1.04 → 1.08. Sing left the foe Asleep 0.96 → 1.00. Turns Swablu was in play and could not pay 4.13 → 4.27. Darkness attached to Swablu 0.34 → 0.35, to Sableye 0.15 → 0.15. Games where that Darkness Energy was prized 10.31% → 10.11%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 10.61%, empty 8.70% → 7.80%, foe_decked 37.10% → 36.12%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 7.85% → 10.61%, empty 8.70% → 7.80%, foe_decked 37.10% → 36.12%.

−Lillie's Determination moves -1.98 pp against the list entering this step, -3.55 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Lillie's Determination: Shuffle your hand into your deck. Then, draw 6 cards. If you have exactly 6 Prize cards remaining, draw 8 cards instead.
Against the start the weighted rate moves -2.16 pp (-3.85 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.98 pp (-3.55 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +3.88 pp (contribution +0.31 pp), 二森林 +3.12 pp (contribution +0.26 pp).
Largest losses: Kecleon -8.38 pp (contribution -0.60 pp), Set M Standard 60 (Mew ex / Spiky Energy) -10.75 pp (contribution -0.59 pp), Mega Starmie -6.00 pp (contribution -0.45 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 0.95 per game. Swablu saw play 1.04 → 1.08. Sing left the foe Asleep 0.96 → 0.95. Turns Swablu was in play and could not pay 4.13 → 4.29. Darkness attached to Swablu 0.34 → 0.34, to Sableye 0.15 → 0.14. Games where that Darkness Energy was prized 10.31% → 10.16%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 8.77%, empty 8.70% → 10.48%, foe_decked 37.10% → 34.93%.
The sample does not show Sing firing more often, so that sentence does not explain the rate.

−Lillie's Poké Doll moves -1.47 pp against the list entering this step, -2.64 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Lillie's Poké Doll: Play this card as if it were a 30-HP Colorless Basic Pokémon. At any time during your turn (before your attack), if this Pokémon is your Active Pokémon, you may discard all cards from it and put it on the bottom of your deck. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.66 pp (-2.95 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.47 pp (-2.64 combined standard errors, gap SE 0.56%).
Largest gains: Mill +1.75 pp (contribution +0.22 pp), Unlimited 60 (Ambipom Hand Fling) +1.75 pp (contribution +0.06 pp), Mega Starmie +0.63 pp (contribution +0.05 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -10.37 pp (contribution -0.57 pp), Set D Standard 60 (Charm Ogerpon) -5.37 pp (contribution -0.51 pp), Set S Standard 60 (Floragato hunter) -4.87 pp (contribution -0.18 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.02 per game. Swablu saw play 1.04 → 1.10. Sing left the foe Asleep 0.96 → 1.02. Turns Swablu was in play and could not pay 4.13 → 4.18. Darkness attached to Swablu 0.34 → 0.37, to Sableye 0.15 → 0.14. Games where that Darkness Energy was prized 10.31% → 10.22%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 9.41%, empty 8.70% → 9.36%, foe_decked 37.10% → 35.49%, turn_prizes 18.05% → 17.23%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 7.85% → 9.41%, empty 8.70% → 9.36%, foe_decked 37.10% → 35.49%, turn_prizes 18.05% → 17.23%.

−Manaphy moves -0.83 pp against the list entering this step, -1.49 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Manaphy: Wave Veil: Prevent all damage done to your Benched Pokémon by attacks from your opponent's Pokémon. Rain Splash [Water] 20
Against the start the weighted rate moves -1.01 pp (-1.81 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.83 pp (-1.49 combined standard errors, gap SE 0.56%).
Largest gains: Celebi Mill +6.00 pp (contribution +0.48 pp), Mill +2.62 pp (contribution +0.33 pp), 二森林 +3.00 pp (contribution +0.25 pp).
Largest losses: Mega Starmie -19.62 pp (contribution -1.47 pp), Doll -3.50 pp (contribution -0.25 pp), Set M Standard 60 (Mew ex / Spiky Energy) -4.00 pp (contribution -0.22 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.01 per game. Swablu saw play 1.04 → 1.08. Sing left the foe Asleep 0.96 → 1.01. Turns Swablu was in play and could not pay 4.13 → 3.74. Darkness attached to Swablu 0.34 → 0.35, to Sableye 0.15 → 0.15. Games where that Darkness Energy was prized 10.31% → 10.25%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 8.70% → 10.76%, decked 21.66% → 21.00%, turn_hp 6.27% → 5.76%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 8.70% → 10.76%, decked 21.66% → 21.00%, turn_hp 6.27% → 5.76%.

−Mime Jr. moves -2.62 pp against the list entering this step, -4.70 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Mime Jr.: Mimed Games [] : Your opponent chooses an attack from 1 of their Pokémon in play. Use the chosen attack as this attack.
Against the start the weighted rate moves -2.80 pp (-4.99 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.62 pp (-4.70 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +1.87 pp (contribution +0.18 pp), Mill +0.37 pp (contribution +0.05 pp).
Largest losses: Kecleon -9.88 pp (contribution -0.71 pp), Set M Standard 60 (Mew ex / Spiky Energy) -11.00 pp (contribution -0.60 pp), Unlimited 60 (Ambipom Hand Fling) -9.63 pp (contribution -0.35 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.02 per game. Swablu saw play 1.04 → 1.13. Sing left the foe Asleep 0.96 → 1.02. Turns Swablu was in play and could not pay 4.13 → 5.07. Darkness attached to Swablu 0.34 → 0.36, to Sableye 0.15 → 0.14. Games where that Darkness Energy was prized 10.31% → 10.23%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 8.70% → 10.13%, foe_decked 37.10% → 34.10%, turn_hp 6.27% → 7.41%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 8.70% → 10.13%, foe_decked 37.10% → 34.10%, turn_hp 6.27% → 7.41%.

−Puzzle of Time moves -2.30 pp against the list entering this step, -4.15 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Puzzle of Time: You may play 2 Puzzle of Time cards at once. • If you played 1 card, look at the top 3 cards of your deck and put them back in any order. • If you played 2 cards, put 2 cards from your discard pile into your hand.
Against the start the weighted rate moves -2.49 pp (-4.44 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.30 pp (-4.15 combined standard errors, gap SE 0.56%).
Largest gains: Mill +0.88 pp (contribution +0.11 pp).
Largest losses: Kecleon -7.00 pp (contribution -0.50 pp), 二森林 -3.50 pp (contribution -0.29 pp), Carpet Set G (Clefairy / Ledian 60) -5.25 pp (contribution -0.27 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.01 per game. Swablu saw play 1.04 → 1.09. Sing left the foe Asleep 0.96 → 1.01. Turns Swablu was in play and could not pay 4.13 → 4.38. Darkness attached to Swablu 0.34 → 0.36, to Sableye 0.15 → 0.14. Games where that Darkness Energy was prized 10.31% → 10.22%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 9.05%, foe_decked 37.10% → 34.64%, turn_prizes 18.05% → 18.70%, turn_hp 6.27% → 6.91%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 7.85% → 9.05%, foe_decked 37.10% → 34.64%, turn_prizes 18.05% → 18.70%, turn_hp 6.27% → 6.91%.

−Rescue Carrier moves -1.57 pp against the list entering this step, -2.81 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Rescue Carrier: Put up to 2 Pokémon, each with 90 HP or less, from your discard pile into your hand.
Against the start the weighted rate moves -1.75 pp (-3.12 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.57 pp (-2.81 combined standard errors, gap SE 0.56%).
Largest gains: 二森林 +1.37 pp (contribution +0.11 pp), Set D Standard 60 (Charm Ogerpon) +0.87 pp (contribution +0.08 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.37 pp (contribution -0.29 pp), Kecleon -3.88 pp (contribution -0.28 pp), Carpet Set G (Clefairy / Ledian 60) -5.25 pp (contribution -0.27 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.00 per game. Swablu saw play 1.04 → 1.08. Sing left the foe Asleep 0.96 → 1.00. Turns Swablu was in play and could not pay 4.13 → 4.39. Darkness attached to Swablu 0.34 → 0.36, to Sableye 0.15 → 0.15. Games where that Darkness Energy was prized 10.31% → 10.40%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: empty 8.70% → 9.98%, foe_decked 37.10% → 35.54%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: empty 8.70% → 9.98%, foe_decked 37.10% → 35.54%.

−Robo Substitute Team Flare Gear moves -1.61 pp against the list entering this step, -2.89 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Robo Substitute Team Flare Gear: Play this card as if it were a 30 HP Colorless Basic Pokémon. At any time during your turn (before your attack), you may discard this card from play. This card can't retreat. If this card is Knocked Out, your opponent can't take any Prize cards for it.
Against the start the weighted rate moves -1.79 pp (-3.19 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.61 pp (-2.89 combined standard errors, gap SE 0.56%).
Largest gains: Doll +2.62 pp (contribution +0.19 pp), Celebi Mill +1.38 pp (contribution +0.11 pp), Mill +0.62 pp (contribution +0.08 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -9.25 pp (contribution -0.51 pp), Kecleon -6.25 pp (contribution -0.45 pp), Set D Standard 60 (Charm Ogerpon) -3.75 pp (contribution -0.36 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 0.99 per game. Swablu saw play 1.04 → 1.11. Sing left the foe Asleep 0.96 → 0.99. Turns Swablu was in play and could not pay 4.13 → 4.19. Darkness attached to Swablu 0.34 → 0.37, to Sableye 0.15 → 0.14. Games where that Darkness Energy was prized 10.31% → 10.15%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 9.50%, empty 8.70% → 9.97%, foe_decked 37.10% → 35.46%, turn_prizes 18.05% → 17.00%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 7.85% → 9.50%, empty 8.70% → 9.97%, foe_decked 37.10% → 35.46%, turn_prizes 18.05% → 17.00%.

−Sableye moves -0.59 pp against the list entering this step, -1.06 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Sableye: Junk Hunt [Darkness] : Put 2 Item cards from your discard pile into your hand.
Against the start the weighted rate moves -0.77 pp (-1.37 combined standard errors, gap SE 0.56%). Against the previous count it moves -0.59 pp (-1.06 combined standard errors, gap SE 0.56%).
Largest gains: Mega Starmie +3.00 pp (contribution +0.22 pp), Carpet Set G (Clefairy / Ledian 60) +0.38 pp (contribution +0.02 pp), Set D Standard 60 (Charm Ogerpon) +0.12 pp (contribution +0.01 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -3.37 pp (contribution -0.18 pp), Doll -2.37 pp (contribution -0.17 pp), Kecleon -2.12 pp (contribution -0.15 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.08 per game. Swablu saw play 1.04 → 1.12. Sing left the foe Asleep 0.96 → 1.08. Turns Swablu was in play and could not pay 4.13 → 4.21. Darkness attached to Swablu 0.34 → 0.37, to Sableye 0.15 → 0.12. Games where that Darkness Energy was prized 10.31% → 9.72%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 7.21%, empty 8.70% → 9.97%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 7.85% → 7.21%, empty 8.70% → 9.97%.

−Team Rocket's Handiwork moves -3.58 pp against the list entering this step, -6.48 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Team Rocket's Handiwork: Flip 2 coins. For each heads, discard 2 cards from the top of your opponent's deck.
Against the start the weighted rate moves -3.76 pp (-6.76 combined standard errors, gap SE 0.56%). Against the previous count it moves -3.58 pp (-6.48 combined standard errors, gap SE 0.55%).
Largest gains: none.
Largest losses: Set D Standard 60 (Charm Ogerpon) -5.50 pp (contribution -0.53 pp), Kecleon -7.25 pp (contribution -0.52 pp), Mega Starmie -6.00 pp (contribution -0.45 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.00 per game. Swablu saw play 1.04 → 1.09. Sing left the foe Asleep 0.96 → 1.00. Turns Swablu was in play and could not pay 4.13 → 4.36. Darkness attached to Swablu 0.34 → 0.36, to Sableye 0.15 → 0.15. Games where that Darkness Energy was prized 10.31% → 10.03%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 8.78%, foe_decked 37.10% → 33.39%, turn_prizes 18.05% → 19.95%, turn_hp 6.27% → 7.18%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 7.85% → 8.78%, foe_decked 37.10% → 33.39%, turn_prizes 18.05% → 19.95%, turn_hp 6.27% → 7.18%.

−Team Rocket's Petrel moves -1.06 pp against the list entering this step, -1.89 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −Team Rocket's Petrel: Search your deck for a Trainer card, reveal it, and put it into your hand. Then, shuffle your deck.
Against the start the weighted rate moves -1.24 pp (-2.20 combined standard errors, gap SE 0.56%). Against the previous count it moves -1.06 pp (-1.89 combined standard errors, gap SE 0.56%).
Largest gains: Set D Standard 60 (Charm Ogerpon) +1.75 pp (contribution +0.17 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) +0.50 pp (contribution +0.06 pp), Mill +0.37 pp (contribution +0.05 pp).
Largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.25 pp (contribution -0.29 pp), Kecleon -3.63 pp (contribution -0.26 pp), Mega Starmie -3.12 pp (contribution -0.23 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.04 per game. Swablu saw play 1.04 → 1.08. Sing left the foe Asleep 0.96 → 1.04. Turns Swablu was in play and could not pay 4.13 → 4.22. Darkness attached to Swablu 0.34 → 0.36, to Sableye 0.15 → 0.14. Games where that Darkness Energy was prized 10.31% → 10.26%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 8.93%, foe_decked 37.10% → 35.94%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 7.85% → 8.93%, foe_decked 37.10% → 35.94%.

−VS Seeker moves -2.31 pp against the list entering this step, -4.20 combined standard errors. Swablu Sing: Sing [Colorless] : The Defending Pokémon is now Asleep. Run Around [Colorless] 10: You may switch Swablu with 1 of your Benched Pokémon.
Cut, −VS Seeker: Put a Supporter card from your discard pile into your hand.
Against the start the weighted rate moves -2.50 pp (-4.50 combined standard errors, gap SE 0.56%). Against the previous count it moves -2.31 pp (-4.20 combined standard errors, gap SE 0.55%).
Largest gains: none.
Largest losses: Set D Standard 60 (Charm Ogerpon) -3.75 pp (contribution -0.36 pp), 二森林 -3.12 pp (contribution -0.26 pp), Carpet Set H (Team Rocket's Zapdos / Pikachu 60) -2.12 pp (contribution -0.25 pp).
The unweighted mean keeps the same cut.
Sing 0.96 → 1.05 per game. Swablu saw play 1.04 → 1.09. Sing left the foe Asleep 0.96 → 1.05. Turns Swablu was in play and could not pay 4.13 → 4.38. Darkness attached to Swablu 0.34 → 0.36, to Sableye 0.15 → 0.15. Games where that Darkness Energy was prized 10.31% → 9.79%. Games whose list had no Darkness Energy 0.00% → 0.00%.
End reasons, weighted: prizes 7.85% → 8.60%, foe_decked 37.10% → 34.83%, turn_prizes 18.05% → 19.29%, turn_hp 6.27% → 6.85%.
Sing says the Defending Pokémon is now Asleep, with no coin and no damage. The weighted rate moved down, and the end reasons that moved are: prizes 7.85% → 8.60%, foe_decked 37.10% → 34.83%, turn_prizes 18.05% → 19.29%, turn_hp 6.27% → 6.85%.

## Foe table at the kept list

| Foe | A | B | Mean | Δ start | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Mill | 25/400 | 18/400 | 5.38% | +1.75 pp | 12.48% |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) | 36/400 | 34/400 | 8.75% | -2.00 pp | 11.56% |
| Set D Standard 60 (Charm Ogerpon) | 94/400 | 91/400 | 23.12% | -3.12 pp | 9.55% |
| 二森林 | 173/400 | 185/400 | 44.75% | +8.12 pp | 8.21% |
| Celebi Mill | 156/400 | 163/400 | 39.88% | +1.62 pp | 8.00% |
| Mega Starmie | 153/400 | 147/400 | 37.50% | -4.63 pp | 7.49% |
| Kecleon | 182/400 | 174/400 | 44.50% | +0.13 pp | 7.20% |
| Doll | 217/400 | 211/400 | 53.50% | +8.63 pp | 7.14% |
| Set M Standard 60 (Mew ex / Spiky Energy) | 230/400 | 220/400 | 56.25% | -1.50 pp | 5.47% |
| Carpet Set G (Clefairy / Ledian 60) | 215/400 | 234/400 | 56.12% | -3.50 pp | 5.23% |
| Worlds 2026 Hedrick Dragapult | 261/400 | 268/400 | 66.12% | -4.13 pp | 3.85% |
| Set S Standard 60 (Floragato hunter) | 307/400 | 310/400 | 77.12% | +6.25 pp | 3.77% |
| Unlimited 60 (Ambipom Hand Fling) | 263/400 | 261/400 | 65.50% | -6.50 pp | 3.63% |
| Set C Standard 60 (Clefairy / Mewtwo) | 341/400 | 335/400 | 84.50% | 0.00 pp | 2.01% |
| Set T Standard 60 (Dragapult ex) | 355/400 | 338/400 | 86.62% | 0.00 pp | 1.73% |
| Chris Brewer Lucario Hariyama | 369/400 | 365/400 | 91.75% | 0.00 pp | 1.07% |
| Unlimited Dragapult (Pidgeot / Rotom V) | 377/400 | 371/400 | 93.50% | 0.00 pp | 0.84% |
| Iron Thorns | 375/400 | 377/400 | 94.00% | 0.00 pp | 0.78% |
