from __future__ import annotations

import pandas as pd
import streamlit as st

from src.data_generation import DISCLAIMER
from src.llm_briefs import generate_ai_brief_with_metadata
from src.pipeline import run_pipeline

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Food Fraud Vulnerability Radar",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
        }

        .stApp {
            background-color: #f8fafc;
        }

        /* Sidebar dark panel */
        [data-testid="stSidebar"] {
            background-color: #0f172a !important;
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #f8fafc !important;
        }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] .stMarkdown {
            color: #cbd5e1 !important;
        }
        [data-testid="stSidebar"] .stSlider > div > div > div {
            color: #94a3b8 !important;
        }

        /* Buttons */
        .stButton > button {
            background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.65rem 1.25rem !important;
            font-weight: 600 !important;
            letter-spacing: 0.02em !important;
            transition: all 0.2s ease !important;
            width: 100% !important;
        }
        .stButton > button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 6px 16px rgba(245, 158, 11, 0.35) !important;
        }
        .stButton > button:active {
            transform: translateY(0) !important;
        }

        /* Metric cards */
        [data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 1.1rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            border-left: 5px solid #f59e0b;
            transition: transform 0.2s ease;
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
        }
        [data-testid="stMetric"] label {
            color: #64748b !important;
            font-size: 0.7rem !important;
            text-transform: uppercase !important;
            letter-spacing: 0.08em !important;
            font-weight: 600 !important;
        }
        [data-testid="stMetric"] > div:last-child {
            color: #0f172a !important;
            font-size: 1.6rem !important;
            font-weight: 700 !important;
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
            background-color: transparent;
            border-bottom: 2px solid #e2e8f0;
            padding-bottom: 0;
        }
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            padding: 0 22px;
            background-color: transparent;
            border-radius: 10px 10px 0 0;
            color: #64748b;
            font-weight: 500;
            font-size: 0.9rem;
            border: none;
            border-bottom: 3px solid transparent;
            letter-spacing: -0.01em;
        }
        .stTabs [aria-selected="true"] {
            color: #0f172a !important;
            font-weight: 600 !important;
            border-bottom: 3px solid #f59e0b !important;
            background-color: rgba(245, 158, 11, 0.06) !important;
        }

        /* Dataframes */
        .stDataFrame {
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            overflow: hidden;
        }
        .stDataFrame thead tr th {
            background-color: #f1f5f9 !important;
            color: #334155 !important;
            font-weight: 600 !important;
            font-size: 0.78rem !important;
            text-transform: uppercase !important;
            letter-spacing: 0.04em !important;
        }
        .stDataFrame tbody tr:nth-child(even) td {
            background-color: #fafafa !important;
        }

        /* Containers */
        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 14px;
            border-color: #e2e8f0 !important;
            background-color: #ffffff;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
        }

        /* Headers */
        h1 {
            color: #0f172a !important;
            font-weight: 800 !important;
            letter-spacing: -0.03em !important;
            line-height: 1.15 !important;
        }
        h2, h3 {
            color: #1e293b !important;
            font-weight: 600 !important;
            letter-spacing: -0.01em !important;
        }

        /* Alerts / info boxes */
        .stAlert {
            border-radius: 12px !important;
            border: 1px solid #e2e8f0 !important;
            background-color: #ffffff !important;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03) !important;
        }
        .stAlert [data-testid="stMarkdownContainer"] {
            color: #334155 !important;
        }

        /* Caption */
        .stCaption {
            color: #94a3b8 !important;
            font-size: 0.8rem !important;
        }

        /* Divider */
        hr {
            border-color: #e2e8f0 !important;
            margin: 1.2rem 0 !important;
        }

        /* Selectbox / multiselect chips */
        .stMultiSelect span[data-baseweb="tag"] {
            background-color: #f1f5f9 !important;
            color: #334155 !important;
            border-radius: 6px !important;
        }

        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #f1f5f9;
        }
        ::-webkit-scrollbar-thumb {
            background: #cbd5e1;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #94a3b8;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Helpers ───────────────────────────────────────────────────────────────────


def _style_confidence(val: str) -> str:
    if val == "High":
        return "background-color: #d1fae5; color: #065f46; font-weight: 600; border-radius: 6px; padding: 2px 8px;"
    if val == "Medium":
        return "background-color: #fef3c7; color: #92400e; font-weight: 600; border-radius: 6px; padding: 2px 8px;"
    return "background-color: #fee2e2; color: #991b1b; font-weight: 600; border-radius: 6px; padding: 2px 8px;"


def _style_causal_role(val: str) -> str:
    if val == "cause":
        return "background-color: #fee2e2; color: #991b1b; font-weight: 600; border-radius: 6px; padding: 2px 8px;"
    if val == "effect":
        return "background-color: #dbeafe; color: #1e40af; font-weight: 600; border-radius: 6px; padding: 2px 8px;"
    return "background-color: #f1f5f9; color: #475569; font-weight: 600; border-radius: 6px; padding: 2px 8px;"


def _style_topsis_table(df: pd.DataFrame, column: str = "Confidence") -> pd.DataFrame:
    """Return a styled TOPSIS dataframe for Streamlit."""
    styled = df.style.applymap(_style_confidence, subset=[column])
    return styled


def _style_dematel_table(df: pd.DataFrame, column: str = "Role") -> pd.DataFrame:
    """Return a styled DEMATEL dataframe for Streamlit."""
    styled = df.style.applymap(_style_causal_role, subset=[column])
    return styled


# ── Cached pipeline ───────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def cached_pipeline(
    seed: int,
    suppliers: int,
    ingredients: int,
    lots: int,
    volatility: float,
    documentation_quality: float,
    testing_coverage: float,
) -> dict:
    return run_pipeline(
        seed=seed,
        number_of_suppliers=suppliers,
        number_of_ingredients=ingredients,
        number_of_lots=lots,
        market_volatility_level=volatility,
        documentation_quality_level=documentation_quality,
        testing_coverage_level=testing_coverage,
        generate_briefs=False,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
        <div style="margin-bottom: 1.5rem;">
            <h2 style="color: #f8fafc; margin-bottom: 0.2rem;">🛡️ Vulnerability Radar</h2>
            <p style="color: #94a3b8; font-size: 0.85rem; margin: 0;">
                DEMATEL–TOPSIS decision-support demo
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""<p style="color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600; margin-bottom: 0.5rem;">Scenario Dimensions</p>""", unsafe_allow_html=True)
    number_of_suppliers = st.number_input("Suppliers", min_value=3, max_value=15, value=12, step=1, label_visibility="collapsed")
    number_of_ingredients = st.number_input("Ingredients", min_value=3, max_value=10, value=8, step=1, label_visibility="collapsed")
    number_of_lots = st.number_input("Lots", min_value=30, max_value=800, value=240, step=10, label_visibility="collapsed")

    st.divider()

    st.markdown("""<p style="color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600; margin-bottom: 0.5rem;">Risk Parameters</p>""", unsafe_allow_html=True)
    market_volatility_level = st.slider("Market volatility", 0.0, 1.0, 0.45, 0.05, label_visibility="collapsed")
    documentation_quality_level = st.slider("Documentation quality", 0.0, 1.0, 0.78, 0.05, label_visibility="collapsed")
    testing_coverage_level = st.slider("Testing coverage", 0.0, 1.0, 0.65, 0.05, label_visibility="collapsed")

    st.divider()

    st.markdown("""<p style="color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600; margin-bottom: 0.5rem;">Reproducibility</p>""", unsafe_allow_html=True)
    random_seed = st.number_input("Random seed", min_value=1, max_value=9999, value=42, step=1, label_visibility="collapsed")

    selected_settings = {
        "seed": int(random_seed),
        "suppliers": int(number_of_suppliers),
        "ingredients": int(number_of_ingredients),
        "lots": int(number_of_lots),
        "volatility": float(market_volatility_level),
        "documentation_quality": float(documentation_quality_level),
        "testing_coverage": float(testing_coverage_level),
    }

    if "scenario_settings" not in st.session_state:
        st.session_state["scenario_settings"] = selected_settings

    if st.button("🚀 Generate synthetic scenario", use_container_width=True):
        st.session_state["scenario_settings"] = selected_settings
        st.toast("Scenario generated successfully", icon="✅")

    st.divider()
    st.caption(f"**Disclaimer:** {DISCLAIMER}")

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN CONTENT
# ═══════════════════════════════════════════════════════════════════════════════
active_settings = st.session_state["scenario_settings"]
result = cached_pipeline(**active_settings)

cards_by_pair = {card["supplier_ingredient_id"]: card for card in result["vulnerability_cards"]}
topsis = result["topsis_results"].copy()
for index in range(3):
    topsis[f"top_driver_{index + 1}"] = topsis["supplier_ingredient_id"].map(
        lambda pair_id: cards_by_pair[pair_id]["top_vulnerability_drivers"][index]["criterion"]
    )

# ── Hero header ───────────────────────────────────────────────────────────────
hero = st.container()
with hero:
    st.markdown("""
        <div style="margin-bottom: 0.5rem;">
            <h1 style="font-size: 2.2rem;">🛡️ Synthetic Food Fraud Vulnerability Radar</h1>
            <p style="color: #64748b; font-size: 1.05rem; margin-top: 0.3rem; line-height: 1.5;">
                Evaluate supplier × ingredient vulnerability with <strong>DEMATEL–TOPSIS</strong> multi-criteria analysis.<br>
                <span style="font-size: 0.9rem;">Causal mapping · Priority ranking · AI-generated briefs</span>
            </p>
        </div>
    """, unsafe_allow_html=True)

    summary_cols = st.columns(4)
    summary_cols[0].metric("Suppliers", len(result["raw_data"]["suppliers"]))
    summary_cols[1].metric("Ingredients", len(result["raw_data"]["ingredients"]))
    summary_cols[2].metric("Pairs", len(result["raw_data"]["supplier_ingredients"]))
    summary_cols[3].metric("Lots", len(result["raw_data"]["purchase_lots"]))

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tabs = st.tabs([
    "📊 Synthetic Scenario",
    "🕸️ DEMATEL Cause Map",
    "🏆 TOPSIS Ranking",
    "🎴 Vulnerability Card",
    "📖 Methodology",
])

# ── Tab 0: Synthetic Scenario ─────────────────────────────────────────────────
with tabs[0]:
    st.subheader("Synthetic Scenario")
    st.info(
        "All suppliers, products, regions, lots, audits, tests and prices are fictional. "
        "The naming theme is Sailor Moon / magical girl for demo clarity.",
        icon="ℹ️",
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""<p style="color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 600; margin-bottom: 0.4rem;">Suppliers</p>""", unsafe_allow_html=True)
        st.dataframe(
            result["raw_data"]["suppliers"],
            use_container_width=True,
            hide_index=True,
            column_config={
                "supplier_id": st.column_config.TextColumn("ID", width="small"),
                "supplier_name": st.column_config.TextColumn("Name"),
                "country_region": st.column_config.TextColumn("Region"),
                "supplier_tier": st.column_config.TextColumn("Tier"),
                "years_active": st.column_config.NumberColumn("Years", width="small"),
                "audit_score": st.column_config.NumberColumn("Audit", width="small"),
                "certification_status": st.column_config.TextColumn("Certification"),
                "traceability_maturity": st.column_config.TextColumn("Traceability"),
            },
        )
    with c2:
        st.markdown("""<p style="color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 600; margin-bottom: 0.4rem;">Ingredients</p>""", unsafe_allow_html=True)
        st.dataframe(
            result["raw_data"]["ingredients"].drop(columns=["base_market_price"]),
            use_container_width=True,
            hide_index=True,
            column_config={
                "ingredient_id": st.column_config.TextColumn("ID", width="small"),
                "ingredient_name": st.column_config.TextColumn("Name"),
                "commodity_group": st.column_config.TextColumn("Group"),
                "economic_value_index": st.column_config.NumberColumn("Value Idx", format="%.2f"),
                "substitution_difficulty": st.column_config.NumberColumn("Subst. Diff.", format="%.2f"),
                "adulteration_attractiveness": st.column_config.NumberColumn("Adulteration", format="%.2f"),
                "testing_complexity": st.column_config.NumberColumn("Test Compl.", format="%.2f"),
            },
        )

