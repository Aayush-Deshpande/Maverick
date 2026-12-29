# -*- coding: utf-8 -*-
"""What the paper slides say: how they solved it, what came out, the catch, why it is relevant for us, what we took,
a simple drawing (flow) and, only where a number proves the point, a small chart (bars) or a real photo."""
S = {}


def _s(k, how, found, catch, why, took, flow, bars=None, photo=None, loop=None):
    S[k] = dict(how=how, found=found, catch=catch, why=why, took=took, flow=flow, bars=bars, photo=photo, loop=loop)


_s("p1_1",
   "The UAV and its twin are written as one probabilistic graphical model. First the twin is matched to the real wing. Then every new strain reading in flight updates its estimate of the damage, and the twin uses this estimate to choose the next manoeuvre.",
   "They simulated wing damage during a mission. The twin noticed it from the sensor data and changed from sharp turns (3g, three times the normal weight on the wing) to softer ones (2g).",
   "The damage in flight was only simulated, and it is about the wing, not the engine.",
   "An engine has the same problem as the wing. A part wears out inside, nobody can see it, and the sensors only give hints.",
   "We also make one twin for each engine and not one for all. It learns how each engine differs from the average and updates the values nobody can measure with a Kalman filter.",
   [("plane", "Real UAV", "wing is measured"), ("cube", "Digital twin", "matched to this wing"), ("chart", "New sensor data", "strain in flight"), ("cycle", "Belief update", "how much damage?"), ("flag", "Decision", "softer turns")], loop="the next flight data update the twin again")
_s("p1_2",
   "They fly a simulated light aircraft twice: once with a fault, once healthy. The difference between the two flights, the residual, goes into a small neural network (1D-CNN) that names one of 19 faults, for example in cooling or lubrication. A language model then writes the report.",
   "Residuals clearly beat raw sensor data. And the choice of input mattered about five times more than the choice of network. Even a simple model did well when it got the residuals.",
   "Everything is simulated. We read the manuscript version of this paper.",
   "They have the same problem as we do: a light aircraft with a piston engine, and no recordings of broken engines.",
   "We work with the residual too. In ANUMAAN every step after the twin sees only the difference between measured and healthy.",
   [("plane", "Flight with fault", "19 engine faults"), ("cube", "Same flight, healthy", "the digital twin"), ("chart", "Residual", "the difference"), ("layers", "1D-CNN", "names the fault"), ("report", "LLM", "writes the report")],
   bars=("Score for naming the right fault (1.0 is perfect)", [("Raw sensor data", 0.914, "0.91"), ("Residuals", 0.961, "0.96")], 1.0))
_s("p1_3",
   "A deep operator network (DeepONet) learns from physics simulations how pressure and flow behave inside a hot reactor pipe. After training it only needs the operating conditions, and it returns the values for every point of the pipe.",
   "The answer comes in a fraction of a second instead of minutes. So the network can run live inside a digital twin and act as a sensor in a place where a real one would not survive.",
   "It was trained and tested on simulated data. Turbulence was harder to predict than pressure.",
   "The pressure inside each cylinder would tell us a lot, but nobody installs a pressure sensor in every cylinder of a UAV engine.",
   "The idea of virtual sensors. Our twin calculates peak cylinder pressure and oil film thickness, and the app always marks them as estimates.",
   [("gauge", "Operating conditions", "speed at the inlet"), ("layers", "DeepONet", "learned from physics"), ("search", "Virtual sensor", "value at every point"), ("cube", "Digital twin", "live monitoring")],
   bars=("Seconds for one answer", [("Physics simulation", 200, "200 s"), ("Neural network", 0.135, "0.14 s")], 200))
_s("p1_4",
   "They use reinforcement learning. The AI practises in a simulator of the reactor and gets a reward when the plasma has the right shape. The simulator also copies sensors, magnets and delays. After training, the network goes straight to the real reactor.",
   "It controlled real plasma without any retraining, in many different shapes. It even held two separate plasmas in the reactor at the same time. This is called zero-shot transfer from simulation to reality.",
   "It needed an excellent simulator, and a reactor is a very different machine.",
   "We cannot break real engines to train an AI, so our faults also come from a simulator. The big question is whether this can work on a real machine.",
   "Our simulator also copies the sensors and not only the engine. It adds sensor noise and small differences between engines, and we check the result on real NASA flights.",
   [("laptop", "Simulator", "practise safely"), ("check", "Reward", "right plasma shape"), ("layers", "Trained network", "controls the magnets"), ("power", "Real reactor", "no retraining")])
