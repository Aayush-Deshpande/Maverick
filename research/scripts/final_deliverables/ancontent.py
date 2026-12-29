# -*- coding: utf-8 -*-
"""All text for the ANUMAAN seminar documents. Every number about a paper comes from that paper; every number about
ANUMAAN comes from docs/verification or docs_site/technical on branch Beta and keeps its evidence label."""
import re
import build_folder as F

SURVEY = "Digital-Twin-Enabled AI for UAV Engine Health Monitoring: A Survey of Fault Detection, Diagnosis, Prognostics and Intelligent Maintenance"
PROJECT = "ANUMAAN: An AI-Enabled Digital Twin for UAV Engine Health Monitoring"
SHORT = "ANUMAAN"
COLLEGE_SUB = "(An Autonomous Institute affiliated to Savitribai Phule Pune University)"
DEPT = "Department of Computer Science and Business Systems"
AY = "2026-27"
GUIDE, COORD, HOD, DIRECTOR = "Prof. Vidyashree Kokane", "Dr. Kirti Deshpande", "Dr. K. P. Moholkar", "Dr. A. M. Badadhe"
GROUP = "1"
SITE = "www.midnight-ciphers.in"

# ------------------------------------------------------------------ members
MEMBERS = [
    dict(key="aayush", module="M1", short="Digital Twin and Fly-Inspired AI", ask="What should a healthy engine look like right now?",
         step="Know what is normal", owns="Sensor check, digital twin, Kalman filter, virtual sensors and the fly-inspired memory",
         took=[("One twin per engine", "Kapteyn updates the twin of one aircraft. Ours also learns how one engine differs from the average one."),
               ("Compare with a healthy copy", "Wei got better results with the difference between measured and healthy than with raw readings. Our whole system works this way."),
               ("Estimate what cannot be measured", "Hossain uses virtual sensors in a reactor. Our twin estimates values such as peak cylinder pressure."),
               ("Learn in simulation, copy the fly", "Degrave trained in a simulator and then controlled a real machine. Dasgupta gave us the idea for our memory of normal patterns.")],
         build=[("Sensor check", "finds readings that are stuck, missing, noisy or impossible and sets them aside."),
                ("Physics twin", "calculates what a healthy engine would show at this altitude, power and temperature."),
                ("Kalman filter (UKF)", "estimates hidden values from noisy readings, for example how well the cooling works."),
                ("Virtual sensors", "give values nobody can measure in flight, such as peak cylinder pressure."),
                ("Fly memory (FlyHash)", "stores patterns like the fly stores smells, and checks if a pattern is known or new.")],
         out="Result: for every reading, the difference between the real engine and the healthy twin.",
         concl="My part is the digital twin. It calculates what each reading of a healthy engine would be, at the same altitude, power and weather. It also estimates values that no sensor can measure, such as the pressure inside a cylinder. The memory inspired by the fruit fly then checks if a difference looks familiar or new.",
         todo="So far the twin knows our simulated engines and recorded NASA flights. The next step is to learn a real UAV engine from its healthy flights.",
         hand="So now we know what a healthy engine should look like, and we have the difference. But small differences are normal. When should we really worry? Prasad will take that."),
    dict(key="prasad", module="M2", short="Anomaly Detection", ask="Is this difference real, and when should an alarm sound?",
         step="Notice the problem", owns="Anomaly scores, autoencoder, alarm limits and slow drift. An alarm needs 3 unusual checks in the last 5 (one check per second)",
         took=[("Predict first, then compare", "Erdem predicts the normal value, and Hartwell scores how unexpected a reading is. We score the difference from the twin."),
               ("Look at how readings develop", "Khattak shows that the recent past matters. We watch slow drift with a separate method."),
               ("Combine physics and AI", "Yan builds engine physics into the network. In our system the twin removes the physics before the AI looks at the data."),
               ("Wait before the alarm", "Sezgin cut false alarms from 66 to 8 per hour with a short wait. We check the engine every second and wait until 3 of the last 5 checks are unusual.")],
         build=[("Mahalanobis distance", "measures how far all readings together are from their normal values."),
                ("Autoencoder", "rebuilds healthy patterns. If it cannot rebuild one, the pattern is new."),
                ("Conformal limits", "decide where the alarm starts. They are learned from healthy data of the same engine."),
                ("Alarm rule", "the engine is checked once per second. If 3 of the last 5 checks are unusual, the alarm starts."),
                ("CUSUM", "adds up small differences, so it also finds a fault that grows very slowly.")],
         out="Result: an alarm, and the list of readings that are unusual.",
         concl="My part decides when a difference is large enough for an alarm. The system checks the engine once every second. An alarm comes only if at least 3 of the last 5 checks look unusual, so one short jump in a reading is ignored. In 17 hours of real NASA flights, the main alarm came 5 times by mistake and the slow-drift warning 9 times. Our goal is one in ten hours.",
         todo="The false alarms have to come down. For that we need longer healthy recordings of one real engine, so that the alarm limits fit it better.",
         hand="Now we know that something is wrong. But the alarm does not tell us what. Is it a sensor, an injector or the cooling? Krushna will find out."),
    dict(key="krushna", module="M3", short="Fault Diagnosis and AI Assistant", ask="What is the cause, and can we trust the explanation?",
         step="Find the cause", owns="Bayesian ranking, sensor or engine check, second opinion, repair advice and the AI assistant",
         took=[("Sensor or engine?", "Phoulady separates sensor faults from valve faults. Our ranking always includes a wrong sensor."),
               ("Learn from few faults", "Li reuses a trained network, Karhinen learns from simulation. We take our fault patterns from simulated engines."),
               ("Search before answering", "Xie cut invented answers in half by searching the documents first. Our assistant also searches the live readings and the manuals."),
               ("The AI explains, it does not decide", "In Fahim's test, 79 of 100 AI reports had a false statement. In our system fixed rules decide, and the AI only explains.")],
         build=[("Bayesian ranking", "compares the readings with the pattern of every known fault and gives each a probability."),
                ("Sensor or engine", "a wrong sensor is always one of the possible causes."),
                ("Second opinion", "the fly-inspired memory compares the case with earlier ones and learns from repairs."),
                ("Repair advice", "comes from a fixed fault list, never from a language model."),
                ("AI assistant (RAG)", "semantic search in the manuals plus live engine data, then the LLM answers. Its numbers are checked.")],
         out="Result: the likely causes, each with a probability, the evidence and what to check.",
         concl="My part finds the cause. The system compares the difference with the pattern of every known fault and gives each one a probability. A wrong sensor is always one of the options. The AI assistant explains the result in simple words, but it does not choose the fault.",
         todo="The fault patterns come from our simulator. They still have to be compared with confirmed faults of real engines.",
         hand="We know the cause now, and we can explain it. But the operator has one more question, the most important one: how long do I have? Suyash will answer that."),
    dict(key="suyash", module="M4", short="Remaining Life and Decision", ask="How long will it last, and what should we do?",
         step="Decide what to do", owns="Time to limit, remaining life, Monte Carlo mission outlook, glide range, status and work order",
         took=[("Use a strict test", "In Özcan's strict test the error went from 5 to 85 flights. We test only on engines the model has never seen."),
               ("Give a range, not one number", "Lang shows that a range can be right on average and still wrong for one engine. We test ours on new engines."),
               ("Replace a dead sensor", "Tang rebuilds a lost signal. We replace a failed temperature sensor with the value of the twin."),
               ("Turn the forecast into a decision", "Xue uses the forecast to choose the best moment for service. Our system gives a status, a mission outlook and a work order.")],
         build=[("Time to limit", "follows the trend of each reading and says when it will cross its limit."),
                ("Remaining life (RUL)", "boosted trees predict how many hours are left. The result is a range, not one number."),
                ("Monte Carlo", "simulates the mission 4,000 times, each time a little differently, and counts how often no limit is reached."),
                ("Glide range", "shows which airfields the UAV can still reach if the engine stops."),
                ("Status and work order", "GO, ADVISORY, CAUTION or NO-GO, and what the workshop should check.")],
         out="Result: the status of the engine, the time left and a work order for the workshop.",
         concl="My part says how much time is left. The system calculates when a reading will reach its limit, gives the remaining life as a range of hours, and simulates the mission 4,000 times. From this the operator gets a status from GO to NO-GO, and the workshop gets a work order.",
         todo="The remaining life has only been tested on simulated engines. It still needs data of real engines that ran until they were worn out.",
         hand="And with that, the temperature from the first slide has become a decision. Thank you. We are happy to take your questions."),
]
for m, f in zip(MEMBERS, F.MEMBERS):
    m.update(name=f[2], prn=f[3], topic=f[4], papers=["p%s_%d" % (f[0][1], k) for k in range(1, 6)], ids=[p[0] for p in f[6]], extra=F.EXTRA[f[0]])
    assert m["module"] == f[0]