# ── Tab 1: DEMATEL ────────────────────────────────────────────────────────────
with tabs[1]:
    st.subheader("DEMATEL Cause Map")
    st.caption("Prominence (D+R) vs. Relation (D−R).  Causal drivers sit above the axis; effects below.")

    dematel = result["dematel_results"].copy()
    dematel_display = dematel[["criterion_code", "criterion_name", "D_plus_R", "D_minus_R", "causal_role", "weight"]].copy()
    dematel_display.columns = ["Code", "Criterion", "Prominence (D+R)", "Relation (D−R)", "Role", "Weight"]

    col_table, col_chart = st.columns([3, 2])
    with col_table:
        st.dataframe(
            _style_dematel_table(dematel_display),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Code": st.column_config.TextColumn("Code", width="small"),
                "Criterion": st.column_config.TextColumn("Criterion"),
                "Prominence (D+R)": st.column_config.NumberColumn("Prominence", format="%.3f"),
                "Relation (D−R)": st.column_config.NumberColumn("Relation", format="%.3f"),
                "Role": st.column_config.TextColumn("Role", width="small"),
                "Weight": st.column_config.NumberColumn("Weight", format="%.3f"),
            },
        )
    with col_chart:
        chart_df = dematel.rename(columns={"D_plus_R": "Prominence (D+R)", "D_minus_R": "Relation (D−R)"})
        st.scatter_chart(
            chart_df,
            x="Prominence (D+R)",
            y="Relation (D−R)",
            color="causal_role",
            size="weight",
        )

