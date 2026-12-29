"""Builds FINAL_DELIVERABLES/papers with one numbered folder per member, a PAPERS.md in each and a roster, laid out like research/papers."""
import re, shutil
import pymupdf
import build_folder as F
P = F.OUT / 'papers'
LINE = {  # library number: what it does, why it matters for ANUMAAN
 2: ('An LLM agent works beside the digital twin of a simulated plant and writes the record of each action.', 'Control was the same with and without the LLM, so the AI may explain and need not decide.'),
 3: ('Repairs late and missing UAV readings with a smooth curve and looks for faults on a small computer.', 'We also estimate missing readings, and we keep the gap visible.'),
 4: ('Predicts the life of a simulated jet engine and colours a 3D engine by its condition.', 'Our 3D twin also lights the affected part.'),
 5: ('Compares a deep network with two simple detectors on a simulated light aircraft.', 'The deep network was no better on healthy flights, so we start with simple detectors.'),
 9: ('Sets alarm limits with a promise about false alarms, tested on a simulated chemical plant.', 'False alarms rose from 3.6 to 34.3 % in healthy operation it had not seen. Our limits must cover all conditions.'),
 13: ('Finds the root cause of engine faults from 634 written records with a Bayesian network.', 'We also rank causes with Bayesian reasoning.'),
 14: ('Detects faults of a simulated UAV and shows with SHAP which sensor decided.', 'We also show the evidence for each cause.'),
 17: ('Review of anomaly detection in general aviation flight data.', 'Shows what is needed before an anomaly can be called wear.'),
 18: ('An assistant decides whether a question is about the machine or about the manual.', 'Our assistant also uses live state and manuals.'),
 21: ('Review of AI agents for maintenance.', 'Background for our assistant.'),
 22: ('Lets a language model call fixed vibration analysis tools, so each step can be repeated.', 'The model asks, the tools calculate. We follow the same rule.'),
 23: ('Monitors ship generators. A language model is used only when an operator asks or an anomaly is confirmed.', 'Monitoring keeps running without the language model, as in our system.'),
 24: ('Searches for a rival explanation to test whether an AI claim is weak.', 'An idea for a stronger check of our assistant.'),
 28: ('Public data set of 128 simulated jet engines that run until they fail.', 'The usual test ground for life prediction.'),
 30: ('Combines a life forecast with rules for ending a mission. Only the abstract was available.', 'Close to our mission decision.'),
 31: ('Turns a smell into a sparse fingerprint, as the fruit fly does (FlyHash).', 'The basis of our fly-inspired detector.'),
 33: ('Tests how long four detectors should wait before an alarm, on wind turbines.', 'The reason for our rule of 3 unusual results out of 5.'),
 34: ('Review of fault diagnosis for satellites and UAVs.', 'Shows that engines of UAVs are hardly covered.'),
 35: ('Introduces SHAP, which divides a prediction among its inputs.', 'The usual way to explain a model.'),
 36: ('Introduces the LSTM network for sequences.', 'Used in many of the papers we compare.'),
 37: ('Introduces retrieval-augmented generation: search first, then answer.', 'The principle of our assistant.'),
 38: ('Introduces ReAct: a language model thinks, calls a tool and reads the result.', 'The basis of tools for AI assistants.'),
 39: ('Shows how calibration data give alarm limits with a statistical promise.', 'The method behind our alarm limits.'),
 41: ('Finds faults made on purpose in a real ship diesel engine.', 'A real piston engine. We used its data to test our confidence values.'),
 42: ('Rejects faults that fit none of the known ones.', 'A system must be able to say that it does not know the fault.'),
 43: ('Grades the health of an engine in levels. The title says UAV, the data are simulated jet engines.', 'A reminder to check the data behind a title.'),
 46: ('Review of fault diagnosis from classic machine learning to language models.', 'Background for the diagnosis part.'),
 47: ('Janelia and Google DeepMind build a virtual fruit fly that walks and flies.', 'Background for the fly idea. It is about movement, not detection.'),
 48: ('Measures how well fault knowledge moves between small piston aero engines.', 'Moving to another engine is the hardest case, which is also our next step.'),
 49: ('Hears a wrong ignition timing of a piston aero engine from its sound waves.', 'Direct evidence on the kind of engine we study.'),
 50: ('Hears faults of UAV motors with a network inspired by nerve cells and tuned by a genetic algorithm.', 'The score fell from 0.94 to 0.07 under strong noise.'),
 51: ('Review of digital twins and AI for aviation maintenance. Only the abstract was available.', 'Background for the twin part.'),
 52: ('Review of deep learning for anomalies in UAV flight data. Only the abstract was available.', 'Background for the detection part.'),
 53: ('Shows that a common way of scoring detectors makes even random scores look excellent.', 'We count alarm events and not only points.'),
 54: ('NASA watches spacecraft data with an LSTM and ignores weak error peaks.', 'The share of correct alarms rose from 49 to 88 %.'),
 55: ('NASA compares a running jet engine with its model and finds bleed-valve faults.', 'The same idea as our difference from the twin.'),
 56: ('Learns bearing faults from simulation and recognizes most of them on a test rig.', 'Simulated faults can be useful for real machines.'),
 59: ('Compares deep networks on airline flights with the judgement of experts.', 'Helps to choose a network for sequences.'),
 60: ('Predicts remaining life as a range and corrects it. Coverage rose from 59 to 80 %.', 'We show remaining life as a calibrated range.'),
 61: ('Compares a language model with an LSTM for the life of bearings.', 'The simple LSTM was better and much faster.'),
 62: ('Plans the time and the extent of maintenance from a predicted range.', 'Shows how a range leads to a decision.'),
 63: ('A tiny neural network finds fake messages on the CAN bus within microseconds.', 'Our engine link also uses the CAN bus.'),
 65: ('Compares small forecasting models with language models for finding anomalies.', 'The small models were better and cheaper.'),
 67: ('Argues for models that can be read directly instead of explaining a black box.', 'Our diagnosis is readable by design.')}
