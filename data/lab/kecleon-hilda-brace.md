# Kecleon with Hilda and Survival Brace

The candidate exchanges the one Neutralization Zone for one Survival Brace. The control is the [Hilda for Penny trial](kecleon-hilda.md). Both have 60 cards, one Hilda and one Penny.

Seed `20261231` with 400 games per seat. The candidate uses the Hilda trial's card order with the replacement in the Zone slot. Each seat starts its own generator. The streams can diverge as play changes. The Kecleon mirror uses the Hilda lab's original pre-Hilda opponent.

The 11 active matchups had 92.96% of the Hilda lab's starting weight. The parked rates are the historical 0-Hilda estimates used by the Penny row. Parked matchups were held at those rates (d60, t60, g, t-unl, s60, h, g30). The Set M control replay matched the historical wins, endings and Whip counts in both seats.

| Matchup | Weight | Zone A | Zone B | Zone avg. | Brace A | Brace B | Brace avg. | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Set M Standard 60 (Mew ex / Spiky Energy) | 19.10% | 43.50% | 48.25% | 45.88% | 45.75% | 48.50% | 47.12% | +1.25 pp |
| Kecleon | 16.76% | 52.25% | 52.75% | 52.50% | 67.25% | 66.50% | 66.88% | +14.37 pp |
| Doll | 16.51% | 53.75% | 50.25% | 52.00% | 53.00% | 53.25% | 53.12% | +1.12 pp |
| Mill | 8.59% | 75.75% | 78.00% | 76.88% | 77.00% | 75.50% | 76.25% | -0.63 pp |
| 二森林 | 6.91% | 81.00% | 82.50% | 81.75% | 82.50% | 77.00% | 79.75% | -2.00 pp |
| Celebi Mill | 5.45% | 82.75% | 82.75% | 82.75% | 81.25% | 81.75% | 81.50% | -1.25 pp |
| Set C Standard 60 (Clefairy / Mewtwo) | 4.48% | 84.25% | 81.75% | 83.00% | 89.25% | 90.25% | 89.75% | +6.75 pp |
| Mega Starmie | 4.11% | 89.50% | 90.25% | 89.88% | 85.75% | 86.00% | 85.88% | -4.00 pp |
| Worlds 2026 Hedrick Dragapult | 3.98% | 85.75% | 86.25% | 86.00% | 83.50% | 85.25% | 84.38% | -1.62 pp |
| Chris Brewer Lucario Hariyama | 3.85% | 88.25% | 86.75% | 87.50% | 87.75% | 87.75% | 87.75% | +0.25 pp |
| Iron Thorns | 3.23% | 92.50% | 91.75% | 92.12% | 91.50% | 91.50% | 91.50% | -0.62 pp |

Weighted Zone 66.80% ± 0.57%. Weighted Brace 69.44% ± 0.56%. Change +2.64 pp with an estimated SE of 0.80% over replayed matchups.

## Sequence counts

Whip and KO columns count the turn immediately after the save. A KO means Colorful Whip itself knocked out the opposing Active. The blocker line requires the protected Pokémon to survive until Kecleon's next turn.

| Scope | Games | Brace attached (blocker) | Arven finds | Teammates finds | Kecleon save | Next Whip | Whip KO | Blocker save | Next Whip | Whip KO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Set M | 800 | 664 (80) | 323 | 188 | 392 | 316 | 195 | 79 | 44 | 17 |
| Active field | 8,800 | 6787 (271) | 4206 | 691 | 2332 | 1918 | 1207 | 235 | 117 | 65 |

## Check against the current Kecleon lock

A separate comparison used the live Hilda/Penny lock as the opponent and the live card order on both sides. Both subject lists used the same seed and 400 games per seat. The older mirror remains the one used in the weighted Hilda comparison above.

| Subject | A wins | B wins | Mean |
| --- | ---: | ---: | ---: |
| Neutralization Zone | 208/400 | 192/400 | 50.00% |
| Survival Brace | 260/400 | 262/400 | 65.25% |

