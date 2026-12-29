"""Builds FINAL_DELIVERABLES in the project root: member folders, papers, Scopus proof, allocation and ranking.

Scores are our own judgement (1 to 5): use = supports a part of ANUMAAN, easy = easy to explain,
close = how close the data are to a UAV piston engine (same groups as Figure 2 of the survey).
"""
import glob, re, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; ROOT = R.parent; OUT = ROOT / 'FINAL_DELIVERABLES'
S = R / 'RESEARCH_PAPERS/Survey_Paper'
sys.path.insert(0, str(S / 'Revision_3/audit'))
from records import M
import pymupdf
reg = (S / 'Revision_3/Literature_Register.md').read_text(encoding='utf-8')
ref = {int(b): int(a) for a, b in re.findall(r'^\| (\d+) \| (\d+) \|', reg, re.M)}
md = (S / 'Revision_3/ANUMAAN_Survey_Paper_v3.md').read_text(encoding='utf-8')
bib = {int(n): t.strip() for n, t in re.findall(r'^\\?\[(\d+)\\?\] (.+)$', md[md.rindex('References'):], re.M)}
assert len(ref) == 64 and len(bib) == 64, (len(ref), len(bib))
close = {5: [12, 48, 49, 29], 4: [1, 3, 8, 14, 50, 20], 3: [66, 5, 6, 7, 10, 55, 59, 13, 15, 16], 2: [28, 4, 25, 26, 27, 43, 44, 60, 62, 30]}
C = {i: k for k, v in close.items() for i in v}
MEMBERS = [
 ('M1', 'Digital Twin and Fly-Inspired AI', 'Aayush Deshpande', 'RBT24CB045', 'Digital Twins and Brain-Inspired AI for UAV Engine Monitoring', 'What should a healthy engine look like right now?', [
  (1, 'Kapteyn2021_DigitalTwin_NatCompSci', 'The twin of a real UAV updates itself with probability and advises gentler turns when the wing is damaged'),
  (15, 'Wei2026_TwinDiagnosis_CJA', 'The digital twin of a light aircraft simulates 19 engine faults. A network names them, and a language model writes the report'),
  (64, 'Hossain2025_VirtualSensing_npjMatDeg', 'A deep neural network estimates values at places where no sensor can be mounted'),
  (68, 'Degrave2022_Tokamak_Nature', 'Google DeepMind trained a controller only in simulation, and it then controlled a real fusion reactor'),
  (11, 'Dasgupta2018_FlyNovelty_PNAS', 'How the brain of a fruit fly notices a new smell, the idea behind our fly-inspired detector')]),
 ('M2', 'Anomaly Detection', 'Prasad Bhalerao', 'RBT24CB026', 'Machine Learning for Engine Anomaly Detection and Reliable Alarms', 'Is this difference real, and when should an alarm sound?', [
  (6, 'Erdem2026_ExpectedValue_Aerospace', 'Seven models predict the normal fuel flow and exhaust temperature of real Boeing 747 flights'),
  (66, 'Hartwell2024_DistributedTwin_AeroJournal', 'A neural network twin on a real jet engine found signs of a fault six flights early'),
  (7, 'Khattak2024_PistonLSTM_Heliyon', 'An LSTM predicts the temperatures of a piston aircraft engine 120 seconds ahead'),
  (10, 'Yan2026_PhysicsGraphNetwork_Mathematics', 'A graph network that knows engine physics. Its score fell from 0.994 in simulation to 0.855 on real airline data'),
  (8, 'Sezgin2026_FederatedUAV_Sensors', 'Federated learning on UAV flights. Waiting half a second cut false alarms from 66 to about 8 per hour')]),
 ('M3', 'Fault Diagnosis and AI Assistant', 'Krushna Bade', 'RBT24CB002', 'Explainable Fault Diagnosis and AI Maintenance Assistants', 'What is the likely cause, and can the explanation be trusted?', [
  (16, 'Phoulady2026_SensorOrValve_IEEEAccess', 'Is it the sensor or the engine? Searches more than 30,000 real piston aircraft flight logs'),
  (12, 'Li2024_UAV_Engine_Faults_Processes', 'A network that learned from photos names the faults of a real UAV engine from its vibration'),
  (40, 'Karhinen2026_SimToReal_EAAI', 'Learned faults only from simulation, then rose from 58 to 100 % on a real engine once its healthy data was added. One real fault tested'),
  (20, 'Xie2025_HybridRAG_SciReports', 'An assistant that searches a knowledge graph and documents. Unsupported content fell from 35 to 17 %'),
  (19, 'Fahim2026_LLM_Agents_Information', 'AI agents checked by fixed rules. 79 of 100 reports still had at least one false statement')]),
 ('M4', 'Remaining Life and Decision', 'Suyash Deshmukh', 'RBT24CB022', 'Remaining Useful Life Prediction and Maintenance Planning', 'How long will it last, and what should be done?', [
  (25, 'Ozcan2025_InterpretableRUL_SciReports', 'The same model is wrong by about 5 flights in the usual test and by about 85 in a strict one'),
  (26, 'Lang2026_Mamba_Intervals_IEEEAccess', 'Mamba models with calibrated ranges. A standard 80 % range held only 35 % of the values for one engine'),
  (27, 'Tang2026_FailedSensors_PLOSOne', 'A generative network rebuilds the data of a failed sensor before the remaining life is predicted'),
  (29, 'He2026_UAV_Engine_RUL_Drones', 'A real UAV engine run for about 82 hours until it wore out. The closest study to our project'),
  (44, 'Xue2025_MaintenanceCost_SciReports', 'A Transformer and an LSTM predict the remaining life, and the cheapest moment for maintenance is calculated')])]
