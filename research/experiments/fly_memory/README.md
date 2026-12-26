# Fly-inspired fault memory: does a "gut feeling" help the diagnosis?

**Evidence: SIMULATION**, 26 Dec 2026. In the app as D92 (advice only).

## Idea
The published fly circuit (Dasgupta 2017) ignores the size of a deviation. That hurt detection (8.8 % caught, see ../fly_detector) but suits recognition: a mild and a severe case should "smell" the same. One memory per fault, taught from a few recorded alarms, extended by one example per signed-off repair.

## Result 1: alone it is not better than the Bayesian isolator
First guess correct on 142 engine faults, unseen tails. "Nearest" = nearest neighbour in the first laboratory test.

| Test | Isolator | Memory as in the app |
|---|---|---|
| Strong faults (tail 2001) | 101 | **108** |
| Half strength (2002) | **110** | 89 |
| Other flight condition (2003) | **97** | 93 |

**A mistake worth keeping:** the first laboratory test gave 112, 99 and 103. It was unfair: every fault sat on cylinder 2 and the memory knew only cylinder 2, while the isolator had to consider all of them.

## Result 2: agreement is a trust signal
Isolator confident (posterior >= 0.7), engine and sensor faults together:

| Tail | Cases | Right overall | Memory agrees: right | Memory differs or unfamiliar: right |
|---|---|---|---|---|
| 1000 (used to set the threshold) | 248 | 84 % | 181: 96 % | 67: 52 % |
| 2001 strong | 195 | 86 % | 155: **98 %** | 40: **40 %** |
| 2002 half | 186 | 93 % | 138: **97 %** | 48: **81 %** |
| 2003 other condition | 188 | 86 % | 141: **95 %** | 47: **60 %** |

**Controls.** Taking the same number of cases by the isolator's own confidence: right in 88, 99 and 92 % against 98, 97 and 94 % for agreement. So agreement helps clearly on strong faults, slightly in another condition, and not on mild faults. Plain nearest neighbour as the second method: 95, 96 and 92 %. **The value is in having a second, different method, not in the fly.**

## Result 3: unknown faults
With a fault removed from the memory, 46 to 51 % of its cases are called unfamiliar, while 86 to 94 % of known faults stay familiar. 6 to 10 % of random patterns pass as familiar.

## Limits
One simulator made the lessons and the tests. No significance test yet. The disagreement cases are few (40 to 48 per tail). Nothing here was measured on a real engine.

## Reproduce
`scripts/diagnose/gen_fly_lessons.py` (Beta) makes the lessons; the regenerated files matched the evaluated ones in 426 of 439 recordings and gave the same scores. The scripts here read recorded runs from D:/AI/handoff/fly_id (made by gen_runs*.py).
