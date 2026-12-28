# How to check a paper by hand (about 5 minutes)

Worked example: **Krushna Bade, paper 05**, "Predictive Maintenance MCP: An Open-Source Framework for Bridging
Large Language Models and Industrial Condition Monitoring via the Model Context Protocol", Applied Sciences, 2026.
Every other paper is checked the same way; its details are in `papers/<Member>/PAPERS.md`.

## Step 1. The PDF is the paper
Open `papers/Krushna_Bade/05_Predictive_Maintenance_MCP_….pdf`, page 1.

| Look for | Where on page 1 (MDPI layout) | Should say |
|---|---|---|
| Journal | top-left logo | *applied sciences* |
| Title and author | centre | the title above; Luigi Gianpio Di Maggio, Politecnico di Torino |
| Dates | left column | Received 28 Jan 2026, Accepted 13 Mar 2026, Published 15 Mar 2026 |
| Citation and DOI | left column / footer | Appl. Sci. 2026, 16, 2812; https://doi.org/10.3390/app16062812 |

Other publishers: Taylor & Francis, De Gruyter and Elsevier put journal, ISSN and DOI on a cover page;
Nature (Scientific Reports) and IEEE put journal and DOI in the header of page 1.

## Step 2. The DOI is real
Click https://doi.org/10.3390/app16062812. It must open the same title on mdpi.com.
The PDF we downloaded is https://www.mdpi.com/2076-3417/16/6/2812/pdf.

## Step 3. The journal is in Scopus (this is the requirement)
1. Open https://www.scopus.com/sources (no login needed).
2. Left box: choose **Title**, type `Applied Sciences`, click **Find sources**.
   Find the row **Applied Sciences (Switzerland)**, CiteScore 6.1.
   Compare with `Journal_Scopus_Title/Krushna_Bade/05_….png` (our row is highlighted in yellow).
3. Same page, choose **ISSN**, type `2076-3417`. Exactly one result: Applied Sciences (Switzerland).
   Compare with `Journal_Scopus_ISSN/Krushna_Bade/05_….png`.
4. Click the journal name, or open https://www.scopus.com/sourceid/21100829268.
   "Years currently covered by Scopus" must include 2026, and no "discontinued" notice.
   All 22 journals are in `Journal_Scopus_Coverage.md`.

## Step 4 (extra, optional). The paper itself is in Scopus
1. https://www.scopus.com → **Author Search** → last name `Di Maggio`, first name `Luigi` → Search.
2. Open "Di Maggio, Luigi Gianpio, Politecnico di Torino".
3. The newest document is this paper (Applied Sciences (Switzerland), 2026).
   Compare with `Paper_Scopus/Krushna_Bade/05_….png`.

The free profile shows only the author's newest document, so this step works for 26 of the 45 papers.
With a Scopus login, search the DOI in Document search instead; that works for every paper.

## Step 5. The numbers match (when the study notes exist)
Every number in a study note names its table or figure in the PDF ("Table 3", "Fig. 5"). Open that table and compare.

## Survey papers (28 December 2026)
Same checks for the 34 papers in `RESEARCH_PAPERS/Survey_Paper/NEW_PAPERS_2026-12-28.md`. Screenshots: `Journal_Scopus_ISSN/Survey_Papers/` and `Paper_Scopus/Survey_Papers/`, same number and name as the paper. An author profile needs up to 9 seconds before it lists the papers.