BY = {m["key"]: m for m in MEMBERS}
IDX = {k: i for m in MEMBERS for k, i in zip(m["papers"], m["ids"])}


# ------------------------------------------------------------------ papers
from anpapers import P, ALSO, LIB
# the paper texts above belong to these library numbers; stop if the division in build_folder.py says otherwise
WRITTEN = LIB
assert WRITTEN == IDX, "paper texts do not match the division: %s" % [k for k in P if WRITTEN[k] != IDX[k]]
for k, p in P.items():
    i = IDX[k]; b = F.bib[F.ref[i]]
    names, rest = b.split(', “', 1); title, rest = rest.split('”, ', 1); rest = re.sub(r'\s*https?://\S+$', '', rest).rstrip('.')
    j = F.M[i]['journal']; doi = F.M[i]['doi']
    p.update(id=i, title=title, cite=F.short(i), year=str(F.M[i]['year']), journal=j, doi=doi, venue=rest,
             ieee='%s, "%s," <i>%s</i>%s, doi: %s.' % (names, title, j, rest[len(j):], doi))
    assert rest.startswith(j), (rest, j)
    assert '—' not in ' '.join(map(str, p.values())), k


def ieee(i):
    """IEEE text for any survey paper by library number."""
    for p in P.values():
        if p['id'] == i:
            return p['ieee']
    names, rest = F.bib[F.ref[i]].split(', “', 1); title, rest = rest.split('”, ', 1); rest = re.sub(r'\s*https?://\S+$', '', rest).rstrip('.')
    j = F.M[i].get('journal') or ''; j = j if rest.startswith(j) else rest.split(', vol.')[0]
    return '%s, "%s," <i>%s</i>%s%s.' % (names, title, j, rest[len(j):], ', doi: ' + F.M[i]['doi'] if F.M[i].get('doi') else ', ' + F.M[i]['url'])