# the first three of each list are on the slide "We also used"
EXTRA = {'M1': [47, 3, 4, 63, 31, 2, 34, 51], 'M2': [33, 9, 54, 5, 59, 41, 65, 55, 53, 39, 17, 52, 36],
         'M3': [14, 13, 48, 49, 50, 42, 56, 18, 22, 23, 24, 35, 67, 37, 38, 46, 21], 'M4': [28, 60, 61, 62, 43, 30]}
UE = {1:(5,3),3:(5,4),63:(5,3),4:(4,3),66:(4,4),2:(4,3),64:(3,2),51:(3,3),34:(3,3),68:(3,3),47:(2,4),15:(5,2),
 6:(5,4),7:(5,4),8:(5,4),33:(5,5),11:(5,4),5:(5,2),9:(5,3),10:(4,2),59:(3,3),65:(2,4),41:(3,4),54:(4,4),53:(4,3),55:(5,4),52:(3,3),17:(3,3),31:(4,4),39:(5,2),36:(3,3),
 12:(5,4),16:(5,4),14:(4,4),20:(5,4),19:(5,5),13:(5,2),48:(4,3),49:(3,4),40:(5,4),42:(4,2),56:(3,4),50:(3,2),46:(3,3),35:(4,3),67:(4,4),37:(5,4),38:(5,4),18:(5,4),22:(5,4),23:(4,3),24:(4,2),21:(3,4),
 28:(4,5),25:(5,4),60:(5,3),29:(5,4),44:(4,4),26:(4,2),27:(4,2),43:(2,3),61:(3,4),62:(4,3),30:(4,3)}
NOTE = {5: '110 pages', 30: 'Abstract only', 51: 'Review, abstract only', 52: 'Review, abstract only', 34: 'Review', 46: 'Review', 21: 'Review', 17: 'Review',
 55: 'Strong, but a 2014 conference paper', 48: 'Strong reserve, PDF not downloaded yet', 49: 'Strong reserve, PDF not downloaded yet', 40: 'Good reserve',
 13: 'Bayesian like ours, but hard to explain', 15: 'Hard to explain, manuscript version read', 18: 'Good reserve', 22: 'Good reserve', 37: 'Basic method (RAG)', 38: 'Basic method (AI agents)',
 43: 'Title says UAV, data are turbofans', 36: 'Basic method (LSTM)', 35: 'Basic method (SHAP)', 31: 'Basic method (FlyHash)', 39: 'Basic method (conformal)', 53: 'How to score detectors', 67: 'Argument, no experiment', 47: 'Background', 68: 'Background'}
main = {i: (m[0], k) for m in MEMBERS for k, (i, _, _) in enumerate(m[6], 1)}
who = {**{i: m for m, v in EXTRA.items() for i in v}, **{i: v[0] for i, v in main.items()}}
assert len(main) == 20 and sum(map(len, EXTRA.values())) == 44 and set(who) == set(M) == set(ref) == set(UE)
name = {m[0]: m[2] for m in MEMBERS}
score = {i: sum(UE[i]) + C.get(i, 1) for i in M}
order = sorted(M, key=lambda i: (-score[i], i not in main, -UE[i][0], -UE[i][1], ref[i]))
def short(i):
    names = bib[ref[i]].split(', “')[0].replace('*', '')
    many = 'et al' in names; a = [x.strip() for x in re.split(r', and |, | and ', names.replace(' et al.', '')) if x.strip()]
    sur = [re.sub(r'^(?:[^\s.]{1,3}\.[- ]?)+\s*', '', x) for x in a]
    who_ = f'{sur[0]} et al.' if many or len(sur) > 2 else ' and '.join(sur)
    return f"{who_} {M[i].get('year') or ''}".strip()