_s("p1_5",
   "A smell activates about 50 neurons. They are connected at random to about 2,000 others, and only the strongest 5 % stay active. This pattern is the fingerprint of the smell. If the fly has met it before, the response is weak. If it is new, the response is strong.",
   "The model matched recorded brain responses of real flies. As an algorithm, this fly Bloom filter also beat earlier filters on several data sets, and no network has to be trained.",
   "The fingerprint ignores how strong the signal is, and nobody had tried it on engines.",
   "Our engine asks the same question: is this pattern familiar, or have we never seen it? And we have too few faults to train a big network.",
   "FlyHash is one of the detectors in our system. We added the size of the deviation to the fingerprint, because a growing fault keeps the same pattern. It now finds about as many faults as a standard statistical method.",
   [("bulb", "Smell", "50 neurons"), ("gears", "Spread out", "2,000 neurons, random"), ("list", "Fingerprint", "strongest 5 %"), ("question", "Seen before?", "compare with memory"), ("warn", "New!", "strong response")],
   bars=("Faults caught by our own version (in our simulator)", [("Original fly idea", 8.8, "9 %"), ("With size added", 40.8, "41 %")], 60))

_s("p2_1",
   "Seven models, from linear regression to LSTM, learn the normal fuel flow and exhaust temperature of real Boeing 747 flights. Each model is then tested on a complete flight it has never seen.",
   "The models can predict what is normal. But when seconds of the same flight were in training and test, the error looked less than half as big as it really was. This is data leakage.",
   "Only four flights, and all engines were healthy.",
   "Our detector needs the same thing: a healthy value for every reading, so that it has something to compare with.",
   "Our twin first calculates the healthy value, and the detector then scores the difference. We test only on engines that the system has never seen.",
   [("plane", "Real 747 flights", "flight recorder"), ("layers", "ML model", "learns normal"), ("gauge", "Expected value", "for this moment"), ("chart", "Difference", "measured minus expected")],
   bars=("Error of the same model for fuel flow (kg/h)", [("Same flight in training", 48.0, "48"), ("Flight never seen", 115.1, "115")], 140))
_s("p2_2",
   "A small neural network runs on the engine computer itself. It predicts every signal and says how sure it is. If a reading surprises the network, this piece of data gets a high novelty score and is sent to the ground.",
   "It found a real engine fault in flight data from Rolls-Royce. Similar signs were already there six flights earlier, and the existing monitoring system had not reported them.",
   "One engine and one confirmed fault. It says that something is strange, but not what.",
   "It is one of the few papers where a digital twin runs on a real aircraft engine. It shows that our idea can work in practice.",
   "Our detector works in the same way. It gives a high score when a reading is far away from the value that the twin expected.",
   [("gear", "Jet engine", "live signals"), ("layers", "Small CNN on board", "predicts the signal"), ("question", "Surprised?", "novelty score"), ("globe", "Send to ground", "only what matters"), ("cycle", "Update the twin", "and send it back")], loop="the improved twin goes back to the engine")
_s("p2_3",
   "The network looks at the last two minutes of 15 signals, such as temperatures and airspeed. One LSTM branch reads the raw signal, a second one reads a smoothed version. Together they predict how the temperatures will continue.",
   "It can warn up to two minutes before the engine gets too hot. Simple methods such as a decision tree were far less accurate, because they do not see how the signal develops.",
   "Only 11 flights. "Flameout" means here that a temperature limit was crossed.",
   "This is a six-cylinder piston engine in a small aircraft. Most other papers use jet engines, so this one is close to ours.",
   "We also look at how a reading develops over time. One method (CUSUM) watches for slow drift, and another one calculates when a reading will reach its limit.",
   [("gauge", "Last 2 minutes", "15 signals, e.g. temperatures"), ("chart", "Raw and smoothed", "two inputs"), ("layers", "Two LSTM branches", "network with memory"), ("clock", "Next 2 minutes", "predicted temperature"), ("warn", "Early warning", "before it overheats")],
   bars=("Prediction error for the cylinder head temperature (lower is better)", [("Decision tree", 22.02, "22.0"), ("This LSTM", 0.52, "0.5")], 27))
