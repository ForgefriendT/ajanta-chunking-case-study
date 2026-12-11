# Chunking Strategies for Cement Plant Safety SOPs

**Case Study 65: Ajanta Cement Works Safety Department (Tasks 85.1 to 85.5)**
Course: LLMs, RAG & Agentic AI · B.Tech CSE 2024–28

| | |
|---|---|
| **Student** | Fauzan Baig |
| **Roll No.** | 150096724092 |
| **Semester** | 5 |
| **Cohort** | Elon Musk |

---

## 1. What is this project? (read this first)

A safety chatbot at a cement plant answers workers' questions from 310 safety procedures (SOPs).
It uses **RAG (Retrieval-Augmented Generation)**:

```
SOP files ──► cut into chunks ──► search finds the 5 best chunks ──► LLM writes the answer from them
                 ▲
                 └── THIS is what we compare: three ways of cutting
```

The chatbot sometimes **leaves out a step** or **mixes the PPE of two procedures**. Both problems come
from *how the text was cut*. We compare three ways of cutting:

| Code | Strategy | In one sentence |
|---|---|---|
| S1 | Fixed | Cut every 300 tokens, whatever is there |
| S2 | Recursive | Cut at paragraphs, then sentences, max 300 tokens, 50 tokens repeated |
| S3 | Heading-aware | One chunk per numbered section, labelled with the SOP title and section |

**Answer: S3 wins.** It removes 73.7% of missing-step errors and 81.8% of mixed-SOP errors for Rs. 247.50 more per month.

## 2. The report

📄 **[report/Case_Study_Report.pdf](report/Case_Study_Report.pdf)** (also as [HTML](report/Case_Study_Report.html))

🌐 **Online version:** once GitHub Pages is switched on (Settings → Pages → Branch: `main`, folder `/ (root)`), the report opens at
**https://forgefriendt.github.io/ajanta-chunking-case-study/**

It explains every task in plain words, with all calculations, charts, a recommendation, a glossary and viva questions.

🎤 **Presenting?** Use the 14-slide [Presentation](report/Presentation.pdf).

🎓 **New to LLMs? Start with the 4-page visual [Learning Guide](report/Learning_Guide.pdf)** (key terms, pictures, viva questions).

## 3. How to run the code

You only need **Python 3.10 or newer**. Nothing to install.

```bash
python run_all.py
```

Or run each step on its own:

```bash
python step1_case_study_calculations.py
```

```bash
python step2_chunking_demo.py
```

All results are saved into the `outputs/` folder.

## 3a. Interactive website (Streamlit)

`streamlit_app.py` is a 7-tab website: Overview, Case Study Maths, Cost Calculator (sliders), Chunking Lab
(cut the SOPs yourself), Ask a Question (see what each strategy retrieves), Fairness and Viva Prep.

Run it on your laptop:

```bash
pip install -r requirements.txt
```

```bash
streamlit run streamlit_app.py
```

Put it online for free: go to **share.streamlit.io** → sign in with GitHub → **Create app** →
repository `ForgefriendT/ajanta-chunking-case-study`, branch `main`, main file `streamlit_app.py` → **Deploy**.

## 4. Where is each task answered?

| Task | Report section | Code that proves it |
|---|---|---|
| 85.1 (a) Explain strategies + 7-step cut example | Section 3 | `chunking_lab/fixed_chunker.py`, `recursive_chunker.py`, `heading_aware_chunker.py`; "Demo 3" in step 2 |
| 85.1 (b) Why S1 mixes two SOPs + fix | Section 3.3 | `boundary_auditor.py` (the "two SOPs" check) |
| 85.2 (a) Defect percentages | Section 4.1 | `step1_case_study_calculations.py` |
| 85.2 (b) Link defects to errors | Section 4.2 | `step1_case_study_calculations.py` (chance per question) |
| 85.3 (a) Error rates + reduction | Section 5.1–5.2 | `step1_case_study_calculations.py` |
| 85.3 (b) Monthly cost, is S3 worth it? | Section 5.3–5.4 | `step1_case_study_calculations.py` |
| 85.4 (a) Why headings help | Section 6.1 | step 2: S2 fails the kiln PPE question, S3 passes |
| 85.4 (b) Long sections | Section 6.2 | `heading_aware_chunker.py` → `pack_sub_steps_into_parts` |
| 85.5 (a) Is it fair? | Section 7.1 | `step1_case_study_calculations.py` (context size, confidence ranges, Fisher test) |
| 85.5 (b) Token-matched test + one more test | Section 7.2–7.3 | `keyword_search.py` → `search_within_token_budget`; "Demo 5" |

