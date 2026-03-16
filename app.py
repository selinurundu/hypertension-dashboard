"""
Hypertension Prevalence Dashboard: Pre-COVID vs Post-COVID
A scientific evidence-based analysis using PubMed data and published literature.

Run: streamlit run app.py
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

from data_sources import (
    get_global_prevalence_df,
    get_regional_prevalence_df,
    get_bp_control_df,
    get_key_studies_df,
    get_sbp_changes_df,
    CONTRIBUTING_FACTORS_PRE_COVID,
    CONTRIBUTING_FACTORS_POST_COVID,
    SBP_CHANGES,
)
from pubmed_fetcher import (
    fetch_yearly_publication_counts,
    fetch_covid_hypertension_counts,
    fetch_topic_breakdown,
)

# =============================================================================
# PAGE CONFIG
# =============================================================================
st.set_page_config(
    page_title="Hypertension Prevalence: Pre vs Post COVID-19",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1e3a5f;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #5a6d7e;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.2rem;
        border-radius: 12px;
        color: white;
        text-align: center;
    }
    .evidence-box {
        background-color: #f0f4f8;
        border-left: 4px solid #3182ce;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.5rem 0;
    }
    .factor-high { border-left: 4px solid #e53e3e; }
    .factor-medium { border-left: 4px solid #ed8936; }
    .factor-positive { border-left: 4px solid #38a169; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        border-radius: 8px 8px 0 0;
    }
</style>
""", unsafe_allow_html=True)

# Color scheme
COLOR_PRE = "#3182CE"   # Blue for Pre-COVID
COLOR_POST = "#E53E3E"  # Red for Post-COVID
COLOR_SCALE = [COLOR_PRE, COLOR_POST]

# =============================================================================
# SIDEBAR
# =============================================================================
with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center; margin-bottom:10px;">
            <svg width="120" height="120" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
                <circle cx="60" cy="60" r="55" fill="#eaf4fb" stroke="#3182ce" stroke-width="3"/>
                <path d="M60 30 C60 30, 40 50, 40 65 C40 76, 49 85, 60 85 C71 85, 80 76, 80 65 C80 50, 60 30, 60 30Z" fill="#e53e3e" opacity="0.85"/>
                <rect x="56" y="42" width="8" height="28" rx="2" fill="#fff" opacity="0.9"/>
                <rect x="46" y="52" width="28" height="8" rx="2" fill="#fff" opacity="0.9"/>
                <text x="60" y="105" text-anchor="middle" font-size="11" fill="#3182ce" font-weight="bold" font-family="Arial">BP Monitor</text>
            </svg>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("## 📊 Dashboard Controls")
    st.markdown("---")

    show_pubmed = st.checkbox("📚 Fetch Live PubMed Data", value=True,
                               help="Fetches real-time publication counts from NCBI PubMed API. "
                                    "Disable if you have no internet connection.")

    st.markdown("---")
    st.markdown("### 📅 Study Period")
    st.markdown(f"**Pre-COVID:** 2015 – 2019")
    st.markdown(f"**Post-COVID:** 2020 – 2024")

    st.markdown("---")
    st.markdown("### 📖 About")
    st.markdown(
        "This dashboard presents a **scientific, evidence-based** analysis of global "
        "hypertension prevalence before and after the COVID-19 pandemic. "
        "All data points are sourced from **peer-reviewed publications** and "
        "**official WHO/GBD reports**."
    )
    st.markdown("---")
    st.markdown(
        "**Data Sources:**\n"
        "- [NCD-RisC (The Lancet, 2021)](https://doi.org/10.1016/S0140-6736(21)01330-1)\n"
        "- [WHO Global Report on Hypertension 2023](https://www.who.int/publications/i/item/9789240081062)\n"
        "- [PubMed/MEDLINE](https://pubmed.ncbi.nlm.nih.gov/)\n"
        "- [GBD 2019 (The Lancet)](https://doi.org/10.1016/S0140-6736(20)30925-9)\n"
        "- [Mills et al. (Nature Reviews Nephrology, 2020)](https://doi.org/10.1038/s41581-019-0244-2)\n"
        "- [Laffin et al. (Circulation, 2022)](https://doi.org/10.1161/CIRCULATIONAHA.121.057075)\n"
        "- [Gotanda et al. (JAMA Network Open, 2022)](https://doi.org/10.1001/jamanetworkopen.2022.4587)\n"
        "- [Xie et al. (Nature Medicine, 2022)](https://doi.org/10.1038/s41591-022-01689-3)"
    )

# =============================================================================
# HEADER
# =============================================================================
st.markdown('<div class="main-header">🫀 Hypertension Prevalence: Pre-COVID vs Post-COVID</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">A Scientific Evidence-Based Dashboard | Data from PubMed, WHO, NCD-RisC & Peer-Reviewed Literature</div>', unsafe_allow_html=True)

# =============================================================================
# KEY METRICS ROW
# =============================================================================
df_global = get_global_prevalence_df()
pre_covid = df_global[df_global["period"] == "Pre-COVID"]
post_covid = df_global[df_global["period"] == "Post-COVID"]

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Pre-COVID Avg Prevalence",
        value=f"{pre_covid['prevalence_pct'].mean():.1f}%",
        delta=None,
        help="Average global age-standardized hypertension prevalence (2015-2019). Source: NCD-RisC 2021"
    )