_s("p2_4",
   "Every sensor is a node in a graph. The links between them come from engine physics and from healthy data. An attention mechanism learns which sensors and which moments matter. The network rebuilds healthy data, so a large error means that something is wrong.",
   "It was the best of nine models, in simulation and on real airline flights. But even the best model lost a lot when it moved from simulated to real data.",
   "Only ten abnormal real flights, and no test on an engine it had not seen.",
   "In an engine everything is connected: more fuel means more heat and more speed. So we cannot judge one sensor alone.",
   "We combine physics with AI as well. The twin removes everything that physics can explain, for example a climb or a hot day, and the AI looks only at the rest.",
   [("gauge", "Sensors", "nodes of a graph"), ("gears", "Links", "physics and data"), ("search", "Attention", "what matters now?"), ("cycle", "Rebuild the data", "as if healthy"), ("warn", "Large error", "anomaly")],
   bars=("Score for finding anomalies (1.0 is perfect)", [("Simulated engines", 0.994, "0.99"), ("Real airline flights", 0.855, "0.86")], 1.0))
_s("p2_5",
   "Each site trains an LSTM on its own UAV flights and shares only the weights of the network, never the flight data. This is federated learning. The LSTM predicts the next readings, and an alarm is raised only if the error stays high for a moment.",
   "Learning together was as good as putting all data in one place. And waiting only half a second removed most of the false alarms.",
   "Few healthy flights, and the failures were triggered on purpose.",
   "An operator will switch off a system that gives false alarms every few minutes. In defence it also helps that flight data can stay at the base.",
   "The short wait before an alarm. Our system checks the engine once every second. It raises an alarm only if at least 3 of the last 5 checks look unusual, so one short jump in a reading is ignored.",
   [("lock", "Each site", "trains on its own data"), ("globe", "Share the weights", "not the flights"), ("layers", "Common LSTM", "predicts next readings"), ("clock", "Still high?", "wait half a second"), ("warn", "Alarm", "only if it stays")],
   bars=("False alarms per hour", [("Alarm at once", 66.0, "66"), ("Wait half a second", 8.17, "8")], 80))

_s("p3_1",
   "Simple rules search more than 30,000 real flight logs for suspicious flights. A trained person marks the exact seconds of the problem. Neural networks then learn to label every second as normal, sensor fault or sticking valve.",
   "The network finds the right seconds very well. But it often cuts one long event into several pieces, so the score drops when complete events are counted.",
   "One person made the labels, and no repair record confirms them.",
   "In our example a temperature rises. The first question is always the same: is the engine sick, or is the sensor lying?",
   "Our system checks the sensors first. When it lists the possible causes, a wrong sensor is always one of them.",
   [("db", "30,000 flight logs", "real piston aircraft"), ("list", "Simple rules", "find strange flights"), ("user", "Expert", "marks the seconds"), ("layers", "TCN and U-Net", "learn the labels"), ("check", "Sensor or valve?", "for every second")],
   bars=("Score of the best network (1.0 is perfect)", [("Counted by second", 0.933, "0.93"), ("Counted by event", 0.689, "0.69")], 1.0))
_s("p3_2",
   "They broke a real UAV engine on purpose, for example by unplugging an injector. The vibration becomes an image, and ResNet-18, a network that already knows millions of photos, learns to read it. Only its last layer is trained again. This is transfer learning.",
   "The network named the engine state correctly in 97 % of cases, although there were only a few examples of each fault.",
   "The test was tiny and came from the same engine.",
   "It is one of very few studies with real faults on a real UAV piston engine.",
   "A model can learn a fault from very few examples. We have no recordings of a broken engine, so we create the fault patterns in our simulator.",
   [("wrench", "Break it on purpose", "real UAV engine"), ("chart", "Vibration", "becomes an image"), ("layers", "ResNet-18", "already knows photos"), ("search", "Name the fault", "healthy or one of 4 faults")], photo="p3_2_photo")
