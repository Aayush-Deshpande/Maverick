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

## Aerodynamic Coupling: Glide Polar Reachability Cone Engine

If propulsion health degrades to critical levels ($HI_{\text{eng}} < 0.20$ or impending loss of power), the system instantly transitions from passive monitoring to active **Aircraft Reachability Decision Support**:

```mermaid
flowchart TB
    UAV["Aircraft at Altitude z_alt, Position (x0, y0)"]
    Polar["Power-Off Glide Polar: (L/D)_max<br/>V_glide = sqrt(2*W / (rho * S * C_L_opt))"]
    Wind["Local Ambient Wind Vector W(z)<br/>Speed & Heading"]
    
    UAV --> Polar
    UAV --> Wind
    Polar --> Cone["Dynamic 3D Reachability Glide Cone<br/>R_reach(psi) = z_alt * (L/D)_eff(psi)"]
    Wind --> Cone
    
    Cone --> Ranking["Airfield Reachability Ranking & HUD<br/>1. AFS Leh Runway 07: Reachable (+4,200 ft margin)<br/>2. FOB Nyoma Strip: Reachable (+1,100 ft margin)<br/>3. Highway Strip: Out of Range (-800 ft deficit)"]
    Ranking --> HUD["1-Click Tactical Divert on Pilot HUD"]
```

### 1. Unpowered Aerodynamic Glide Equations
For a fixed-wing MALE UAV (e.g., Tapas-BH-201 with wing area $S$, aspect ratio $AR$, and zero-lift drag coefficient $C_{D0}$):

$$C_L = \frac{2 \cdot W_{\text{uav}}}{\rho_0(z) \cdot v_{\text{tas}}^2 \cdot S}, \quad C_D = C_{D0} + \frac{C_L^2}{\pi \cdot AR \cdot e}$$

The maximum lift-to-drag glide ratio is:
$$\left(\frac{L}{D}\right)_{\max} = \frac{1}{2 \cdot \sqrt{C_{D0} \cdot \frac{1}{\pi \cdot AR \cdot e}}}$$

Under an ambient wind vector $\mathbf{W} = [W_x, W_y]^T$, the maximum glide ground range along bearing $\psi$ is:
$$R_{\text{glide}}(\psi) = z_{\text{alt}} \cdot \left(\frac{L}{D}\right)_{\max} \cdot \left( 1 + \frac{W_x \cos\psi + W_y \sin\psi}{V_{\text{best-glide}}} \right)$$

### 2. Emergency Airfield Reachability Ranking
The engine evaluates all designated airbases, forward operating strips, and emergency landing zones within $150\text{ km}$:

$$\Delta z_{\text{margin}, i} = z_{\text{alt}} - \frac{d_i}{\left(\frac{L}{D}\right)_{\text{eff}}(\psi_i)} - z_{\text{runway}, i}$$

Airfields with positive arrival altitude margin ($\Delta z_{\text{margin}, i} > 500\text{ m}$ / $1,640\text{ ft}$) are highlighted in green on the pilot's tactical HUD, offering an instantaneous 1-click divert routing vector.

---

## Related Systems

- [Mission Planning](16-mission-planning.md)
- [Degradation Modeling and Wear Kinetics](13-degradation-modeling.md)
- [Operator Ground Control Station](20-operator-gcs.md)
- [Validation and Experiments](21-validation-and-experiments.md)
