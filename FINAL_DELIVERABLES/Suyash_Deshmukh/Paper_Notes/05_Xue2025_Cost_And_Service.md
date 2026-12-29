# Paper 5: From a forecast to a decision

**Predictive maintenance programs for aircraft engines based on remaining useful life prediction.** Xue and others, *Scientific Reports* (Nature portfolio), vol. 15, 2025. DOI 10.1038/s41598-025-19957-w. Indexed in Scopus.

## In one minute

A forecast alone does not repair anything. Service too early wastes life, too late risks a failure. The authors predict the remaining life with a Transformer and an LSTM together. When the prediction falls below a limit, the engine is serviced. They try many limits, calculate the total cost of a mission and take the cheapest. Result: about 12 % cheaper than service on fixed dates.

## Terms you need

| Term | Meaning |
|---|---|
| Periodic maintenance | Service on fixed dates, for example every 5 hours, no matter how the engine is |
| Predictive maintenance | Service when the forecast says it is time |
| Corrective maintenance | Repair after the failure. Very expensive |
| Threshold | The limit where the service starts, for example "fewer than X flights left" |
| Transformer | Self-attention over the whole sequence: every time step compares itself with every other one. Parallel and good for long dependencies, but the cost grows with the square of the length |
| LSTM | Recurrent network with a cell state. Three gates (forget, input, output), each a small sigmoid layer, control what is deleted, written and passed on. That avoids the vanishing gradient of a plain RNN |
| Bayesian optimization | Fits a probabilistic model to the results so far and picks the next settings where an improvement is most likely |
| Availability | The share of time in which the engine can be used |
| Total cost | Flying plus service plus repairs |

## The problem

Fixed dates are safe but wasteful. Waiting too long is cheap until something breaks. Where is the best point?

Think of the oil change of a motorbike: every week is a waste of money, never is a breakdown on the highway.

## How it works, step by step

1. **Forecast:** Transformer and LSTM together predict the flights left (NASA C-MAPSS).
2. **Cost list (assumed):**

| Event | Cost | Time |
|---|---|---|
| One hour of flying | 10 | |
| Regular check every 5 hours | 10 | |
| Planned change of the engine | 20 | 0.5 h |
| Repair after a failure | 100 | 5 h |

3. **Try different limits:** a low limit uses the engine longer, but the risk grows. A high limit is safe, but wastes life.
4. **Simulate missions** of 1,000, 2,000 and 3,000 hours and add up everything.
5. **Take the limit** with the lowest cost.

## The results, and what the numbers mean

For a mission of 1,000 hours (first data set):

| Strategy | Cost | Availability |
|---|---|---|
| Fixed service dates | **11,635** | 98.8 % |
| Service by forecast | **10,250** | 99.4 % |

(11,635 − 10,250) ÷ 11,635 = 11.9 % cheaper. For longer missions the advantage was smaller: about 2 % for 2,000 hours and 4 % for 3,000 hours. The numbers have no currency, because the prices are assumed.

## Deeper: how it works technically

- **Trans-LSTM:** the Transformer encoder finds long-range dependencies, the LSTM the local order. Hyperparameters with Bayesian optimization.
- **Cost per engine:** C = C_p if it is changed before the failure, C = C_c if it fails first. Total cost = sum over all engines that are needed for the mission.
- **Availability** = MTBF / (MTBF + mean repair time).
- **The threshold δ** is found by simulating the mission for every δ and taking the minimum. That is a one-dimensional optimization and no learning.
- **Exact values, first data set:** 1,000 h: 10,250 against 11,635. 2,000 h: 20,730 against 21,210. 3,000 h: 31,170 against 32,600.
- **Our Monte Carlo:** for each reading with a predicted crossing we draw a log-normal time whose median is the prediction and whose 95 % range is the predicted interval. A trial fails if the earliest crossing is before the end of the mission.

## Weak points

- The prices are assumed. With other prices the result changes.
- Spare parts, people and workshops are left out.
- Simulated engines.
- The comparison with a check every 5 hours is easy to beat.

## Our slide, part by part

- **Drawing:** engine data → Transformer and LSTM → below the limit? too early or too late → service at the best moment.
- **Chart:** 11,635 against 10,250. Lower is better. Say "cost units, not rupees or dollars".

**You can say:** "You can change the oil of your bike every week. Safe, but a waste of money. Or never, until it stops on the highway. The best moment is somewhere in between. This paper calculates it. With the AI forecast, a 1,000 hour mission costs about 12 percent less than with fixed service dates. The prices are assumed, so take the idea and not the exact number."

## What it has to do with ANUMAAN

- **What we took:** a forecast has to end in a decision.
- **How we do it:**
  1. **Monte Carlo:** we simulate the rest of the mission 4,000 times and count how often no limit is reached.
  2. **Status:** GO, ADVISORY, CAUTION or NO-GO.
  3. **Work order:** what the workshop should check.
- **Difference:** we do not calculate costs. There is an economics part in our repository, but the running program does not use it. Do not claim it.

## Questions that may come

1. **Why don't you calculate the cost?** We have no real prices. An invented price would give an invented result.
2. **What is Monte Carlo?** Try it many times with random numbers and count.
3. **Why 4,000 times?** Enough for a stable result (the error is below about 1.6 percentage points) and fast enough to repeat it every 30 seconds.
4. **What does 100 % mean in your mission outlook?** We see no limit coming. It does not mean that nothing can happen.
5. **Who decides in the end?** The operator. ANUMAAN only gives advice.

## If you remember only one sentence

A forecast is only useful if it ends in a decision: fly on, come back or repair.
