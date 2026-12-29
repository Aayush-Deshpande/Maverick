# Questions that may come, with short answers

First answer in one sentence. Give details only if they ask again. If you do not know: "That was not part of my work, but I can look it up." Never invent a number.

## About the project

1. **What is ANUMAAN in one sentence?** A web application that compares a UAV piston engine with a digital twin in perfect health, finds the cause of a difference and says how much time is left.
2. **What is new?** Not the single methods. New is the complete chain for UAV piston engines in one running system: twin, detection, diagnosis, remaining life, mission decision. None of our 20 papers tests the whole chain on such an engine.
3. **Is it running?** Yes, at www.midnight-ciphers.in, with five simulated engines.
4. **Did you connect a real engine?** No. We tested with recorded NASA flights, and the live link with a second program that plays the engine.
5. **Can it control the UAV?** No. It gives advice, a person decides.
6. **What would you need for real use?** Healthy recordings of one real engine, then a phase where it only listens, then confirmed faults, then certification.

## About the digital twin

7. **What makes it a twin and not a simulation?** It gets the measured situation of this one engine every second, knows its small differences, and its result is compared with the real readings.
8. **Physics or AI?** Physics, plus a small regression that learns the offset of this engine.
9. **How exact is it?** On a healthy simulated engine the head temperature differs by less than 1 °C.
10. **What if the twin itself is wrong?** A separate check looks if the errors behave like noise. And real flights showed us weak points that the simulator had hidden.
11. **How often does it calculate?** Once per second of engine time. The Kalman filter every five seconds.

## About detection

12. **How is the alarm limit set?** From healthy data of the same engine that was not used for learning, with the 99 % quantile.
13. **What does 3 of 5 mean?** One check per second. The main alarm needs at least 3 unusual checks in the last 5.
14. **How many false alarms do you have?** On 17 hours of real NASA flights the main alarm came 5 times by mistake and was silent 99.8 % of the time. The drift warning came 9 times. Target: one in ten hours.
15. **Why is the fruit fly in there?** It is a cheap way to recognise unknown patterns without training. It is as good as Mahalanobis, not better.
16. **What does it not find?** Faults that hardly move the readings. In a single second only about 41 % of the faulty readings are noticed, over time more.

## About diagnosis

17. **How do you know the fault patterns?** We started every fault in the simulator at half and at full strength and recorded the pattern.
18. **How good is it?** Simulated engines: first guess right in 221 of 284, in the first three in 246.
19. **And on a real engine with faults?** On a real ship diesel only 57 % right, and it was too sure of itself (93 %). So the confidence must be corrected with real data.
20. **What if the fault is unknown?** The ranking can only choose from its list. The fly memory can say "not familiar".

## About the assistant

21. **Which LLM?** Gemini Flash-Lite in the cloud, or a local model with Ollama. It can be changed by a setting.
22. **Can it hallucinate?** In words, yes. Numbers that are not in the data are held back. The diagnosis, the status and the repair advice never come from the LLM.
23. **Is it agentic?** A small agent: it can call functions, at most three model calls per question, read only.
24. **Why RAG and not fine-tuning?** The live state changes every second and manuals get new editions. Retrieval uses them at once, fine-tuning cannot.
25. **What about prompt injection?** Documents and live data are marked as data, not as instructions, and the assistant cannot control anything. The output is checked too.

## About the remaining life

26. **What was the model trained on?** 120 simulated engines per type that ran until they were worn out. The wear speeds are assumed.
27. **How good is it?** True value inside the range in 94 to 97 of 100 checks on 100 new engines. But the ranges are wide.
28. **Why not deep learning?** Little data, a small server, and trees are strong on such tables.
29. **What exactly does the Monte Carlo do?** It draws 4,000 times a possible moment for each limit from the predicted range and counts how often none comes before the end of the mission.
30. **Why 100 % for a healthy engine?** No trend towards a limit, so no crossing. It does not mean that nothing can happen.

## About the method and honesty

31. **You simulate the faults and find them yourself. Isn't that cheating?** The monitoring part never sees which fault was started, and the test engines are different from the training engines. But yes, it is easier than reality. That is why we also show the real flights and the ship engine.
32. **Which results are real, which simulated?** Real: false alarms (NASA) and the ship engine. Simulated: 221 of 284, the remaining life, 9 to 41 %.
33. **What was the hardest part?** False alarms on real flights. The simulator had never shown them.
34. **What did you take from the literature?** One thing from each paper, see the last column of the comparison table.

## Traps: do not say this

- "We use federated learning, edge computing, MAVLink, rainflow counting." These are ideas or experiments in the repository, not part of the running system.
- Old claims from the hackathon slides, such as 73 % fewer false positives, 113 times faster or 45 crore saved. We have no proof for them.
- "Our system predicts failures of real engines."
