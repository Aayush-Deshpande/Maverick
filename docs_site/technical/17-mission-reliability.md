# Mission Reliability Enhancement

PS-26054's title names three specific outcomes: health monitoring, fault prediction, and **mission reliability enhancement**. The first two are answered by the detection and prognostics layers. The third turns the engine's condition into decisions about the flight: will a limit be reached before the mission ends, which parts carry extra load, and which airfield can be reached if the engine stops.

## The mission outlook

| Question | Answer in the application | Based on |
|---|---|---|
| Will an engine limit be reached before the mission ends? | A probability with a 95 % range | The twin's predicted time to each limit |
| What gives way first? | The reading that reaches its limit first; without one, the part most loaded by the suspected fault | The same prediction, and the diagnosis |
| Which parts carry extra load? | A list with the physical reason | The diagnosed fault and its path through the engine (`configs/reliability.json`) |
| Will the engine keep running? | For Rotax engines, 99.7 % over 18 hours (99.7 to 99.8 %): an average healthy engine. For the two diesels, **no data** | 87 in-flight failures at 1.56 per 10,000 hours, ATSB report AR-2013-107 |

**How the probability is computed.** Each predicted limit crossing ([Remaining Useful Life](14-remaining-useful-life.md)) becomes a lognormal time: its median is the prediction, its 95 % range is the predicted interval. 4,000 simulated missions draw a time for each. A crossing inside the mission ends that trial. The share of trials without one is the result, with a Wilson score interval. It reacts to every fault that moves a reading toward a limit.

**Where the failure rate comes from.** Until December 2026 the application used failure rates we had chosen ourselves. The search for a published one:

- NASA/CR-2001-210647 publishes Weibull ages from the logbooks of 33 light aircraft. Its engine curve is fitted to 864 logged part repairs as if each were a separate engine's life. Used as a failure probability it would make engines look far safer than they are, so it is not used.
- The Australian Transport Safety Bureau's report AR-2013-107 counts total engine failures, losses of power and rough running in flight, against hours flown, for light aeroplanes from 2009 to 2014. Rotax: 87 events, 1.56 per 10,000 hours. **Used.** It covers all Rotax engines including two-strokes, and no unmanned aircraft.
- No independent rate was found for the two diesel engines.

The chance of no power loss is exp(-rate x hours), with the 95 % range of a count of 87. It is an average for a healthy engine, so it **disappears as soon as a fault is suspected or a limit is being approached**.

## How fast each part is being used up

`backend/prognose/life_use.py` compares each part with the healthy engine **in the same flight condition**: 1 is normal, 2 is used up twice as fast. Every cylinder has its own value from its own sensor. See [Degradation Modeling](13-degradation-modeling.md).

---

## If the engine stops

Then the only question left is which airfield the aircraft can still reach. ANUMAAN works out the glide range from the aircraft's height, position, headwind and glide performance, and checks the path against real terrain. Each airfield gets one of four answers: reachable, marginal, blocked by terrain, or out of reach.

The terrain check matters. From 20,000 ft over the Ladakh range, a calculation by distance alone would call both Leh and Thoise reachable. The ridges in between say otherwise.

The method, the assumed airframe values and the measured examples are in [Missions, Recording and Replay](16-mission-planning.md), section 7.

---

## Related Systems

- [Mission Planning](16-mission-planning.md)
- [Degradation Modeling and Wear Kinetics](13-degradation-modeling.md)
- [Operator Ground Control Station](20-operator-gcs.md)
- [Validation and Experiments](21-validation-and-experiments.md)