WHY = {1: 'Gives the definition we use: one twin per machine, updated by its readings.', 66: 'Proves on a real engine that a twin can pick out what is unusual.', 15: 'Closest to our method: compare with a twin, then diagnose the difference. Read in the manuscript version.',
 64: 'Our twin also estimates values that no sensor measures.', 68: 'Our AI also learns in simulation first. This is the best example that it can work on a real machine.', 6: 'The heart of our method: predict the healthy value, then look at the difference.',
 7: 'One of the few studies on a piston aircraft engine.', 8: 'Counts false alarms per hour, as we do.', 10: 'Shows how much a detector can lose between simulation and real flights.', 11: 'The idea behind the fly-inspired memory in our detector.',
 16: 'Our ranking also asks first whether the sensor is wrong.', 12: 'A real UAV engine with real faults.', 40: 'Healthy data of one real engine can close the gap to simulation. This is our planned next step.', 20: 'Our assistant also searches before it answers.', 19: 'The reason why our assistant explains but never decides.',
 25: 'We test only on engines the model has never seen.', 26: 'A range must hold for one engine and not only on average.', 27: 'Sensors fail in flight, and the forecast must survive that.', 29: 'Real wear of a UAV engine can be seen in its sensors.', 44: 'Connects a forecast with a decision, the last step of our system.'}
nz = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
stem = lambda t: re.sub(r'_+', '_', re.sub(r'[^A-Za-z0-9]+', '_', t)).strip('_')[:88].rstrip('_')
heads = {}
for g in ('papers/**/*.pdf', 'RESEARCH_PAPERS/Survey_Paper/PapersPDF/*.pdf', 'RESEARCH_PAPERS/Survey_Paper/Search_2026-12-29/pdf/*.pdf'):
    for f in F.R.glob(g):
        d = pymupdf.open(f); heads[f] = (nz(''.join(d[i].get_text() for i in range(min(2, len(d))))), len(d))
def pdf(i):
    if i == 36: return None                         # its title appears in other papers, and we have no copy
    k = nz(F.M[i]['title'])[:38]; h = [f for f, (t, _) in heads.items() if k in t] or [f for f in heads if k[:30] in nz(f.stem)]
    return h[0] if h else None
note = {}; roster = ['# Paper roster', '', 'All 64 papers of the survey, divided between the four members like in research/papers. In each folder 01 to 05 are the main papers with one slide each, 06 to 08 are the short mentions on the slide "We also used", and the rest belongs to the same topic. Ref. is the number in the survey.', '']
total = 0
for m, topic, person, prn, title, q, papers in F.MEMBERS:
    d = P / person.replace(' ', '_'); d.mkdir(parents=True, exist_ok=True)
    for old in d.glob('[0-9][0-9]_*.pdf'): old.unlink()
    main = {i: w for i, _, w in papers}; ids = list(main) + F.EXTRA[m]; rows = []; body = []
    for n, i in enumerate(ids, 1):
        r = F.M[i]; role = 'main paper' if n < 6 else ('also used' if n < 9 else 'same topic'); src = pdf(i); name = f'{n:02d}_{stem(r["title"])}.pdf'
        if src: shutil.copyfile(src, d / name); total += 1; pages = heads[src][1]; cell = f'[PDF]({name})'
        else: pages = ''; cell = 'not on disk'
        link = 'https://doi.org/' + r['doi'] if r.get('doi') else r['url']; what, why = (main[i] + '.', WHY[i]) if i in main else LINE[i]
        rows.append(f"| {n:02d} | {role} | {r['title']} | {F.short(i)} | {r.get('journal') or ''} | [{F.ref[i]}] | {cell} |")
        body += ['', f"## {n:02d}. {r['title']}", '', '| Field | Value |', '|---|---|', f'| Role | {role} |', f'| Authors and year | {F.short(i)} |', f"| Journal | {r.get('journal') or ''} |", f'| Link | {link} |', f'| Survey reference | [{F.ref[i]}] |', f'| Length | {str(pages) + " pages" if pages else "PDF not on disk"} |', '', f'**What it does:** {what}', '', f'**Why it matters for ANUMAAN:** {why}']
    head = [f'# {person} ({prn}): paper list', '', f'**Module:** {m} {topic}  ', f'**Seminar topic:** {title}  ', f'**Question:** {q}', '', '01 to 05 are the main papers, one slide each. 06 to 08 are mentioned briefly. The others belong to the same topic in our survey.', '', '## Summary', '', '| # | Role | Title | Authors | Journal | Ref. | File |', '|---|---|---|---|---|---|---|'] + rows
    (d / 'PAPERS.md').write_text('\n'.join(head + body) + '\n', encoding='utf-8')
    roster += [f'## {m} {topic}: {person} ({prn})', '', f'Question: {q}', '', '| # | Role | Title | Authors | Journal | Ref. | File |', '|---|---|---|---|---|---|---|'] + [x.replace('[PDF](', f"[PDF]({person.replace(' ', '_')}/") for x in rows] + ['']
    print(person, len(ids), 'papers,', len(list(d.glob('*.pdf'))), 'PDFs')
(P / 'ROSTER.md').write_text('\n'.join(roster), encoding='utf-8'); assert '—' not in '\n'.join(roster); print('PDFs', total)
