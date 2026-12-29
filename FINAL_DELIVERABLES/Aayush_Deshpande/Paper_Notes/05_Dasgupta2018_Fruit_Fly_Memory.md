# Paper 5: How a fruit fly notices something new

**A neural data structure for novelty detection.** S. Dasgupta, T. C. Sheehan, C. F. Stevens and S. Navlakha, *Proceedings of the National Academy of Sciences (PNAS)*, vol. 115, 2018. DOI 10.1073/pnas.1814448115. Indexed in Scopus.

## In one minute

A fruit fly knows at once if a smell is new. Its brain turns the smell into a small pattern of active cells, like a **fingerprint**. If the fly knows the fingerprint, it stays calm. If not, it reacts. The authors show that this works like a famous trick from computer science, the **Bloom filter**, only smarter. We use the same idea to notice new patterns in engine readings.

## Terms you need

| Term | Meaning |
|---|---|
| Neuron | A nerve cell. It is active (it *fires*) or quiet |
| Novelty detection | Finding out if something was never seen before |
| Hash | A function that maps a big input to a short code |
| Bloom filter | A very small memory that answers only one question: have I seen this before? Google uses such filters to check if a web page was already visited |
| Random projection | Mixing the inputs with random connections |
| Winner-take-all | Keep only the k largest activations and set the rest to 0 |
| Sparse | Almost all entries are zero, here 95 % |
| Synapse | The connection between two nerve cells. It can get weaker or stronger |
| Kenyon cells | The name of the 2,000 cells in the fly brain |

## The problem

An animal has to know quickly if something is new, because new can mean danger or food. The brain of a fly is tiny. How can it do this with so little memory?

## How it works, step by step

1. **Smell:** about 50 types of sensor cells in the nose react, each with a different strength.
2. **Make all smells equally strong:** the brain removes the total strength. Strong or weak coffee is still coffee.
3. **Spread out:** the 50 signals go to about 2,000 cells. Each of them listens to only about 6 inputs, chosen at **random**.
4. **Winners only:** the strongest 5 %, about 100 cells, stay on. This is the fingerprint. Similar smells get similar fingerprints.
5. **Remember:** each active cell is connected to an output cell. When a smell has been experienced, these connections get **weaker**.
6. **Test:** when a smell comes, add up its connections.
   - All weak: the smell is known, the answer is small.
   - Many still strong: the smell is new, the answer is big.

**Better than a normal Bloom filter in three ways:** it says *how* new something is and not only yes or no. Similar smells count as half known. And it slowly forgets.

## The results, and what the numbers mean

- The authors compared their model with measured reactions of real flies. The correlation was −0.94: the more cells two smells share, the weaker the reaction. (−1 or +1 would be a perfect relation, 0 none.)
- As an algorithm it was better than two older filters on several data sets.
- Nothing has to be trained. The connections are random and stay as they are.

## Deeper: how it works technically

- **Locality-sensitive hashing:** similar inputs get overlapping codes. Classic LSH **reduces** the dimension, the fly **expands** it from 50 to 2,000 and then makes it sparse.
- **Update rule:** active synapses w ← w·δ (weaker), inactive ones w ← w + ε (slowly recover). Novelty = mean weight of the active synapses.
- **Our detector in formulas:** x = [Σ^(−1/2)·(z − μ) ; 4·1₁₃], code = Top26(W·x), novelty = 1 − mean(min(1, f_i / 0.05)), where f_i is how often cell i was active in healthy running. W is a fixed random 520 × 26 matrix.
- **Whitening** with Σ^(−1/2) removes the correlation between the readings. Σ is estimated with Ledoit-Wolf shrinkage, which is stable for little data.
- **The size trick:** the constant 4 stands for 4 standard deviations. Deviations far below it lose the winner-take-all against the constants.
- On the fruit fly odour data the correlation with the true novelty was 0.66, for the older distance-sensitive filter 0.54.

## Weak points

- **Step 2 is a problem for us.** It removes the strength. For a smell that is good, for an engine it is not: a small deviation is noise, a big one is a fault.
- Nobody had tried it on engines in this paper.

## What we changed

1. **Remove the normal movement:** engine readings rise and fall together. We take this shared movement away first (*whitening*).
2. **Add a comparison:** besides the 13 engine values we give 13 fixed values. A small deviation loses against them, a big one wins. So the fingerprint now also depends on the size.

| Method, on simulated faults | Faulty readings noticed (with 1 false alarm per 100 healthy ones) |
|---|---|
| Original fly idea | 9 % |
| **Our version** | **41 %** |
| Mahalanobis distance (classic statistics) | 41 % |

So our change helped a lot, but the result is **as good as** classic statistics, not better. About half of the faults move the readings so little that no method sees them in a single second.

## Our slide, part by part

- **Drawing:** smell (50 neurons) → spread out (2,000 neurons, random) → fingerprint (strongest 5 %) → seen before? → new: strong response.
- **Chart:** this is **our own** result and not from the paper. 9 % before, 41 % after our change.
- **"41 % means: 41 of 100 faulty readings were noticed."** Each reading is one second. A fault lasts many seconds, so there are many chances.

**You can say:** "Now something different: a fruit fly. Its brain is tiny, but it knows at once if a smell is new. The smell goes to 2,000 cells, and only the strongest five percent stay on. That is a fingerprint. Known fingerprint: calm. New one: attention. We use the same trick for engine readings. But we found a weakness: the fly ignores how strong the signal is. For an engine this is bad. So we added the size, and the share of noticed readings went from 9 to 41 percent. That is as good as a classic statistical method, not better."

## What it has to do with ANUMAAN

We use the fly idea in **two** places. Do not mix them up:

| | FlyHash detector | Fly memory |
|---|---|---|
| Step | Anomaly detection | Diagnosis |
| Question | Is this pattern new? | Which fault looks like this? |
| Size of the deviation | important, added by us | ignored, like in the real fly |
| Effect | can raise an alarm | advice only |

In numbers: 13 values, 520 artificial cells, each listens to 6 inputs, 26 stay on.

## Questions that may come

1. **Why use it if it is not better?** It is fast, needs no training, and it judges in a different way. Several independent detectors together are safer. And it can learn new examples at once.
2. **Is it a neural network?** It is inspired by one, but nothing is trained. The connections are random.
3. **Why random connections?** Random mixing spreads different inputs to different cells. The fly does it too. We also tested the real wiring of a fly brain, and it was not better.
4. **What is a Bloom filter?** A small memory that says "never seen" or "probably seen".
5. **Is this neuromorphic AI?** It is brain-inspired, but it runs on a normal computer.

## If you remember only one sentence

The fly turns a smell into a fingerprint and checks if it knows it. We do the same with engine readings and also look at the size.