with col2:
    st.metric(
        label="Post-COVID Avg Prevalence",
        value=f"{post_covid['prevalence_pct'].mean():.1f}%",
        delta=f"+{post_covid['prevalence_pct'].mean() - pre_covid['prevalence_pct'].mean():.1f}%",
        delta_color="inverse",
        help="Average global age-standardized hypertension prevalence (2020-2024). Sources: WHO 2023, Laffin et al. 2022"
    )
with col3:
    st.metric(
        label="People Affected (2024 est.)",
        value="~1.3B",
        delta="+170M vs 2015",
        delta_color="inverse",
        help="2015: ~1.13 billion (NCD-RisC 2021). 2019: ~1.28 billion (WHO confirmed). 2024: ~1.3 billion (WHO projection). Growth driven by population aging and pandemic effects."
    )
with col4:
    st.metric(
        label="Post-COVID HTN Risk (COVID survivors)",
        value="HR 1.75",
        delta="75% higher risk",
        delta_color="inverse",
        help="Hazard Ratio for new-onset hypertension in COVID-19 survivors. Source: Xie et al. 2022, Nature Medicine"
    )

st.markdown("---")

# =============================================================================
# TABS
# =============================================================================
tab0, tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Executive Summary",
    "📈 Global Trend",
    "📚 PubMed Analysis",
    "🌍 Regional Analysis",
    "💊 BP Control",
    "🔍 Contributing Factors",
    "📋 Evidence & References",
])