# ------------------------------------------------------------------ project
INTRO = [("The mission", "MALE UAVs (Medium Altitude, Long Endurance) stay in the air for many hours on surveillance, reconnaissance and defence missions.", "plane"),
         ("The risk", "Nobody on board can hear or smell a failing engine. A failure in flight can end the mission and cost the aircraft.", "gear"),
         ("The gap", "Conventional monitoring waits until a fixed limit is crossed. It does not say what is wrong or how much time is left.", "warn"),
         ("The goal", "Notice the change early, find the cause and estimate the time left, while the aircraft can still return.", "bulb")]
# problem statement 26054, wording kept close to docs/00_official_problem_statement.md
PS_TITLE = "AI-Enabled Real-Time Digital Twin System for Health Monitoring, Fault Prediction and Mission Reliability Enhancement of Aero Piston Engines used in MALE UAVs"
PS = [("What is at stake", "MALE UAVs carry out long intelligence, surveillance, maritime and strategic defence missions. A piston engine failure in flight can lead to mission abort, loss of the aircraft or an unsafe recovery.", "flag", "pink"),
      ("Where today's systems fail", "Conventional engine monitoring is threshold-based and reactive. It indicates a failure only after the abnormality has occurred, and it can hardly estimate the remaining useful life.", "warn", "yellow"),
      ("What DRDO asks for", "An indigenous digital twin that mirrors the real engine during the flight. It combines live sensor data, physics-based models and AI, and it is meant for the ground control stations of MALE UAVs.", "shield", "green")]
PS_MUST = [("Monitor", "engine health in real time", "gauge"), ("Detect", "abnormal operating conditions", "search"), ("Predict", "failures before they occur", "bulb"), ("Estimate", "remaining useful life", "clock"), ("Simulate", "missions, weather and altitude", "area"), ("Replay", "flights for later analysis", "cycle")]
STORY = [("1. Climb", "The UAV climbs.\nOne engine\ntemperature rises.", "blue", "plane"), ("2. No alarm", "It is still below\nthe limit.", "yellow", "check"),
         ("3. Is it real?", "Harmless climb,\nbad sensor or\nreal fault?", "pink", "question"), ("4. What caused it?", "Injector, ignition\nor cooling?", "purple", "search"),
         ("5. How long?", "Minutes, hours\nor weeks?", "orange", "clock"), ("6. Decision", "Continue,\ncome back or\nland now?", "green", "flag")]
WHY = [("Normal changes", "In a climb or on a hot day every reading changes, although the engine is healthy.", "blue", "chart"),
       ("False alarms", "If a system warns too often, people start to ignore it, and then they also miss the real fault.", "yellow", "warn"),
       ("Few faults", "Engines rarely fail, so there are very few recordings of real faults that AI could learn from.", "purple", "db"),
       ("No reasons", "A red light alone does not say if it is the sensor, the fuel or the cooling.", "pink", "question")]
