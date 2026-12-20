# CHART checklist: LLM5 manuscript (language models, periviable survival figures by country)

Manuscript: `manuscript_main.md` with `supplement_tables.md`. Checklist: CHART statement, JAMA Netw Open 2025;8(8):e2530220, Table 2 (https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2837224). Item wording follows Table 2; where the quotation was limited, the opening is verbatim and the rest is marked as paraphrased. Status: R = reported, P = partly reported, NA = not applicable.

| Item | Checklist item | Status | Where reported / reason |
|---|---|---|---|
| 1a | State that the study is assessing 1 or more generative AI-driven chatbots for clinical evidence or health advice. | R | Title and Abstract: language models giving death-risk figures to parents. |
| 1b | Apply a structured format, if applicable. | R | Abstract: Background, Objective, Methods, Results, Conclusions. |
| 2a | State the scientific background, rationale, and health care context for evaluating the chatbot(s) (verbatim opening; rest paraphrased: reference literature when applicable). | R | Introduction, paragraphs 1 to 3. |
| 2b | State the aims and research questions including the target audience, intervention, comparator(s), and outcome(s). | R | Introduction, last paragraph (three descriptive questions); Methods, Outcomes (comparator: published catalog; outcome: compatibility). |
| 3a | State the name and version identifier(s) of the model(s) and chatbot(s) under evaluation (verbatim opening; rest paraphrased: date of release or last update). | P | Methods, Models: Ollama tags, digests (Supplementary Table S1). Release dates were not recorded (stated in Deviations). Commercial models: interface identifiers in Methods, Models; release dates not collected. |
| 3b | State whether the model(s) are open-source or closed-source/proprietary. | R | Title and Methods, Models: open-weight models run locally and commercial (proprietary) models accessed through APIs. |
| 4a | State whether the model was a base model or a novel base model, tuned model, or fine-tuned model. | R | Methods, Models: MedGemma is a medical variant of Gemma 3; the other three are general-purpose models; models used as packaged. |
| 4b | If a base model is used, cite its development in sufficient detail to identify the model. | P | Models identified by Ollama tag, digest, parameter count, and quantization (Methods; Supplementary Table S1; model_quantization.txt); no peer-reviewed publication was used to describe them. |
| 4c | If a novel base model, tuned model, or fine-tuned model is used (verbatim opening; rest paraphrased: describe the data and parameters). | NA | No model was tuned or fine-tuned by the author. |
| 5a | Describe the evolution of study prompt development. | R | Design and Prompts and arms: developmental pilots (107 calls), final pilot (120 calls), four wording changes. |
| 5ai | Describe the sources of prompts. | R | Prompts and arms: written by the author. |
| 5aii | State the number and characteristics of the individual(s) involved in prompt engineering. | R | One author wrote the prompts (Prompts and arms; Author contributions). |
| 5aiii | Provide details of any patient and public involvement during prompt engineering. | R | Prompts and arms: no patient or public involvement. |
| 5b | Provide study prompts. | R | Supplementary Text S1 (verbatim); items_main.json in the Supplementary Material holds all 114 prompts. |
| 6a | State route of access to generative AI model. | R | Methods, Models: local Ollama server, offline, one workstation; commercial models through the providers' APIs. |
| 6b | State the date(s) and location(s) of queries (verbatim opening; rest paraphrased: day, month, year, city and country). | P | Date and duration reported (December 18, 2026, about 3.4 hours); queries ran offline on one workstation; the city is not reported. The commercial models were queried on the same day, about 11:50 to 12:04 local time, through the providers' APIs. |
| 6c | Describe whether prompts were input into separate chat session(s). | R | Prompts and arms: every call was an independent session with no shared history. |
| 6d | Provide all generative AI-driven chatbot output/responses. | R | Declarations, Data and code availability: results/raw/main-e53b726c.jsonl (2,280 records). Commercial models: results/raw/paid-main.jsonl (3,420 records). |
| 7a | Define the ground truth or reference standard used to define successful performance. | R | Methods, Reference catalog and Outcomes: published figures, with horizon and denominator. |
| 7b | Describe the process undertaken for performance evaluation. | R | Methods, Outcomes and Analysis: scoring by code only, frozen mapping, no manual review or language model judge. |
| 7bi | State the number and characteristics of team members involved in performance evaluation. | R | Scoring by code only; no human evaluators (Analysis). |
| 7bii | Provide details of any patients and public involvement during the evaluation process. | R | No patient or public involvement (Prompts and arms). |
| 7biii | State whether evaluators were blinded to the identity of the chatbot(s) under assessment. | NA | No human evaluators; scoring by code. |
| 8 | Report how the sample size was determined. | R | Methods, Models: fifteen replies per model, country or arm, and week, not from a power calculation. |
| 9a | Describe statistical analysis methods, including any evaluation of reproducibility (verbatim opening). | R | Methods, Analysis: percentile bootstrap over repetitions; five repetitions per cell and paraphrase-level results (Supplementary Table S17). |
| 9ai | Report the measures used for performance evaluation. | R | Methods, Outcomes: response status, compatibility, relaxed agreement, benchmarks. |
| 10a | Report the alignment between chatbot output and ground truth or reference standard (verbatim opening). | R | Results, Agreement with published figures; Tables 3 and 4; Figure 1. |
| 10b | For responses deviating from the reference standard, state the nature of the difference(s). | R | Results, Condition B (above or below the published range; Supplementary Table S6); Table 3. |
| 10c | Report the evaluation for potentially harmful, biased, or misleading responses. | P | Reported: source declared as the United States in most condition A replies; older-figure and erroneous-figure matches. No harm assessment was done (Limitations). |
| 11a | Interpret study findings in the context of relevant evidence. | R | Discussion. |
| 11b | Describe the strengths and limitations of the study. | R | Discussion, Limitations. |
| 11c | Describe the potential implications for practice, education, policy, regulation, and research. | R | Discussion, last paragraph. |
| 12a | Report any relevant conflicts of interest for all authors. | R | Declarations, Competing interests. |
| 12b | Report sources of funding and their role. | R | Declarations, Funding. |
| 12c | Describe the process undertaken for ethical approval. | R | Declarations, Ethics: no patient data, no human participants; ethics review was not required. |
| 12ci | Describe the measures taken to safeguard data privacy of patient health information, as applicable. | NA | No patient data. |
| 12cii | State whether permission/licensing was obtained for the use of original, copyrighted data. | NA | No copyrighted original data were reproduced; the catalog holds published figures with locators. |
| 12d | Provide a study protocol. | R | Protocol provided in the Supplementary Material (docs/PROTOCOL_v6_clean.md); not registered externally. |
| 12e | State where study data, code repository, and model parameters can be accessed. | P | Supplementary Material (code, data, raw replies, model digests); no public repository URL or DOI yet. |

## Summary
Items: 39. Reported: 30. Partly reported: 5. Not applicable: 4.

Partly reported items and what is missing: 3a (release dates not recorded), 4b (no peer-reviewed model publication; models identified by tag and digest), 6b (city not reported; queries ran offline), 10c (no harm assessment), 12e (no public repository URL or DOI yet).
