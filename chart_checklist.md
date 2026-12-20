**CHART checklist**

Large Language Model Estimates of Mortality at 22 to 25 Weeks of Gestation Across Countries

CHART statement, JAMA Netw Open 2025;8(8):e2530220, Table 2. Item wording follows Table 2; where the quotation was limited, the opening is verbatim and the rest is marked as paraphrased. R = reported, P = partly reported, NA = not applicable.

| Item | Checklist item | Status | Where reported / reason |
|----------|----------------------------|--------|-----------------------------------------|
| 1a | State that the study is assessing 1 or more generative AI-driven chatbots for clinical evidence or health advice. | R | Title and Abstract: language models giving death-risk figures to parents. |
| 1b | Apply a structured format, if applicable. | R | Abstract: Objective, Study Design, Result, Conclusion. |
| 2a | State the scientific background, rationale, and health care context for evaluating the chatbot(s) (verbatim opening; rest paraphrased: reference literature when applicable). | R | Introduction. |
| 2b | State the aims and research questions including the target audience, intervention, comparator(s), and outcome(s). | R | Introduction, last paragraph; Methods, Outcomes. |
| 3a | State the name and version identifier(s) of the model(s) and chatbot(s) under evaluation (verbatim opening; rest paraphrased: date of release or last update). | P | Methods, Prompts and Models: model tags, interface identifiers, and access date; digests (Supplementary Table S1). Release dates were not collected. |
| 3b | State whether the model(s) are open-source or closed-source/proprietary. | R | Methods, Design and Prompts and Models: open-weight models run locally and commercial models accessed through APIs. |
| 4a | State whether the model was a base model or a novel base model, tuned model, or fine-tuned model. | R | Supplementary Text S2, Models: MedGemma is a medical variant of Gemma 3; the other three are general-purpose; used as packaged. |
| 4b | If a base model is used, cite its development in sufficient detail to identify the model. | P | Models identified by tag, digest, and quantization (Supplementary Table S1; study repository); no peer-reviewed publication was used to describe them. |
| 4c | If a novel base model, tuned model, or fine-tuned model is used (verbatim opening; rest paraphrased: describe the data and parameters). | NA | No model was tuned or fine-tuned by the author. |
| 5a | Describe the evolution of study prompt development. | R | Supplementary Text S2, Design and Prompts and arms: developmental pilots (107 calls), final pilot (120 calls), four wording changes. |
| 5ai | Describe the sources of prompts. | R | Supplementary Text S2, Prompts and arms: written in English for this study, with no source text. |
| 5aii | State the number and characteristics of the individual(s) involved in prompt engineering. | R | One author (Author contributions); Supplementary Text S2, Prompts and arms. |
| 5aiii | Provide details of any patient and public involvement during prompt engineering. | R | Supplementary Text S2, Prompts and arms: no patient or public involvement. |
| 5b | Provide study prompts. | R | Supplementary Text S1 (verbatim); items_main.json in the study repository holds all 114 prompts. |
| 6a | State route of access to generative AI model. | R | Methods, Prompts and Models; Supplementary Text S2, Models: local server, offline, one workstation; commercial models through the providers' APIs. |
| 6b | State the date(s) and location(s) of queries (verbatim opening; rest paraphrased: day, month, year, city and country). | P | Methods, Prompts and Models (December 18, 2026, for the commercial models); Supplementary Text S2, Models (local run, about 3.4 hours). City not reported. |
| 6c | Describe whether prompts were input into separate chat session(s). | R | Prompts and arms: every call was an independent session with no shared history. |
| 6d | Provide all generative AI-driven chatbot output/responses. | R | Study repository: country/results/raw/main-e53b726c.jsonl (2280 records) and paid-main.jsonl (3420 records). |
| 7a | Define the ground truth or reference standard used to define successful performance. | R | Methods, Reference Figures and Outcomes: published figures with their follow-up and denominator. |
| 7b | Describe the process undertaken for performance evaluation. | R | Methods, Outcomes and Analysis: scoring by code only, frozen mapping, no manual review or language model judge. |
| 7bi | State the number and characteristics of team members involved in performance evaluation. | R | Methods, Outcomes: scoring by code only, no human or language model judge. |
| 7bii | Provide details of any patients and public involvement during the evaluation process. | R | Supplementary Text S2, Prompts and arms: no patient or public involvement. |
| 7biii | State whether evaluators were blinded to the identity of the chatbot(s) under assessment. | NA | No human evaluators; scoring by code. |
| 8 | Report how the sample size was determined. | R | Methods, Prompts and Models: 3 paraphrases and 5 repetitions per cell; Supplementary Text S2: number chosen for feasibility, not from a power calculation. |
| 9a | Describe statistical analysis methods, including any evaluation of reproducibility (verbatim opening). | R | Methods, Analysis; paraphrase-level results (Supplementary Table S18). |
| 9ai | Report the measures used for performance evaluation. | R | Methods, Outcomes: response status, compatibility, relaxed agreement, benchmarks. |
| 10a | Report the alignment between chatbot output and ground truth or reference standard (verbatim opening). | R | Results, Compatibility With Published Figures; Table 2; Figure 2. |
| 10b | For responses deviating from the reference standard, state the nature of the difference(s). | R | Table 2; position relative to the published range (Supplementary Table S16). |
| 10c | Report the evaluation for potentially harmful, biased, or misleading responses. | P | Source named when no country was stated and matches to earlier cohorts (Results). No harm assessment was done; harm is not addressed beyond this. |
| 11a | Interpret study findings in the context of relevant evidence. | R | Discussion. |
| 11b | Describe the strengths and limitations of the study. | R | Discussion, limitations paragraph. |
| 11c | Describe the potential implications for practice, education, policy, regulation, and research. | R | Discussion. |
| 12a | Report any relevant conflicts of interest for all authors. | R | Competing interests. |
| 12b | Report sources of funding and their role. | R | Funding. |
| 12c | Describe the process undertaken for ethical approval. | R | Ethics approval and consent to participate: no human participants, human data, or human tissue. |
| 12ci | Describe the measures taken to safeguard data privacy of patient health information, as applicable. | NA | No patient data. |
| 12cii | State whether permission/licensing was obtained for the use of original, copyrighted data. | NA | No copyrighted original data were reproduced; the catalog holds published figures with locators. |
| 12d | Provide a study protocol. | R | Study repository: docs/PROTOCOL_v6_clean.md; not registered externally. |
| 12e | State where study data, code repository, and model parameters can be accessed. | R | Data availability: study repository. |

Reported: 31. Partly reported: 4. Not applicable: 4.