STATEMENT = "Build an AI system that watches the piston engine of a UAV, notices a problem before a limit is crossed, finds the likely cause, and tells the operator what to do next."
OBJECTIVES = [("Know what is normal", "Build a digital twin and check every sensor.", "shield"),
              ("Notice early", "Detect anomalies with few false alarms.", "search"),
              ("Explain the cause", "Rank the faults and show the evidence.", "bulb"),
              ("Help to decide", "Predict the time left and give a clear status.", "flag")]
SCOPE_IN = ["Five piston engines used or planned for UAVs", "Simulated engines and recorded flights", "Detection, diagnosis, remaining life and advice", "Web application with a 3D engine and an AI assistant"]
SCOPE_OUT = ["Controlling the engine. ANUMAAN only advises", "Certification for flight", "Tests on a physical UAV engine (next step)", "Damage to the airframe"]
STEPS = [("Read papers", "what others tried and\nwhere they failed", "blue"), ("Build the engine", "physics model of five\nengines and their faults", "green"),
         ("Build the twin", "a healthy copy\nof each engine", "green"), ("Add the AI", "detect, diagnose,\npredict, explain", "purple"),
         ("Build the app", "live console, 3D engine,\nassistant", "yellow"), ("Test it", "unseen engines and\nreal NASA flights", "orange")]
RULES = [("The AI never sees the answer", "The simulator knows which fault was started. The monitoring part receives only sensor readings. An automatic test checks this."),
         ("Test engines are always new", "An engine used for testing was never used for learning."),
         ("Every number has a source", "Engine limits come from manuals and certificates. A missing value is shown as missing.")]
TECH = [("Engine and AI", ["Python, NumPy, SciPy", "scikit-learn", "Our own fly-inspired detector"], "code"),
        ("Server", ["FastAPI and WebSocket", "Docker", "Cloud server with a backup"], "db"),
        ("Screens", ["React and TypeScript", "Three.js for the 3D engine", "Works in a normal browser"], "laptop"),
        ("Assistant", ["LLM: Gemini, or local with Ollama", "RAG: semantic search in manuals", "Function calling for live data"], "robot")]
FEAS = [("Technical", ["Runs live today with five engines", "Needs 200 MB of memory. A laptop has 8,000 or more", "A new reading is on the screen in a few milliseconds"], "laptop", "blue"),
        ("Financial", ["Open-source software", "Free cloud server", "No special hardware"], "card", "green"),
        ("Operational", ["Opens in a browser", "Only gives advice, a person decides", "A new engine is a new data file"], "people", "yellow")]
RESULTS = [  # question, answer in plain words, tested on, colour, icon
    ("How often is there a false alarm?", "We played 17 hours of real NASA flights with a healthy engine through our system. The main alarm was silent 99.8 % of the time and came 5 times by mistake. The warning for slow drift came 9 times. Our target is one false alarm in ten hours.", "Real flights (NASA)", "yellow", "warn"),
    ("Does it find the right fault?", "We started 284 faults in simulated engines that the system had never seen. In 221 cases its first guess was right. In 246 cases the right fault was among its first three guesses.", "Our simulator", "green", "search"),
    ("Is the remaining life correct?", "The system gives a range, for example 8 to 61 hours. We checked it on 100 new simulated engines. In 94 to 97 out of 100 checks, the true value was inside the range. But the ranges are still wide.", "Our simulator", "blue", "clock"),
    ("What happens on another machine?", "We also tried recordings of a real ship diesel engine. There the system said it was 93 % sure, but it was right in only 57 % of the cases. Before real use it needs data of real faults.", "Real ship engine", "pink", "gear")]
IDEA = [("gear", "Real engine", "sends its readings: speed, temperatures, pressures"), ("cube", "Digital twin", "a computer model of the same engine in perfect health"), ("question", "Compare", "do both show the same values?"),
        ("robot", "AI", "finds out what is wrong and how long it can wait"), ("people", "Operator", "sees what to do: fly on, come back or land")]
IDEA_EX = [("Example 1: nothing is wrong", "The UAV climbs and the engine gets hotter. The twin climbs too, and it also gets hotter. Both show the same temperature, so there is no alarm.", "green"),
           ("Example 2: something is wrong", "The engine gets hotter, but the twin stays cooler. The climb cannot explain this temperature. ANUMAAN reports it even if no limit is crossed yet.", "pink")]