The current mirror gained +15.25 pp. The original mirror accounted for +2.41 pp of the weighted gain. Set M gained +1.25 pp with an estimated SE of 2.49%. The Set M sequence counts show how often a protected Pokémon bought a turn, and the win-rate estimate has more sampling uncertainty than the mirror result.

## 400-game Set M recheck

The revised pilot checks for counters from the opposing Active before searching for and attaching Brace. If this turn's hit would make the wearer lose full HP, Brace can go to a full-HP backup or stay in hand. A blocker can still wear it when it can stay at full HP. An attached Brace becomes active again once its wearer returns to full HP.

The named swap still exchanges Neutralization Zone for Survival Brace. The recheck uses seed `20261231` and 200 games in each seat, for 400 games total. The control and field weights come from the saved Hilda/Penny trial. Other candidate cells are reused because Set M is the only active opponent with these recoil effects.

| Set M | A wins | B wins | Rate |
| --- | ---: | ---: | ---: |
| Zone, saved | 174/400 | 193/400 | 45.88% |
| Brace, revised | 96/200 | 92/200 | 47.00% |

Set M changes +1.12 pp with SE 3.05%. The revised Brace pilot recorded 203 damaging Whips on the turn after a save and 137 direct Knock Outs on those Whips.

The fixed-weight estimate changes from 66.80% to 69.41% (+2.61 pp, SE 0.87%). Restoring Neutralization Zone with the candidate's loss weights changes 70.11% to 68.33%, a difference of -1.79 pp with SE 0.84%. Paradox check: one direction gains.

## 400 games per active matchup

Each active matchup has 200 games per seat at seed `20261231`. Set M uses the 400-game recheck above. The other active matchups were replayed with the same pilot and card order. The Zone control, pre-Hilda mirror opponent, and frozen weights come from the original Hilda comparison. The seven parked matchups keep their stored rates.

| Matchup | Weight | Zone | Brace wins A + B | Brace | Change | SE | Brace saves | Next-turn Whip KOs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Set M Standard 60 (Mew ex / Spiky Energy) | 19.10% | 45.88% | 96 + 92 | 47.00% | +1.12 pp | 3.05% | 260 | 137 |
| Kecleon | 16.76% | 52.50% | 135 + 127 | 65.50% | +13.00 pp | 2.96% | 260 | 179 |
| Doll | 16.51% | 52.00% | 99 + 99 | 49.50% | -2.50 pp | 3.06% | 0 | 0 |
| Mill | 8.59% | 76.88% | 154 + 154 | 77.00% | +0.12 pp | 2.58% | 0 | 0 |
| 二森林 | 6.91% | 81.75% | 161 + 153 | 78.50% | -3.25 pp | 2.46% | 0 | 0 |
| Celebi Mill | 5.45% | 82.75% | 162 + 161 | 80.75% | -2.00 pp | 2.38% | 0 | 0 |
| Set C Standard 60 (Clefairy / Mewtwo) | 4.48% | 83.00% | 178 + 184 | 90.50% | +7.50 pp | 1.98% | 291 | 171 |
| Mega Starmie | 4.11% | 89.88% | 171 + 172 | 85.75% | -4.13 pp | 2.05% | 125 | 37 |
| Worlds 2026 Hedrick Dragapult | 3.98% | 86.00% | 166 + 168 | 83.50% | -2.50 pp | 2.22% | 35 | 14 |
| Chris Brewer Lucario Hariyama | 3.85% | 87.50% | 177 + 172 | 87.25% | -0.25 pp | 2.04% | 228 | 70 |
| Iron Thorns | 3.23% | 92.12% | 180 + 189 | 92.25% | +0.12 pp | 1.64% | 113 | 51 |

Weighted Zone 66.80%. Weighted Brace 68.52%. 正向提升 +1.72 pp with SE 0.98%.
With the candidate's loss weights, restoring Zone moves 68.98% to 68.11%. 负向提升 -0.87 pp with SE 0.95%. 悖论提升 no.
