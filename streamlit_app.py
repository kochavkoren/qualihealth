"""QUALI Health: a question-first explorer for the public research pilot."""

import json
from base64 import b64encode
from html import escape
import re
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd
import pydeck as pdk
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
MARK = ROOT / "docs" / "assets" / "quali-health-mark.svg"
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
    "Health data may have leaked": (
        "Who should explain the incident, and where can a person raise a concern?",
        ("BR-003", "BR-017", "P-DE-014", "P-DE-021", "P-UK-021"),
        "These are related starting records, not a complete inventory of breach duties. "
        "The Fortaleza and Stuttgart cards link to specific breach rules and complaint routes.",
    ),
    "A person wants to see or correct a record": (
        "How can the person get a copy or ask for a correction?",
        ("BR-003", "BR-020", "P-DE-018", "P-DE-021", "P-UK-013", "P-UK-021"),
        "A right to see a record is not necessarily a route to correct it. Check the scope and the source.",
    ),
    "Browse all situations": (
        "What does the public record show about this use of AI?",
        (),
        "Browse the passages by jurisdiction. Look at the exact source and what it leaves unanswered.",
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


def filter_catalog(records, countries, scenario_ids=()):
    if scenario_ids:
        records = records.loc[records["working_id"].isin(scenario_ids)]
    if countries:
        patterns = "|".join(MODULES[country][0] for country in countries)
        records = records.loc[records["working_id"].str.match(patterns)]
    return records


def value(label, content):
    st.markdown(f"**{tr(label)}**")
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
    st.markdown(tr('#### What this passage supports'))
    st.caption(f"{row['jurisdiction']} · {row['legal_force']} · {row['regulatory_layer']}")
    value(tr('What the institution must or is advised to do'), row["institutional_duty"])
    value(tr('What a person can do'), row["patient_option"])
    value(tr('Practical route, if recorded'), row["practical_channel"])
    value(tr('When this applies'), row["trigger"])
    value(tr('Exceptions and limits'), row["exceptions_and_limits"])
    st.markdown(tr('#### How this record was checked'))
    st.write(tr('**Last documented search:** {0}', row['search_checked_on'].split(' ')[0] or tr("Not recorded")))
    st.write(tr('**Last recorded source check:** {0}', row['checked_on'].split(' ')[0] or tr("Not recorded")))
    st.write(tr('**Review status in this release:** {0}', row['review_status'] or tr("Not recorded")))
    st.caption(
        tr('A search date is not a verification date. A recorded source check does not mean the passage has had independent human verification.')
    )
    code = row["working_id"]
    module = next((name for name, (pattern, _) in MODULES.items() if re.match(pattern, code)), None)
    st.write(tr('**AI assistance:** {0}', tr(research_provenance(module))))
    with st.expander(tr('Source and comparison details')):
        value(tr('Responsible actor'), row["regulated_actor"])
        value(tr('Source and exact passage'), f"{row['title_en']} · {row['exact_locator']}")
        value(tr('How far the comparison goes'), row["comparability_note"])
        st.caption(
            tr('Source {0} · Search {1}', row['source_id'], row['search_id'])
        )
    if safe_https(row["official_url"]):
        st.link_button(tr('Read the official source'), row["official_url"])


def wider_jurisdictions(country, jurisdiction):
    if country == "Germany":
        if jurisdiction.startswith("DE-"):
            return (("DE", "German federal sources"), ("EU", "European Union sources"))
        if jurisdiction == "DE":
            return (("EU", "European Union sources"),)
    if country == "Brazil" and jurisdiction.startswith("BR-"):
        return (("BR", "Brazilian federal sources"),)
    if country == "United States" and jurisdiction.startswith("US-"):
        return (("US", "U.S. federal sources"),)
    if country == "United Kingdom":
        if jurisdiction in ("GB-ENG", "GB-SCT", "GB-WLS"):
            return (("GB", "Great Britain sources"), ("UK", "UK-wide sources"))
        if jurisdiction in ("GB", "UK-NIR"):
            return (("UK", "UK-wide sources"),)
    return ()


def render_wider_sources(scope, country, jurisdiction, starting_ids):
    layers = wider_jurisdictions(country, jurisdiction)
    if not layers:
        return
    matches = filter_catalog(scope, (), starting_ids)
    groups = [(label, matches.loc[matches["jurisdiction"].eq(code)]) for code, label in layers]
    groups = [(label, rows) for label, rows in groups if not rows.empty]
    if not groups:
        return
    st.markdown(tr('### Related sources at other levels'))
    st.caption(tr('These are separate from the selected jurisdiction. A related source does not establish that a rule applies to your case.'))
    for label, rows in groups:
        st.markdown(f"**{tr(label)}**")
        for _, item in rows.iterrows():
            title = item["measure_or_instrument"]
            locator = item["exact_locator"]
            st.markdown(f"- {title}, {locator} · {item['legal_force']}")
            if safe_https(item["official_url"]):
                st.markdown(tr('  [Read official source]({0})', item['official_url']))


def render_explorer(records, defaults=None):
    default_country, default_jurisdiction, default_situation = defaults or ("", "", "")
    modules = ("All four country modules", *MODULES)
    country = st.selectbox(tr('Where did it happen?'), modules, index=modules.index(default_country) if default_country in modules else 0, format_func=tr)
    countries = () if country == modules[0] else (country,)
    module_scope = filter_catalog(records, countries)
    scope = module_scope
    jurisdiction = ""
    if countries:
        present = set(scope["jurisdiction"])
        places = JURISDICTIONS[country]
        codes = sorted(present | set(places), key=lambda code: places.get(code, code))
        jurisdiction = st.selectbox(
            tr(TERRITORY_LABELS[country]), ["", *codes],
            index=codes.index(default_jurisdiction) + 1 if country == default_country and default_jurisdiction in codes else 0,
            format_func=lambda code: (
                (places.get(code, code) + ("" if code in present else " · " + tr("no entries yet")))
                if code else tr("All jurisdictions in this module")
            ),
            key=f"jurisdiction_{country}",
        )
        if country == "Germany":
            st.caption(
                tr('Germany is the pilot’s only EU member-state case. A Land is a German federal state. Land-level, German federal, and EU entries are listed separately. We plan to study other EU member states in the next phase.')
            )
        if jurisdiction:
            scope = scope.loc[scope["jurisdiction"].eq(jurisdiction)]
            st.caption(tr('Results for the selected jurisdiction come first. Related sources from other levels appear separately below.'))
    situations = tuple(SCENARIOS)
    situation = st.selectbox(tr('What happened?'), situations, index=situations.index(default_situation) if default_situation in situations else 0, format_func=tr)
    question, scenario_ids, cue = SCENARIOS[situation]
    st.markdown(f"**{tr(question)}**")
    st.caption(tr(cue))
    guided = st.checkbox(tr('Limit to this situation’s starting records'), value=bool(scenario_ids),
                        key=f"guided_{situation}", disabled=not scenario_ids)
    starting_ids = scenario_ids if guided else ()
    found = filter_catalog(scope, (), starting_ids)
    st.caption(tr('{0} of {1} coded passages · preliminary catalog', len(found), len(records)))
    if found.empty:
        st.info(
            tr('No matching passage in this selection. This pilot is still in progress: no match does not mean no rule exists.')
        )
        render_wider_sources(module_scope, country, jurisdiction, starting_ids)
        st.markdown(tr('[Read coverage and limits]({0}/blob/main/COVERAGE.md)', GITHUB))
        return

    by_id = found.set_index("working_id", drop=False)
    record = st.selectbox(
        tr('Choose a passage to read'),
        by_id.index.tolist(),
        format_func=lambda code: (
            f"{by_id.at[code, 'jurisdiction']} · {by_id.at[code, 'measure_or_instrument']} "
            f"· {by_id.at[code, 'exact_locator']}"
        ),
    )
    row = by_id.loc[record]
    render_record(row)
    with st.expander(tr('Browse or download the matching passages')):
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
            tr('Download matching passages (.csv)'), found.to_csv(index=False),
            "quali-health-matching-passages.csv", "text/csv",
        )

    render_wider_sources(module_scope, country, jurisdiction, starting_ids)