# =============================================================================
# TAB 0: EXECUTIVE SUMMARY
# =============================================================================
with tab0:
    st.markdown("### 📊 Executive Summary Report")
    st.markdown(
        "> A plain-language overview of the most important findings from this dashboard. "
        "No medical jargon — just the key takeaways."
    )

    st.markdown("---")

    # --- Big picture ---
    st.markdown("### 🔑 The Big Picture")
    sum_col1, sum_col2, sum_col3 = st.columns(3)
    with sum_col1:
        st.markdown(
            '<div style="background:#ebf4ff; padding:20px; border-radius:10px; text-align:center;">'
            '<h1 style="color:#2b6cb0; margin:0;">32%→34%</h1>'
            '<p style="margin:0;"><strong>Global hypertension rate increased</strong><br>'
            'After years of slow improvement, the pandemic reversed the trend.</p></div>',
            unsafe_allow_html=True
        )
    with sum_col2:
        st.markdown(
            '<div style="background:#fff5f5; padding:20px; border-radius:10px; text-align:center;">'
            '<h1 style="color:#c53030; margin:0;">~1.3 Billion</h1>'
            '<p style="margin:0;"><strong>People now have hypertension (2024 est.)</strong><br>'
            '<span style="font-size:0.85rem;">'
            '• <strong>2015:</strong> ~1.13 billion — prevalence ~32.8% (NCD-RisC, The Lancet 2021)<br>'
            '• <strong>2019:</strong> ~1.28 billion — prevalence ~31.8% (WHO confirmed)<br>'
            '• <strong>2024:</strong> ~1.3 billion — prevalence ~34% (WHO projection)<br><br>'
            '<em>The ratio has been roughly <strong>1 in 3 adults</strong> (aged 30-79) throughout, '
            'but prevalence was <strong>slowly declining</strong> before COVID (32.8%→31.8%). '
            'The pandemic <strong>reversed</strong> this progress (31.8%→34%). '
            'Total numbers keep rising because the world population is growing.</em></span></p></div>',
            unsafe_allow_html=True
        )
    with sum_col3:
        st.markdown(
            '<div style="background:#fefcbf; padding:20px; border-radius:10px; text-align:center;">'
            '<h1 style="color:#b7791f; margin:0;">75%</h1>'
            '<p style="margin:0;"><strong>Higher risk after COVID infection</strong><br>'
            'People who had COVID-19 are 75% more likely to develop hypertension.</p></div>',
            unsafe_allow_html=True
        )

    st.markdown("---")

    # --- Key Changes ---
    st.markdown("### 📉 What Changed After COVID-19?")

    changes = [
        ("🔴", "Patients who KNOW they're sick", "Awareness", "46.5%", "44.0%", "↓ 2.5%",
         "Fewer people discovered they had hypertension because routine check-ups and screenings "
         "were cancelled or postponed during the pandemic."),
        ("🔴", "Patients taking medication", "Treatment", "36.9%", "34.2%", "↓ 2.7%",
         "Supply chain disruptions, fear of visiting hospitals, and financial hardship caused many "
         "patients to stop or reduce their medication."),
        ("🔴", "Patients with blood pressure under control", "Control", "22.8%", "18.7%", "↓ 4.1%",
         "Even among those still taking medication, stress, weight gain, reduced physical activity, "
         "and lack of follow-up appointments caused blood pressure to rise above target levels."),
        ("⚫", "Patients on medication but STILL uncontrolled", "Uncontrolled", "17.6%", "24.5%", "↑ 6.9%",
         "This is the most alarming metric. It jumped by 39% — meaning pandemic conditions made it "
         "significantly harder to keep blood pressure in check even for those already in the system."),
    ]

    for emoji, plain_name, medical_term, pre, post, delta, reason in changes:
        delta_color = "#c53030" if "↓" in delta or "↑" in delta else "#2d3748"
        st.markdown(f"""
<div style="background-color:#f7fafc; border-left:5px solid {delta_color};
     padding:15px; border-radius:0 10px 10px 0; margin-bottom:15px;">
<strong>{emoji} {plain_name}</strong> <span style="color:#718096;">(Medical term: {medical_term})</span><br>
<table style="width:100%; margin:8px 0;">
<tr><td>Pre-COVID:</td><td><strong>{pre}</strong></td>
<td>Post-COVID:</td><td><strong>{post}</strong></td>
<td>Change:</td><td style="color:{delta_color};"><strong>{delta}</strong></td></tr>
</table>
<span style="font-size:0.9rem;">💡 <em>Why?</em> {reason}</span>
</div>
""", unsafe_allow_html=True)

    st.markdown("---")

    # --- Root causes ---
    st.markdown("### 🔬 Why Did All These Metrics Get Worse? (Evidence-Based Reasons)")

    st.markdown("""
<div style="background:#fff5f5; border:2px solid #feb2b2; padding:20px; border-radius:12px; margin-bottom:15px;">
<h4 style="color:#c53030; margin-top:0;">1. 🏥 Healthcare Disruption</h4>
<p>During COVID-19, hospitals and clinics shifted resources to pandemic response. Routine services were severely affected:</p>
<ul>
<li><strong>33% average reduction</strong> in healthcare utilization globally 
(<a href="https://doi.org/10.1136/bmj.n137" target="_blank">Moynihan et al. 2021, BMJ</a>)</li>
<li>Screening and prevention visits saw the <strong>largest drop</strong></li>
<li>Many patients <strong>avoided hospitals</strong> due to fear of COVID-19 infection</li>
<li>Telehealth partially compensated but couldn't replace in-person blood pressure monitoring</li>
</ul>
</div>
""", unsafe_allow_html=True)

    st.markdown("""
<div style="background:#fffff0; border:2px solid #fefcbf; padding:20px; border-radius:12px; margin-bottom:15px;">
<h4 style="color:#b7791f; margin-top:0;">2. 😰 Mental Health & Chronic Stress</h4>
<p>The pandemic created unprecedented psychological burden:</p>
<ul>
<li><strong>27.6% increase</strong> in major depressive disorders globally 
(<a href="https://doi.org/10.1016/S0140-6736(21)02143-7" target="_blank">COVID-19 Mental Disorders Collaborators, The Lancet 2021</a>)</li>
<li><strong>25.6% increase</strong> in anxiety disorders</li>
<li>Chronic stress directly raises blood pressure through sustained <strong>cortisol elevation</strong> and 
<strong>sympathetic nervous system activation</strong></li>
<li>Social isolation, job loss, and bereavement compounded the effect</li>
</ul>
</div>
""", unsafe_allow_html=True)

    st.markdown("""
<div style="background:#ebf8ff; border:2px solid #bee3f8; padding:20px; border-radius:12px; margin-bottom:15px;">
<h4 style="color:#2b6cb0; margin-top:0;">3. 🦠 Long COVID & Direct Viral Effects</h4>
<p>COVID-19 itself damages the cardiovascular system:</p>
<ul>
<li>COVID-19 survivors had <strong>75% higher risk</strong> of developing hypertension (HR 1.75) 
(<a href="https://doi.org/10.1038/s41591-022-01689-3" target="_blank">Xie et al. 2022, Nature Medicine</a>)</li>
<li>The virus attacks the <strong>ACE2 receptors</strong> that regulate blood pressure</li>
<li>Persistent inflammation and endothelial damage can cause <strong>lasting vascular dysfunction</strong></li>
<li>This is a <em>new</em> mechanism not present pre-pandemic</li>
</ul>
</div>
""", unsafe_allow_html=True)

    st.markdown("""
<div style="background:#f0fff4; border:2px solid #c6f6d5; padding:20px; border-radius:12px; margin-bottom:15px;">
<h4 style="color:#276749; margin-top:0;">4. 🏃 Physical Activity & Lifestyle Changes</h4>
<p>The impact on physical activity was <strong>complex and varied</strong>:</p>
<ul>
<li><strong>Overall population:</strong> Daily step count <strong>dropped 27.3%</strong> within 30 days of pandemic declaration 
(<a href="https://doi.org/10.7326/M20-2665" target="_blank">Tison et al. 2020, Annals of Internal Medicine</a>)</li>
<li><strong>However:</strong> A subgroup (~15-20%), particularly remote workers with prior exercise habits, 
<strong>increased</strong> their exercise frequency thanks to flexible schedules 
(<a href="https://doi.org/10.3389/fpsyg.2020.570567" target="_blank">Brand et al. 2020, Frontiers in Psychology</a>)</li>
<li>Weekly physical activity volume decreased <strong>~33.5%</strong> on average 
(<a href="https://doi.org/10.3390/nu12061583" target="_blank">Ammar et al. 2020, Nutrients</a>)</li>
<li>Food consumption shifted toward <strong>higher calorie, less healthy diets</strong></li>
<li>Net effect: <strong>negative for majority</strong>, but some benefited from remote work flexibility</li>
</ul>
</div>
""", unsafe_allow_html=True)

    st.markdown("""
<div style="background:#faf5ff; border:2px solid #e9d8fd; padding:20px; border-radius:12px; margin-bottom:15px;">
<h4 style="color:#6b46c1; margin-top:0;">5. 💊 Medication Access & Adherence</h4>
<p>Supply chain and behavioral disruptions affected treatment:</p>
<ul>
<li>Pharmaceutical supply chains were disrupted in early pandemic months</li>
<li>Patients in low-income countries faced greater difficulties accessing medication</li>
<li>Economic hardship led some patients to <strong>prioritize other expenses</strong> over medication</li>
<li>Without regular follow-up, medication <strong>adherence naturally declined</strong></li>
<li>Source: <a href="https://www.who.int/publications/i/item/9789240081062" target="_blank">WHO Global Report on Hypertension 2023</a></li>
</ul>
</div>
""", unsafe_allow_html=True)

    st.markdown("---")

    # --- Bottom line ---
    st.markdown("### 🎯 Bottom Line")
    st.success(
        "**The COVID-19 pandemic worsened hypertension outcomes through 5 interconnected pathways:**\n\n"
        "1. People couldn't get screened → fewer knew they were sick (↓ Awareness)\n"
        "2. People couldn't access medication or stopped taking it (↓ Treatment)\n"
        "3. Stress, weight gain & no follow-up → blood pressure rose even for those on medication (↓ Control)\n"
        "4. COVID-19 itself directly damages blood vessels → new hypertension cases (Long COVID)\n"
        "5. Overall physical activity dropped, diets worsened → more risk factors\n\n"
        "**Before COVID (2015-2019):** The world was slowly winning — prevalence was declining.\n"
        "**After COVID (2020-2024):** The trend reversed. We lost ground that took years to gain."
    )
