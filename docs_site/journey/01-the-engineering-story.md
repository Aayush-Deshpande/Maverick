# Our Story: From an Empty Screen to a Working Twin

When the problem statements for Smart India Hackathon (SIH 2026) came out, most college teams went looking for web apps, booking systems and chatbots. We scrolled past dozens of them until one title stopped us:

**PS-26054 (DRDO): "AI-Enabled Real-Time Digital Twin for Health Monitoring, Fault Prediction, and Mission Reliability Enhancement of Aero Piston Engines used in MALE UAVs."**

It was a bit terrifying. Aero piston engines? Medium-Altitude Long-Endurance (MALE) drones? Unscented Kalman Filters?

None of us were aerospace scientists. We were engineering undergraduates who liked building things. Some friends told us to pick something easier, with tutorials on YouTube. But we kept coming back to this one. We thought: *If we are going to spend months of our college lives building something, why not build something that actually matters for our national defense?*

So we chose PS-26054 and formed a team.

---

## 2 September: our visit to DRDO Pune

We had been reading manuals and research papers in the college library, but we couldn't build a defence system by guessing. We needed to hear how things work in the real world.

On 2nd September we travelled to Pune to visit the **DRDO Research & Development Establishment (Engineers) - R&DE (Engrs)**.

![Our visit to the gates of DRDO R&DE (Engrs) in Pune on 2nd September](/images/DRDO.webp)

Until then, defence research was something we read about. Seeing the place and talking to people who had done this work for years made it real.

Three things stayed with us from those conversations:
1. **A lot is at stake.** A MALE UAV like Tapas or Rustam is not a toy drone. It is a multi-million-rupee military aircraft that watches borders.
2. **The conditions are brutal.** Missions last 18 to 24 hours. The aircraft takes off in the +50°C summer heat of the Rajasthan desert, climbs through turbulent air, and circles over the -40°C peaks of Ladakh at 25,000 feet.
3. **You can't pull over.** If a cylinder starts misfiring, an oil seal cracks or the turbocharger lags over hostile terrain, the operator on the ground has seconds to notice, decide whether to abort, and glide the aircraft home.

On the way out, we stopped thinking of ANUMAAN as a college project. We promised ourselves there would be no dummy data and no pre-recorded graphs. Every number, every temperature rise and every alarm had to come from real physics.

---

## Hostel labs and endless cups of chai

The weeks after that visit were some of the hardest of our college lives, and some of the best.

We had lectures in the morning and practicals after that. Then we went to the computer lab or squeezed into a hostel room, started work around 6:00 PM, and often didn't stop until 4:00 AM.

![Late night hackathon grind with code, coffee, and textbooks](/assets/playwright/01_runtime_workspace.png)

If you had walked in, you would have seen:
* Laptops running hot with the fans at full speed.
* Tables covered in handwritten equations for engine kinematics and gas laws.
* Several Blender windows open, with someone trying to clean up a heavy CAD mesh.
* Sticky notes on the wall for the bugs that wouldn't go away.
* A mountain of paper cups from the canteen, and empty biscuit packets.

Exams and submission deadlines didn't wait for us either. Some days we ran on three hours of sleep and argued about how a graph should look, or why a sensor reading was drifting.

---

## The bugs that kept us awake

We hit a wall almost every day. These three we still talk about:

* **The engine that froze the browser.** The first time we loaded the Rotax 912 model in WebGL, the tab froze. The model had hundreds of thousands of raw polygons, and the page took 45 seconds to load. We spent days learning Draco mesh compression and splitting the engine into separate parts, so that we could light up one faulty spark plug without slowing everything down.
* **The infinite pressure.** In our first week of engine physics, every time we took the simulated engine to 5,000 RPM, the cylinder pressure shot up to `NaN` (Not a Number) and crashed the backend. At 3:00 AM one night we found out why: we had passed an angle in degrees, not radians, into the sine function.
* **The CAN bus.** Real aircraft engines talk to their computers over a network called the CAN bus, and none of us had ever read a raw CAN frame. We sat with the manuals and worked through 29-bit message IDs and byte masks by hand until our eyes burned, so the system could read live engine frames 20 times a second without dropping one.

---

## 3:30 on a Tuesday morning

We had spent four nights in a row connecting the physics backend to the live WebSocket stream and the 3D view. Around 3:30 in the morning, on a Tuesday, we started the engine, set the throttle to cruise at 5,000 RPM, and clicked the button to inject **Fault F01: Ignition Misfire on Cylinder 2**.

For the first time, everything happened together:
1. The engine slowed down as it lost torque from that cylinder.
2. The exhaust temperature on Cylinder 2 fell from 780°C down to ambient cold.
3. The vibration chart showed a sharp pulse at half-order engine frequency.
4. On the 3D model, Cylinder 2 lit up in warning amber.
5. The diagnostic panel said: *"Cylinder 2 Ignition Misfire (Confidence: 99.4%)"*.

Nobody spoke for about three seconds. Then the whole room started cheering. We woke up some friends next door and made another round of chai.

---

## Next: showing it to other people

Now we had to stand in front of our professors and technical judges and convince them that it was real.

Read the next chapter: [Facing the Evaluators: College Round to the Grand Finale](02-preparing-for-evaluation.md).