def render_downloads(records, sources, searches):
    st.header(tr('Take the evidence with you'))
    with st.expander(tr("U.S. policy update: AI in health · 21 December 2026")):
        st.caption(tr("By Kochav Koren · QUALI Health"))
        st.markdown(tr("**In force.** Louisiana requires verbal notice before a recording that AI will transcribe. Rhode Island requires notice and a post-visit accuracy check when AI documents a visit. Vermont’s law sets conditions on AI use in mental health services."))
        st.markdown(tr("**Starting 1 January 2027.** Check California’s clinical AI laws and the specified coverage-review rules in Georgia and Colorado. **Not law:** bills in South Carolina and Texas, and an agency draft in Utah."))
        st.caption(tr("This is a dated, AI-assisted update based on selected official sources, not a full 51-jurisdiction survey or a revision of the Zenodo deposit. Independent second review is pending."))
        st.markdown(tr("[Read the full update and official sources (English)]({0})", "https://github.com/kochavkoren/qualihealth/blob/main/docs/updates/2026-12-21-us-health-ai.md"))
    if st.session_state.get("qh_language", "en") != "en":
        st.caption(tr("The source texts and downloadable datasets are kept in their published languages."))
    st.write(tr('{0} coded passages · {1} official source records · {2} documented searches', len(records), len(sources), len(searches)))
    flags = {"Brazil": "🇧🇷", "Germany": "🇩🇪", "United Kingdom": "🇬🇧", "United States": "🇺🇸"}
    # Read the versioned workbook assets on every render so downloads use the deployed files.
    for country, (_, filename) in MODULES.items():
        st.caption(tr('**{0} · Research provenance.** {1}', tr(country), tr(research_provenance(country))))
        st.download_button(
            tr('{0} Download {1} workbook (.xlsx)', flags[country], tr(country)), (DATA / filename).read_bytes(),
            filename, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        if country == "United States":
            st.caption(tr('**United States.** Kochav Koren is a doctoral researcher at Duquesne University and a researcher affiliated with its [Center for Interpretive and Qualitative Research (CIQR)](https://www.duq.edu/academics/colleges-and-schools/liberal-arts/departments-and-centers/center-for-interpretive-and-qualitative-research/index.php). He thanks [Erik Garrett](https://www.duq.edu/faculty-and-staff/erik-garrett.php) for his academic guidance.'))
    st.markdown(tr('**CSV tables**'))
    for label, filename in (
        ("provisions", "provisions.csv"), ("sources", "sources.csv"), ("search log", "search-log.csv")
    ):
        st.download_button(
            tr('Download {0} (.csv)', tr(label)), (DATA / filename).read_bytes(), filename, "text/csv"
        )


def render_method():
    st.header(tr('How we read the public record'))
    st.markdown(tr('#### A phenomenological starting point'))
    st.markdown(tr('QUALI Health takes a phenomenological starting point: how does AI become present in a person’s lived experience of health? A person may notice it immediately, discover it later, or never know whether it shaped a record or recommendation. The catalog documents what public rules say; it does not establish what any person experienced.'))
    st.markdown(tr('Kochav Koren acknowledges [Michael Hanke](https://sigaa.ufrn.br/sigaa/public/programa/noticias_desc.jsf?id=4893&lc=en_US&noticia=185702626), his former doctoral adviser at UFRN, whose teaching in social phenomenology and interpretation of Alfred Schutz helped shape this approach to lived experience.'))
    st.markdown(
        tr('This interface adapts Kochav Koren’s [*Manual Analógico do Planejamento em UX*]({0}). It starts with an encounter, follows the relations it puts in play, and makes room to revise the question after reading. The scenarios are research entry points, not fixed user profiles or evidence about what happened in practice.', BOOK)
    )
    st.markdown(
        tr('1. **Situate the encounter.** Who is affected, and what is the institution doing?\n2. **Check the passage.** Follow the exact locator, status, date, and scope.\n3. **Revisit the question.** Note what the source leaves open and what to check next.')
    )
    st.markdown(tr('#### How the pilot was built'))
    st.write(tr('Kochav Koren reports that the underlying policy research for the United States and Brazil modules was conducted without AI assistance. The United Kingdom and Germany modules used AI assistance; the step in which it was used is not recorded for each entry. The project aims to keep people responsible for checking the source, interpreting the text, and making corrections. Coding is provisional; independent second review is pending.'))
    st.markdown(tr('#### How we update and verify the data'))
    st.write(
        tr('For the next phase, we propose weekly searches of official sources and dated monthly releases when reviewed changes are ready. Material corrections should be published as soon as they are checked. This is the proposed routine, not a claim that every module has already been checked weekly.')
    )
    st.markdown(
        tr('1. **Log the search.** Record the jurisdiction, source, date, and result, even when no new text is found.\n2. **Check the source.** Record the exact passage and its status. Note where AI helped and what a person checked. Keep independent review separate from initial coding.\n3. **Document the change.** Explain what changed and why in the changelog; keep dated releases citable.')
    )
    st.markdown(
        tr('[Search log]({0}/blob/main/data/search-log.csv) · [Change history]({1}/blob/main/CHANGELOG.md)', GITHUB, GITHUB)
    )
    st.markdown(tr('#### What comes next in Europe'))
    st.write(tr('Germany is the pilot’s only EU member-state case. EU-level instruments are a separate layer, not evidence of coverage in other member states. The next phase we plan is a country-by-country qualitative comparison: read official texts in context, check how EU and national rules interact, and document what each source does and does not support.'))
    st.markdown(tr('#### About the project'))
    st.markdown(tr('**United States.** Kochav Koren is a doctoral researcher at Duquesne University and a researcher affiliated with its [Center for Interpretive and Qualitative Research (CIQR)](https://www.duq.edu/academics/colleges-and-schools/liberal-arts/departments-and-centers/center-for-interpretive-and-qualitative-research/index.php). He thanks [Erik Garrett](https://www.duq.edu/faculty-and-staff/erik-garrett.php) for his academic guidance.'))
    st.markdown(tr('**Brazil.** Kochav Koren is a postdoctoral researcher in the [Graduate Program in Communication and Semiotics](https://www.pucsp.br/pos-graduacao/mestrado-doutorado/comunicacao-e-semiotica) at the Pontifical Catholic University of São Paulo (PUC-SP). He thanks his postdoctoral supervisor, José Luiz Aidar Prado, for his guidance.'))
    st.caption(tr('These are the author’s affiliations and personal acknowledgments, not institutional sponsorship or endorsement.'))
    st.markdown(tr('#### Methodological acknowledgment'))
    st.markdown(tr('Our documentation draws on the open-research-infrastructure editorial by Silke Fürst, Johannes Breuer, Dimitri Prandner, Christian Strippel, Christian Schwarzenegger, and Erik Koenen. [*A Format of Its Own*](https://www.cogitatiopress.com/mediaandcommunication/article/view/13581) informs how we make each record traceable to its source and exact passage, show the limits of a search, and document corrections. QUALI Health is Kochav Koren’s project; this acknowledgment credits a published methodological influence, not a collaboration or endorsement.'))
    st.info(tr('A missing entry does not show that a jurisdiction has no rule.'))
    st.markdown(
        tr('[Codebook]({0}/blob/main/CODEBOOK.md) · [Coverage and limits]({1}/blob/main/COVERAGE.md) · [Suggest a correction]({2}/blob/main/CONTRIBUTING.md)', GITHUB, GITHUB, GITHUB)
    )


LOCALES = {"en": "English", "pt-BR": "🇧🇷 Português", "de": "🇩🇪 Deutsch"}


LOCALE_PATH = ROOT / "locales" / "ui.json"


@st.cache_data
def locale_catalog(file_revision):
    # Include the file revision so edits to the catalog invalidate the cached translations.
    return json.loads(LOCALE_PATH.read_text(encoding="utf-8"))


def tr(text, *args):
    language = st.session_state.get("qh_language", "en")
    localized = text if language == "en" else locale_catalog(LOCALE_PATH.stat().st_mtime_ns).get(language, {}).get(text, text)
    return localized.format(*args) if args else localized


def set_language():
    st.session_state["qh_language"] = st.session_state.get("qh_language_choice") or "en"


def render_logo():
    brand, languages = st.columns([1.4, 1], vertical_alignment="center")
    with brand:
        render_wordmark()
    with languages:
        active = st.session_state.get("qh_language", "en")
        st.pills(
            "Language / Idioma / Sprache", tuple(LOCALES),
            default=active, format_func=LOCALES.__getitem__,
            selection_mode="single", key="qh_language_choice", on_change=set_language,
            label_visibility="collapsed",
        )


def render_wordmark():
    mark = b64encode(MARK.read_bytes()).decode("ascii")
    st.html(
        '<div style="display:flex;align-items:center;gap:0.65rem;max-width:100%;">'
        f'<img src="data:image/svg+xml;base64,{mark}" width="52" height="52" alt="" '
        'style="flex:0 0 52px;display:block;">'
        '<span style="color:#1A5BB1;font-size:clamp(1.8rem,6vw,2.6rem);'
        'font-weight:750;line-height:1.15;user-select:text;">QUALI Health</span>'
        '</div>'
    )


# Simplified public-domain land outlines (Natural Earth, 1:110m); bundled, not fetched by the browser.
RESEARCH_MAP_LAND = json.loads(
    "{\"type\":\"FeatureCollection\",\"features\":[{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[145.4,-40.79],[148.29,-40.88],[147.91,-43.21],[146.05,-43.55],[145.4,-40.79]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[173.02,-40.92],[174.25,-41.35],[173.08,-43.85],[169.33,-46.64],[166.68,-46.22],[173.02,-40.92]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[174.61,-36.16],[178.52,-37.7],[175.24,-41.69],[173.82,-39.51],[174.7,-37.38],[172.64,-34.53],[174.61,-36.16]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[50.06,-13.56],[47.1,-24.94],[44.04,-24.99],[43.25,-22.06],[44.45,-16.22],[47.71,-14.59],[49.19,-12.04],[50.06,-13.56]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[143.56,-13.76],[145.37,-14.98],[146.39,-18.96],[153.14,-26.07],[152.89,-31.64],[150,-37.43],[146.32,-39.04],[140.64,-38.02],[138.21,-34.38],[136.83,-35.26],[137.81,-32.9],[135.99,-34.89],[131.33,-31.5],[118.02,-35.06],[115.03,-34.2],[115.69,-31.61],[113.34,-26.12],[114.23,-26.3],[114.15,-21.76],[120.86,-19.68],[125.69,-14.23],[129.62,-14.97],[132.36,-11.13],[136.49,-11.86],[135.5,-15],[140.22,-17.71],[142.52,-10.67],[143.56,-13.76]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[124.44,-10.14],[123.46,-10.24],[127.34,-8.4],[124.44,-10.14]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[108.62,-6.78],[115.71,-8.37],[105.37,-6.85],[106.05,-5.9],[108.62,-6.78]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[151.98,-5.48],[148.32,-5.75],[151.54,-4.17],[151.98,-5.48]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[134.14,-1.15],[135.46,-3.37],[138.33,-1.7],[144.58,-3.86],[150.69,-10.58],[144.74,-7.63],[142.63,-9.33],[137.61,-8.41],[138.67,-7.32],[137.93,-5.39],[132.98,-4.11],[131.99,-2.82],[133.7,-2.21],[130.52,-0.94],[134.14,-1.15]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[125.24,1.42],[120.18,0.24],[120.94,-1.41],[123.34,-0.62],[121.51,-1.9],[123.16,-5.34],[120.97,-2.63],[120.43,-5.53],[119.37,-5.38],[120.04,0.57],[125.24,1.42]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[128.69,1.13],[128.1,-0.9],[127.93,2.17],[128.69,1.13]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[105.82,-5.85],[102.58,-4.22],[95.29,5.48],[97.48,5.25],[103.84,0.1],[106.11,-3.06],[105.82,-5.85]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[117.88,1.83],[119,0.9],[117.81,0.78],[116.15,-4.01],[110.22,-2.93],[109.09,-0.46],[109.66,2.01],[113,3.1],[116.73,6.92],[119.18,5.41],[117.31,3.23],[117.88,1.83]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[126.38,8.41],[125.4,5.58],[123.61,7.83],[121.92,7.19],[125.41,9.76],[126.38,8.41]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[81.22,6.2],[79.87,6.76],[80.15,9.82],[81.79,7.52],[81.22,6.2]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[121.32,18.5],[122.52,17.09],[121.73,14.33],[123.95,13.78],[124.08,12.54],[120.07,14.97],[121.32,18.5]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-72.58,19.87],[-68.32,18.61],[-74.46,18.34],[-72.33,18.67],[-72.58,19.87]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[110.34,18.68],[108.63,19.37],[110.79,20.08],[110.34,18.68]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-79.68,22.77],[-74.18,20.28],[-77.76,19.86],[-81.8,22.64],[-84.97,21.9],[-79.68,22.77]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[121.18,22.79],[120.75,21.97],[120.11,23.56],[121.5,25.3],[121.18,22.79]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[15.52,38.23],[15.1,36.62],[12.43,37.61],[15.52,38.23]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[9.21,41.21],[8.81,38.91],[8.16,40.95],[9.21,41.21]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[140.98,37.14],[140.25,35.14],[135.79,33.46],[135.08,34.6],[130.99,33.89],[132,33.15],[130.2,31.42],[129.41,33.3],[132.62,35.43],[135.68,35.53],[141.37,41.38],[140.98,37.14]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[143.91,44.17],[145.54,43.26],[139.96,41.57],[141.97,45.55],[143.91,44.17]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-56.13,50.69],[-56.8,49.81],[-53.48,49.25],[-53.07,46.66],[-54.24,47.75],[-59.27,47.6],[-55.41,51.59],[-56.13,50.69]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[143.65,50.75],[144.65,48.98],[143.17,49.31],[143.51,46.14],[142.09,45.97],[142.21,54.23],[143.65,50.75]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-6.79,52.26],[-9.98,51.82],[-9.69,53.88],[-6.73,55.17],[-5.66,54.55],[-6.79,52.26]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-3.01,58.63],[-4.07,57.55],[-1.96,57.68],[-3.12,55.97],[1.68,52.74],[1.45,51.29],[-5.25,49.96],[-3.41,51.43],[-5.27,51.99],[-4.58,53.5],[-2.95,53.98],[-6.15,56.79],[-5.01,58.63],[-3.01,58.63]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-85.16,65.66],[-80.1,63.73],[-87.22,63.54],[-85.16,65.66]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-14.51,66.46],[-13.61,65.13],[-18.66,63.5],[-22.76,63.96],[-21.78,64.4],[-23.96,64.89],[-22.23,65.38],[-24.33,65.61],[-14.51,66.46]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-175.01,66.58],[-169.9,65.98],[-172.96,64.25],[-178.69,66.11],[-180,64.98],[-180,68.96],[-175.01,66.58]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-90.55,69.5],[-87.35,67.2],[-85.52,69.88],[-82.62,69.66],[-81.26,67.6],[-85.77,66.56],[-93.16,62.02],[-94.68,58.95],[-92.3,57.09],[-82.27,55.15],[-79.91,51.21],[-78.6,52.56],[-79.83,54.67],[-76.54,56.53],[-78.52,58.8],[-77.34,59.85],[-78.11,62.32],[-73.84,62.44],[-69.59,61.06],[-69.29,58.96],[-67.65,58.21],[-64.58,60.34],[-61.8,56.34],[-57.33,54.63],[-55.68,52.15],[-60.03,50.24],[-66.4,50.23],[-71.1,46.82],[-65.06,49.23],[-64.47,46.24],[-61.52,45.88],[-60.52,47.01],[-59.8,45.92],[-65.36,43.55],[-66.16,44.47],[-64.43,45.29],[-67.14,45.14],[-70.69,43.03],[-69.97,41.64],[-75.53,39.5],[-75.94,37.22],[-76.35,39.15],[-75.73,35.55],[-81.34,31.44],[-80.38,25.21],[-84.1,30.09],[-93.85,29.71],[-96.59,28.31],[-97.87,22.44],[-96.29,19.32],[-92.04,18.7],[-90.28,21],[-87.05,21.54],[-88.93,15.89],[-83.41,15.27],[-83.81,11.1],[-81.44,8.79],[-76.84,8.64],[-71.75,12.44],[-71.7,9.07],[-69.94,12.16],[-68.19,10.55],[-61.88,10.72],[-62.39,9.95],[-57.15,5.97],[-51.32,4.2],[-50.39,-0.08],[-44.91,-1.55],[-44.58,-2.69],[-39.98,-2.87],[-35.6,-5.15],[-34.73,-7.34],[-38.67,-13.06],[-40.94,-21.94],[-47.65,-24.89],[-48.89,-28.67],[-53.81,-34.4],[-58.43,-33.91],[-56.79,-36.9],[-59.23,-38.72],[-62.34,-38.83],[-62.75,-41.03],[-65.12,-41.06],[-63.46,-42.56],[-67.29,-45.55],[-65.99,-48.13],[-69.14,-50.73],[-68.15,-52.35],[-71.01,-53.83],[-74.95,-52.26],[-75.61,-48.67],[-74.13,-46.94],[-75.64,-46.65],[-72.72,-42.38],[-74.33,-43.22],[-71.44,-32.42],[-70.16,-19.76],[-71.46,-17.36],[-76.01,-14.65],[-81.25,-6.14],[-79.77,-2.66],[-80.93,-1.06],[-77.13,3.85],[-78.18,8.32],[-79.56,8.93],[-80.89,7.22],[-85.66,9.93],[-87.49,13.3],[-103.5,18.29],[-105.49,19.95],[-106.03,22.77],[-114.78,31.8],[-109.43,23.19],[-112.18,24.74],[-117.3,33.05],[-120.62,34.61],[-124.4,40.31],[-124.69,48.18],[-122.59,47.1],[-122.84,49],[-127.44,50.83],[-134.08,58.12],[-147.11,60.88],[-151.72,59.16],[-150.62,61.28],[-158.43,55.99],[-164.79,54.4],[-157.04,58.92],[-161.97,58.67],[-166.12,61.5],[-160.78,64.79],[-168.11,65.67],[-161.68,66.12],[-166.76,68.36],[-156.58,71.36],[-136.5,68.9],[-128.14,70.48],[-108.88,67.38],[-106.15,68.8],[-101.45,67.65],[-97.67,68.58],[-96.13,67.29],[-94.23,69.07],[-96.47,70.09],[-95.21,71.92],[-90.55,69.5]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-114.17,73.12],[-108.19,71.65],[-108.4,73.09],[-106.52,73.08],[-101.09,69.58],[-113.31,68.54],[-117.34,69.96],[-112.42,70.37],[-119.4,71.56],[-114.17,73.12]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-86.56,73.16],[-82.32,73.75],[-80.75,72.06],[-72.24,71.56],[-66.97,69.19],[-68.81,68.72],[-61.85,66.86],[-63.92,65],[-68.02,66.26],[-64.67,63.39],[-68.78,63.75],[-66.17,61.93],[-74.83,64.68],[-77.71,64.23],[-77.9,65.31],[-73.96,65.45],[-72.93,67.73],[-78.96,70.17],[-89.89,71.22],[-89.44,73.13],[-85.83,73.8],[-86.56,73.16]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-100.36,73.84],[-97.38,73.76],[-96.72,71.66],[-102.5,72.51],[-100.44,72.71],[-101.54,73.36],[-100.36,73.84]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-93.2,72.77],[-95.41,72.06],[-96.02,73.44],[-90.51,73.86],[-93.2,72.77]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-120.46,71.4],[-125.93,71.87],[-123.94,73.68],[-124.92,74.29],[-115.51,73.48],[-120.46,71.4]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-98.5,76.72],[-98.16,75],[-102.5,75.56],[-98.5,76.72]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-108.21,76.2],[-105.7,75.48],[-112.22,74.42],[-117.71,75.22],[-115.4,76.48],[-108.21,76.2]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[57.54,70.72],[51.46,72.01],[55.63,75.08],[68.85,76.54],[58.48,74.31],[55.42,72.37],[57.54,70.72]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-94.68,77.1],[-79.83,74.92],[-89.76,74.52],[-97.12,76.75],[-94.68,77.1]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[106.97,76.97],[114.13,75.85],[109.4,74.18],[126.98,73.57],[131.29,70.79],[132.25,71.84],[139.87,71.49],[139.15,72.42],[140.47,72.85],[169.58,68.69],[170.45,70.1],[175.72,69.88],[180,68.96],[180,64.98],[177.41,64.61],[179.23,62.3],[170.33,59.88],[163.54,59.87],[162.02,58.24],[163.19,57.62],[162.12,54.86],[156.79,51.01],[155.91,56.77],[164.47,62.55],[160.12,60.54],[159.3,61.77],[156.72,61.43],[154.22,59.76],[155.04,59.15],[142.2,59.04],[135.13,54.73],[139.9,54.19],[141.38,52.24],[138.22,46.31],[127.53,39.76],[129.09,35.08],[126.49,34.39],[126.86,36.89],[124.71,38.11],[125.32,39.55],[121.05,38.9],[121.64,40.95],[118.04,39.2],[118.91,37.45],[122.36,37.45],[119.15,34.91],[121.91,31.69],[121.68,28.23],[115.89,22.78],[110.44,20.34],[108.52,21.72],[105.88,19.75],[109.34,13.43],[109.2,11.67],[105.16,8.6],[100.1,13.41],[99.22,9.24],[102.96,5.52],[104.23,1.29],[101.39,2.76],[98.34,7.79],[97.16,16.93],[94.19,16.04],[94.32,18.21],[91.42,22.77],[86.98,21.5],[80.32,15.9],[79.86,10.36],[77.54,7.97],[73.53,15.99],[72.63,21.36],[70.47,20.88],[66.37,25.43],[57.4,25.74],[56.49,27.14],[54.72,26.48],[51.52,27.87],[50.12,30.15],[47.97,29.98],[51.79,24.02],[54.01,24.12],[56.36,26.4],[56.85,24.24],[59.81,22.31],[55.27,17.23],[43.48,12.64],[42.65,16.77],[34.63,28.06],[34.92,29.5],[33.92,27.65],[32.42,29.85],[37.48,18.61],[42.72,11.74],[44.61,10.44],[51.11,12.02],[51.05,10.64],[47.74,4.22],[39.2,-4.68],[40.78,-14.69],[34.79,-19.78],[35.61,-23.71],[32.57,-25.73],[32.2,-28.75],[25.78,-33.94],[18.38,-34.14],[11.79,-18.07],[13.69,-10.73],[11.92,-5.04],[8.8,-1.11],[9.4,3.73],[5.9,4.26],[4.33,6.27],[-9,4.83],[-16.61,12.17],[-17.62,14.73],[-16.15,18.11],[-16.97,21.89],[-5.93,35.76],[-2.17,35.17],[9.51,37.35],[11.1,36.9],[10.34,33.79],[19.09,30.27],[21.54,32.84],[33.77,30.97],[36.16,36.65],[27.64,36.66],[26.17,39.46],[33.51,42.02],[38.35,40.95],[41.7,41.96],[36.68,45.24],[39.12,47.26],[34.96,46.27],[36.33,45.11],[33.88,44.36],[32.45,45.33],[33.3,46.08],[30.75,46.58],[27.67,42.58],[28.81,41.05],[22.63,40.26],[24.04,37.66],[22.49,36.41],[19.54,41.72],[13.14,45.74],[12.59,44.09],[18.48,40.17],[16.87,40.44],[16.1,37.99],[15.41,40.05],[8.89,44.37],[3.1,43.08],[-2.15,36.67],[-8.9,36.87],[-9.39,43.03],[-1.38,44.02],[-1.19,46.01],[-4.59,48.68],[-1.62,48.64],[-1.93,49.78],[8.12,53.53],[8.54,57.11],[10.58,57.73],[9.65,55.47],[10.94,54.01],[19.66,54.43],[21.27,55.19],[21.58,57.41],[24.12,57.03],[23.34,59.19],[29.12,60.03],[21.32,60.72],[21.54,63.19],[25.4,65.11],[22.18,65.72],[17.85,62.75],[17.12,61.34],[18.79,60.08],[15.88,56.1],[12.94,55.36],[10.36,59.47],[5.67,58.59],[4.99,61.97],[14.76,67.81],[24.55,71.03],[28.17,71.19],[41.06,67.46],[38.38,66],[33.18,66.63],[37.01,63.85],[37.18,65.14],[39.59,64.52],[42.09,66.48],[43.95,66.07],[43.45,68.57],[46.25,68.25],[46.35,66.67],[53.72,68.86],[59.94,68.28],[60.55,69.85],[68.51,68.09],[66.69,71.03],[69.2,72.84],[72.59,72.78],[71.85,71.41],[73.67,68.41],[71.28,66.32],[72.42,66.17],[75.05,67.76],[73.1,71.45],[74.66,72.83],[76.36,71.15],[77.58,72.27],[81.5,71.75],[80.51,73.65],[86.82,73.94],[86.01,74.46],[87.17,75.12],[104.35,77.7],[106.97,76.97]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[105.08,78.31],[99.44,77.92],[102.09,79.35],[105.08,78.31]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[18.25,79.7],[21.54,78.96],[15.91,76.77],[10.44,79.65],[18.25,79.7]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[25.45,80.41],[27.41,80.06],[17.37,80.32],[25.45,80.41]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[99.94,78.88],[91.18,80.34],[95.94,81.25],[99.94,78.88]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-87.02,79.66],[-85.81,79.34],[-90.8,78.22],[-96.71,80.16],[-92.41,81.26],[-87.02,79.66]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-68.5,83.11],[-61.85,82.63],[-76.91,79.32],[-75.39,78.53],[-80.56,76.18],[-89.49,76.47],[-88.26,77.9],[-84.98,77.54],[-87.96,78.37],[-85.09,79.35],[-86.93,80.25],[-81.85,80.46],[-91.59,81.89],[-68.5,83.11]]]}},{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Polygon\",\"coordinates\":[[[-27.1,83.52],[-20.85,82.73],[-31.9,82.2],[-12.21,81.29],[-20.05,80.18],[-17.73,80.13],[-19.7,78.75],[-18.47,76.99],[-21.68,76.63],[-19.83,76.1],[-20.67,75.16],[-19.37,74.3],[-23.57,73.31],[-22.3,72.18],[-24.79,72.33],[-21.75,70.66],[-25.54,71.43],[-26.36,70.23],[-22.35,70.13],[-39.81,65.46],[-42.82,62.68],[-43.38,60.1],[-48.26,60.86],[-51.63,63.63],[-53.97,67.19],[-50.87,69.93],[-54.68,69.61],[-54.36,70.82],[-51.39,70.57],[-55.83,71.65],[-54.72,72.59],[-58.59,75.52],[-68.5,76.06],[-71.4,77.01],[-66.76,77.38],[-73.3,78.04],[-65.71,79.39],[-68.02,80.12],[-62.65,81.77],[-44.52,81.66],[-46.76,82.63],[-27.1,83.52]]]}}]}"
)


def render_research_entry(records):
    st.header(tr('What’s your case?'))
    st.info(
        tr('**No personal health information. No IP tracking by this app.** There is nothing to type or upload. Your selections only filter public documents. The map does not use your location.')
    )
    situation = st.selectbox(tr('Choose a situation'), tuple(SCENARIOS), index=None, placeholder=tr('Select a situation'), format_func=tr)
    points = [
        {"country": "United States", "lon": -100, "lat": 37},
        {"country": "Brazil", "lon": -52, "lat": -13},
        {"country": "United Kingdom", "lon": -4, "lat": 55},
        {"country": "Germany", "lon": 12, "lat": 49},
    ]
    map_chart = pdk.Deck(
        layers=[
            pdk.Layer("GeoJsonLayer", RESEARCH_MAP_LAND, id="land_outlines", pickable=False,
                      filled=True, stroked=False, get_fill_color=[221, 232, 245, 255]),
            pdk.Layer("ScatterplotLayer", points, id="country_modules", pickable=True,
                      get_position="[lon, lat]", get_fill_color=[26, 91, 177, 220],
                      get_radius=200000, radius_min_pixels=12, radius_max_pixels=16),
        ],
        initial_view_state=pdk.ViewState(latitude=22, longitude=-46, zoom=0.85),
        map_provider=None,
        map_style=None,
        tooltip={"text": "{country}"},
    )
    st.caption(tr('Choose a country on the map or from the list. The dots show research modules, not individual cases.'))
    event = st.pydeck_chart(
        map_chart, height=255, on_select="rerun", key="research_map",
        alt=tr('Map of four research modules: Brazil, Germany, United Kingdom, and United States. The same options are in the list below.'),
    )
    st.caption(tr('Land outlines: [Natural Earth](https://www.naturalearthdata.com/).'))
    marker = event.selection.objects.get("country_modules", [])
    mapped = marker[0].get("country", "") if marker else ""
    modules = ("All four country modules", *MODULES)
    country = st.selectbox(
        tr('Choose a country'), modules,
        index=modules.index(mapped) if mapped in modules else 0,
        key=f"research_country_{mapped}", format_func=tr,
    )
    jurisdiction = ""
    if country in MODULES:
        places = JURISDICTIONS[country]
        present = set(filter_catalog(records, (country,))["jurisdiction"])
        codes = sorted(present | set(places), key=lambda code: places.get(code, code))
        jurisdiction = st.selectbox(
            tr(TERRITORY_LABELS[country]), ("", *codes),
            format_func=lambda code: (
                (places.get(code, code) + ("" if code in present else " · " + tr("no entries yet")))
                if code else tr("All jurisdictions in this module")
            ),
            key=f"research_jurisdiction_{country}",
        )
    if st.button(tr('Search public records'), type="primary", disabled=situation is None):
        st.session_state["research_filters"] = (country, jurisdiction, situation)
        st.switch_page(protections_page, query_params={"view": "search"})


def apply_comparison_theme():
    st.html("""
        <style>
        .st-key-home_primary_title, .st-key-site_footer {
            background: #F1F2F4;
            border-radius: 0.9rem;
            padding: 0.75rem 1rem;
        }
        .st-key-case_fortaleza, .st-key-case_stuttgart,
        .st-key-policy_comparison, .st-key-case_comparison {
            background: #F0F6FF;
            border: 1px solid #C9DDF5;
            border-radius: 0.9rem;
            padding: 1rem;
        }
        .st-key-city_cases [data-testid="stHorizontalBlock"] { align-items: stretch; }
        .st-key-city_cases [data-testid="stColumn"] > :first-child,
        .st-key-city_cases [data-testid="stLayoutWrapper"]:has(> .st-key-case_fortaleza),
        .st-key-city_cases [data-testid="stLayoutWrapper"]:has(> .st-key-case_stuttgart) { height: 100%; }
        .st-key-city_cases [data-testid="stElementContainer"]:has([data-testid="stPageLink"]) {
            margin-top: auto;
        }
        .qh-city-photo { margin: 0; }
        .qh-city-photo img {
            display: block;
            width: 100%;
            height: auto;
            aspect-ratio: 2 / 1;
            object-fit: cover;
            border-radius: 0.5rem;
        }
        .qh-city-photo figcaption {
            color: #354a63;
            font-size: 0.8rem;
            margin-top: 0.35rem;
        }
        .st-key-policy_comparison h2, .st-key-case_comparison h3 {
            color: #1A5BB1;
        }
        @media (max-width: 480px) {
            .st-key-case_fortaleza, .st-key-case_stuttgart,
            .st-key-policy_comparison, .st-key-case_comparison { padding: 0.75rem; }
        }
        </style>
    """)


def comparison_groups(records, scenario_ids=()):
    matches = filter_catalog(records, (), scenario_ids)
    return {country: filter_catalog(matches, (country,)) for country in MODULES}


def render_policy_comparison(records):
    with st.container(key="policy_comparison"):
        st.header(tr('One question, four countries'))
        st.write(tr('Compare what public documents say in Brazil, Germany, the United Kingdom, and the United States.'))
        st.caption(tr('No personal details needed. Choose a question; the app only filters public documents.'))
        choices = tuple(SCENARIOS)
        situation = st.selectbox(
            tr('Choose a question to compare'),
            choices,
            index=None,
            placeholder=tr('Select a question'),
            format_func=lambda choice: (
                tr("Browse all public records") if not SCENARIOS[choice][1] else tr(SCENARIOS[choice][0])
            ),
            key="compare_policy_question",
        )
        if situation is None:
            st.caption(tr('Read the same question across all four modules, then open the exact source.'))
            return
        question, starting_ids, cue = SCENARIOS[situation]
        st.write(tr(question))
        st.caption(tr(cue))
        grouped = comparison_groups(records, starting_ids)
        st.caption(tr('These are starting passages from a provisional pilot. No match does not mean no protection.'))
        columns = st.columns(2)
        for i, (country, passages) in enumerate(grouped.items()):
            with columns[i % 2]:
                with st.expander(tr('{0} · {1} related passages', tr(country), len(passages))):
                    if passages.empty:
                        st.write(tr('No starting passage in this selection. Try browsing all public records.'))
                        continue
                    entries = passages.set_index("working_id", drop=False)
                    selected_record = st.selectbox(
                        tr('Passage in {0}', tr(country)),
                        entries.index.tolist(),
                        format_func=lambda code: f"{entries.at[code, 'jurisdiction']} · {entries.at[code, 'measure_or_instrument']}",
                        key=f"compare_passage_{country}",
                    )
                    entry = entries.loc[selected_record]
                    st.caption(f"{entry['jurisdiction']} · {entry['legal_force']} · {entry['review_status']}")
                    value(tr('What the institution must or is advised to do'), entry["institutional_duty"])
                    value(tr('What a person can do'), entry["patient_option"])
                    value(tr('Practical route, if recorded'), entry["practical_channel"])
                    value(tr('When this applies'), entry["trigger"])
                    value(tr('Exceptions and limits'), entry["exceptions_and_limits"])
                    value(tr('Exact passage'), entry["exact_locator"])
                    value(tr('How far the comparison goes'), entry["comparability_note"])
                    st.caption(tr('Source check: {0} · {1}', entry['checked_on'].split(' ')[0] or tr("Not recorded"), tr(research_provenance(country))))
                    if safe_https(entry["official_url"]):
                        st.link_button(tr('Read the official source'), entry["official_url"])


CITY_PHOTOS = {
    "fortaleza": (
        "Fortaleza’s beachfront and skyline",
        "Pascal Moulin",
        "https://commons.wikimedia.org/wiki/File:Praia_de_Fortaleza.jpg",
    ),
    "stuttgart": (
        "Stuttgart and its surrounding hills, seen from the Birkenkopf",
        "Jorge1767",
        "https://commons.wikimedia.org/wiki/File:Stuttgart_View_from_Birkenkopf.jpg",
    ),
}


def render_city_photo(city):
    alt, author, source = CITY_PHOTOS[city]
    image = Path(__file__).resolve().parent / "docs" / "assets" / f"case-{city}.webp"
    src = b64encode(image.read_bytes()).decode("ascii")
    st.html(
        '<figure class="qh-city-photo">'
        f'<img src="data:image/webp;base64,{src}" alt="{escape(tr(alt))}" width="704" height="352">'
        f'<figcaption>{escape(tr("Photo: {0} · Public domain", author))}'
        f' · <a href="{escape(source)}" target="_blank" rel="noopener noreferrer">{escape(tr("Photo source"))}</a>'
        '</figcaption></figure>'
    )


def render_home():
    st.set_page_config(
        page_title=tr('Who bears the burden of AI in health? | QUALI Health'), page_icon=MARK.read_text(encoding="utf-8"),
    )
    render_logo()
    apply_comparison_theme()
    st.caption(tr("QUALI Health is proudly open source. The code is on [GitHub](https://github.com/kochavkoren/qualihealth), and the open data are on [Zenodo](https://doi.org/10.5281/zenodo.25475736)."))
    st.caption(tr("**Cite the dataset:**") + " " + "Koren, K. (2026). *QUALI Health: Public Policy and AI in Health — Research Materials* (Version 1.1) [Dataset]. Zenodo. [https://doi.org/10.5281/zenodo.25475736](https://doi.org/10.5281/zenodo.25475736)")
    with st.container(key="home_primary_title"):
        st.title(tr('Who bears the burden of AI in health?'))
        st.write(
            tr('When AI shapes a health record, a recommendation, or a decision, who has to find out what happened and work out how to challenge it?')
        )
        st.caption(tr('QUALI Health · An open-source pilot by Kochav Koren'))
    st.header(tr('How real is AI’s presence in your experience of health?'))
    st.write(
        tr('You feel a pain that won’t go away. A health app asks what you’re feeling before you speak to anyone. Where did AI enter that experience, and what did it change?')
    )

    st.markdown(tr('### Compare the same experience in two places'))
    st.write(tr('The same fictional breach. Two different routes for asking what happened.'))
    with st.container(key="city_cases"):
        ceara, germany = st.columns(2)
        with ceara:
            with st.container(key="case_fortaleza", height="stretch"):
                render_city_photo('fortaleza')
                st.markdown(tr('#### Fortaleza, Ceará, Brazil'))
                st.write(tr('A clinic’s copy of your heart-rate history leaks. Who should tell you?'))
                st.page_link(protections_page, label=tr('Read the Fortaleza case'), query_params={"case": "fortaleza"})
        with germany:
            with st.container(key="case_stuttgart", height="stretch"):
                render_city_photo('stuttgart')
                st.markdown(tr('#### Stuttgart, Baden-Württemberg, Germany'))
                st.write(tr('The same breach. Which steps are still yours to take?'))
                st.page_link(protections_page, label=tr('Read the Stuttgart case'), query_params={"case": "stuttgart"})
    st.page_link(protections_page, label=tr('What protections apply where you live?'), icon=":material/arrow_forward:")
    records, sources, searches = load_catalog()
    render_policy_comparison(records)
    st.divider()
    with st.expander(tr('About the project: origin, AI use, ethics, and open data')):
        st.write(
            tr('We study who can make sense of and use public protections when AI enters an experience of health. AI literacy is also a public responsibility: institutions should explain what AI did, who is accountable, and where someone can turn.')
        )
        st.markdown(tr('### Where QUALI Health began'))
        st.write(tr('QUALI Health grew out of Kochav Koren’s experience of listening in a community wellness committee, where he has participated since 2026. A question stayed with him: how can someone know what technology has done in an experience of health if nobody told them it was there or asked whether they agreed to its use?'))
        st.write(tr('Conversations with social work researchers helped sharpen that question. The committee experience and those conversations are starting points, not sources of data for this catalog. The catalog draws on public policy documents. No personal stories, patient records, or committee discussions are published here.'))
        ai_tab, ethics_tab = st.tabs((tr('Use of AI'), tr('Research ethics and open data')))
        with ai_tab:
            st.markdown(tr('### How this site and its research were made'))
            st.write(tr('This website’s design, code, and text were produced with AI under Kochav Koren’s supervision. Koren set the research question and editorial direction, drawing on his own experience of listening. How the site was built is separate from how the policy research was done.'))
            st.markdown(tr('**Policy research:** The United States and Brazil modules were researched without AI assistance, as reported by Koren. The United Kingdom and Germany modules used AI assistance. Where the role of AI was not recorded for a particular entry, the record says so.'))
        with ethics_tab:
            st.markdown(tr('#### Bioethics: privacy by design'))
            st.write(
                tr('You should not have to give up privacy to learn how to protect it. This tool lets you look up public rules without telling us anything about your own health.')
            )
            st.markdown(
                tr('- **No personal health information.** There are no text fields or uploads. Choose a general situation and jurisdiction; those selections only filter public documents.\n- **No location lookup.** The map uses bundled geographic outlines and fixed markers for research modules. It does not ask for your location or load tiles from an external map provider.\n- **No IP tracking by the app.** The application does not read, log, or use visitor IP addresses. The hosting infrastructure handles the technical connection separately. This is not a claim that the host keeps no connection logs or a certification of legal compliance.')
            )
            st.markdown(tr('#### Research ethics: what belongs in the dataset'))
            st.write(tr('The current QUALI Health catalog analyzes public policy documents: laws, bills, and official guidance. It does not recruit people or use interviews, observations of participants, private committee discussions, patient records, or identifiable private information. Kochav Koren’s lived experience motivated the question; it is not part of the dataset.'))
            st.write(tr('This phase is public-document analysis, not a study of human participants. This statement describes the project’s scope; it is not a formal ethics-board determination or approval. If a future phase involves participants or private information, we will check the applicable ethics requirements before collecting or publishing those data.'))
            st.markdown(tr('#### Open data'))
            st.info(tr('[View and cite the research materials on Zenodo (version 1.1)](https://doi.org/10.5281/zenodo.25475736)'))
            st.write(tr('Zenodo holds the citable deposit of the public research materials. GitHub remains the working repository. Personal accounts, patient records, and private committee discussions are not part of the deposit.'))
            st.markdown(tr('[Human-subjects research: HHS guidance](https://www.hhs.gov/ohrp/education-and-outreach/online-education/human-research-protection-training/lesson-2-what-is-human-subjects-research/index.html)'))
        st.markdown(tr('#### Visual identity'))
        st.write(tr('Forthcoming logo design: Pedro Oliveira. The mark currently shown is provisional.'))
        st.markdown(tr('#### Related manuscript'))
        st.write(tr('Dr. Erik Garrett is Kochav Koren’s doctoral supervisor at Duquesne University.'))
        st.markdown(tr('*How U.S. State Laws on Healthcare AI Address Human Judgment and Algorithmic Representation*, co-authored by Kochav Koren and Erik Garrett, draws on part of this research and is under editorial review at *Frontiers in Communication*. It has not been accepted or published by the journal.'))
    with st.expander("Impressum"):
        st.markdown(tr('**Dr. Kochav Koren** · Creator and research lead, QUALI Health'))
        st.write(tr('Researcher affiliated with the Center for Interpretive and Qualitative Research (CIQR), Duquesne University.'))
        st.write(tr('Postdoctoral researcher in the Graduate Program in Communication and Semiotics, PUC São Paulo (PUC-SP).'))
        st.markdown(tr('Project and media enquiries: [kochavkoren@gmail.com](mailto:kochavkoren@gmail.com).'))
        st.caption(tr('This opens your email app. No enquiry is submitted through this site.'))
        st.write(tr('Forthcoming logo design: Pedro Oliveira. The mark currently shown is provisional.'))
        st.markdown('#### ' + tr('Photo credits'))
        st.markdown(tr('**Fortaleza:** {0} · [Original photo]({1}) · Public domain', *CITY_PHOTOS["fortaleza"][1:]))
        st.markdown(tr('**Stuttgart:** {0} · [Original photo]({1}) · Public domain', *CITY_PHOTOS["stuttgart"][1:]))
        st.caption(tr('The photographs are cropped for the cards.'))
        st.caption(tr('Thank you to Pascal Moulin and Jorge1767 for making their photographs available to everyone.'))
    render_research_entry(records)
    st.divider()
    downloads, method = st.tabs((tr('Download data'), tr('Read the method')))
    with downloads:
        render_downloads(records, sources, searches)
    with method:
        render_method()
    render_footer()


def render_fortaleza_example(*, expanded=False):
    with st.expander(tr('Try an example: When heart-rate data leaks in Fortaleza, Ceará, Brazil'), expanded=expanded):
        st.caption(tr('Fictional example. No patient records are used. This is not a report about any real product, service, or incident.'))
        st.write(
            tr('You live in Fortaleza, Ceará, Brazil. You have a heart condition and track your heart rate on a smartwatch. At a visit, you choose to share that history with your clinic. The clinic uses AI to draft a summary without telling you. Later, a security breach exposes a copy of the clinic’s records. A coworker sees your name and heart-rate history in a file that was passed around. You now have to explain something about your health that you had chosen not to share at work.')
        )
        st.markdown(tr('#### What can I ask the clinic?'))
        st.markdown(
            tr('- Which of my records were exposed, and who can tell me what happened?\n- Did anyone review the AI-generated summary before it went into my record?\n- How can I see the summary and ask for a correction?')
        )
        st.caption(tr('The use of AI and the security breach raise different questions. One does not establish the cause of the other.'))
        st.markdown(tr('#### What does the public record say?'))
        st.write(tr('Read the state and federal sources separately. Neither tells you what happened in this fictional case.'))
        st.markdown(
            tr('**Ceará.** [Law No. 17,611/2021, arts. 2–3](https://www2.al.ce.gov.br/legislativo/legislacao5/leis2021/17611.htm) sets general AI requirements about privacy, control over supplied data, and human oversight. The passage in our catalog does not describe a specific clinical route for challenging an AI-drafted note.')
        )
        st.markdown(
            tr('**Brazil.** The [General Data Protection Law (LGPD), arts. 5, 11, 18 and 48](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm) treats identifiable health data as sensitive and provides rights such as access and correction. Article 48 requires the data controller to notify the national data protection authority and affected people when an incident may pose a relevant risk or cause relevant harm.')
        )
        st.markdown(tr('#### What remains open?'))
        st.write(
            tr('What would you need to know to tell whether someone reviewed the summary, or to find the clinic’s route for asking for a correction?')
        )
        st.caption(
            tr('Not stated in this source is different from not yet checked. Neither means a protection or a route for raising a concern does not exist.')
        )
        st.caption(
            tr('To find the state passage below, select Brazil, then Ceará. Choose “Browse all situations” to see the general AI rule. Article 48 is linked here for this example, not presented as a newly coded catalog entry.')
        )


def render_stuttgart_example(*, expanded=False):
    with st.expander(tr('Compare: The same fictional breach in Stuttgart, Baden-Württemberg, Germany'), expanded=expanded):
        st.caption(tr('Fictional example. No real clinic, person, or incident is described.'))
        st.write(
            tr('Imagine the same experience in Stuttgart. You share your smartwatch heart-rate history with your clinic. It uses AI to draft a note without telling you. A breach later exposes the clinic’s copy, and someone at work sees it. You did not cause the breach.')
        )
        st.markdown(tr('#### What can I ask the clinic?'))
        st.markdown(
            tr('- What was exposed, and who is the contact for more information?\n- What are the likely consequences, and what has the clinic done to limit the harm?\n- Did someone review the AI-drafted note, and how can I ask for a correction?')
        )
        st.markdown(tr('#### What does the public record say?'))
        st.markdown(
            tr('**European Union.** [GDPR, arts. 33–34 and 77](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng) sets the threshold for telling affected people: likely high risk, subject to exceptions. When notice is required, it must identify a contact, explain likely consequences, and describe what the controller has done or plans to do. Article 77 provides a right to complain to a supervisory authority.')
        )
        st.markdown(
            tr('**Baden-Württemberg.** The [state data protection authority’s complaint page](https://www.baden-wuerttemberg.datenschutz.de/beschwerde/) names the authority and provides a way to file a complaint where it is competent. This is a regional route for exercising an EU-level right, not a separate regional breach-notification law.')
        )
        st.markdown(tr('#### What remains open?'))
        st.write(
            tr('Did the clinic notify the person in time and in language they could understand? Could they file a complaint without help, and did it lead to a correction? The public rules and forms cannot answer those questions.')
        )


def render_comparison():
    st.markdown(tr('### Where does the work fall?'))
    st.markdown(
        tr('**Fortaleza.** Brazil’s LGPD requires notice to affected people for incidents that may pose a relevant risk or cause relevant harm. The [ANPD’s petition route](https://www.gov.br/anpd/pt-br/fluxo-da-peticao-do-titular) explains how to bring an unresolved personal-data request to the national authority after first seeking an answer from the controller.')
    )
    st.markdown(
        tr('**Stuttgart.** The GDPR requires notice to affected people when high risk is likely, subject to exceptions. The regional authority posts a complaint route, making it possible to identify an office and a form without first finding the name of the law.')
    )
    st.write(
        tr('These are different documented routes, not a ranking of protection. The question of injustice is how much of the work of understanding the breach and seeking a remedy is left to a person who did not cause it. The sources show the published steps; they do not show outcomes or how easy those steps are in practice.')
    )


def render_protections():
    st.set_page_config(
        page_title=tr('What protections apply where you live? | QUALI Health'), page_icon=MARK.read_text(encoding="utf-8"),
    )
    render_logo()
    apply_comparison_theme()
    st.page_link(home_page, label=tr('Back to QUALI Health'), icon=":material/arrow_back:")
    st.title(tr('What protections apply where you live?'))
    st.write(
        tr('Start with what happened and where. Follow the public record to see what it explains and what it leaves open.')
    )
    st.caption(tr('The catalog shows what the public record says, not what happened to you or what applies to every case.'))
    st.caption(tr('Your choices only filter public sources. This app does not ask for personal health information or track IP addresses.'))
    selected_case = st.query_params.get("case")
    defaults = st.session_state.get("research_filters") if st.query_params.get("view") == "search" else None
    records, _, _ = load_catalog()
    if defaults:
        st.header(tr('Explore matching public records'))
        render_explorer(records, defaults)
        st.divider()
    with st.container(key="case_comparison"):
        render_fortaleza_example(expanded=selected_case == "fortaleza")
        render_stuttgart_example(expanded=selected_case == "stuttgart")
        render_comparison()
    if not defaults:
        render_explorer(records)
    render_footer()


def render_footer():
    st.divider()
    with st.container(key="site_footer"):
        st.caption(
            tr('Provisional coding. Independent second review is pending. Not a comprehensive legal inventory or legal advice. No patient records are included.')
        )
        st.caption(tr('Repository documentation was inspired by [Fürst, Breuer, and colleagues](https://www.cogitatiopress.com/mediaandcommunication/article/view/13581).'))
        st.caption(
            tr('The app does not log or use visitor IP addresses. Hosting infrastructure handles the technical connection separately from the app.')
        )
        st.markdown(tr('[View the project on GitHub]({0})', GITHUB))
        st.caption(tr('Dr. Kochav Koren · Feito com afeto em Pittsburgh 🌉 ❤️'))


if __name__ == "__main__":
    st.set_page_config(layout="centered")
    home_page = st.Page(render_home, title="QUALI Health", default=True)
    protections_page = st.Page(render_protections, title=tr("Explore protections"), url_path="protections")
    st.navigation([home_page, protections_page], position="hidden").run()

