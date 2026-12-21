# QUALI Health

<img src="docs/assets/quali-health-logo.svg" alt="QUALI Health" width="420">

**What if no one asked before using AI in your care?**

You use a health app, see a clinician, or speak with a counselor. Later, you learn that AI helped record, summarize, or process what you shared. Nobody told you beforehand or asked whether you agreed. What could you have known, refused, or challenged? Start with a situation and see what the public record says.

Explore what public rules say about AI in health apps, consultations, and counseling when people are not told or asked to consent. Whether notice or consent is required depends on the use and the applicable rules.

## Explore the public app

[Open QUALI Health on Streamlit](https://qualihealth.streamlit.app/). Start with a situation, find the passage and its limits, then note what you still need to check. The flow applies the contextual and iterative approach of Kochav Koren's [*Manual Analógico do Planejamento em UX*](https://editoraappris.com.br/produto/manual-analogico-do-planejamento-em-ux-figuras-de-interacao-e-o-loop-da-aprendizagem-continua/). The situations are research entry points, not fixed user profiles or claims about what happened in practice.

To run the same interface locally: `python -m pip install -r requirements.txt`, then `streamlit run streamlit_app.py`.

## Download the research pilot

| Workbook (.xlsx) | Coded passages | Official source records |
|---|---:|---:|
| [Brazil](data/QUALI-Health-Brazil-V3-Public.xlsx) | 21 | 13 |
| [Germany](data/QUALI-Health-Germany-V3-Public.xlsx) | 22 | 13 |
| [United Kingdom](data/QUALI-Health-UK-V3-Public.xlsx) | 22 | 13 |
| [United States](data/QUALI-Health-USA-V8-Public.xlsx) | 13 | 8 |

These are provisional research records, not a comprehensive legal inventory or legal advice. An independent second reading remains pending. [Check what the pilot covers](COVERAGE.md) before interpreting a gap.

## Find an answer

1. **Find a passage.** Open [Provisions](data/provisions.csv) and start with a use, an institution, or a patient option.
2. **Read the official text.** Match the `source_id` in [Sources](data/sources.csv), then open the official link and find the exact locator.
3. **Check the status and scope.** A proposal, a rule in force, and an official guide do different work. Check the date, the responsible actor, the territory, and any exception.
4. **See what we searched.** Match `search_id` in the [Search Log](data/search-log.csv). A gap in the pilot does not show that a jurisdiction has no rule.

## Try the method

**Follow a rule back to its source.** In the US workbook, find California AB 3030. Find its cited passage and check when the requirement applies and when it does not. What would go missing if you called it simply “the AI rule”?

**Compare without mistaking silence for absence.** Ask the same question of two sources: do they describe a way for a patient to reach a person after receiving an AI-generated message? Record whether the passage answers the question, is silent, or has not yet been checked. Do not infer that a patient has no such option just because one document does not mention it.

## How we document the work

[Read the codebook](CODEBOOK.md) · [See the coverage](COVERAGE.md) · [Suggest a correction](CONTRIBUTING.md) · [Review changes](CHANGELOG.md)

### Methodological acknowledgment

Our documentation draws on the open-research-infrastructure editorial by Silke Fürst, Johannes Breuer (Center for Advanced Internet Studies, CAIS), Dimitri Prandner, Christian Strippel, Christian Schwarzenegger, and Erik Koenen. [*A Format of Its Own*](https://www.cogitatiopress.com/mediaandcommunication/article/view/13581) informs how we make each record traceable to its source and exact passage, show the limits of a search, and document corrections. QUALI Health is Kochav Koren’s project; this acknowledgment credits a published methodological influence, not a collaboration or endorsement.

We do not include patient records.
