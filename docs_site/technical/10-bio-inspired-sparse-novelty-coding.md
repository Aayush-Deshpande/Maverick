# Bio-Inspired Sparse Novelty Coding

Before ANUMAAN can diagnose a fault it has to answer a cheaper question: does this engine look the way it normally looks? Bio-Inspired Sparse Novelty Coding is one of the three detectors that answer it on every tick. It is modelled on the way a fruit fly decides whether a smell is new.

It learns only from healthy running. That matters here, because we found no public data of these engine types failing.

---

## The idea from the fly

A fly's smell circuit spreads about fifty input channels onto roughly two thousand neurons, each listening to only a few inputs. One inhibitory neuron then silences all but the most active few percent. What is left is a sparse pattern: similar smells give similar patterns. Synapses that have seen a pattern before respond less, so an unfamiliar pattern stands out.

Computer science knows the first part as **FlyHash** (Dasgupta, Stevens and Navlakha, *Science* 2017) and the novelty part as a variant of a Bloom filter (Dasgupta, Sheehan, Stevens and Navlakha, *PNAS* 2018). ANUMAAN did not invent either.

## The flaw we found, and the fix

Keeping only the strongest few percent records *which* inputs stand out, not *how much*. A deviation and the same deviation ten times larger give exactly the same pattern. For smells that is useful: a scent is the same scent when it is stronger. For an engine it is not, because a small deviation is noise and a large one is a fault.

ANUMAAN's scorer changes the input in two ways:

1. **Whitening.** Engine readings rise and fall together. That shared movement, learned from healthy data, is removed, so a reading that breaks the pattern stands out.
2. **A constant reference.** Thirteen fixed inputs are added beside the thirteen features. Small deviations lose the competition to the reference; large ones win it. The pattern now depends on size.

## How it works

```mermaid
flowchart LR
    A[13 residual features] --> B[Whiten on healthy data]
    B --> C[Add constant reference]
    C --> D[Expand to 520 units<br/>6 random inputs each]
    D --> E[Keep the top 5 %<br/>26 units]
    E --> F[How often was each unit<br/>active in healthy running?]
    F --> G[Novelty score]
```

The features $\mathbf{z} \in \mathbb{R}^{13}$ are the calibrated residuals described in [Residual Analysis](08-residual-analysis.md): cylinder temperatures summarised by mean, maximum, minimum and spread, plus five scalar channels. With the healthy mean $\boldsymbol\mu$ and covariance $\boldsymbol\Sigma$ (Ledoit-Wolf shrinkage):

$$
\mathbf{x} = \left[\, \boldsymbol\Sigma^{-1/2}(\mathbf{z} - \boldsymbol\mu)\; ;\; 4 \cdot \mathbf{1}_{13} \,\right], \qquad
A = \operatorname{Top}_{26}(\mathbf{W}\mathbf{x})
$$

$\mathbf{W}$ is a fixed random matrix (520 rows, 6 non-zero entries each), set by a seed and never trained. If $f_i$ is the share of healthy frames in which unit $i$ was active, the score is

$$
\text{novelty} = 1 - \frac{1}{|A|} \sum_{i \in A} \min\!\left(1, \frac{f_i}{0.05}\right)
$$

An alarm needs the score above a split-conformal threshold set on held-out healthy frames, and three such frames out of five. It costs about 0.1 ms per frame. Code: `FlyMagnitudeScorer` in `backend/detect/scorers.py`.

## Measured

**On its own (SIMULATION).** Five engines, five unseen tails each, every applicable registry fault at three severities. "Caught" is the share of fault samples above the level that 1 % of healthy samples exceed.

| Detector | Caught |
|---|---|
| Published FlyHash scorer | 8.8 % |
| **ANUMAAN's version** | **40.8 %** |
| Mahalanobis distance | 40.9 % |
| k-nearest neighbours | 42.6 % |
| Isolation forest | 20.1 % |

About half the fault runs never raise an alarm with any of these detectors, because many registry faults barely move the thirteen features.

**In the full application (SIMULATION).** Replacing the published scorer with this one changed no diagnosis, highlighted part or status in 426 paired fault injections. It finds the same faults as the two statistical detectors beside it.

**On real flights.** With simulated fault effects added to NASA ACES recordings of a Rotax 914, it caught 9 to 11 %, and Mahalanobis distance and k-nearest neighbours 6 to 11 %. All are weak on that data, and the differences were not tested for significance.

## What we do not claim

- It is not more accurate than standard detectors. It matches Mahalanobis distance.
- The *real* wiring of a fly brain does not help. A recurrent network wired from a published fly connectome scored the same as one wired at random, so the application uses random wiring.
- Others have applied fly-inspired detectors to machine data, and have described the same size flaw.

---

## Related Systems

- [The AI and ML Architecture](09-ai-ml-architecture.md)
- [Residual Analysis](08-residual-analysis.md)
- [Fault Diagnosis](11-fault-diagnosis.md)
