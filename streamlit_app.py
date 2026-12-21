"""QUALI Health: a question-first explorer for the public research pilot."""

from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
GITHUB = "https://github.com/kochavnobre/qualihealth"
BOOK = (
    "https://editoraappris.com.br/produto/"
    "manual-analogico-do-planejamento-em-ux-figuras-de-interacao-e-o-loop-da-aprendizagem-continua/"
)
MODULES = {
    "Brazil": (r"BR-\d+$", "QUALI-Health-Brazil-V3-Public.xlsx"),
    "Germany": (r"P-DE-", "QUALI-Health-Germany-V3-Public.xlsx"),
    "United Kingdom": (r"P-UK-", "QUALI-Health-UK-V3-Public.xlsx"),
    "United States": (r"P-\d+$", "QUALI-Health-USA-V8-Public.xlsx"),
}
SCENARIOS = {
    "A visit is recorded or transcribed": (
        "What can the person find out, decline, or ask someone to review?",
        ("P-UK-011", "P-UK-012", "P-UK-013", "P-UK-018", "P-UK-019", "P-010", "P-011"),
        "Distinguish consultation guidance from rules specific to psychotherapy. "
        "Check who is asked, when, and what the text says happens after a refusal.",
    ),
    "A patient receives an AI-generated message": (
        "How would the patient know, and is there a way to reach a person?",
        ("P-001", "P-002", "P-005", "P-006", "P-DE-002", "BR-007"),
        "A general disclosure duty is not the same as a way to contact a human. "
        "A proposed obligation is not a rule in force.",
    ),
    "An automated decision affects care or coverage": (
        "Who makes the decision, and how can a person challenge it?",
        ("BR-004", "BR-009", "P-DE-005", "P-UK-001", "P-UK-002", "P-UK-003",
         "P-003", "P-004", "P-007", "P-008"),
        "Distinguish a human making the original decision from human review on request. "
        "Check whether the passage addresses clinical care, insurance, or data processing.",
    ),
    "Health data is used or shared": (
        "What use is allowed, and when can a person object or request a change?",
        ("BR-001", "BR-002", "BR-003", "P-DE-004", "P-DE-011", "P-DE-013",
         "P-DE-019", "P-DE-020", "P-UK-004"),
        "Check the purpose and the legal basis. An objection to a specific research use "
        "does not necessarily apply to other uses of the record.",
    ),
    "Start with my own question": (
        "What does the public record show about this use of AI?",
        (),
        "Start with a term or a law number. Look for the exact passage and what it leaves unanswered.",
    ),
}


@st.cache_data(ttl=900)
def load_catalog():
    read = lambda name: pd.read_csv(DATA / name, dtype=str, keep_default_na=False)
    provisions, sources, searches = read("provisions.csv"), read("sources.csv"), read("search-log.csv")
    records = provisions.merge(
        sources[["source_id", "official_url", "title_en", "checked_on"]],
        on="source_id",
        how="left",
        validate="many_to_one",
    ).fillna("")
    return records, sources, searches


def filter_catalog(records, countries, query, scenario_ids=()):
    if scenario_ids:
        records = records.loc[records["working_id"].isin(scenario_ids)]
    if countries:
        patterns = "|".join(MODULES[country][0] for country in countries)
        records = records.loc[records["working_id"].str.match(patterns)]
    for term in query.casefold().split():
        if records.empty:
            break
        matches = records.apply(
            lambda row: any(term in str(value).casefold() for value in row), axis=1
        )
        records = records.loc[matches.astype(bool)]
    return records


def value(label, content):
    st.markdown(f"**{label}**")
    st.text(content or "Not recorded in this coding entry.")


def safe_https(url):
    parts = urlsplit(url)
    return parts.scheme == "https" and bool(parts.hostname) and not parts.username


def render_record(row):
    st.markdown("#### What this passage supports")
    st.caption(f"{row['jurisdiction']} · {row['legal_force']} · {row['regulatory_layer']}")
    value("What the institution must or is advised to do", row["institutional_duty"])
    value("What a person can do", row["patient_option"])
    value("Practical route, if recorded", row["practical_channel"])
    value("When this applies", row["trigger"])
    value("Exceptions and limits", row["exceptions_and_limits"])
    with st.expander("Source, comparison, and review details"):
        value("Responsible actor", row["regulated_actor"])
        value("Source and exact passage", f"{row['title_en']} · {row['exact_locator']}")
        value("How far the comparison goes", row["comparability_note"])
        st.caption(
            f"Source {row['source_id']} · Search {row['search_id']} · "
            f"Review: {row['review_status']} · Checked: "
            f"{row['checked_on'].split(' ')[0] or 'not recorded'}"
        )
    if safe_https(row["official_url"]):
        st.link_button("Read the official source", row["official_url"])