# ── Tab 2: TOPSIS ─────────────────────────────────────────────────────────────
with tabs[2]:
    st.subheader("TOPSIS Ranking")
    st.caption("Higher vulnerability index = closer to the synthetic high-risk ideal.  Not evidence of fraud.")

    with st.container(border=True):
        filter_cols = st.columns(4)
        ingredient_filter = filter_cols[0].multiselect("Ingredient", sorted(topsis["ingredient_name"].unique()))
        commodity_filter = filter_cols[1].multiselect("Commodity group", sorted(topsis["commodity_group"].unique()))
        tier_filter = filter_cols[2].multiselect("Supplier tier", sorted(topsis["supplier_tier"].unique()))
        confidence_filter = filter_cols[3].multiselect("Confidence level", sorted(topsis["confidence_level"].unique()))

    filtered = topsis.copy()
    if ingredient_filter:
        filtered = filtered[filtered["ingredient_name"].isin(ingredient_filter)]
    if commodity_filter:
        filtered = filtered[filtered["commodity_group"].isin(commodity_filter)]
    if tier_filter:
        filtered = filtered[filtered["supplier_tier"].isin(tier_filter)]
    if confidence_filter:
        filtered = filtered[filtered["confidence_level"].isin(confidence_filter)]

    display_df = filtered[
        [
            "rank",
            "supplier_name",
            "ingredient_name",
            "commodity_group",
            "supplier_tier",
            "food_fraud_vulnerability_index",
            "confidence_level",
            "top_driver_1",
            "top_driver_2",
            "top_driver_3",
        ]
    ].copy()
    display_df.columns = [
        "Rank", "Supplier", "Ingredient", "Group", "Tier",
        "Vulnerability Index", "Confidence", "Driver 1", "Driver 2", "Driver 3",
    ]

    st.dataframe(
        _style_topsis_table(display_df),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", width="small"),
            "Supplier": st.column_config.TextColumn("Supplier"),
            "Ingredient": st.column_config.TextColumn("Ingredient"),
            "Group": st.column_config.TextColumn("Group", width="small"),
            "Tier": st.column_config.TextColumn("Tier", width="small"),
            "Vulnerability Index": st.column_config.NumberColumn("Vulnerability Index", format="%.3f"),
            "Confidence": st.column_config.TextColumn("Confidence", width="small"),
            "Driver 1": st.column_config.TextColumn("Driver 1", width="medium"),
            "Driver 2": st.column_config.TextColumn("Driver 2", width="medium"),
            "Driver 3": st.column_config.TextColumn("Driver 3", width="medium"),
        },
    )

