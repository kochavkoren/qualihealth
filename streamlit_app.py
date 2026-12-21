"""QUALI Health: a question-first explorer for the public research pilot."""

import re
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
JURISDICTIONS = {
    "United States": {
        "US": "United States (federal)",
        "US-AL": "Alabama",
        "US-AK": "Alaska",
        "US-AZ": "Arizona",
        "US-AR": "Arkansas",
        "US-CA": "California",
        "US-CO": "Colorado",
        "US-CT": "Connecticut",
        "US-DE": "Delaware",
        "US-DC": "Washington, D.C.",
        "US-FL": "Florida",
        "US-GA": "Georgia",
        "US-HI": "Hawaii",
        "US-ID": "Idaho",
        "US-IL": "Illinois",
        "US-IN": "Indiana",
        "US-IA": "Iowa",
        "US-KS": "Kansas",
        "US-KY": "Kentucky",
        "US-LA": "Louisiana",
        "US-ME": "Maine",
        "US-MD": "Maryland",
        "US-MA": "Massachusetts",
        "US-MI": "Michigan",
        "US-MN": "Minnesota",
        "US-MS": "Mississippi",
        "US-MO": "Missouri",
        "US-MT": "Montana",
        "US-NE": "Nebraska",
        "US-NV": "Nevada",
        "US-NH": "New Hampshire",
        "US-NJ": "New Jersey",
        "US-NM": "New Mexico",
        "US-NY": "New York",
        "US-NC": "North Carolina",
        "US-ND": "North Dakota",
        "US-OH": "Ohio",
        "US-OK": "Oklahoma",
        "US-OR": "Oregon",
        "US-PA": "Pennsylvania",
        "US-RI": "Rhode Island",
        "US-SC": "South Carolina",
        "US-SD": "South Dakota",
        "US-TN": "Tennessee",
        "US-TX": "Texas",
        "US-UT": "Utah",
        "US-VT": "Vermont",
        "US-VA": "Virginia",
        "US-WA": "Washington",
        "US-WV": "West Virginia",
        "US-WI": "Wisconsin",
        "US-WY": "Wyoming"
    },
    "United Kingdom": {
        "UK": "United Kingdom (UK-wide)",
        "GB": "Great Britain (England, Scotland and Wales)",
        "GB-ENG": "England",
        "UK-NIR": "Northern Ireland",
        "GB-SCT": "Scotland",
        "GB-WLS": "Wales"
    },
    "Brazil": {
        "BR": "Brazil (federal)",
        "BR-AC": "Acre",
        "BR-AL": "Alagoas",
        "BR-AP": "Amapá",
        "BR-AM": "Amazonas",
        "BR-BA": "Bahia",
        "BR-CE": "Ceará",
        "BR-DF": "Federal District",
        "BR-ES": "Espírito Santo",
        "BR-GO": "Goiás",
        "BR-MA": "Maranhão",
        "BR-MT": "Mato Grosso",
        "BR-MS": "Mato Grosso do Sul",
        "BR-MG": "Minas Gerais",
        "BR-PA": "Pará",
        "BR-PB": "Paraíba",
        "BR-PR": "Paraná",
        "BR-PE": "Pernambuco",
        "BR-PI": "Piauí",
        "BR-RJ": "Rio de Janeiro (state)",
        "BR-RJ-MUNICIPAL": "Rio de Janeiro (municipal)",
        "BR-RN": "Rio Grande do Norte",
        "BR-RS": "Rio Grande do Sul",
        "BR-RO": "Rondônia",
        "BR-RR": "Roraima",
        "BR-SC": "Santa Catarina",
        "BR-SP": "São Paulo",
        "BR-SE": "Sergipe",
        "BR-TO": "Tocantins"
    },
    "Germany": {
        "EU": "European Union",
        "DE": "Germany (federal)",
        "DE-BW": "Baden-Württemberg",
        "DE-BY": "Bavaria",
        "DE-BE": "Berlin",
        "DE-BB": "Brandenburg",
        "DE-HB": "Bremen",
        "DE-HH": "Hamburg",
        "DE-HE": "Hesse",
        "DE-MV": "Mecklenburg-Western Pomerania",
        "DE-NI": "Lower Saxony",
        "DE-NW": "North Rhine-Westphalia",
        "DE-RP": "Rhineland-Palatinate",
        "DE-SL": "Saarland",
        "DE-SN": "Saxony",
        "DE-ST": "Saxony-Anhalt",
        "DE-SH": "Schleswig-Holstein",
        "DE-TH": "Thuringia"
    }
}

