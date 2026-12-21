# QUALI Health

QUALI Health is a public research project by Kochav Koren on AI governance in health. Compare what public rules say you can know, refuse, or challenge in Brazil, Germany, the United Kingdom, and the United States.

<img src="docs/assets/quali-health-logo.svg" alt="QUALI Health" width="420">

**How real is AI’s presence in your experience of health?**

You feel a pain that won’t go away. Before you speak to anyone, a health app asks what you’re feeling and suggests what to do next. Where did AI enter that experience? What did it change for you?

Follow what AI did, from the first question to any note, recommendation, or decision that followed. Then see what public rules say you can know, refuse, or challenge where you live.

Explore where AI enters everyday experiences of health and what public policies say you can know, refuse, or challenge where you live. Whether notice or consent is required depends on the use and the applicable rules.

QUALI Health is an open research project about how AI enters your experience of health. We start with what a person notices, what they only discover later, and what changes for them. Then we turn to public policies to ask what people can know, refuse, or challenge.

## Explore the public app

[Open QUALI Health on Streamlit](https://qualihealth.streamlit.app/). Start with a situation, find the passage and its limits, then note what you still need to check. The flow applies the contextual and iterative approach of Kochav Koren's [*Manual Analógico do Planejamento em UX*](https://editoraappris.com.br/produto/manual-analogico-do-planejamento-em-ux-figuras-de-interacao-e-o-loop-da-aprendizagem-continua/). The situations are research entry points, not fixed user profiles or claims about what happened in practice.

To run the same interface locally: `python -m pip install -r requirements.txt`, then `streamlit run streamlit_app.py`.

## U.S. policy updates

- [U.S. policy update: AI in health, 21 December 2026](docs/updates/2026-12-21-us-health-ai.md) · Kochav Koren. Selected enacted laws, bills and proposals, with links to official texts. This update is separate from the Zenodo dataset.

## Download the research pilot

| Workbook (.xlsx) | Coded passages | Official source records |
|---|---:|---:|
| [Brazil](data/QUALI-Health-Brazil-V3-Public.xlsx) | 21 | 13 |
| [Germany](data/QUALI-Health-Germany-V3-Public.xlsx) | 22 | 13 |
| [United Kingdom](data/QUALI-Health-UK-V3-Public.xlsx) | 22 | 13 |
| [United States](data/QUALI-Health-USA-V8-Public.xlsx) | 13 | 8 |

These are provisional research records, not a comprehensive legal inventory or legal advice. An independent second reading remains pending. [Check what the pilot covers](COVERAGE.md) before interpreting a gap.

### How the pilot was built

Kochav Koren reports that the underlying policy research for the United States and Brazil modules was conducted without AI assistance. The United Kingdom and Germany modules used AI assistance; the step in which it was used is not recorded for each entry. The project aims to keep people responsible for checking the source, interpreting the text, and making corrections. Coding is provisional; independent second review is pending.

Germany is the pilot’s only EU member-state case. EU-level instruments are a separate layer, not evidence of coverage in other member states. The next phase we plan is a country-by-country qualitative comparison: read official texts in context, check how EU and national rules interact, and document what each source does and does not support.

## Find an answer

1. **Find a passage.** Open [Provisions](data/provisions.csv) and start with a use, an institution, or a patient option.
2. **Read the official text.** Match the `source_id` in [Sources](data/sources.csv), then open the official link and find the exact locator.
3. **Check the status and scope.** A proposal, a rule in force, and an official guide do different work. Check the date, the responsible actor, the territory, and any exception.
4. **See what we searched.** Match `search_id` in the [Search Log](data/search-log.csv). A gap in the pilot does not show that a jurisdiction has no rule.

## Try the method

**Follow a rule back to its source.** In the US workbook, find California AB 3030. Find its cited passage and check when the requirement applies and when it does not. What would go missing if you called it simply “the AI rule”?

**Compare without mistaking silence for absence.** Ask the same question of two sources: do they describe a way for a patient to reach a person after receiving an AI-generated message? Record whether the passage answers the question, is silent, or has not yet been checked. Do not infer that a patient has no such option just because one document does not mention it.

## Where QUALI Health began

QUALI Health grew out of Kochav Koren’s experience of listening in a community wellness committee, where he has participated since 2026. A question stayed with him: how can someone know what technology has done in an experience of health if nobody told them it was there or asked whether they agreed to its use?

Conversations with social work researchers helped sharpen that question. The committee experience and those conversations are starting points, not sources of data for this catalog. The catalog draws on public policy documents. No personal stories, patient records, or committee discussions are published here.

## How this site and its research were made

This website’s design, code, and text were produced with AI under Kochav Koren’s supervision. Koren set the research question and editorial direction, drawing on his own experience of listening. How the site was built is separate from how the policy research was done.

**Policy research:** The United States and Brazil modules were researched without AI assistance, as reported by Koren. The United Kingdom and Germany modules used AI assistance. Where the role of AI was not recorded for a particular entry, the record says so.

## Research ethics and OSF

The current QUALI Health catalog analyzes public policy documents: laws, bills, and official guidance. It does not recruit people or use interviews, observations of participants, private committee discussions, patient records, or identifiable private information. Kochav Koren’s lived experience motivated the question; it is not part of the dataset.

This phase is public-document analysis, not a study of human participants. This statement describes the project’s scope; it is not a formal ethics-board determination or approval. If a future phase involves participants or private information, we will check the applicable ethics requirements before collecting or publishing those data.

We plan to use the Open Science Framework (OSF) to archive dated, citable snapshots of the public dataset, protocol, codebook, and search log, linked to the matching GitHub version. GitHub remains the working repository. Personal accounts and committee discussions will not be deposited. The OSF record is planned and is not yet linked here.

[Human-subjects research: HHS guidance](https://www.hhs.gov/ohrp/education-and-outreach/online-education/human-research-protection-training/lesson-2-what-is-human-subjects-research/index.html) · [How OSF registrations work](https://help.osf.io/article/330-registrations)

## Related manuscript

*How U.S. State Laws on Healthcare AI Address Human Judgment and Algorithmic Representation*, co-authored by Kochav Koren and Erik Garrett, draws on part of this research and is under editorial review at *Frontiers in Communication*. It has not been accepted or published by the journal.

## About the project

**United States.** Kochav Koren is a doctoral researcher at Duquesne University and a researcher affiliated with its [Center for Interpretive and Qualitative Research (CIQR)](https://www.duq.edu/academics/colleges-and-schools/liberal-arts/departments-and-centers/center-for-interpretive-and-qualitative-research/index.php). He thanks [Erik Garrett](https://www.duq.edu/faculty-and-staff/erik-garrett.php) for his academic guidance.

**Brazil.** Kochav Koren is a postdoctoral researcher in the [Graduate Program in Communication and Semiotics](https://www.pucsp.br/pos-graduacao/mestrado-doutorado/comunicacao-e-semiotica) at the Pontifical Catholic University of São Paulo (PUC-SP). He thanks his postdoctoral supervisor, José Luiz Aidar Prado, for his guidance.

These are the author’s affiliations and personal acknowledgments, not institutional sponsorship or endorsement.

### A phenomenological starting point

QUALI Health takes a phenomenological starting point: how does AI become present in a person’s lived experience of health? A person may notice it immediately, discover it later, or never know whether it shaped a record or recommendation. The catalog documents what public rules say; it does not establish what any person experienced.

Kochav Koren acknowledges [Michael Hanke](https://sigaa.ufrn.br/sigaa/public/programa/noticias_desc.jsf?id=4893&lc=en_US&noticia=185702626), his former doctoral adviser at UFRN, whose teaching in social phenomenology and interpretation of Alfred Schutz helped shape this approach to lived experience.

## How we document the work

[Read the codebook](CODEBOOK.md) · [See the coverage](COVERAGE.md) · [Suggest a correction](CONTRIBUTING.md) · [Review changes](CHANGELOG.md)

### Methodological acknowledgment

Our documentation draws on the open-research-infrastructure editorial by Silke Fürst, Johannes Breuer, Dimitri Prandner, Christian Strippel, Christian Schwarzenegger, and Erik Koenen. [*A Format of Its Own*](https://www.cogitatiopress.com/mediaandcommunication/article/view/13581) informs how we make each record traceable to its source and exact passage, show the limits of a search, and document corrections. QUALI Health is Kochav Koren’s project; this acknowledgment credits a published methodological influence, not a collaboration or endorsement.

We do not include patient records.