LIMITS = ["It has not been connected to a real UAV engine yet.", "Fault results come from our simulator. Real fault recordings of these engines are not public.",
          "False alarms on real NASA flights: 5 in 17 hours, silent 99.8 % of the time. Target: 1 in 10 hours.", "Some engine data is not public, so we had to assume it. These values are marked."]
NEXT = ["Record healthy flights of one real engine and adjust the twin to it.", "Connect to a running engine, only listen, and compare our results with the workshop.",
        "Correct how sure the system is, with the first confirmed real faults.", "Move a light version on board the aircraft."]
# conclusion slide: one for the whole project, the same in all four decks
END = [("The problem", "warn", "pink", "An engine failure can cost a MALE UAV its defence mission and the aircraft itself. A fixed limit reacts late and does not say what is wrong or how much time is left."),
       ("What the papers showed", "books", "purple", "AI has a method for every step. But results fall on new data: one detector scored 0.99 in simulation and 0.86 on real flights (1 = perfect). None of our 20 papers tests the whole path."),
       ("What we built", "wrench", "green", "ANUMAAN connects all steps for five engine types: it compares the engine with a healthy digital twin, raises an alarm, ranks the causes, estimates the time left and gives one clear status."),
       ("How well it works", "check", "yellow", "Our simulator: the first guess was right for 221 of 284 faults. Real NASA flights with a healthy engine: 5 false alarms in 17 hours, silent 99.8 % of the time."),
       ("What comes next", "flag", "orange", "Record healthy flights of one real UAV engine, calibrate the twin with them, and compare our warnings with what the workshop finds.")]
GAP = "Each paper is strong in its own step. None of the 20 tests the whole path, from the sensor to the decision, on a UAV piston engine. ANUMAAN connects the steps."

COMPARE = {
 "aayush": [["Paper", "AI method", "Data", "Real machine?", "What we took"],
    ["Probabilistic graphical model", "UAV wing", "Yes, damage simulated", "One twin per engine"], ["Residuals, CNN and an LLM report", "Simulated light aircraft", "No", "Compare with healthy"],
    ["Deep operator network", "Reactor simulations", "No", "Virtual sensors"], ["Reinforcement learning", "Simulator, then reactor", "Yes, without retraining", "Learn in simulation"], ["Hashing like the fly brain", "Fly recordings, data sets", "Biology", "Memory for patterns"]],
 "prasad": [["Paper", "AI method", "Data", "Key result", "What we took"],
    ["Seven regression models", "Real 747 flights", "Error doubles on an unseen flight", "Predict, then compare"], ["CNN with uncertainty", "Real jet engine", "Saw signs six flights earlier", "Score what is unexpected"],
    ["LSTM with two branches", "Real piston aircraft", "Two minutes of warning", "Watch the trend"], ["Graph attention network", "Simulated and airline", "Weaker on real flights", "Physics plus data"], ["Federated LSTM", "Real UAV flights", "66 false alarms per hour, then only 8", "Wait before the alarm"]],
 "krushna": [["Paper", "AI method", "Data", "Key result", "What we took"],
    ["TCN and U-Net", "Real piston aircraft logs", "Good per second, weaker per event", "A wrong sensor is a cause too"], ["ResNet-18, transfer learning", "Real UAV engine", "97 % correct, small test", "Learn from few examples"],
    ["CNN, sim-to-real", "Simulated, real gas engine", "Found 58 %, later 100 % of the faults", "Add healthy real data"], ["RAG with knowledge graph", "Aircraft fault records", "Hallucinations: from 35 % to 17 %", "Search, then answer"], ["LLM agents and rules", "Bearings", "79 of 100 reports had an error", "AI explains, rules decide"]],
 "suyash": [["Paper", "AI method", "Data", "Key result", "What we took"],
    ["Boosted tree ensemble", "Simulated jet engines", "Wrong by 5 flights, by 85 in a strict test", "Test on new engines"], ["Mamba ensemble, conformal", "Simulated jet engines", "Range failed for one engine", "Range per engine"],
    ["GAN with LSTM", "Simulated jet engines", "39 % more error without repair", "Replace a dead sensor"], ["Convolution, Transformer", "Real UAV engine", "Wear seen over 82 hours", "Normal sensors show wear"], ["Transformer and LSTM", "Simulated jet engines", "12 % lower cost", "From forecast to decision"]]}
for m in MEMBERS:
    c = COMPARE[m["key"]]
    for r, k in zip(c[1:], m["papers"]):
        r.insert(0, P[k]["cite"])
    assert all(len(r) == 5 for r in c), m["key"]