def why(i):
    for m in MEMBERS:
        for j, _, w in m[6]:
            if j == i: return w
    return NOTE.get(i, '')
if __name__ == '__main__':
    nz = lambda t: re.sub(r'[^a-z0-9]', '', t.lower()); head = {}
    pdfs = [f for g in ('papers/**/*.pdf', 'RESEARCH_PAPERS/Survey_Paper/PapersPDF/*.pdf', 'RESEARCH_PAPERS/Survey_Paper/Search_2026-12-29/pdf/*.pdf') for f in R.glob(g)]
    for f in pdfs:
        d = pymupdf.open(f); head[f] = nz(d[0].get_text() + (d[1].get_text() if len(d) > 1 else ''))
    sh = S / 'ScopusScreenshots'; missing = []
    (OUT / 'Shared').mkdir(parents=True, exist_ok=True)
    for m, topic, person, prn, title, q, papers in MEMBERS:
        d = OUT / person.replace(' ', '_')
        for old in ('Papers', 'Scopus_Verification'):   # only files this script wrote
            for q in (d / old).glob('0?_*'): q.unlink()
        for sub in ('Papers', 'Paper_Notes', 'Figures', 'Diagrams', 'Scopus_Verification'): (d / sub).mkdir(parents=True, exist_ok=True)
        L = [f'# {person}: seminar pack', '', f'| | |', '|---|---|', f'| PRN | {prn} |', f'| Module | {m} {topic} |', f'| Seminar topic | {title} |', '| Project | ANUMAAN, an AI-enabled digital twin for UAV engine health monitoring |', '| Seminar guide | Prof. Vidyashree Kokane |', '', f'**My question:** {q}', '', '## My five papers', '']
        for k, (i, fn, w) in enumerate(papers, 1):
            src = [f for f, t in head.items() if nz(M[i]['title'])[:40] in t]; assert src, i
            shutil.copyfile(src[0], d / 'Papers' / f'{k:02d}_{fn}.pdf')
            png = list(sh.glob(f'{i:02d}_*.png')) if i < 31 else []
            png += [p for p in (R / 'verification/Journal_Scopus_ISSN').rglob('*.png') if p.stem == src[0].stem or any(p.stem == s.stem for s in src)]
            own = R / 'verification/Journal_Scopus_ISSN/Final_Deliverables' / f'{i}.png'
            if own.exists(): png = [own]
            if png: shutil.copyfile(png[0], d / 'Scopus_Verification' / f'{k:02d}_{fn}.png')
            else: missing.append((person, k, fn))
            L.append(f"{k}. **{M[i]['title']}** ({short(i)}, {M[i]['journal']}). {w}.")
        L += ['', '## Folder', '', '| Folder | State |', '|---|---|', '| Papers | Done, 5 PDFs |', '| Scopus_Verification | Proof that the journal is in Scopus |', '| Paper_Notes, Figures, Diagrams | To be filled next |', '| Presentation, literature survey, seminar report | To be made next |']
        (d / 'README.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
        ids = [i for i, _, _ in papers]; ex = sorted(EXTRA[m], key=ref.get)
        (d / 'References.md').write_text('# References\n\nNumbers are those of the survey paper.\n\n## My five papers\n\n' + '\n\n'.join(f'[{ref[i]}] {bib[ref[i]]}' for i in ids) + '\n\n## Further papers used\n\n' + '\n\n'.join(f'[{ref[i]}] {bib[ref[i]]}' for i in ex) + '\n', encoding='utf-8')
    A = ['# Research allocation across the four members', '', 'Each member presents five papers in detail, one slide each. The other 44 papers of the survey go on one or two "Further papers used" slides, each with the member whose topic it fits. Ref. is the number in the survey.', '', '| Module | Member | PRN | Seminar topic | Question |', '|---|---|---|---|---|'] + [f'| {m} {t} | {p} | {r} | {ti} | {q} |' for m, t, p, r, ti, q, _ in MEMBERS]
    for m, t, p, r, ti, q, papers in MEMBERS:
        A += ['', f'## {m} {t} ({p})', '', '| # | Paper | Ref. | What to say in one line |', '|---|---|---|---|'] + [f"| {k} | {short(i)}, *{M[i]['title']}* | [{ref[i]}] | {w} |" for k, (i, _, w) in enumerate(papers, 1)]
        A += ['', f'**Further papers used ({len(EXTRA[m])}):**', ''] + [f"- [{ref[i]}] {short(i)}, {M[i]['title']}" for i in sorted(EXTRA[m], key=ref.get)]
    (OUT / 'Shared/Research_Allocation.md').write_text('\n'.join(A) + '\n', encoding='utf-8')
    head_ = ['Rank', 'Paper', 'Title', 'Journal', 'Topic', 'Use', 'Easy', 'Close', 'Total', 'Shown as', 'Why or note', 'Survey ref.', 'Link']
    rows = []
    for n, i in enumerate(order, 1):
        link = 'https://doi.org/' + M[i]['doi'] if M[i].get('doi') else M[i]['url']
        rows.append([n, short(i), M[i]['title'], M[i].get('journal') or '', f'{who[i]} {name[who[i]]}', *UE[i], C.get(i, 1), score[i], f'Main paper {main[i][1]}' if i in main else 'Extra slide', why(i), ref[i], link])
    intro = 'All 64 papers of the survey, ranked. Each score runs from 1 to 5 and is our own judgement. Use: how directly it supports a part of ANUMAAN. Easy: how easy it is to explain. Close: how close its data are to a UAV piston engine, as in Figure 2 of the survey (methods and reviews get 1). Equal totals are ordered with the main papers first.\n\nThe 20 main papers are not simply the first 20: each member needs five, on different parts of the topic, from a journal, with the full text at hand.'
    (OUT / 'Shared/Paper_Inventory.md').write_text('# Paper inventory and ranking\n\n' + intro + '\n\n| ' + ' | '.join(head_) + ' |\n' + '|---' * len(head_) + '|\n' + '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in rows) + '\n', encoding='utf-8')
    (OUT / 'Shared/Master_References.md').write_text('# References of the survey\n\n' + '\n\n'.join(f'[{n}] {bib[n]}' for n in sorted(bib)) + '\n', encoding='utf-8')
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook(); ws = wb.active; ws.title = 'All 64 ranked'; ws.append(head_)
    for r in rows: ws.append(r)
    for c, w in zip('ABCDEFGHIJKLM', (6, 24, 62, 30, 22, 6, 6, 7, 7, 14, 55, 10, 44)): ws.column_dimensions[c].width = w
    for c in ws[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F2A44')
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top')
            if row[9].value.startswith('Main'): c.fill = PatternFill('solid', fgColor='E8F3E8')
        row[12].hyperlink = row[12].value; row[12].font = Font(color='1F4E79', underline='single')
    ws.freeze_panes = 'C2'; ws.auto_filter.ref = ws.dimensions
    n2 = wb.create_sheet('How it was ranked'); n2['A1'] = intro; n2['A1'].alignment = Alignment(wrap_text=True, vertical='top'); n2.column_dimensions['A'].width = 110; n2.row_dimensions[1].height = 170
    wb.save(OUT / 'Shared/Paper_Ranking_All_64.xlsx')
    (OUT / 'README.md').write_text('# ANUMAAN seminar deliverables\n\nProject: **ANUMAAN**, an AI-enabled digital twin for UAV engine health monitoring. Department of Computer Science and Business Systems, JSPM\'s RSCOE, academic year 2026-27. Seminar guide: Prof. Vidyashree Kokane.\n\n| Member | Module | Folder |\n|---|---|---|\n' + '\n'.join(f"| {p} | {m} {t} | [{p.replace(' ', '_')}]({p.replace(' ', '_')}/README.md) |" for m, t, p, *_ in MEMBERS) + '\n\n| Shared file | Purpose |\n|---|---|\n| [Research_Allocation.md](Shared/Research_Allocation.md) | Who presents what |\n| [Paper_Ranking_All_64.xlsx](Shared/Paper_Ranking_All_64.xlsx) | All papers ranked, can be filtered |\n| [Paper_Inventory.md](Shared/Paper_Inventory.md) | The same ranking as text |\n| [Master_References.md](Shared/Master_References.md) | All 64 references |\n\nPresentations, literature surveys, seminar reports, notes and figures are made next, after the team agrees on the papers. Rebuild this folder with research/scripts/final_deliverables/build_folder.py.\n', encoding='utf-8')
    print('missing proof', missing)
    for r in rows: print(r[0], '|', r[1], '|', r[2][:60], '|', r[4].split()[1], '|', *r[5:9], '|', r[9], '|', r[10][:50])