## 5. Folder map

```
ajanta-chunking-case-study/
├── README.md                          ← you are here
├── run_all.py                         ← runs everything in order
├── streamlit_app.py                   ← the interactive website
├── requirements.txt                   ← packages the website needs
├── step1_case_study_calculations.py   ← maths for Tasks 85.2, 85.3, 85.5 (uses the exam's numbers)
├── step2_chunking_demo.py             ← real demo: chunk 4 sample SOPs 3 ways and test them
│
├── chunking_lab/                      ← small helper library, one idea per file
│   ├── settings.py                    ← every number in one place (chunk sizes, k, prices)
│   ├── case_study_data.py             ← Tables 85.1, 85.2, 85.3 copied exactly
│   ├── corpus_loader.py               ← reads SOP files into "labelled words"
│   ├── chunk_model.py                 ← what a chunk is
│   ├── fixed_chunker.py               ← S1
│   ├── recursive_chunker.py           ← S2
│   ├── heading_aware_chunker.py       ← S3
│   ├── boundary_auditor.py            ← finds the 3 boundary defects
│   ├── keyword_search.py              ← tiny search engine (BM25): top-k or token budget
│   ├── statistics_helpers.py          ← confidence range + "is it just luck?" test
│   └── table_printer.py               ← prints neat tables
│
├── data/
│   ├── sample_sops/                   ← 4 invented cement-plant SOPs (Markdown)
│   └── demo_questions.py              ← 8 test questions + the phrases a full answer needs
│
├── outputs/                           ← created when you run the code
│   ├── step1_case_study_results.md
│   ├── step2_demo_results.md
│   └── chunks_S1_Fixed.txt …          ← open these to SEE every chunk
│
└── report/
    ├── Case_Study_Report.pdf          ← the final report
    ├── Case_Study_Report.html         ← same report, opens in any browser
    ├── Learning_Guide.pdf / .html     ← short visual guide + viva questions
    ├── Presentation.pdf / .html       ← 14-slide deck for the class presentation
    └── make_pdf.js                    ← optional: rebuild the PDF from the HTML
```

## 6. How the demo works (simple version)

1. **Load**: every word of the 4 SOPs is stored with a label: which SOP and which section it came from.
2. **Chunk**: the same words are cut three ways (S1, S2, S3).
3. **Audit**: because every word is labelled, checking "does this chunk mix two SOPs?" is easy.
4. **Search**: for each test question, a keyword search engine (BM25) picks the best chunks.
5. **Check**: did every required step / PPE item *from the correct SOP* reach the LLM? If not, the LLM could not have answered completely.

No LLM or API key is used. We measure **what the LLM would receive**, which is exactly what chunking controls.

**Simplifications (stated honestly):**
- 1 word is counted as 1 token (real tokenisers give about 1.3 tokens per word).
- BM25 keyword search is used instead of an embedding model.
- Chunk sizes are scaled down about 5× (300 → 60) because the sample SOPs are short.
- The sample SOPs are invented for teaching; they are not real Ajanta Cement Works documents.

## 7. Key results

| Metric | S1 Fixed | S2 Recursive | S3 Heading-aware |
|---|---|---|---|
| Missing-step rate | 21.1% | 14.4% | **5.6%** |
| Mixed-SOP rate | 12.2% | 10.0% | **2.2%** |
| Recall@5 | 0.62 | 0.71 | **0.86** |
| Faithfulness | 0.84 | 0.88 | **0.93** |
| Monthly input cost | Rs. 675.00 | Rs. 607.50 | Rs. 922.50 |