TERRITORY_LABELS = {
    "United States": "State, D.C., or federal level",
    "United Kingdom": "UK nation or wider jurisdiction",
    "Brazil": "State, Federal District, or wider jurisdiction",
    "Germany": "Land, federal level, or European Union",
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
    records = records.merge(
        searches[["search_id", "checked_on"]].rename(columns={"checked_on": "search_checked_on"}),
        on="search_id",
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


def research_provenance(module):
    if module in ("United States", "Brazil"):
        return "The underlying policy research for this module was conducted without AI assistance, as reported by the project author."
    if module in ("United Kingdom", "Germany"):
        return "This module used AI assistance. The AI step for this individual entry is not documented."
    return "AI assistance is not documented for this module."


def render_record(row):
    st.markdown("#### What this passage supports")
    st.caption(f"{row['jurisdiction']} · {row['legal_force']} · {row['regulatory_layer']}")
    value("What the institution must or is advised to do", row["institutional_duty"])
    value("What a person can do", row["patient_option"])
    value("Practical route, if recorded", row["practical_channel"])
    value("When this applies", row["trigger"])
    value("Exceptions and limits", row["exceptions_and_limits"])
    st.markdown("#### How this record was checked")
    st.write(f"**Last documented search:** {row['search_checked_on'].split(' ')[0] or 'Not recorded'}")
    st.write(f"**Last recorded source check:** {row['checked_on'].split(' ')[0] or 'Not recorded'}")
    st.write(f"**Review status in this release:** {row['review_status'] or 'Not recorded'}")
    st.caption(
        "A search date is not a verification date. A recorded source check does not mean "
        "the passage has had independent human verification."
    )
    code = row["working_id"]
    module = next((name for name, (pattern, _) in MODULES.items() if re.match(pattern, code)), None)
    st.write(f"**AI assistance:** {research_provenance(module)}")
    with st.expander("Source and comparison details"):
        value("Responsible actor", row["regulated_actor"])
        value("Source and exact passage", f"{row['title_en']} · {row['exact_locator']}")
        value("How far the comparison goes", row["comparability_note"])
        st.caption(
            f"Source {row['source_id']} · Search {row['search_id']}"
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
    country = st.selectbox("Where did it happen?", ("All four country modules", *MODULES))
    countries = () if country == "All four country modules" else (country,)
    scope = filter_catalog(records, countries, "")
    if countries:
        present = set(scope["jurisdiction"])
        places = JURISDICTIONS[country]
        codes = sorted(present | set(places), key=lambda code: places.get(code, code))
        jurisdiction = st.selectbox(
            TERRITORY_LABELS[country], ["", *codes],
            format_func=lambda code: (
                (places.get(code, code) + ("" if code in present else " · no entries yet"))
                if code else "All jurisdictions in this module"
            ),
            key=f"jurisdiction_{country}",
        )
        if country == "Germany":
            st.caption(
                "Germany is the pilot’s only EU member-state case. A Land is a German federal state. "
                "Land-level, German federal, and EU entries are listed separately. "
                "We plan to study other EU member states in the next phase."
            )
        if jurisdiction:
            scope = scope.loc[scope["jurisdiction"].eq(jurisdiction)]
            st.caption("Showing this jurisdiction only. Select all jurisdictions to read across levels.")
            if scope.empty:
                st.info(
                    "No provision has been coded here yet. This is an ongoing project, and more "
                    "jurisdictions are planned for a later phase. A gap in the catalog does not mean "
                    "there is no rule. Check the wider layers and the coverage notes."
                )
                st.markdown(f"[Read coverage and limits]({GITHUB}/blob/main/COVERAGE.md)")
                return
    situation = st.selectbox("What happened?", tuple(SCENARIOS))
    question, scenario_ids, cue = SCENARIOS[situation]
    st.markdown(f"**{question}**")
    st.caption(cue)
    query = st.text_input("Search the catalog", placeholder="Try consent, HIPAA, or AB 3030")
    guided = st.checkbox("Limit to this situation’s starting records", value=bool(scenario_ids),
                        key=f"guided_{situation}", disabled=not scenario_ids)
    found = filter_catalog(scope, (), query, scenario_ids if guided else ())
    st.caption(f"{len(found)} of {len(records)} coded passages · preliminary catalog")
    if found.empty:
        st.info(
            "No matching passage in this selection. Broaden the search or clear a filter. "
            "This pilot is still in progress. No match does not mean no rule exists."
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
        st.caption(f"**{country} · Research provenance.** {research_provenance(country)}")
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
    st.markdown("#### How the pilot was built")
    st.write("Kochav Koren reports that the underlying policy research for the United States and Brazil modules was conducted without AI assistance. The United Kingdom and Germany modules used AI assistance; the step in which it was used is not recorded for each entry. The project aims to keep people responsible for checking the source, interpreting the text, and making corrections. Coding is provisional; independent second review is pending.")
    st.markdown("#### How we update and verify the data")
    st.write(
        "For the next phase, we propose weekly searches of official sources and dated monthly "
        "releases when reviewed changes are ready. Material corrections should be published as "
        "soon as they are checked. This is the proposed routine, not a claim that every module "
        "has already been checked weekly."
    )
    st.markdown(
        "1. **Log the search.** Record the jurisdiction, source, date, and result, even when no new text is found.\n"
        "2. **Check the source.** Record the exact passage and its status. Note where AI helped and what a person checked. "
        "Keep independent review separate from initial coding.\n"
        "3. **Document the change.** Explain what changed and why in the changelog; keep dated releases citable."
    )
    st.markdown(
        f"[Search log]({GITHUB}/blob/main/data/search-log.csv) · "
        f"[Change history]({GITHUB}/blob/main/CHANGELOG.md)"
    )
    st.markdown("#### What comes next in Europe")
    st.write("Germany is the pilot’s only EU member-state case. EU-level instruments are a separate layer, not evidence of coverage in other member states. The next phase we plan is a country-by-country qualitative comparison: read official texts in context, check how EU and national rules interact, and document what each source does and does not support.")
    st.markdown("#### About the project")
    st.markdown("**United States.** Kochav Koren is a doctoral researcher at Duquesne University and a researcher affiliated with its [Center for Interpretive and Qualitative Research (CIQR)](https://www.duq.edu/academics/colleges-and-schools/liberal-arts/departments-and-centers/center-for-interpretive-and-qualitative-research/index.php). He thanks [Erik Garrett](https://www.duq.edu/faculty-and-staff/erik-garrett.php) for his academic guidance.")
    st.markdown("**Brazil.** Kochav Koren is a postdoctoral researcher in the [Graduate Program in Communication and Semiotics](https://www.pucsp.br/pos-graduacao/mestrado-doutorado/comunicacao-e-semiotica) at the Pontifical Catholic University of São Paulo (PUC-SP). He thanks his postdoctoral supervisor, José Luiz Aidar Prado, for his guidance.")
    st.caption("These are the author’s affiliations and personal acknowledgments, not institutional sponsorship or endorsement.")
    st.markdown("#### Methodological acknowledgment")
    st.markdown("Our documentation draws on the open-research-infrastructure editorial by Silke Fürst, Johannes Breuer, Dimitri Prandner, Christian Strippel, Christian Schwarzenegger, and Erik Koenen. [*A Format of Its Own*](https://www.cogitatiopress.com/mediaandcommunication/article/view/13581) informs how we make each record traceable to its source and exact passage, show the limits of a search, and document corrections. QUALI Health is Kochav Koren’s project; this acknowledgment credits a published methodological influence, not a collaboration or endorsement.")
    st.info("A missing entry does not show that a jurisdiction has no rule.")
    st.markdown(
        f"[Codebook]({GITHUB}/blob/main/CODEBOOK.md) · "
        f"[Coverage and limits]({GITHUB}/blob/main/COVERAGE.md) · "
        f"[Suggest a correction]({GITHUB}/blob/main/CONTRIBUTING.md)"
    )


def render_logo():
    logo = ROOT / "docs/assets/quali-health-logo.svg"
    if logo.is_file():
        st.image(str(logo), width=300)


def render_home():
    st.set_page_config(page_title="Who bears the burden of AI in health? | QUALI Health")
    render_logo()
    st.title("Who bears the burden of AI in health?")
    st.markdown(
        "When AI shapes a health record, a recommendation, or a decision, who has to find out "
        "what happened and work out how to challenge it?"
    )
    st.markdown(
        "**QUALI Health** is an open research project about whether people can understand and use "
        "public protections when AI enters their experience of health. AI literacy is also a public "
        "responsibility: institutions should make clear what AI did, who is accountable, and where a person can turn."
    )
    st.header("How real is AI’s presence in your experience of health?")
    st.markdown(
        "You feel a pain that won’t go away. Before you speak to anyone, a health app asks what "
        "you’re feeling and suggests what to do next. Where did AI enter that experience? What did it change for you?"
    )
    st.markdown(
        "Follow what AI did, from the first question to any note, recommendation, or decision that followed. "
        "Then see what public rules say you can know, refuse, or challenge where you live."
    )
    st.caption("QUALI Health · A public research pilot by Kochav Koren")
    records, sources, searches = load_catalog()
    st.markdown("### Compare the same experience in two places")
    st.write("If you did nothing wrong, why is it your job to find out what happened to your health data?")
    ceara, germany = st.columns(2)
    with ceara:
        with st.container(border=True):
            st.markdown("#### Fortaleza, Ceará, Brazil")
            st.write("Your clinic’s copy of the heart-rate records you shared is exposed. Who should tell you, and where can you turn if the clinic does not help?")
            st.page_link(protections_page, label="Read the Fortaleza case", query_params={"case": "fortaleza"})
    with germany:
        with st.container(border=True):
            st.markdown("#### Stuttgart, Baden-Württemberg, Germany")
            st.write("The same fictional breach, with a different set of public rules and complaint routes. What work still falls to you?")
            st.page_link(protections_page, label="Read the Stuttgart case", query_params={"case": "stuttgart"})
    st.page_link(protections_page, label="What protections apply where you live?", icon=":material/arrow_forward:")
    st.markdown("### Where QUALI Health began")
    st.write("QUALI Health grew out of Kochav Koren’s experience of listening in a community wellness committee, where he has participated since 2026. A question stayed with him: how can someone know what technology has done in an experience of health if nobody told them it was there or asked whether they agreed to its use?")
    st.write("Conversations with social work researchers helped sharpen that question. The committee experience and those conversations are starting points, not sources of data for this catalog. The catalog draws on public policy documents. No personal stories, patient records, or committee discussions are published here.")
    st.markdown("### About the project")
    ai_tab, ethics_tab = st.tabs(("Use of AI", "Research ethics and OSF"))
    with ai_tab:
        st.markdown("### How this site and its research were made")
        st.write("This website’s design, code, and text were produced with AI under Kochav Koren’s supervision. Koren set the research question and editorial direction, drawing on his own experience of listening. How the site was built is separate from how the policy research was done.")
        st.markdown("**Policy research:** The United States and Brazil modules were researched without AI assistance, as reported by Koren. The United Kingdom and Germany modules used AI assistance. Where the role of AI was not recorded for a particular entry, the record says so.")
    with ethics_tab:
        st.markdown("#### Research ethics: what belongs in the dataset")
        st.write("The current QUALI Health catalog analyzes public policy documents: laws, bills, and official guidance. It does not recruit people or use interviews, observations of participants, private committee discussions, patient records, or identifiable private information. Kochav Koren’s lived experience motivated the question; it is not part of the dataset.")
        st.write("This phase is public-document analysis, not a study of human participants. This statement describes the project’s scope; it is not a formal ethics-board determination or approval. If a future phase involves participants or private information, we will check the applicable ethics requirements before collecting or publishing those data.")
        st.markdown("#### What will be archived on OSF")
        st.write("We plan to use the Open Science Framework (OSF) to archive dated, citable snapshots of the public dataset, protocol, codebook, and search log, linked to the matching GitHub version. GitHub remains the working repository. Personal accounts and committee discussions will not be deposited. The OSF record is planned and is not yet linked here.")
        st.markdown("[Human-subjects research: HHS guidance](https://www.hhs.gov/ohrp/education-and-outreach/online-education/human-research-protection-training/lesson-2-what-is-human-subjects-research/index.html) · [How OSF registrations work](https://help.osf.io/article/330-registrations)")
    st.markdown("#### Related manuscript")
    st.markdown("*How U.S. State Laws on Healthcare AI Address Human Judgment and Algorithmic Representation*, co-authored by Kochav Koren and Erik Garrett, draws on part of this research and is under editorial review at *Frontiers in Communication*. It has not been accepted or published by the journal.")
    downloads, method = st.tabs(("Download data", "Read the method"))
    with downloads:
        render_downloads(records, sources, searches)
    with method:
        render_method()
    render_footer()


def render_fortaleza_example(*, expanded=False):
    with st.expander("Try an example: When heart-rate data leaks in Fortaleza, Ceará, Brazil", expanded=expanded):
        st.caption("Fictional example. No patient records are used. This is not a report about any real product, service, or incident.")
        st.write(
            "You live in Fortaleza, Ceará, Brazil. You have a heart condition and track your heart "
            "rate on a smartwatch. At a visit, you choose to share that history with your clinic. "
            "The clinic uses AI to draft a summary without telling you. Later, a security breach "
            "exposes a copy of the clinic’s records. A coworker sees your name and heart-rate history "
            "in a file that was passed around. You now have to explain something about your health "
            "that you had chosen not to share at work."
        )
        st.markdown("#### What can I ask the clinic?")
        st.markdown(
            "- Which of my records were exposed, and who can tell me what happened?\n"
            "- Did anyone review the AI-generated summary before it went into my record?\n"
            "- How can I see the summary and ask for a correction?"
        )
        st.caption("The use of AI and the security breach raise different questions. One does not establish the cause of the other.")
        st.markdown("#### What does the public record say?")
        st.write("Read the state and federal sources separately. Neither tells you what happened in this fictional case.")
        st.markdown(
            "**Ceará.** [Law No. 17,611/2021, arts. 2–3](https://www2.al.ce.gov.br/legislativo/legislacao5/leis2021/17611.htm) "
            "sets general AI requirements about privacy, control over supplied data, and human oversight. "
            "The passage in our catalog does not describe a specific clinical route for challenging an AI-drafted note."
        )
        st.markdown(
            "**Brazil.** The [General Data Protection Law (LGPD), arts. 5, 11, 18 and 48](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm) "
            "treats identifiable health data as sensitive and provides rights such as access and correction. "
            "Article 48 requires the data controller to notify the national data protection authority and "
            "affected people when an incident may pose a relevant risk or cause relevant harm."
        )
        st.markdown("#### What remains open?")
        st.write(
            "What would you need to know to tell whether someone reviewed the summary, or to find "
            "the clinic’s route for asking for a correction?"
        )
        st.caption(
            "Not stated in this source is different from not yet checked. Neither means a protection "
            "or a route for raising a concern does not exist."
        )
        st.caption(
            "To find the state passage below, select Brazil, then Ceará. Choose “Start with my own question” "
            "to see the general AI rule. Article 48 is linked here for this example, not presented as a newly coded catalog entry."
        )


def render_stuttgart_example(*, expanded=False):
    with st.expander("Compare: The same fictional breach in Stuttgart, Baden-Württemberg, Germany", expanded=expanded):
        st.caption("Fictional example. No real clinic, person, or incident is described.")
        st.write(
            "Imagine the same experience in Stuttgart. You share your smartwatch heart-rate history "
            "with your clinic. It uses AI to draft a note without telling you. A breach later exposes "
            "the clinic’s copy, and someone at work sees it. You did not cause the breach."
        )
        st.markdown("#### What can I ask the clinic?")
        st.markdown(
            "- What was exposed, and who is the contact for more information?\n"
            "- What are the likely consequences, and what has the clinic done to limit the harm?\n"
            "- Did someone review the AI-drafted note, and how can I ask for a correction?"
        )
        st.markdown("#### What does the public record say?")
        st.markdown(
            "**European Union.** [GDPR, arts. 33–34 and 77](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng) "
            "sets the threshold for telling affected people: likely high risk, subject to exceptions. "
            "When notice is required, it must identify a contact, explain likely consequences, and describe "
            "what the controller has done or plans to do. Article 77 provides a right to complain to a supervisory authority."
        )
        st.markdown(
            "**Baden-Württemberg.** The [state data protection authority’s complaint page](https://www.baden-wuerttemberg.datenschutz.de/beschwerde/) "
            "names the authority and provides a way to file a complaint where it is competent. "
            "This is a regional route for exercising an EU-level right, not a separate regional breach-notification law."
        )
        st.markdown("#### What remains open?")
        st.write(
            "Did the clinic notify the person in time and in language they could understand? "
            "Could they file a complaint without help, and did it lead to a correction? The public rules and forms cannot answer those questions."
        )


def render_comparison():
    st.markdown("### Where does the work fall?")
    st.markdown(
        "**Fortaleza.** Brazil’s LGPD requires notice to affected people for incidents that may pose a relevant "
        "risk or cause relevant harm. The [ANPD’s petition route](https://www.gov.br/anpd/pt-br/fluxo-da-peticao-do-titular) "
        "explains how to bring an unresolved personal-data request to the national authority after first seeking an answer from the controller."
    )
    st.markdown(
        "**Stuttgart.** The GDPR requires notice to affected people when high risk is likely, subject to exceptions. "
        "The regional authority posts a complaint route, making it possible to identify an office and a form without first finding the name of the law."
    )
    st.write(
        "These are different documented routes, not a ranking of protection. The question of injustice is how "
        "much of the work of understanding the breach and seeking a remedy is left to a person who did not cause it. "
        "The sources show the published steps; they do not show outcomes or how easy those steps are in practice."
    )


def render_protections():
    st.set_page_config(page_title="What protections apply where you live? | QUALI Health")
    render_logo()
    st.page_link(home_page, label="Back to QUALI Health", icon=":material/arrow_back:")
    st.title("What protections apply where you live?")
    st.write(
        "Start with where it happened and how AI entered the experience. "
        "Then read what a public rule or guidance document says you may be told, decline, or challenge."
    )
    st.caption("The catalog shows what the public record says, not what happened to you or what applies to every case.")
    st.write(
        "The comparison asks more than whether a safeguard exists on paper: how clearly is it "
        "explained, what does someone have to do to use it, and what has not been verified?"
    )
    selected_case = st.query_params.get("case")
    render_fortaleza_example(expanded=selected_case == "fortaleza")
    render_stuttgart_example(expanded=selected_case == "stuttgart")
    render_comparison()
    records, _, _ = load_catalog()
    render_explorer(records)
    render_footer()


def render_footer():
    st.divider()
    st.caption(
        "Provisional coding. Independent second review is pending. Not a comprehensive "
        "legal inventory or legal advice. No patient records are included."
    )
    st.caption("Repository documentation was inspired by [Fürst, Breuer, and colleagues](https://www.cogitatiopress.com/mediaandcommunication/article/view/13581).")
    st.markdown(f"[View the project on GitHub]({GITHUB})")


if __name__ == "__main__":
    st.set_page_config(layout="wide")
    home_page = st.Page(render_home, title="QUALI Health", default=True)
    protections_page = st.Page(render_protections, title="Explore protections", url_path="protections")
    st.navigation([home_page, protections_page], position="hidden").run()