def render_journal(situation, question, row):
    st.markdown("#### What would you check next?")
    st.caption(
        "Keep one research question, not a patient history. Do not enter names, "
        "medical records, or private information. This note stays in this session "
        "unless you download it."
    )
    step = st.text_input("Next question or source to check", key="next_check", max_chars=500)
    if step.strip():
        note = (
            f"# QUALI Health research note\n\n## Situation\n{situation}\n\n"
            f"## Starting question\n{question}\n\n"
            f"## Evidence\n{row['working_id']} · {row['measure_or_instrument']}\n"
            f"{row['exact_locator']}\n{row['official_url']}\n\n"
            f"## Next check\n{step.strip()}\n"
        )
        st.download_button("Download research note", note, "quali-health-note.md", "text/markdown")


def render_explorer(records):
    st.header("Start with a situation")
    st.write("Choose what is happening. Then ask what each person or institution can do.")
    situation = st.selectbox("Situation", tuple(SCENARIOS))
    question, scenario_ids, cue = SCENARIOS[situation]
    st.markdown(f"**{question}**")
    st.caption(cue)
    st.header("What protections apply where you live?")
    st.write("Choose a jurisdiction and follow the passage back to its source. The catalog shows what the rules say, not what actually happened to you.")
    countries = st.multiselect("Country modules", tuple(MODULES), placeholder="All four modules")
    query = st.text_input("Search the catalog", placeholder="Try consent, HIPAA, or AB 3030")
    guided = st.checkbox("Limit to this situation’s starting records", value=bool(scenario_ids),
                        key=f"guided_{situation}", disabled=not scenario_ids)
    found = filter_catalog(records, countries, query, scenario_ids if guided else ())
    st.caption(f"{len(found)} of {len(records)} coded passages · preliminary catalog")
    if found.empty:
        st.info(
            "No matching passage in this selection. Broaden the search or clear a filter. "
            "This result does not mean no rule exists."
        )
        return

    by_id = found.set_index("working_id", drop=False)
    record = st.selectbox(
        "Choose a passage to read",
        by_id.index.tolist(),
        format_func=lambda code: (
            f"{by_id.at[code, 'jurisdiction']} · {by_id.at[code, 'measure_or_instrument']} "
            f"· {by_id.at[code, 'exact_locator']}"
        ),
    )
    row = by_id.loc[record]
    render_record(row)
    with st.expander("Browse or download the matching passages"):
        labels = {
            "working_id": "Record", "jurisdiction": "Jurisdiction",
            "measure_or_instrument": "Measure", "legal_force": "Status",
            "exact_locator": "Locator", "official_url": "Official source",
        }
        st.dataframe(
            found[list(labels)].rename(columns=labels), hide_index=True, width="stretch",
            column_config={"Official source": st.column_config.LinkColumn(display_text="Open")},
        )
        st.download_button(
            "Download matching passages (.csv)", found.to_csv(index=False),
            "quali-health-matching-passages.csv", "text/csv",
        )
    st.divider()
    render_journal(situation, question, row)