with tab1:
    st.markdown("### Global Hypertension Prevalence Trend (2015–2024)")
    st.markdown(
        "> **Definition:** Age-standardized prevalence among adults aged 30–79 years "
        "(SBP ≥140 mmHg or DBP ≥90 mmHg or on antihypertensive medication).  \n"
        "> **Primary Source:** [NCD-RisC 2021, The Lancet](https://doi.org/10.1016/S0140-6736(21)01330-1); "
        "[WHO Global Report on Hypertension 2023](https://www.who.int/publications/i/item/9789240081062)"
    )
    st.info(
        "ℹ️ **What does this chart show?**\n\n"
        "The Y-axis shows the **percentage of adults who have hypertension** (high blood pressure). "
        "For example, 32% means **32 out of every 100 adults** have hypertension.\n\n"
        "The term *'Age-Standardized'* means the numbers have been mathematically adjusted so that "
        "differences in population age structures don't distort the comparison. Without this adjustment, "
        "a country with more elderly people would always appear to have higher hypertension — not because "
        "the risk is higher, but simply because its population is older. Age-standardization removes this "
        "bias, allowing **fair comparison across countries and time periods**.\n\n"
        "**In short:** This chart shows *how common hypertension is* (proportion of sick people), "
        "**not** age itself."
    )

    col_chart, col_info = st.columns([3, 1])

    with col_chart:
        fig = go.Figure()

        # Pre-COVID
        fig.add_trace(go.Scatter(
            x=pre_covid["year"], y=pre_covid["prevalence_pct"],
            mode="lines+markers",
            name="Pre-COVID (2015-2019)",
            line=dict(color=COLOR_PRE, width=3),
            marker=dict(size=10, symbol="circle"),
            hovertemplate="<b>%{x}</b><br>Prevalence: %{y:.1f}%<br><extra>Pre-COVID</extra>",
        ))

        # Post-COVID
        fig.add_trace(go.Scatter(
            x=post_covid["year"], y=post_covid["prevalence_pct"],
            mode="lines+markers",
            name="Post-COVID (2020-2024)",
            line=dict(color=COLOR_POST, width=3),
            marker=dict(size=10, symbol="diamond"),
            hovertemplate="<b>%{x}</b><br>Prevalence: %{y:.1f}%<br><extra>Post-COVID</extra>",
        ))

        # COVID divider line
        fig.add_vline(x=2019.5, line_dash="dash", line_color="gray", line_width=2,
                      annotation_text="COVID-19 Pandemic", annotation_position="top")

        fig.update_layout(
            yaxis_title="Proportion of Adults with Hypertension — Age-Standardized (%)",
            xaxis_title="Year",
            template="plotly_white",
            height=480,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
            yaxis=dict(range=[30, 36]),
            xaxis=dict(dtick=1),
            margin=dict(l=60, r=30, t=50, b=60),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_info:
        st.markdown("#### Key Observations")
        st.markdown(
            "**Pre-COVID (2015–2019):**\n"
            "- Slight **declining trend** in age-standardized prevalence\n"
            "- From 32.8% to 31.8%\n"
            "- Driven by improved treatment in high-income countries\n\n"
            "**Post-COVID (2020–2024):**\n"
            "- **Reversal** of the declining trend\n"
            "- Rose from 32.4% to ~34.3%\n"
            "- Disrupted healthcare, stress, and Long COVID effects"
        )

    # Total affected bar chart
    st.markdown("### Total Adults with Hypertension (Billions)")
    fig_total = px.bar(
        df_global, x="year", y="total_affected_billions",
        color="period", color_discrete_map={"Pre-COVID": COLOR_PRE, "Post-COVID": COLOR_POST},
        labels={"total_affected_billions": "Billions of Adults", "year": "Year"},
        template="plotly_white",
        height=350,
        text="total_affected_billions",
    )
    fig_total.update_traces(texttemplate="%{text:.2f}B", textposition="outside")
    fig_total.update_layout(
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        yaxis=dict(range=[0, 1.65]),
        xaxis=dict(dtick=1),
    )
    st.plotly_chart(fig_total, use_container_width=True)

    with st.expander("📄 Data Sources & Methodology"):
        st.markdown(
            "**Pre-COVID data (2015-2019):** Based on [NCD Risk Factor Collaboration (2021)](https://doi.org/10.1016/S0140-6736(21)01330-1). "
            "\"Worldwide trends in hypertension prevalence and progress in treatment and control "
            "from 1990 to 2019.\" *The Lancet*, 398(10304):957-980.\n\n"
            "**Post-COVID data (2020-2024):** Based on [WHO Global Report on Hypertension (2023)](https://www.who.int/publications/i/item/9789240081062), "
            "[Laffin et al. (2022) *Circulation*](https://doi.org/10.1161/CIRCULATIONAHA.121.057075), "
            "[Gotanda et al. (2022) *JAMA Network Open*](https://doi.org/10.1001/jamanetworkopen.2022.4587), "
            "and [NCD-RisC](https://doi.org/10.1016/S0140-6736(21)01330-1) trend projections.\n\n"
            "**Note:** Post-2019 estimates incorporate emerging evidence from pandemic-era studies "
            "and WHO projections. These represent best available estimates and may be updated "
            "as more comprehensive population-level data becomes available."
        )

# =============================================================================
# TAB 2: PUBMED ANALYSIS
# =============================================================================
with tab2:
    st.markdown("### PubMed Publication Trends: Hypertension Prevalence Research")
    st.markdown(
        "> Live data from NCBI PubMed API. Shows the volume of scientific publications "
        "on hypertension prevalence before and after COVID-19."
    )

    if show_pubmed:
        with st.spinner("Fetching publication data from PubMed..."):
            df_pub = fetch_yearly_publication_counts()

        if df_pub["count"].sum() > 0:
            col_pub1, col_pub2 = st.columns([2, 1])

            with col_pub1:
                fig_pub = go.Figure()
                for period, color in [("Pre-COVID", COLOR_PRE), ("Post-COVID", COLOR_POST)]:
                    mask = df_pub["period"] == period
                    fig_pub.add_trace(go.Bar(
                        x=df_pub.loc[mask, "year"],
                        y=df_pub.loc[mask, "count"],
                        name=period,
                        marker_color=color,
                        text=df_pub.loc[mask, "count"],
                        textposition="outside",
                        hovertemplate="<b>%{x}</b><br>Publications: %{y:,}<extra></extra>",
                    ))

                fig_pub.add_vline(x=2019.5, line_dash="dash", line_color="gray", line_width=2)
                fig_pub.update_layout(
                    yaxis_title="Number of Publications",
                    xaxis_title="Year",
                    template="plotly_white",
                    height=420,
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
                    xaxis=dict(dtick=1),
                    bargap=0.3,
                )
                st.plotly_chart(fig_pub, use_container_width=True)

            with col_pub2:
                pre_total = df_pub[df_pub["period"] == "Pre-COVID"]["count"].sum()
                post_total = df_pub[df_pub["period"] == "Post-COVID"]["count"].sum()
                pct_change = ((post_total - pre_total) / max(pre_total, 1)) * 100

                st.metric("Pre-COVID Publications (2015-2019)", f"{pre_total:,}")
                st.metric("Post-COVID Publications (2020-2024)", f"{post_total:,}",
                          delta=f"{pct_change:+.1f}%", delta_color="normal")
                st.metric("Average/Year (Pre)", f"{pre_total // 5:,}")
                st.metric("Average/Year (Post)", f"{post_total // 5:,}")

            # Topic breakdown
            st.markdown("### Research Topic Breakdown: Pre vs Post COVID")
            with st.spinner("Fetching topic breakdown..."):
                df_topics = fetch_topic_breakdown()

            if not df_topics.empty:
                fig_topics = go.Figure()
                fig_topics.add_trace(go.Bar(
                    name="Pre-COVID (2015-2019)",
                    x=df_topics["topic"],
                    y=df_topics["Pre-COVID (2015-2019)"],
                    marker_color=COLOR_PRE,
                    text=df_topics["Pre-COVID (2015-2019)"],
                    textposition="outside",
                ))
                fig_topics.add_trace(go.Bar(
                    name="Post-COVID (2020-2024)",
                    x=df_topics["topic"],
                    y=df_topics["Post-COVID (2020-2024)"],
                    marker_color=COLOR_POST,
                    text=df_topics["Post-COVID (2020-2024)"],
                    textposition="outside",
                ))
                fig_topics.update_layout(
                    barmode="group",
                    template="plotly_white",
                    height=420,
                    yaxis_title="Number of Publications",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
                )
                st.plotly_chart(fig_topics, use_container_width=True)

                # Change table
                st.markdown("#### Publication Volume Change by Topic")
                df_display = df_topics.copy()
                df_display["change_pct"] = df_display["change_pct"].apply(lambda x: f"{x:+.1f}%")
                df_display.columns = ["Topic", "Pre-COVID", "Post-COVID", "Change (%)"]
                st.dataframe(df_display, use_container_width=True, hide_index=True)

            # COVID-specific research trend
            st.markdown("### COVID-19 & Hypertension Research Volume")
            with st.spinner("Fetching COVID-hypertension publication data..."):
                df_covid_pub = fetch_covid_hypertension_counts()

            if df_covid_pub["count"].sum() > 0:
                fig_covid = px.line(
                    df_covid_pub, x="year", y="count",
                    markers=True,
                    labels={"count": "Publications", "year": "Year"},
                    template="plotly_white",
                    height=350,
                )
                fig_covid.update_traces(
                    line_color="#805AD5", line_width=3,
                    marker_size=10,
                    text=df_covid_pub["count"],
                    textposition="top center",
                )
                st.plotly_chart(fig_covid, use_container_width=True)
                st.caption("PubMed query: COVID-19/SARS-CoV-2 AND hypertension/blood pressure")
        else:
            st.warning("Could not fetch PubMed data. Please check your internet connection.")
    else:
        st.info("Enable 'Fetch Live PubMed Data' in the sidebar to see publication trends.")

# =============================================================================
# TAB 3: REGIONAL ANALYSIS
# =============================================================================
with tab3:
    st.markdown("### Regional Hypertension Prevalence: Pre-COVID vs Post-COVID")
    st.markdown(
        "> Age-standardized prevalence (%) among adults 30–79 years by WHO/GBD region.  \n"
        "> Sources: [NCD-RisC 2021](https://doi.org/10.1016/S0140-6736(21)01330-1), "
        "[WHO 2023](https://www.who.int/publications/i/item/9789240081062), regional epidemiological studies."
    )
    st.info(
        "ℹ️ **Reading this chart:** Each bar shows the **% of adults with hypertension** in that region. "
        "Higher bar = more people have hypertension. Values are age-standardized for fair comparison "
        "(adjusted so that differences in population age don't skew the results)."
    )

    df_regional = get_regional_prevalence_df()

    # Grouped bar chart
    fig_reg = go.Figure()

    for period, color in [("Pre-COVID (2015-2019)", COLOR_PRE), ("Post-COVID (2020-2024)", COLOR_POST)]:
        mask = df_regional["period"] == period
        fig_reg.add_trace(go.Bar(
            x=df_regional.loc[mask, "region"],
            y=df_regional.loc[mask, "prevalence_pct"],
            name=period,
            marker_color=color,
            text=df_regional.loc[mask, "prevalence_pct"].apply(lambda x: f"{x:.1f}%"),
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Prevalence: %{y:.1f}%<extra></extra>",
        ))

    fig_reg.update_layout(
        barmode="group",
        template="plotly_white",
        height=500,
        yaxis_title="Proportion of Adults with Hypertension — Age-Standardized (%)",
        xaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        yaxis=dict(range=[0, 45]),
        xaxis_tickangle=-25,
        margin=dict(b=120),
        bargap=0.25,
    )
    st.plotly_chart(fig_reg, use_container_width=True)

    # Regional change analysis
    st.markdown("### Prevalence Change by Region")

    regions = df_regional["region"].unique()
    change_data = []
    for region in regions:
        pre_val = df_regional[(df_regional["region"] == region) &
                              (df_regional["period"] == "Pre-COVID (2015-2019)")]["prevalence_pct"].values[0]
        post_val = df_regional[(df_regional["region"] == region) &
                               (df_regional["period"] == "Post-COVID (2020-2024)")]["prevalence_pct"].values[0]
        change_data.append({
            "Region": region,
            "Pre-COVID (%)": pre_val,
            "Post-COVID (%)": post_val,
            "Absolute Change (pp)": round(post_val - pre_val, 1),
            "Relative Change (%)": round((post_val - pre_val) / pre_val * 100, 1),
        })

    df_change = pd.DataFrame(change_data).sort_values("Absolute Change (pp)", ascending=False)

    fig_change = px.bar(
        df_change, x="Region", y="Absolute Change (pp)",
        color="Absolute Change (pp)",
        color_continuous_scale="RdYlBu_r",
        template="plotly_white",
        height=400,
        text="Absolute Change (pp)",
    )
    fig_change.update_traces(texttemplate="+%{text:.1f}pp", textposition="outside")
    fig_change.update_layout(
        xaxis_tickangle=-25,
        yaxis_title="Change in Prevalence (percentage points)",
        coloraxis_showscale=False,
        margin=dict(b=120),
    )
    st.plotly_chart(fig_change, use_container_width=True)

    with st.expander("📄 Regional Data Table with Sources"):
        st.dataframe(df_regional, use_container_width=True, hide_index=True)

# =============================================================================
# TAB 4: BP CONTROL
# =============================================================================
with tab4:
    st.markdown("### Blood Pressure Control Cascade: Pre vs Post COVID-19")
    st.markdown(
        "> The hypertension control cascade shows the proportion of hypertensive adults who are "
        "aware, treated, and controlled.  \n"
        "> Sources: [NCD-RisC 2021](https://doi.org/10.1016/S0140-6736(21)01330-1), "
        "[Mills et al. 2020](https://doi.org/10.1038/s41581-019-0244-2), "
        "[Gotanda et al. 2022](https://doi.org/10.1001/jamanetworkopen.2022.4587), "
        "[WHO 2023](https://www.who.int/publications/i/item/9789240081062)"
    )

    st.info(
        "ℹ️ **How to read this chart — Plain Language Guide:**\n\n"
        "Imagine **100 adults** are tested. About **32 have hypertension** (high blood pressure). "
        "Now, this chart shows what happens to those 32 people:\n\n"
        "- **Awareness** = How many of those 32 people **know** they are sick? "
        "(Have they been told by a doctor?)\n"
        "- **Treatment** = How many are **taking blood pressure medication**?\n"
        "- **Control** = How many are taking medication **AND** their blood pressure is successfully "
        "brought down to safe levels?\n"
        "- **Uncontrolled** = How many are taking medication but their blood pressure is **still too high**?\n\n"
        "A higher bar is better for Awareness, Treatment, and Control. "
        "A **lower** bar is better for Uncontrolled."
    )

    df_control = get_bp_control_df()

    fig_control = go.Figure()
    for period, color in [("Pre-COVID", COLOR_PRE), ("Post-COVID", COLOR_POST)]:
        mask = df_control["period"] == period
        fig_control.add_trace(go.Bar(
            x=df_control.loc[mask, "metric"],
            y=df_control.loc[mask, "value"],
            name=period,
            marker_color=color,
            text=df_control.loc[mask, "value"].apply(lambda x: f"{x:.1f}%"),
            textposition="outside",
        ))

    fig_control.update_layout(
        barmode="group",
        template="plotly_white",
        height=450,
        yaxis_title="Percentage (%)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        yaxis=dict(range=[0, 55]),
    )
    st.plotly_chart(fig_control, use_container_width=True)

    # SBP change during pandemic
    st.markdown("### Mean Systolic Blood Pressure Change During Pandemic (US Adults)")
    st.markdown(
        f"> Source: {SBP_CHANGES['source']}"
    )

    df_sbp = get_sbp_changes_df()
    fig_sbp = px.bar(
        df_sbp, x="period", y="mean_sbp_change_mmHg",
        color="mean_sbp_change_mmHg",
        color_continuous_scale="YlOrRd",
        labels={"mean_sbp_change_mmHg": "Mean SBP Change (mmHg)", "period": ""},
        template="plotly_white",
        height=400,
        text="mean_sbp_change_mmHg",
    )
    fig_sbp.update_traces(texttemplate="+%{text:.2f} mmHg", textposition="outside")
    fig_sbp.update_layout(
        yaxis_title="Mean Change in SBP (mmHg)",
        coloraxis_showscale=False,
        yaxis=dict(range=[-0.5, 3.5]),
    )
    st.plotly_chart(fig_sbp, use_container_width=True)

    col_bp1, col_bp2 = st.columns(2)
    with col_bp1:
        st.markdown(
            "#### ⚠️ Key Findings\n"
            "- Blood pressure **control rates deteriorated** significantly during the pandemic\n"
            "- **Uncontrolled hypertension** rose from 17.6% to 24.5% (+39.2%)\n"
            "- Awareness and treatment rates both declined\n"
            "- SBP increased by up to **2.50 mmHg** in late 2020"
        )
    with col_bp2:
        st.markdown(
            "#### 📊 Clinical Significance\n"
            "- A 2 mmHg population-wide SBP increase translates to:\n"
            "  - **~7% increased stroke mortality**\n"
            "  - **~5% increased coronary heart disease mortality**\n"
            "- Source: [Lewington et al. 2002, *The Lancet*](https://doi.org/10.1016/S0140-6736(02)54837-1)\n"
            "- Even small BP increases at population level have major public health impact"
        )

    st.info(
        "ℹ️ **What does 'SBP change +2.50 mmHg' mean in plain language?**\n\n"
        "SBP = Systolic Blood Pressure = the **top number** when you measure blood pressure (e.g., **120**/80).\n\n"
        "A +2.50 mmHg change means the **average blood pressure of the entire population** rose by 2.50 units. "
        "That sounds small for one person, but across **billions of people**, even a tiny shift has huge consequences:\n\n"
        "- **~7% more deaths from stroke** (brain blood vessel burst/blockage)\n"
        "- **~5% more deaths from heart attacks**\n\n"
        "Think of it like this: if the average speed on a highway goes up by just 2 km/h, "
        "the number of fatal crashes increases significantly across millions of drivers."
    )

# =============================================================================
# TAB 5: CONTRIBUTING FACTORS
# =============================================================================
with tab5:
    st.markdown("### Contributing Factors to Hypertension Prevalence")
    st.markdown(
        "> A comprehensive comparison of risk factors and their documented impact "
        "on hypertension prevalence before and after the COVID-19 pandemic."
    )

    col_pre, col_post = st.columns(2)

    with col_pre:
        st.markdown(f'### 🔵 Pre-COVID Factors (2015–2019)')
        for factor in CONTRIBUTING_FACTORS_PRE_COVID:
            impact_color = "#e53e3e" if factor["impact"] == "High" else "#ed8936"
            st.markdown(f"""
<div style="background-color:#ebf4ff; border-left:4px solid {impact_color};
     padding:12px; border-radius:0 8px 8px 0; margin-bottom:12px;">
<strong>{factor['factor']}</strong>
<span style="float:right; color:{impact_color}; font-weight:bold;">Impact: {factor['impact']}</span><br>
<span style="font-size:0.9rem;">{factor['description']}</span><br>
<span style="font-size:0.8rem; color:#718096;">📚 {factor['evidence']}</span><br>
<span style="font-size:0.8rem; color:#4a5568;">Trend: {factor['trend']}</span>
</div>
""", unsafe_allow_html=True)

    with col_post:
        st.markdown(f'### 🔴 Post-COVID Factors (2020–2024)')
        for factor in CONTRIBUTING_FACTORS_POST_COVID:
            if "Positive" in factor["impact"]:
                impact_color = "#38a169"
            elif "Very High" in factor["impact"]:
                impact_color = "#c53030"
            elif "High" in factor["impact"]:
                impact_color = "#e53e3e"
            else:
                impact_color = "#ed8936"

            bg_color = "#fff5f5" if "Positive" not in factor["impact"] else "#f0fff4"

            st.markdown(f"""
<div style="background-color:{bg_color}; border-left:4px solid {impact_color};
     padding:12px; border-radius:0 8px 8px 0; margin-bottom:12px;">
<strong>{factor['factor']}</strong>
<span style="float:right; color:{impact_color}; font-weight:bold;">Impact: {factor['impact']}</span><br>
<span style="font-size:0.9rem;">{factor['description']}</span><br>
<span style="font-size:0.8rem; color:#718096;">📚 {factor['evidence']}</span><br>
<span style="font-size:0.8rem; color:#4a5568;">Trend: {factor['trend']}</span>
</div>
""", unsafe_allow_html=True)

    # Physical Activity Deep Dive
    st.markdown("---")
    st.markdown("### 🏃 Physical Activity During COVID-19: A Nuanced View")

    col_act1, col_act2 = st.columns(2)

    with col_act1:
        st.markdown("""
#### Evidence for DECREASED Physical Activity
| Study | Finding |
|-------|---------|
| Tison et al. 2020, *Ann Intern Med* | Daily step count ↓ 27.3% within 30 days of pandemic declaration (187 countries, wearable data) |
| Ammar et al. 2020, *Nutrients* | Weekly PA volume ↓ 33.5% during confinement (N=1,047, international survey) |
| Stockwell et al. 2021, *BMJ Open Sport Exerc Med* | Systematic review: majority of studies show PA decrease during lockdowns |
| Fitbit data (2020) | Average active minutes ↓ 12% globally in March-April 2020 |
        """)

    with col_act2:
        st.markdown("""
#### Evidence for INCREASED Exercise in Subgroups
| Study | Finding |
|-------|---------|
| Brand et al. 2020, *Front Psychol* | 15-20% of respondents increased exercise frequency, especially those with prior exercise habits |
| Wilke et al. 2021, *BMJ Open Sport Exerc Med* | Remote workers with flexible schedules showed increased structured exercise in some demographics |
| Ding et al. 2020, *Br J Sports Med* | Some populations leveraged home-based exercise programs effectively |
| Castañeda-Babarro et al. 2020 | Higher education & younger adults more likely to maintain/increase PA |
        """)

    st.markdown("""
> **Scientific Consensus:** While a **subset of the population** (particularly remote workers with
> prior exercise habits and flexible schedules) increased their structured exercise during the pandemic,
> the **population-level evidence overwhelmingly shows a net decrease** in physical activity.
> This is an important nuance: individual experiences may differ significantly from the population trend.
>
> *The net effect on hypertension prevalence was negative (contributing to increased prevalence),
> but the heterogeneity of responses highlights the importance of personalized public health interventions.*
    """)

# =============================================================================
# TAB 6: EVIDENCE & REFERENCES
# =============================================================================
with tab6:
    st.markdown("### 📋 Key Evidence Base")
    st.markdown(
        "> All data in this dashboard is sourced from peer-reviewed publications and official reports. "
        "Below is the complete reference list with key findings and DOIs."
    )

    df_studies = get_key_studies_df()

    # Filter
    period_filter = st.selectbox(
        "Filter by period:",
        ["All", "Pre-COVID", "Post-COVID", "Both"],
        index=0,
    )

    if period_filter != "All":
        df_filtered = df_studies[df_studies["period"] == period_filter]
    else:
        df_filtered = df_studies

    for _, study in df_filtered.iterrows():
        period_badge = {
            "Pre-COVID": "🔵",
            "Post-COVID": "🔴",
            "Both": "🟣",
        }.get(study["period"], "⚪")

        if study["doi"].startswith("10."):
            doi_url = f"https://doi.org/{study['doi']}"
            title_html = f'<a href="{doi_url}" target="_blank" style="color:#1a365d; text-decoration:none;"><em>{study["title"]}</em></a>'
            doi_html = f'<a href="{doi_url}" target="_blank" style="color:#3182ce; text-decoration:underline;">DOI: {study["doi"]}</a>'
        else:
            title_html = f'<em>{study["title"]}</em>'
            doi_html = study["doi"]

        st.markdown(f"""
<div style="background-color:#f8f9fa; border:1px solid #e2e8f0;
     padding:15px; border-radius:8px; margin-bottom:12px;">
<strong>{period_badge} {study['authors']} ({study['year']})</strong><br>
{title_html}<br>
<span style="color:#4a5568;">{study['journal']}, {study['volume']}</span><br>
<span style="font-size:0.85rem; color:#2d3748;"><strong>Key Finding:</strong> {study['key_finding']}</span><br>
<span style="font-size:0.8rem;">{doi_html}</span>
</div>
""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(
        "### Methodology Notes\n\n"
        "1. **Hypertension Definition:** SBP ≥140 mmHg and/or DBP ≥90 mmHg and/or "
        "currently taking antihypertensive medication (WHO/ISH standard).\n\n"
        "2. **Age Standardization:** All prevalence figures are age-standardized to the "
        "WHO World Standard Population for comparability across regions and time periods.\n\n"
        "3. **Pre-COVID Period:** January 2015 – December 2019 (5 years).\n\n"
        "4. **Post-COVID Period:** January 2020 – December 2024 (5 years).\n\n"
        "5. **PubMed Data:** Fetched in real-time from NCBI E-utilities API using standardized "
        "MeSH term queries. Publication counts reflect indexed articles as of the query date.\n\n"
        "6. **Limitations:** Post-2019 global prevalence estimates carry higher uncertainty "
        "due to disrupted surveillance systems during the pandemic. Regional estimates may "
        "be based on limited post-pandemic population surveys. Projections for 2023-2024 "
        "are based on trend extrapolation from available data.\n\n"
        "7. **Physical Activity Data:** The relationship between COVID-19 and physical activity "
        "is heterogeneous. Dashboard presents evidence for both overall population decrease "
        "and subgroup increases to provide a balanced scientific perspective."
    )

# =============================================================================
# FOOTER
# =============================================================================
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#a0aec0; font-size:0.85rem;'>"
    "Hypertension Prevalence Dashboard | Built with Streamlit & Plotly | "
    "Data from PubMed, WHO, NCD-RisC & Peer-Reviewed Literature<br>"
    "⚠️ This dashboard is for educational and research purposes only. "
    "Consult healthcare professionals for medical decisions."
    "</div>",
    unsafe_allow_html=True,
)
