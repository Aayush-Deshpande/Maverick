# Facing the Evaluators: College Round to the Grand Finale

It's one thing to build something at night in a hostel room. It's another to stand in front of senior professors and defend it.

In November we reached the **Institute-Level Presentation and Evaluation Round** at our college (JSPM RSCOE Innovation and Incubation Foundation - IIF). This round would decide whether ANUMAAN represented our college in the Smart India Hackathon.

---

## Outside the room

That morning, the hallway outside the incubation foundation was packed. Teams were pacing up and down, going over their slides, fixing their ties and doing one last dry run.

We were nervous too, but we had already made a decision: **no boring slide decks**.

Almost every team had around 20 slides of bullet points and screenshots. We were going to introduce the project briefly, open our laptops and run the whole system live.

That's a risky thing to do in an evaluation. If the server crashes, a WebSocket drops or the browser runs out of memory, you have nothing to show. But we had tested ANUMAAN so many times that we trusted it.

---

## Our turn

We walked into a glass-walled discussion room. Across the wooden desk sat our evaluators, senior professors and technical mentors with years of academic and industry experience.

![Presenting our live digital twin to the college evaluators and professors](/images/sih-2026-1.jpg)

We plugged in the laptops, started the backend simulation server and opened the Flight Deck console.

We began with our visit to DRDO R&DE (Engrs) in Pune on 2nd September. Then we explained why a UAV on a long border mission, in desert heat or sub-zero Himalayan air, needs something better than a warning light that comes on after the engine has failed.

The evaluators sat forward in their chairs, and it stopped feeling like a grading session.

---

## The 3D twin, and the hard questions

We turned the laptop around so the judges could see the 3D engine.

![Demonstrating the 3D engine model and answering questions from the evaluation panel](/images/sih-2026-2.jpg)

We showed them three things, live:
1. **Normal cruise.** The engine running smoothly at 5,000 RPM, with readings from all four cylinders updating 20 times every second.
2. **A fault.** We triggered a simulated clogged fuel injector. They watched the fuel flow dip, the cylinder cool down and the part light up on the 3D model.
3. **What to do about it.** The system told the pilot to reduce power straight away so the engine wouldn't seize, and worked out whether the UAV could glide back to base.

Then came the questions:

* *"Is this 3D view just a pre-rendered video, or is it genuinely tied to your calculations?"*
  We asked one of the professors to pick any cylinder and any fault. He chose an ignition misfire on Cylinder 4. Within half a second the screen updated, the sensor residuals spiked, and Cylinder 4 turned red on the 3D model.
* *"Where did you get the engine parameters? Are these made-up numbers?"*
  We showed them our research notes, the engine manuals, and public flight logs from Rotax 912 and NASA Altus UAV flights. We explained how our formulas get from basic thermodynamics to pressure, torque and temperature.
* *"Can an AI like this actually run on a lightweight UAV computer?"*
  We explained how we split the work: light anomaly detection runs fast at the edge, and the deeper diagnostics and fleet analytics run on the ground station.

---

## The result

After nearly twenty minutes of demonstration and questions, the lead evaluator leaned back, took off his glasses and smiled.

He told us it was rare to see undergraduates take on a real defence problem in this depth, and build their own physics models instead of pasting together generic templates.

When the results came out, our team had been selected to represent the institute at SIH 2026. After all those nights, the cold chai and the lost weekends, we were mostly relieved.

---

## Next: the Grand Finale

At the Smart India Hackathon Grand Finale we'll meet strong student teams and defence evaluators from across the country. Until then we're making ANUMAAN smoother to use and quicker to spot a fault.

We are ready.

---

## Watch the walkthrough

This video shows the live flight deck, a fault being injected and the 3D twin:

[![Watch ANUMAAN System Demonstration](https://img.youtube.com/vi/L97JAlS9Z7c/maxresdefault.jpg)](https://youtu.be/L97JAlS9Z7c)

Watch on YouTube: [https://youtu.be/L97JAlS9Z7c](https://youtu.be/L97JAlS9Z7c)

---

Back to [SIH Journey Overview](index.md) or explore our [Technical Documentation](../technical/01-introducing-ps26054.md).
