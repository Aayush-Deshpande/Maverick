# Paper 5: Learning together, and fewer false alarms

**Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation.** A. Sezgin, *Sensors* (MDPI), vol. 26, 2026. DOI 10.3390/s26206376. Indexed in Scopus.

## In one minute

Two ideas in one paper. First: several sites can train one AI together **without sharing their flight data**. Second: do not raise an alarm at once. If you wait half a second to see whether the problem stays, false alarms fall from 66 to 8 per hour. We use the second idea.

## Terms you need

| Term | Meaning |
|---|---|
| Telemetry | Data that an aircraft sends: speed, position, angles and so on |
| Weights | The trained parameters θ of the network. In federated learning only these travel |
| Federated learning | Each client trains locally for a few epochs, the server averages the weights (FedAvg) and sends the result back. Raw data never leaves the client |
| FedAvg | θ = Σ (n_k / n) · θ_k: the average of the client weights, weighted by the number of samples |
| Client | One participant in federated learning |
| LSTM | Recurrent network with a cell state. Three gates (forget, input, output), each a small sigmoid layer, control what is deleted, written and passed on. That avoids the vanishing gradient of a plain RNN |
| Self-supervised | The target comes from the data itself, here the next time step. No labels needed |
| Threshold | The limit where an alarm starts |
| Persistence | How long the value must stay above the limit |
| AUC | Area under the ROC curve: the probability that a random anomaly gets a higher score than a random normal sample. 0.5 is guessing. Independent of the threshold |
| Flight-disjoint | A flight is either in the training or in the test, never in both |
| Detection delay | Time from the start of the failure to the alarm |

## The problem

Flight data is sensitive, especially in defence. Nobody wants to send it to one central place. And a detector that raises false alarms all the time gets switched off.

## How it works, step by step

1. **Data:** ALFA, a public data set of a real UAV. 47 flights: 36 with a failure started on purpose (23 engine, the others rudder, elevator and aileron), 11 normal ones. Together 82 minutes.
2. **13 clients:** the flights are sorted into 13 groups by recording session. Important: these are **not** 13 different aircraft. The federated setting is simulated.
3. **Network:** a small LSTM reads 5 seconds of 52 signals and predicts the next moment.
4. **Score:** the prediction error. Large error means something unusual.
5. **Federated training:** 20 rounds. In each round every client trains for a short time, then the weights are averaged.
6. **Alarm:** the error must be above the limit **and stay there** for a certain time.

## The results, and what the numbers mean

**Learning together:**

| Training | AUC | Failed flights found |
|---|---|---|
| Each client alone | 0.889 | 65 % |
| **Federated** | **0.908** | **83 %** |
| All data in one place | 0.904 | 84 % |

So federated is about as good as putting all data together. The small differences are not significant.

**Waiting before the alarm** (same network, same limit, only the waiting time changes):

| Waiting time | False alarms per hour | Failed flights found | Delay |
|---|---|---|---|
| 0 seconds | 66 | 87 % | 0.7 s |
| **0.5 seconds** | **8** | 83 % | 3.4 s |

So waiting has a price: a few failures are missed and the alarm comes later. The goal of one false alarm per hour was **not** reached with any setting.

## Deeper: how it works technically

- **Model:** one LSTM layer with 64 units, window of 50 samples (5 s at 10 Hz), 52 channels, one linear output layer. Score = MSE of the next-step forecast.
- **Federated setup:** 20 rounds, 2 local epochs, 13 clients. The data is non-IID, because the sessions differ. FedProx (extra term that keeps clients close to the global model) brought nothing here.
- **Threshold:** 0.99 quantile of the calibration scores with a rolling baseline. One global threshold gave fewer false alarms than one per client (66 against 202 per hour).
- **Event precision** at the 0.5 s setting: 0.85, so 85 of 100 alarms were real. Without waiting only 0.43.
- **Evaluation:** 3-fold, flight-disjoint, 5 seeds, bootstrap over whole flights.

## Weak points

- Only 11 normal flights. So the false alarm rate is a rough value.
- The failures were started on purpose, and the clients are only simulated.
- Federated learning alone does not guarantee privacy. Weights can also reveal something.

## Our slide, part by part

- **Drawing:** each site trains on its own data → share the weights, not the flights → common LSTM → still high? wait half a second → alarm.
- **Chart:** 66 against 8 false alarms per hour. 66 per hour is more than one every minute. Nobody can work like that.
- **What we took (green box):** only the waiting, **not** federated learning.

**You can say:** "You know a smoke detector that screams every time you cook. After a week you take the battery out. The same happens with engine alarms. This detector raised 66 false alarms per hour. Then the author waited just half a second to see if the problem stays, and it was 8. We use the same idea: our system checks the engine once per second, and an alarm needs three unusual checks in the last five."

## What it has to do with ANUMAAN

- **Used:** the waiting rule. `PersistenceGate` in `detector.py`: 3 of the last 5 checks.
- **Not used:** federated learning. There is an experiment in our repository, but the running program does not load it. Say clearly: next step.

## Questions that may come

1. **Why 3 of 5 and not 5 of 5?** One normal value in between should not stop a real alarm. 3 of 5 is a compromise between fast and calm.
2. **Did you test other values?** We set it from the idea of about three seconds of waiting. It is marked as an assumption in our settings.
3. **Is federated learning safe?** Raw data stays at home, but it is not a full guarantee. The author says this too.
4. **Why is AUC not enough?** It says how well the score separates, but not how often the alarm rings per hour.
5. **Your own false alarms?** On 17 hours of real NASA flights the main alarm came 5 times by mistake and was silent 99.8 % of the time.

## If you remember only one sentence

A short wait before the alarm removes most false alarms, but the alarm comes a little later.