# ── Tab 3: Vulnerability Card ─────────────────────────────────────────────────
with tabs[3]:
    st.subheader("Vulnerability Card")

    selected_pair = st.selectbox(
        "Select a supplier–ingredient pair",
        topsis["supplier_ingredient_id"].tolist(),
        format_func=lambda pair_id: f"#{cards_by_pair[pair_id]['ranking_position']} · {cards_by_pair[pair_id]['supplier_name']} / {cards_by_pair[pair_id]['ingredient_name']}",
    )
    card = cards_by_pair[selected_pair]

    # Top metrics
    m1, m2, m3 = st.columns(3)
    m1.metric("Ranking position", f"#{card['ranking_position']}")
    m2.metric("TOPSIS score", f"{card['food_fraud_vulnerability_index']:.3f}")
    m3.metric("Confidence", card["confidence_level"])

    st.divider()

    # Causal interpretation
    st.markdown("""<p style="color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 600; margin-bottom: 0.4rem;">DEMATEL Causal Interpretation</p>""", unsafe_allow_html=True)
    st.info(card["dematel_causal_interpretation"], icon="🕸️")

    # Drivers + Criteria tables
    driver_col, criteria_col = st.columns(2)
    with driver_col:
        st.markdown("""<p style="color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 600; margin-bottom: 0.4rem;">Top Vulnerability Drivers</p>""", unsafe_allow_html=True)
        drivers_df = pd.DataFrame(card["top_vulnerability_drivers"])
        drivers_df = drivers_df[["criterion_code", "criterion", "score", "weight", "dematel_role", "driver_contribution"]]
        drivers_df.columns = ["Code", "Criterion", "Score", "Weight", "Role", "Contribution"]
        st.dataframe(
            _style_dematel_table(drivers_df),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Code": st.column_config.TextColumn("Code", width="small"),
                "Criterion": st.column_config.TextColumn("Criterion"),
                "Score": st.column_config.NumberColumn("Score", format="%.2f"),
                "Weight": st.column_config.NumberColumn("Weight", format="%.3f"),
                "Role": st.column_config.TextColumn("Role", width="small"),
                "Contribution": st.column_config.NumberColumn("Contribution", format="%.3f"),
            },
        )

    with criteria_col:
        st.markdown("""<p style="color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 600; margin-bottom: 0.4rem;">All Criteria Scores</p>""", unsafe_allow_html=True)
        criteria_df = pd.DataFrame(
            [
                {"Criterion": values["criterion_name"], "Score": values["score"], "Weight": values["weight"], "Role": values["dematel_role"]}
                for values in card["criteria_scores"].values()
            ]
        )
        st.dataframe(
            _style_dematel_table(criteria_df),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Criterion": st.column_config.TextColumn("Criterion"),
                "Score": st.column_config.NumberColumn("Score", format="%.2f"),
                "Weight": st.column_config.NumberColumn("Weight", format="%.3f"),
                "Role": st.column_config.TextColumn("Role", width="small"),
            },
        )

    # Recommended actions
    st.markdown("""<p style="color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 600; margin-bottom: 0.4rem;">Recommended Verification Actions</p>""", unsafe_allow_html=True)
    for action in card["recommended_verification_actions"]:
        st.markdown(f"""
            <div style="background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 0.7rem 1rem; margin-bottom: 0.5rem; display: flex; align-items: center; gap: 0.6rem; box-shadow: 0 1px 2px rgba(15,23,42,0.03);">
                <span style="color: #f59e0b; font-size: 1.1rem;">▸</span>
                <span style="color: #334155; font-size: 0.95rem;">{action}</span>
            </div>
        """, unsafe_allow_html=True)

    # AI Brief
    st.divider()
    st.markdown("""<p style="color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 600; margin-bottom: 0.4rem;">AI-Generated Executive Brief</p>""", unsafe_allow_html=True)
    if st.button("✨ Generate AI brief for selected card", use_container_width=False):
        with st.spinner("Drafting brief …"):
            brief_result = generate_ai_brief_with_metadata(card)
        status = "fallback" if brief_result.used_fallback else "LLM"
        st.caption(f"Brief source: **{status}** · provider={brief_result.provider} · model={brief_result.model}")
        if brief_result.used_fallback and brief_result.error:
            st.warning(f"LLM call failed; showing controlled fallback. Error: {brief_result.error}")
        st.markdown(brief_result.text)
    else:
        st.markdown("""
            <div style="background-color: #f1f5f9; border: 1px dashed #cbd5e1; border-radius: 10px; padding: 1rem; color: #64748b; text-align: center; font-size: 0.9rem;">
                Click the button above to generate an AI executive brief for this pair.
            </div>
        """, unsafe_allow_html=True)

    st.caption(card["disclaimer"])