_s("p3_3",
   "A physics model simulates faults of a large gas engine, and a CNN learns from them. Then they close the gap to reality step by step: first with normalization and noise, then by adding recordings of the real, healthy engine.",
   "Straight from the simulator the network was almost guessing on the real engine. With the healthy recordings it detected the real fault every time.",
   "Only one real fault was available, a misfire in one cylinder.",
   "We have the same plan: learn the faults in a simulation, then use the system on a real engine.",
   "Our next step: record healthy flights of one real engine and add them to our simulated data. Healthy data is easy to get, because every normal flight produces it.",
   [("laptop", "Simulated faults", "from a physics model"), ("layers", "CNN", "one sensor is enough"), ("gears", "Add noise", "and normalize"), ("check", "Add healthy data", "of the real engine"), ("gear", "Real engine", "20 cylinders")],
   bars=("Fault detected on the real engine", [("Simulation only", 58, "58 %"), ("Plus noise", 92, "92 %"), ("Plus healthy data", 100, "100 %")], 115))
_s("p3_4",
   "HybridRAG gives the LLM an open-book exam. For each question it combines vector search, keyword search and a knowledge graph that links faults and causes. The LLM may answer only from the retrieved passages.",
   "The answers got better, and hallucinations were cut in half compared with normal RAG.",
   "17 % is still too much to trust it blindly in aircraft repair.",
   "A technician will ask our system questions too. An invented repair step would be dangerous.",
   "Our assistant is also a RAG system. Before it answers, it gets the live engine state and the best passages from the manuals by semantic search.",
   [("question", "Question", "from the technician"), ("search", "Three searches", "vector, keyword, graph"), ("list", "Best passages", "after reranking"), ("robot", "Language model", "uses only these"), ("check", "Answer", "with a source")],
   bars=("Hallucination rate (lower is better)", [("Normal RAG", 35.43, "35 %"), ("HybridRAG", 16.67, "17 %")], 45))
_s("p3_5",
   "Several LLM agents study the vibration of a bearing. They can call real analysis tools. Fixed rules check every fault they claim, and unclear cases go to a technician. Then the authors check whether the written reports are true.",
   "The agents were hardly better than the simple rules alone. Nearly every number in the reports was right, and still 79 of 100 reports contained a false statement.",
   "Bearings, not engines, and no test with real technicians.",
   "We also use an LLM in our project. This paper shows which part of the work we should not give to it.",
   "In ANUMAAN, statistics and fixed rules find the fault. The language model only explains it, and the numbers in its answer are checked against the live data.",
   [("chart", "Vibration", "of a bearing"), ("robot", "LLM agents", "call real tools"), ("shield", "Fixed rules", "check the fault"), ("report", "Report", "is it true?"), ("people", "Technician", "unclear cases")],
   bars=("Correct diagnoses", [("Rules alone", 66.4, "66 %"), ("Rules plus AI agents", 67.3, "67 %")], 100))

_s("p4_1",
   "An ensemble of boosted trees predicts how many flights an engine has left. The author tests it twice: with the official test that everybody uses, and with a strict one that keeps a time gap between training and test data.",
   "In the official test the model looks brilliant. In the strict test it is worse than simply guessing the average every time.",
   "Simulated jet engines.",
   "We use the same type of model for remaining life. With an easy test, we could believe that it works although it does not.",
   "We test our life model only on engines it has never seen, and we compare its error with a simple guess of the average life.",
   [("db", "Engine histories", "NASA C-MAPSS"), ("layers", "Boosted trees", "three models together"), ("clock", "Flights left", "the prediction"), ("question", "Two tests", "official and strict")],
   bars=("Average error in flights", [("Official test", 5.0, "5"), ("Always guess the average", 57.4, "57"), ("Strict test", 85.1, "85")], 105))
_s("p4_2",
   "Several Mamba networks read the sensor history. Mamba is a newer alternative to the Transformer that handles long sequences with less work. If the networks disagree, the range gets wider. A calibration step then corrects both ends of the range.",
   "On average, the ranges were right. But for one engine, a standard method held the true life in only 35 of 100 cases, although it had promised 80.",
   "Simulated engines, and even their method gives no guarantee for one engine.",
   "An operator has to decide about one specific engine. A range that is only right on average does not help.",
   "We show remaining life as a range and not as one number. We set the width of the range with 120 simulated engines and then test it on new ones.",
   [("chart", "Sensor history", "long sequences"), ("layers", "Several Mamba models", "an ensemble"), ("question", "Do they agree?", "if not, wider range"), ("gears", "Calibration", "each end separately"), ("clock", "Life as a range", "not one number")],
   bars=("How often the true life was inside the range (one engine)", [("Promised", 80, "80 %"), ("Standard method", 35, "35 %")], 100))
