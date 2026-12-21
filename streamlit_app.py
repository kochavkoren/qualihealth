from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
GITHUB = "https://github.com/kochavnobre/qualihealth"
MODULES = {
    "Brazil": (r"BR-\d+$", "QUALI-Health-Brazil-V3-Public.xlsx"),
    "Germany": ("P-DE-", "QUALI-Health-Germany-V3-Public.xlsx"),
    "United Kingdom": ("P-UK-", "QUALI-Health-UK-V3-Public.xlsx"),
    "United States": (r"P-\d+$", "QUALI-Health-USA-V8-Public.xlsx"),
}


@st.cache_data
def load_catalog():
    provisions = pd.read_csv(DATA / "provisions.csv", dtype=str, keep_default_na=False)
    sources = pd.read_csv(DATA / "sources.csv", dtype=str, keep_default_na=False)
    searches = pd.read_csv(DATA / "search-log.csv", dtype=str, keep_default_na=False)
    provisions = provisions.merge(
        sources[["source_id", "official_url", "title_en", "checked_on"]],
        on="source_id",
        how="left",
        validate="many_to_one",
    ).fillna("")
    return provisions, sources, searches


def filter_catalog(provisions, countries, query):
    if countries:
        patterns = "|".join(MODULES[country][0] for country in countries)
        provisions = provisions.loc[provisions["working_id"].str.match(patterns)]
    for term in query.casefold().split():
        if provisions.empty:
            break
        matches = provisions.apply(
            lambda row: any(term in str(value).casefold() for value in row), axis=1
        ).astype(bool)
        provisions = provisions.loc[matches]
    return provisions


def value(label, content):
    if content:
        st.markdown(f"**{label}**")
        st.text(content)


def safe_https(url):
    parts = urlsplit(url)
    return parts.scheme == "https" and bool(parts.hostname) and not parts.username


st.set_page_config(page_title="QUALI Health | AI in healthcare policy", layout="wide")
logo = ROOT / "docs/assets/quali-health-logo.svg"
if logo.is_file():
    st.image(str(logo), width=350)
st.title("QUALI Health")
st.caption("Public research pilot · Kochav Koren")
st.markdown(
    "Before we ask patients to trust AI, ask what the institution lets them "
    "know, question, or challenge."
)

provisions, sources, searches = load_catalog()
stats = st.columns(3)
stats[0].metric("Country modules", len(MODULES))
stats[1].metric("Coded passages", len(provisions))
stats[2].metric("Official source records", len(sources))
st.caption(
    "Provisional coding. Independent second review is pending. "
    "Not an exhaustive legal inventory or legal advice."
)

explore, download, method = st.tabs(["Explore the catalog", "Download data", "How to use it"])

with explore:
    countries = st.multiselect("Country modules", tuple(MODULES), placeholder="All countries")
    query = st.text_input("Search the catalog", placeholder="Try consent, HIPAA, or AB 3030")
    found = filter_catalog(provisions, countries, query)
    st.caption(f"{len(found)} of {len(provisions)} coded passages")
    if found.empty:
        st.info("No matching passages. Try fewer terms or clear the country filter.")
    else:
        labels = {
            "working_id": "Record",
            "jurisdiction": "Jurisdiction",
            "measure_or_instrument": "Measure",
            "legal_force": "Status",
            "exact_locator": "Locator",
            "official_url": "Official source",
        }
        st.dataframe(
            found[list(labels)].rename(columns=labels),
            hide_index=True,
            width="stretch",
            column_config={"Official source": st.column_config.LinkColumn(display_text="Open")},
        )
        by_id = found.set_index("working_id")
        record = st.selectbox(
            "Read a coded passage",
            by_id.index.tolist(),
            format_func=lambda code: f"{code} · {by_id.at[code, 'measure_or_instrument']}",
        )
        row = by_id.loc[record]
        value("What it says", row["institutional_duty"])
        value("What the patient can do", row["patient_option"])
        value("Who must act", row["regulated_actor"])
        value("Exceptions and limits", row["exceptions_and_limits"])
        value("Source", f"{row['title_en']} · {row['exact_locator']}")
        if safe_https(row["official_url"]):
            st.link_button("Read the official source", row["official_url"])
        st.caption(
            f"Source {row['source_id']} · Search {row['search_id']} · "
            f"Last checked: {row['checked_on'] or 'not recorded'}"
        )
        st.download_button(
            "Download matching passages (.csv)",
            found.to_csv(index=False),
            "quali-health-matching-passages.csv",
            "text/csv",
        )

with download:
    for country, (_, filename) in MODULES.items():
        st.download_button(
            f"Download {country} workbook (.xlsx)",
            (DATA / filename).read_bytes(),
            filename,
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    st.markdown("**Machine-readable tables**")
    for label, filename in (
        ("Provisions", "provisions.csv"),
        ("Sources", "sources.csv"),
        ("Search log", "search-log.csv"),
    ):
        st.download_button(
            f"Download {label.lower()} (.csv)",
            (DATA / filename).read_bytes(),
            filename,
            "text/csv",
        )

with method:
    st.markdown(
        "1. Find a passage by country, use, or patient option.\n"
        "2. Open the official source and check the locator, status, scope, and dates.\n"
        "3. Check which sources were searched before drawing conclusions about gaps."
    )
    st.info("A missing entry does not show that a jurisdiction has no rule.")
    st.markdown(
        f"[Read the codebook]({GITHUB}/blob/main/CODEBOOK.md) · "
        f"[Check coverage]({GITHUB}/blob/main/COVERAGE.md) · "
        f"[Suggest a correction]({GITHUB}/blob/main/CONTRIBUTING.md)"
    )
    st.caption(f"The public search log documents {len(searches)} search records.")

st.divider()
st.markdown(f"[View the project and source files on GitHub]({GITHUB})")