# ── Tab 4: Methodology ────────────────────────────────────────────────────────
with tabs[4]:
    st.subheader("Methodology & Limitations")

    with st.container(border=True):
        st.markdown("""
            <div style="padding: 0.5rem 0;">
                <h4 style="color: #0f172a; margin-bottom: 0.8rem;">What this system does</h4>
                <ul style="color: #334155; line-height: 1.7; padding-left: 1.2rem;">
                    <li><strong>DEMATEL</strong> uncovers causal relationships among vulnerability criteria—distinguishing root causes from observed effects.</li>
                    <li><strong>TOPSIS</strong> ranks every supplier–ingredient pair by proximity to a synthetic high-vulnerability ideal.</li>
                    <li>The <strong>language model</strong> narrates results; it does not calculate scores or accuse suppliers.</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)

    st.divider()

    cols = st.columns(2)
    with cols[0]:
        with st.container(border=True):
            st.markdown("""
                <div style="padding: 0.5rem 0;">
                    <h4 style="color: #0f172a; margin-bottom: 0.8rem;">Synthetic data boundaries</h4>
                    <ul style="color: #334155; line-height: 1.7; padding-left: 1.2rem;">
                        <li>All suppliers, products, regions, lots, audits, tests and prices are fictional.</li>
                        <li>The Sailor Moon / magical girl naming theme is for demo clarity only.</li>
                        <li>The DEMATEL matrix encodes documented synthetic expert assumptions.</li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)
    with cols[1]:
        with st.container(border=True):
            st.markdown("""
                <div style="padding: 0.5rem 0;">
                    <h4 style="color: #0f172a; margin-bottom: 0.8rem;">Interpretation guardrails</h4>
                    <ul style="color: #334155; line-height: 1.7; padding-left: 1.2rem;">
                        <li>TOPSIS ranks <em>vulnerability</em>, not guilt or confirmed fraud.</li>
                        <li>Confidence levels reflect data coverage, not statistical confidence intervals.</li>
                        <li>The system is intended for decision-support demonstration only.</li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)
