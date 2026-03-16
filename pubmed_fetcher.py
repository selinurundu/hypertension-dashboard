"""
PubMed E-utilities API integration for fetching publication counts.
Uses NCBI Entrez E-utilities (no API key required, but rate-limited to 3 req/sec).
"""

import time
import requests
import pandas as pd
import streamlit as st

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"


def _search_pubmed_count(query: str, min_date: str, max_date: str) -> int:
    """Search PubMed and return the count of results for a given query and date range."""
    params = {
        "db": "pubmed",
        "term": query,
        "rettype": "count",
        "retmode": "json",
        "mindate": min_date,
        "maxdate": max_date,
        "datetype": "pdat",  # publication date
    }
    try:
        resp = requests.get(ESEARCH_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return int(data["esearchresult"]["count"])
    except Exception:
        return 0


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_yearly_publication_counts(
    query: str = '("hypertension"[MeSH] OR "hypertension"[Title/Abstract]) AND ("prevalence"[MeSH] OR "prevalence"[Title/Abstract])',
    start_year: int = 2015,
    end_year: int = 2024,
) -> pd.DataFrame:
    """
    Fetch yearly publication counts from PubMed for a given query.
    Returns a DataFrame with columns: year, count, period.
    """
    years = []
    counts = []

    for year in range(start_year, end_year + 1):
        count = _search_pubmed_count(query, f"{year}/01/01", f"{year}/12/31")
        years.append(year)
        counts.append(count)
        time.sleep(0.35)  # Rate limiting (max 3 requests/sec without API key)

    df = pd.DataFrame({
        "year": years,
        "count": counts,
        "period": ["Pre-COVID" if y < 2020 else "Post-COVID" for y in years],
    })
    return df


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_covid_hypertension_counts(
    start_year: int = 2020,
    end_year: int = 2024,
) -> pd.DataFrame:
    """
    Fetch yearly publication counts for COVID-19 + hypertension research.
    """
    query = (
        '("COVID-19"[MeSH] OR "SARS-CoV-2"[MeSH] OR "coronavirus"[Title/Abstract]) '
        'AND ("hypertension"[MeSH] OR "blood pressure"[Title/Abstract])'
    )
    years = []
    counts = []

    for year in range(start_year, end_year + 1):
        count = _search_pubmed_count(query, f"{year}/01/01", f"{year}/12/31")
        years.append(year)
        counts.append(count)
        time.sleep(0.35)

    return pd.DataFrame({"year": years, "count": counts})


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_topic_breakdown(year_start: int = 2015, year_end: int = 2024) -> pd.DataFrame:
    """
    Fetch publication counts for specific hypertension-related subtopics.
    """
    topics = {
        "Hypertension + Prevalence": '("hypertension"[MeSH]) AND ("prevalence"[MeSH])',
        "Hypertension + Treatment": '("hypertension"[MeSH]) AND ("treatment outcome"[MeSH] OR "antihypertensive agents"[MeSH])',
        "Hypertension + Risk Factors": '("hypertension"[MeSH]) AND ("risk factors"[MeSH])',
        "Hypertension + Obesity": '("hypertension"[MeSH]) AND ("obesity"[MeSH])',
        "Hypertension + Physical Activity": '("hypertension"[MeSH]) AND ("exercise"[MeSH] OR "physical activity"[Title/Abstract])',
    }

    rows = []
    for topic_name, query in topics.items():
        pre_count = _search_pubmed_count(query, f"{year_start}/01/01", "2019/12/31")
        time.sleep(0.35)
        post_count = _search_pubmed_count(query, "2020/01/01", f"{year_end}/12/31")
        time.sleep(0.35)
        rows.append({
            "topic": topic_name,
            "Pre-COVID (2015-2019)": pre_count,
            "Post-COVID (2020-2024)": post_count,
            "change_pct": round((post_count - pre_count) / max(pre_count, 1) * 100, 1),
        })

    return pd.DataFrame(rows)