_s("p4_3",
   "A GAN, a kind of generative AI, learns how the sensors of an engine belong together. If one sensor dies, the generator rebuilds its signal from the others. A second network then predicts the remaining life. Both learn together, so the repair serves the prediction.",
   "With the rebuilt signal the prediction stayed good. Without the repair the error was 39 % higher.",
   "The system has to know which sensor failed, and the engines are simulated.",
   "Sensors fail in real flights. A dead temperature sensor must not turn our life forecast into nonsense.",
   "Our sensor check also finds failed sensors and sets them aside. If it is a temperature sensor, the value of the twin takes its place, and the app marks it as an estimate.",
   [("warn", "Sensor dies", "signal is lost"), ("gears", "GAN", "rebuilds the signal"), ("layers", "Life model", "CNN and LSTM"), ("clock", "Remaining life", "still usable")],
   bars=("Prediction error in flights (RMSE)", [("Without repair", 16.89, "16.9"), ("With repair", 12.15, "12.2")], 21))
_s("p4_4",
   "They put a small two-stroke UAV engine on a test stand and ran it for about 82 hours, until piston and cylinder were worn out. Every second, 17 signals such as thrust, speed and temperature were recorded. Convolutions and a Transformer learned to read the wear from them.",
   "The wear is visible in normal sensors, and the network could follow it very precisely from new to worn out.",
   "It is one engine, and the test data come from the same engine. The result is a percentage, not hours.",
   "This is the study closest to our project: a real UAV piston engine, run to its end.",
   "It shows that normal sensors are enough to see the wear. We also give the remaining life in hours and not in percent, because a mission is planned in hours.",
   [("gear", "New UAV engine", "on a test stand"), ("clock", "82 hours", "until it was worn out"), ("chart", "17 signals", "every second"), ("layers", "Transformer", "learns the wear")], photo="p4_4")
_s("p4_5",
   "A Transformer and an LSTM together predict the remaining life. When the prediction falls below a limit, the engine is serviced. The authors simulate whole missions with different limits and add up all costs.",
   "Service at the right moment was cheaper than service on fixed dates, and the engine was available a little more often.",
   "The prices are assumed, and spare parts and staff are left out.",
   "After a forecast, somebody still has to decide: fly on, come back, or open the engine.",
   "Our system also turns the forecast into a decision. It simulates the mission 4,000 times (Monte Carlo), gives a status from GO to NO-GO and writes a work order.",
   [("db", "Engine data", "NASA C-MAPSS"), ("layers", "Transformer + LSTM", "remaining life"), ("question", "Below the limit?", "too early, too late"), ("wrench", "Service", "at the best moment")],
   bars=("Cost of a 1,000 hour mission (assumed prices)", [("Fixed service dates", 11635, "11,635"), ("Service by forecast", 10250, "10,250")], 14500))


# one line under every chart: what the numbers mean
NOTE = {
 "p1_2": "1.0 would mean that every fault is named correctly.",
 "p1_3": "The network answers more than 1,000 times faster.",
 "p1_5": "41 % means: 41 of 100 faulty readings were noticed.",
 "p2_1": "For comparison: in cruise, one engine burns about 1,850 kg per hour.",
 "p2_3": "A small number means the prediction is close to the real temperature.",
 "p2_4": "1.0 would mean: every anomaly found, and no false alarm.",
 "p2_5": "66 per hour is more than one false alarm every minute.",
 "p3_1": "One event is one complete problem, from its first to its last second.",
 "p3_3": "The answer is only healthy or faulty, so guessing would give 50 %.",
 "p3_4": "Average score for 100 questions. An LLM judge compared each answer with the right one.",
 "p3_5": "The AI agents solved only about one more case in 100.",
 "p4_1": "85 means: on average, the prediction was wrong by 85 flights.",
 "p4_2": "The true life should be inside in 80 of 100 cases. Here it was only 35.",
 "p4_3": "The prediction is typically wrong by 17 flights, with the repair by 12.",
 "p4_5": "The prices are assumed, so look at the difference: about 12 % cheaper."}
assert set(NOTE) == {k for k, v in S.items() if v["bars"]}
