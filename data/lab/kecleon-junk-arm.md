# One Junk Arm on Kecleon

The lock uses the Poké Radar cut below. To reproduce these games, run `data/lab/kecleon_junk_arm.py` at the revision with the sampled pilot and the zero-copy lock. [Experiment revision](https://github.com/YueZhaoDreams/PokemonSimulator/commit/074bcd5ce900bfdc6d0afb4a4e4f29b92302734f)

Start with four Parallel City, four Prism Energy, two Psychic Energy and one Survival Brace. Every candidate swaps one card for one Junk Arm. The Kecleon opponent uses the starting 60.

“Discard 2 cards from your hand. Search your discard pile for a Trainer card, show it to your opponent, and put it in your hand. You can't choose Junk Arm with this effect.” In the simulator's mixed-era rules, Trainer includes Pokémon Tools and Supporters. The pilot pays with spare cards and values lines that remain playable after payment.

Seed 20261231. 200 games in each seat. The starting list plays the full field, then each cut plays the 90% prefix of the frozen loss weights. Parked rows keep their starting rates in the forward comparison. Reverse comparisons replay any additional foe that reaches their own prefix.

Active weight 92.51%. Parked d60, g, t-unl, h, s60, g30. Archived a, b, c, d, e, f, s, spare. Other exclusions t. Elapsed 2050.6s.

| Foe | Start A | Start B | Start mean | Weight | Selected A | Selected B | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Kecleon | 49.50% | 50.50% | 50.00% | 17.21% | 47.50% | 57.50% | +2.50 pp |
| Set M Standard 60 (Mew ex / Spiky Energy) | 51.00% | 58.00% | 54.50% | 15.66% | 56.00% | 55.00% | +1.00 pp |
| Doll | 62.50% | 62.50% | 62.50% | 12.91% | 66.50% | 65.00% | +3.25 pp |
| Chris Brewer Lucario Hariyama | 81.50% | 76.50% | 79.00% | 7.23% | 75.50% | 79.50% | -1.50 pp |
| Mill | 77.50% | 81.00% | 79.25% | 7.14% | 80.00% | 83.00% | +2.25 pp |
| Set T Standard 60 (Dragapult ex) | 80.00% | 79.00% | 79.50% | 7.06% | 78.50% | 82.50% | +1.00 pp |
| Mega Starmie | 81.50% | 80.50% | 81.00% | 6.54% | 82.50% | 76.00% | -1.75 pp |
| Worlds 2026 Hedrick Dragapult | 82.50% | 81.00% | 81.75% | 6.28% | 82.00% | 83.00% | +0.75 pp |
| Set C Standard 60 (Clefairy / Mewtwo) | 89.00% | 91.00% | 90.00% | 3.44% | 86.50% | 83.50% | -5.00 pp |
| Iron Thorns | 92.50% | 89.00% | 90.75% | 3.18% | 90.00% | 90.50% | -0.50 pp |
| Celebi Mill | 91.00% | 91.00% | 91.00% | 3.10% | 92.00% | 93.50% | +1.75 pp |
| 二森林 | 91.50% | 92.50% | 92.00% | 2.75% | 88.50% | 91.00% | -2.25 pp |
| Set D Standard 60 (Charm Ogerpon) (parked) | 91.50% | 93.50% | 92.50% | 2.58% | 91.50% | 93.50% | 0.00 pp |
| Carpet Set G (Clefairy / Ledian 60) (parked) | 94.50% | 93.50% | 94.00% | 2.07% | 94.50% | 93.50% | 0.00 pp |
| Unlimited Dragapult (Pidgeot / Rotom V) (parked) | 95.50% | 94.00% | 94.75% | 1.81% | 95.50% | 94.00% | 0.00 pp |
| Carpet Set H (Team Rocket's Zapdos / Pikachu 60) (parked) | 98.50% | 99.00% | 98.75% | 0.43% | 98.50% | 99.00% | 0.00 pp |
| Set S Standard 60 (Floragato hunter) (parked) | 99.50% | 98.00% | 98.75% | 0.43% | 99.50% | 98.00% | 0.00 pp |
| Unlimited 60 (Ambipom Hand Fling) (parked) | 99.00% | 100.00% | 99.50% | 0.17% | 99.00% | 100.00% | 0.00 pp |

Baseline 71.03% ± 0.73%. Unweighted 83.86%. Worst Kecleon 50.00%.

Poké Radar is the greedy cut at 71.90% ± 0.73%, +0.87 pp, gap SE 1.03%, 0.84 combined SE. Selection used the first non-paradox cut in the weighted order. Selecting a cut on the measurement seed can make the leading result look higher.

Kecleon contributed the largest change by weight (+0.43 pp). Junk Arm made 0.510 recoveries per game there. It most often recovered Scoop Up Net in that matchup.

| Cut | Weighted | SE | Unweighted | Worst | Forward | Gap SE | Reverse | Net | 悖论提升 | Uses/game |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| Poké Radar | 71.90% | 0.73% | 83.94% | kecleon 52.50% | +0.87 pp | 1.03% | -0.60 pp | +1.47 pp | no | 0.333 |
| Twin Energy | 71.84% | 0.73% | 84.25% | kecleon 51.25% | +0.81 pp | 1.03% | -0.66 pp | +1.48 pp | no | 0.352 |
| M Latios-EX | 71.79% | 0.72% | 83.96% | m60 49.75% | +0.76 pp | 1.03% | -0.36 pp | +1.12 pp | no | 0.357 |
| M Tyranitar-EX | 71.78% | 0.73% | 84.11% | kecleon 51.25% | +0.75 pp | 1.03% | -0.44 pp | +1.19 pp | no | 0.337 |
| Prism Energy | 71.75% | 0.73% | 83.92% | kecleon 52.50% | +0.72 pp | 1.03% | -0.23 pp | +0.95 pp | no | 0.344 |
| Arven | 71.68% | 0.73% | 83.67% | kecleon 52.50% | +0.66 pp | 1.03% | -0.36 pp | +1.02 pp | no | 0.321 |
| Psychic Energy | 71.40% | 0.73% | 83.94% | kecleon 50.75% | +0.37 pp | 1.03% | -0.05 pp | +0.42 pp | no | 0.339 |
| Scoop Up Net | 71.33% | 0.73% | 83.17% | kecleon 51.50% | +0.30 pp | 1.04% | +0.14 pp | +0.16 pp | yes | 0.290 |
| Parallel City | 71.32% | 0.73% | 83.74% | m60 50.50% | +0.29 pp | 1.03% | +0.23 pp | +0.06 pp | yes | 0.331 |
| Luxury Ball | 71.06% | 0.73% | 83.67% | kecleon 49.75% | +0.03 pp | 1.03% | +0.17 pp | -0.14 pp | yes | 0.341 |
| Colress's Tenacity | 71.01% | 0.73% | 83.21% | m60 52.25% | -0.02 pp | 1.04% | +0.39 pp | -0.41 pp | no | 0.359 |
| Hoopa-EX | 70.99% | 0.73% | 83.72% | kecleon 50.75% | -0.04 pp | 1.04% | +0.18 pp | -0.22 pp | no | 0.346 |
| M Manectric-EX | 70.92% | 0.73% | 83.60% | kecleon 50.25% | -0.11 pp | 1.03% | +0.29 pp | -0.40 pp | no | 0.382 |
| Boss's Orders | 70.88% | 0.73% | 83.82% | kecleon 47.75% | -0.14 pp | 1.03% | +0.35 pp | -0.49 pp | no | 0.363 |
| Hilda | 70.88% | 0.74% | 83.32% | kecleon 50.00% | -0.15 pp | 1.04% | +0.35 pp | -0.50 pp | no | 0.370 |
| Rescue Scarf | 70.84% | 0.73% | 83.53% | m60 51.75% | -0.19 pp | 1.04% | +0.44 pp | -0.64 pp | no | 0.345 |
| M Sceptile-EX | 70.79% | 0.73% | 83.56% | kecleon 50.25% | -0.24 pp | 1.04% | +0.41 pp | -0.65 pp | no | 0.383 |
| Teammates | 70.78% | 0.73% | 83.43% | kecleon 50.25% | -0.25 pp | 1.04% | +0.39 pp | -0.64 pp | no | 0.319 |
| Jirachi-EX | 70.71% | 0.74% | 83.06% | kecleon 49.75% | -0.32 pp | 1.04% | +0.68 pp | -1.00 pp | no | 0.271 |
| Dual Ball | 70.51% | 0.73% | 83.76% | kecleon 47.00% | -0.52 pp | 1.03% | +0.77 pp | -1.28 pp | no | 0.348 |
| M Steelix-EX | 70.31% | 0.73% | 83.04% | m60 48.25% | -0.72 pp | 1.04% | +1.20 pp | -1.92 pp | no | 0.387 |
| Nest Ball | 70.26% | 0.74% | 82.83% | kecleon 51.50% | -0.77 pp | 1.04% | +1.04 pp | -1.81 pp | no | 0.329 |
| Night Stretcher | 70.08% | 0.74% | 83.04% | kecleon 48.25% | -0.95 pp | 1.04% | +1.17 pp | -2.12 pp | no | 0.347 |
| Latias ex | 70.05% | 0.74% | 82.72% | kecleon 49.75% | -0.98 pp | 1.04% | +1.21 pp | -2.19 pp | no | 0.387 |
| Volcanion-EX | 69.66% | 0.73% | 82.89% | kecleon 47.75% | -1.37 pp | 1.04% | +1.76 pp | -3.13 pp | no | 0.379 |
| M Gardevoir-EX | 69.62% | 0.73% | 82.72% | m60 43.00% | -1.41 pp | 1.04% | +2.16 pp | -3.56 pp | no | 0.371 |
| Double Colorless Energy | 69.49% | 0.74% | 82.65% | kecleon 46.75% | -1.54 pp | 1.04% | +1.89 pp | -3.43 pp | no | 0.356 |
| Kecleon | 69.30% | 0.74% | 82.17% | kecleon 46.50% | -1.73 pp | 1.04% | +2.30 pp | -4.03 pp | no | 0.353 |
| Survival Brace | 68.18% | 0.73% | 82.19% | kecleon 37.25% | -2.85 pp | 1.03% | +3.46 pp | -6.31 pp | no | 0.360 |
| Fezandipiti ex | 68.09% | 0.74% | 82.08% | kecleon 43.00% | -2.94 pp | 1.04% | +3.49 pp | -6.43 pp | no | 0.298 |

## Changes by matchup and event

### Cut Poké Radar

Printed text of the cut card. “Look at the top 5 cards of your deck, choose as many Pokémon as you like, show them to your opponent, and put them into your hand. Put the other cards back on top of your deck. Shuffle your deck afterward.”

Forward 71.03% → 71.90%. +0.87 pp, gap SE 1.03%, 0.84 combined SE. Unweighted 83.86% → 83.94%. largest gains: Kecleon +2.50 pp (weighted +0.43 pp), Doll +3.25 pp (weighted +0.42 pp), Mill +2.25 pp (weighted +0.16 pp); largest losses: Set C Standard 60 (Clefairy / Mewtwo) -5.00 pp (weighted -0.17 pp), Mega Starmie -1.75 pp (weighted -0.11 pp), Chris Brewer Lucario Hariyama -1.50 pp (weighted -0.11 pp).

On the reverse weights, the candidate records 72.41% and restoring the cut records 71.81%. -0.60 pp, gap SE 1.00%, -0.60 combined SE. Net +1.47 pp. largest gains: Set C Standard 60 (Clefairy / Mewtwo) +5.00 pp (weighted +0.26 pp), Mega Starmie +1.75 pp (weighted +0.13 pp), Chris Brewer Lucario Hariyama +1.50 pp (weighted +0.12 pp); largest losses: Kecleon -2.50 pp (weighted -0.41 pp), Doll -3.25 pp (weighted -0.38 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.00 pp (weighted -0.15 pp).

Junk Arm recoveries per weighted game. Scoop Up Net 0.193, Survival Brace 0.044, Night Stretcher 0.031, Luxury Ball 0.019, Boss's Orders 0.013, Hilda 0.011, Arven 0.006, Teammates 0.004, Poké Radar 0.004, Parallel City 0.003, Rescue Scarf 0.003, Dual Ball 0.002, Colress's Tenacity 0.001, Nest Ball 0.000. Follow-up and setup counters per weighted game. Colorful Whip 5.371 → 5.483, KO after Brace 0.142 → 0.162, Luxury Ball 0.317 → 0.341, Scoop Up Net 0.674 → 0.877, Night Stretcher 0.541 → 0.571, Whip after Hilda 0.146 → 0.154. Largest changes in endings. win:prizes 47.03% → 49.52%, win:foe_empty 21.74% → 20.00%, loss:prizes 15.30% → 14.68%.

### Cut Volcanion-EX

Printed text of the cut card. “Once during your turn (before your attack), you may discard a Fire Energy card from your hand. If you do, during this turn, your Basic Fire Pokémon's attacks do 30 more damage to your opponent's Active Pokémon (before applying Weakness and Resistance). Volcanic Heat 130. ”

Forward 71.03% → 69.66%. -1.37 pp, gap SE 1.04%, -1.32 combined SE. Unweighted 83.86% → 82.89%. largest gains: Chris Brewer Lucario Hariyama +6.25 pp (weighted +0.45 pp), Doll +1.75 pp (weighted +0.23 pp), Mega Starmie +0.75 pp (weighted +0.05 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -5.50 pp (weighted -0.86 pp), Kecleon -2.25 pp (weighted -0.39 pp), Set T Standard 60 (Dragapult ex) -3.00 pp (weighted -0.21 pp).

On the reverse weights, the candidate records 69.63% and restoring the cut records 71.39%. +1.76 pp, gap SE 1.03%, 1.71 combined SE. Net -3.13 pp. largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +5.50 pp (weighted +0.91 pp), Kecleon +2.25 pp (weighted +0.38 pp), Set T Standard 60 (Dragapult ex) +3.00 pp (weighted +0.23 pp); largest losses: Chris Brewer Lucario Hariyama -6.25 pp (weighted -0.30 pp), Doll -1.75 pp (weighted -0.20 pp), Mega Starmie -0.75 pp (weighted -0.04 pp).

Junk Arm recoveries per weighted game. Scoop Up Net 0.216, Survival Brace 0.049, Night Stretcher 0.039, Luxury Ball 0.020, Boss's Orders 0.012, Arven 0.009, Hilda 0.007, Teammates 0.006, Poké Radar 0.006, Parallel City 0.006, Rescue Scarf 0.005, Dual Ball 0.005, Colress's Tenacity 0.001, Nest Ball 0.000. Follow-up and setup counters per weighted game. Colorful Whip 5.371 → 5.603, KO after Brace 0.142 → 0.177, Luxury Ball 0.317 → 0.310, Scoop Up Net 0.674 → 0.903, Night Stretcher 0.541 → 0.598, Whip after Hilda 0.146 → 0.149. Largest changes in endings. win:foe_empty 21.74% → 20.50%, loss:prizes 15.30% → 16.48%, win:prizes 47.03% → 46.42%.

### Cut M Gardevoir-EX

Printed text of the cut card. “Despair Ray 110. Discard as many of your Benched Pokémon as you like. This attack does 10 more damage for each Benched Pokémon you discarded in this way.”

Forward 71.03% → 69.62%. -1.41 pp, gap SE 1.04%, -1.36 combined SE. Unweighted 83.86% → 82.72%. largest gains: Kecleon +5.25 pp (weighted +0.90 pp), Chris Brewer Lucario Hariyama +1.75 pp (weighted +0.13 pp), Doll +0.50 pp (weighted +0.06 pp); largest losses: Set M Standard 60 (Mew ex / Spiky Energy) -11.50 pp (weighted -1.80 pp), Mill -3.50 pp (weighted -0.25 pp), Iron Thorns -5.75 pp (weighted -0.18 pp).

On the reverse weights, the candidate records 69.51% and restoring the cut records 71.67%. +2.16 pp, gap SE 1.02%, 2.11 combined SE. Net -3.56 pp. largest gains: Set M Standard 60 (Mew ex / Spiky Energy) +11.50 pp (weighted +2.11 pp), Iron Thorns +5.75 pp (weighted +0.28 pp), Mill +3.50 pp (weighted +0.27 pp); largest losses: Kecleon -5.25 pp (weighted -0.76 pp), Chris Brewer Lucario Hariyama -1.75 pp (weighted -0.11 pp), Doll -0.50 pp (weighted -0.06 pp).

Junk Arm recoveries per weighted game. Scoop Up Net 0.206, Survival Brace 0.048, Night Stretcher 0.040, Luxury Ball 0.017, Boss's Orders 0.015, Hilda 0.009, Rescue Scarf 0.008, Arven 0.007, Teammates 0.007, Parallel City 0.006, Poké Radar 0.003, Dual Ball 0.003, Nest Ball 0.001, Colress's Tenacity 0.001. Follow-up and setup counters per weighted game. Colorful Whip 5.371 → 5.764, KO after Brace 0.142 → 0.170, Luxury Ball 0.317 → 0.323, Scoop Up Net 0.674 → 0.918, Night Stretcher 0.541 → 0.623, Whip after Hilda 0.146 → 0.151. Largest changes in endings. loss:prizes 15.30% → 17.25%, win:foe_empty 21.74% → 19.80%, loss:empty 6.82% → 5.97%.

### Cut Double Colorless Energy

Printed text of the cut card. “Double Colorless Energy provides ColorlessColorless Energy.”

Forward 71.03% → 69.49%. -1.54 pp, gap SE 1.04%, -1.49 combined SE. Unweighted 83.86% → 82.65%. largest gains: Chris Brewer Lucario Hariyama +4.25 pp (weighted +0.31 pp), Mega Starmie +2.50 pp (weighted +0.16 pp); largest losses: Kecleon -3.25 pp (weighted -0.56 pp), Mill -5.50 pp (weighted -0.39 pp), Set T Standard 60 (Dragapult ex) -4.00 pp (weighted -0.28 pp).

On the reverse weights, the candidate records 69.72% and restoring the cut records 71.61%. +1.89 pp, gap SE 1.02%, 1.85 combined SE. Net -3.43 pp. largest gains: Kecleon +3.25 pp (weighted +0.55 pp), Mill +5.50 pp (weighted +0.46 pp), Set C Standard 60 (Clefairy / Mewtwo) +6.25 pp (weighted +0.33 pp); largest losses: Chris Brewer Lucario Hariyama -4.25 pp (weighted -0.23 pp), Mega Starmie -2.50 pp (weighted -0.13 pp).

Junk Arm recoveries per weighted game. Scoop Up Net 0.211, Survival Brace 0.050, Night Stretcher 0.029, Luxury Ball 0.017, Boss's Orders 0.010, Arven 0.007, Hilda 0.007, Poké Radar 0.006, Teammates 0.006, Rescue Scarf 0.005, Dual Ball 0.004, Parallel City 0.002, Colress's Tenacity 0.001, Nest Ball 0.001. Follow-up and setup counters per weighted game. Colorful Whip 5.371 → 5.373, KO after Brace 0.142 → 0.165, Luxury Ball 0.317 → 0.330, Scoop Up Net 0.674 → 0.906, Night Stretcher 0.541 → 0.581, Whip after Hilda 0.146 → 0.159. Largest changes in endings. win:foe_empty 21.74% → 19.78%, loss:prizes 15.30% → 16.57%, win:prizes 47.03% → 47.86%.

### Cut Kecleon

Printed text of the cut card. “Colorful Whip 30. Reveal any number of Pokémon from your hand, and this attack does 30 damage for each different type of Pokémon you revealed in this way.”

Forward 71.03% → 69.30%. -1.73 pp, gap SE 1.04%, -1.66 combined SE. Unweighted 83.86% → 82.17%. largest gains: Chris Brewer Lucario Hariyama +2.50 pp (weighted +0.18 pp), Set M Standard 60 (Mew ex / Spiky Energy) +1.00 pp (weighted +0.16 pp), Doll +0.50 pp (weighted +0.06 pp); largest losses: Kecleon -3.50 pp (weighted -0.60 pp), Mega Starmie -7.00 pp (weighted -0.46 pp), Set T Standard 60 (Dragapult ex) -6.00 pp (weighted -0.42 pp).

On the reverse weights, the candidate records 69.93% and restoring the cut records 72.23%. +2.30 pp, gap SE 0.99%, 2.32 combined SE. Net -4.03 pp. largest gains: Set C Standard 60 (Clefairy / Mewtwo) +10.00 pp (weighted +0.62 pp), Kecleon +3.50 pp (weighted +0.58 pp), Mega Starmie +7.00 pp (weighted +0.57 pp); largest losses: Chris Brewer Lucario Hariyama -2.50 pp (weighted -0.14 pp), Set M Standard 60 (Mew ex / Spiky Energy) -1.00 pp (weighted -0.14 pp), Doll -0.50 pp (weighted -0.06 pp).

Junk Arm recoveries per weighted game. Scoop Up Net 0.191, Survival Brace 0.048, Night Stretcher 0.043, Luxury Ball 0.019, Boss's Orders 0.012, Hilda 0.010, Arven 0.009, Parallel City 0.005, Rescue Scarf 0.005, Dual Ball 0.004, Teammates 0.003, Poké Radar 0.002, Colress's Tenacity 0.001, Nest Ball 0.000. Follow-up and setup counters per weighted game. Colorful Whip 5.371 → 5.311, KO after Brace 0.142 → 0.163, Luxury Ball 0.317 → 0.319, Scoop Up Net 0.674 → 0.879, Night Stretcher 0.541 → 0.583, Whip after Hilda 0.146 → 0.153. Largest changes in endings. win:foe_empty 21.74% → 20.20%, loss:empty 6.82% → 7.86%, loss:prizes 15.30% → 15.79%.

### Cut Survival Brace

Printed text of the cut card. “You can't have more than 1 ACE SPEC card in your deck.

If the Pokémon this card is attached to has full HP and would be Knocked Out by damage from an attack from your opponent's Pokémon, it is not Knocked Out, and its remaining HP becomes 10. Then, discard this card.”

Forward 71.03% → 68.18%. -2.85 pp, gap SE 1.03%, -2.76 combined SE. Unweighted 83.86% → 82.19%. largest gains: Doll +1.00 pp (weighted +0.13 pp), Celebi Mill +0.50 pp (weighted +0.02 pp); largest losses: Kecleon -12.75 pp (weighted -2.19 pp), Set C Standard 60 (Clefairy / Mewtwo) -9.75 pp (weighted -0.34 pp), Iron Thorns -3.75 pp (weighted -0.12 pp).

On the reverse weights, the candidate records 67.71% and restoring the cut records 71.17%. +3.46 pp, gap SE 1.03%, 3.35 combined SE. Net -6.31 pp. largest gains: Kecleon +12.75 pp (weighted +2.50 pp), Set C Standard 60 (Clefairy / Mewtwo) +9.75 pp (weighted +0.60 pp), Iron Thorns +3.75 pp (weighted +0.15 pp); largest losses: Doll -1.00 pp (weighted -0.11 pp).

Junk Arm recoveries per weighted game. Scoop Up Net 0.237, Night Stretcher 0.039, Luxury Ball 0.018, Boss's Orders 0.012, Hilda 0.010, Rescue Scarf 0.009, Teammates 0.008, Parallel City 0.008, Poké Radar 0.007, Arven 0.006, Dual Ball 0.003, Colress's Tenacity 0.001, Nest Ball 0.000. Follow-up and setup counters per weighted game. Colorful Whip 5.371 → 5.161, KO after Brace 0.142 → 0.005, Luxury Ball 0.317 → 0.328, Scoop Up Net 0.674 → 0.928, Night Stretcher 0.541 → 0.581, Whip after Hilda 0.146 → 0.154. Largest changes in endings. loss:prizes 15.30% → 17.91%, win:prizes 47.03% → 45.09%, win:foe_empty 21.74% → 20.92%.

### Cut Fezandipiti ex

Printed text of the cut card. “Once during your turn, if any of your Pokémon were Knocked Out during your opponent's last turn, you may draw 3 cards. You can't use more than 1 Flip the Script Ability each turn. Cruel Arrow 0. This attack does 100 damage to 1 of your opponent's Pokémon. (Don't apply Weakness and Resistance for Benched Pokémon.)”

Forward 71.03% → 68.09%. -2.94 pp, gap SE 1.04%, -2.83 combined SE. Unweighted 83.86% → 82.08%. largest gains: Doll +2.75 pp (weighted +0.35 pp), Celebi Mill +2.75 pp (weighted +0.09 pp), Iron Thorns +1.00 pp (weighted +0.03 pp); largest losses: Kecleon -7.00 pp (weighted -1.20 pp), Set M Standard 60 (Mew ex / Spiky Energy) -5.00 pp (weighted -0.78 pp), Set T Standard 60 (Dragapult ex) -7.50 pp (weighted -0.53 pp).

On the reverse weights, the candidate records 67.82% and restoring the cut records 71.31%. +3.49 pp, gap SE 1.03%, 3.37 combined SE. Net -6.43 pp. largest gains: Kecleon +7.00 pp (weighted +1.24 pp), Set M Standard 60 (Mew ex / Spiky Energy) +5.00 pp (weighted +0.78 pp), Set T Standard 60 (Dragapult ex) +7.50 pp (weighted +0.65 pp); largest losses: Doll -2.75 pp (weighted -0.30 pp), Iron Thorns -1.00 pp (weighted -0.03 pp).

Junk Arm recoveries per weighted game. Scoop Up Net 0.166, Survival Brace 0.035, Night Stretcher 0.028, Luxury Ball 0.018, Hilda 0.011, Boss's Orders 0.010, Arven 0.008, Teammates 0.007, Rescue Scarf 0.005, Parallel City 0.004, Poké Radar 0.004, Dual Ball 0.002, Colress's Tenacity 0.001. Follow-up and setup counters per weighted game. Colorful Whip 5.371 → 5.339, KO after Brace 0.142 → 0.146, Luxury Ball 0.317 → 0.319, Scoop Up Net 0.674 → 0.841, Night Stretcher 0.541 → 0.543, Whip after Hilda 0.146 → 0.157. Largest changes in endings. win:foe_empty 21.74% → 19.81%, loss:empty 6.82% → 8.42%, loss:prizes 15.30% → 16.81%.