def render_downloads(records, sources, searches):
    st.header("Take the evidence with you")
    st.write(f"{len(records)} coded passages · {len(sources)} official source records · "
             f"{len(searches)} documented searches")
    for country, (_, filename) in MODULES.items():
        st.download_button(
            f"Download {country} workbook (.xlsx)", (DATA / filename).read_bytes(),
            filename, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        if country == "United States":
            st.caption("**United States.** Kochav Koren is a doctoral researcher at Duquesne University and a researcher affiliated with its [Center for Interpretive and Qualitative Research (CIQR)](https://www.duq.edu/academics/colleges-and-schools/liberal-arts/departments-and-centers/center-for-interpretive-and-qualitative-research/index.php). He thanks [Erik Garrett](https://www.duq.edu/faculty-and-staff/erik-garrett.php) for his academic guidance.")
    st.markdown("**CSV tables**")
    for label, filename in (
        ("provisions", "provisions.csv"), ("sources", "sources.csv"), ("search log", "search-log.csv")
    ):
        st.download_button(
            f"Download {label} (.csv)", (DATA / filename).read_bytes(), filename, "text/csv"
        )


def render_method():
    st.header("How we read the public record")
    st.markdown("#### A phenomenological starting point")
    st.markdown("QUALI Health takes a phenomenological starting point: how does AI become present in a person’s lived experience of health? A person may notice it immediately, discover it later, or never know whether it shaped a record or recommendation. The catalog documents what public rules say; it does not establish what any person experienced.")
    st.markdown("Kochav Koren acknowledges [Michael Hanke](https://sigaa.ufrn.br/sigaa/public/programa/noticias_desc.jsf?id=4893&lc=en_US&noticia=185702626), his former doctoral adviser at UFRN, whose teaching in social phenomenology and interpretation of Alfred Schutz helped shape this approach to lived experience.")
    st.markdown(
        f"This interface adapts Kochav Koren’s [*Manual Analógico do Planejamento em UX*]({BOOK}). "
        "It starts with an encounter, follows the relations it puts in play, and makes room "
        "to revise the question after reading. The scenarios are research entry points, not "
        "fixed user profiles or evidence about what happened in practice."
    )
    st.markdown(
        "1. **Situate the encounter.** Who is affected, and what is the institution doing?\n"
        "2. **Check the passage.** Follow the exact locator, status, date, and scope.\n"
        "3. **Revisit the question.** Note what the source leaves open and what to check next."
    )
    st.markdown("#### About the project")
    st.markdown("**United States.** Kochav Koren is a doctoral researcher at Duquesne University and a researcher affiliated with its [Center for Interpretive and Qualitative Research (CIQR)](https://www.duq.edu/academics/colleges-and-schools/liberal-arts/departments-and-centers/center-for-interpretive-and-qualitative-research/index.php). He thanks [Erik Garrett](https://www.duq.edu/faculty-and-staff/erik-garrett.php) for his academic guidance.")
    st.markdown("**Brazil.** Kochav Koren is a postdoctoral researcher in the [Graduate Program in Communication and Semiotics](https://www.pucsp.br/pos-graduacao/mestrado-doutorado/comunicacao-e-semiotica) at the Pontifical Catholic University of São Paulo (PUC-SP). He thanks his postdoctoral supervisor, José Luiz Aidar Prado, for his guidance.")
    st.caption("These are the author’s affiliations and personal acknowledgments, not institutional sponsorship or endorsement.")
    st.markdown("#### Methodological acknowledgment")
    st.markdown("Our documentation draws on the open-research-infrastructure editorial by Silke Fürst, Johannes Breuer (Center for Advanced Internet Studies, CAIS), Dimitri Prandner, Christian Strippel, Christian Schwarzenegger, and Erik Koenen. [*A Format of Its Own*](https://www.cogitatiopress.com/mediaandcommunication/article/view/13581) informs how we make each record traceable to its source and exact passage, show the limits of a search, and document corrections. QUALI Health is Kochav Koren’s project; this acknowledgment credits a published methodological influence, not a collaboration or endorsement.")
    st.info("A missing entry does not show that a jurisdiction has no rule.")
    st.markdown(
        f"[Codebook]({GITHUB}/blob/main/CODEBOOK.md) · "
        f"[Coverage and limits]({GITHUB}/blob/main/COVERAGE.md) · "
        f"[Suggest a correction]({GITHUB}/blob/main/CONTRIBUTING.md)"
    )


def main():
    st.set_page_config(page_title="QUALI Health | AI in your experience of health", layout="wide")
    logo = ROOT / "docs/assets/quali-health-logo.svg"
    if logo.is_file():
        st.image(str(logo), width=300)
    st.title("How real is AI’s presence in your experience of health?")
    st.markdown("You feel a pain that won’t go away. Before you speak to anyone, a health app asks what you’re feeling and suggests what to do next. Where did AI enter that experience? What did it change for you?")
    st.markdown("Follow what AI did, from the first question to any note, recommendation, or decision that followed. Then see what public rules say you can know, refuse, or challenge where you live.")
    st.text("Explore where AI enters everyday experiences of health and what public policies say you can know, refuse, or challenge where you live.")
    st.caption("QUALI Health · A public research pilot by Kochav Koren")
    records, sources, searches = load_catalog()
    explore, downloads, method = st.tabs(("Explore by situation", "Download data", "Read the method"))
    with explore:
        render_explorer(records)
    with downloads:
        render_downloads(records, sources, searches)
    with method:
        render_method()
    st.divider()
    st.caption(
        "Provisional coding. Independent second review is pending. Not a comprehensive "
        "legal inventory or legal advice. No patient records are included."
    )
    st.caption("Repository documentation was inspired by [Fürst, Breuer (CAIS), and colleagues](https://www.cogitatiopress.com/mediaandcommunication/article/view/13581).")
    st.markdown(f"[View the project on GitHub]({GITHUB})")


if __name__ == "__main__":
    main()
