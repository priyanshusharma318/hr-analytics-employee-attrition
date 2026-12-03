"""Reusable Streamlit UI styling, KPI cards, Plotly visual helpers, and governance banners."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config.settings import DATASET_DISCLAIMER

COLOR_STAYED = "#2563EB"
COLOR_LEFT = "#EF4444"
COLOR_PRIMARY = "#1D4ED8"
COLOR_TEAL = "#0D9488"
COLOR_AMBER = "#D97706"
COLOR_SLATE = "#64748B"

PLOTLY_LAYOUT_DEFAULTS = dict(
    template="plotly_white",
    font=dict(family="Inter, Segoe UI, sans-serif", size=12),
    title_font=dict(size=16),
    margin=dict(l=20, r=20, t=55, b=30),
    hoverlabel=dict(bgcolor="white", font_size=12),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)


def inject_enterprise_css() -> None:
    """Apply clean enterprise HR dashboard spacing and card styling."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1400px;
        }
        div[data-testid="stMetric"] {
            background-color: rgba(148, 163, 184, 0.08);
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 10px;
            padding: 12px 16px;
        }
        .hr-banner {
            background-color: rgba(37, 99, 235, 0.08);
            border-left: 4px solid #2563EB;
            padding: 10px 14px;
            border-radius: 6px;
            font-size: 0.9rem;
            margin-bottom: 1rem;
        }
        .hr-caution {
            background-color: rgba(217, 119, 6, 0.09);
            border-left: 4px solid #D97706;
            padding: 10px 14px;
            border-radius: 6px;
            font-size: 0.88rem;
            margin-top: 0.5rem;
            margin-bottom: 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    """Render standardized page header and historical benchmark notice."""
    inject_enterprise_css()
    st.title(title)
    st.caption(subtitle)
    st.markdown(
        f'<div class="hr-banner"><strong>Scope Notice:</strong> {DATASET_DISCLAIMER}</div>',
        unsafe_allow_html=True,
    )


def render_kpi_row(kpis: dict[str, float | int]) -> None:
    """Display the 6 headline workforce KPIs in clean metric cards."""
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Employee Records", f"{kpis['total_employees']:,}")
    c2.metric("Stayed (Attrition = No)", f"{kpis['employees_stayed']:,}")
    c3.metric("Left (Attrition = Yes)", f"{kpis['employees_left']:,}")
    c4.metric("Overall Attrition Rate", f"{kpis['attrition_rate_pct']:.2f}%")
    c5.metric("Avg Monthly Income", f"${kpis['avg_monthly_income']:,.0f}")
    c6.metric("Avg Years at Company", f"{kpis['avg_years_at_company']:.2f} yrs")


def guard_empty_filter(df: pd.DataFrame) -> bool:
    """Warn and return True if active filters yield zero records."""
    if df.empty:
        st.warning(
            "No employee records match the currently selected filters. "
            "Use **Reset All Filters** in the sidebar to restore records."
        )
        return True
    return False


def style_plotly_figure(fig: go.Figure, height: int = 400) -> go.Figure:
    """Apply consistent layout, typography, and height across Plotly charts."""
    fig.update_layout(**PLOTLY_LAYOUT_DEFAULTS, height=height)
    return fig


def make_attrition_bar_chart(
    grouped_df: pd.DataFrame,
    category_col: str,
    title: str,
    horizontal: bool = False,
    overall_rate: float | None = None,
    height: int = 400,
) -> go.Figure:
    """Build an interactive Plotly attrition rate bar chart showing numerator and denominator."""
    plot_df = grouped_df.copy()
    plot_df["label_text"] = plot_df.apply(
        lambda r: f"{r['attrition_rate_pct']:.1f}% ({int(r['employees_left'])}/{int(r['total_employees'])})",
        axis=1,
    )

    if horizontal:
        plot_df = plot_df.sort_values("attrition_rate_pct", ascending=True)
        fig = px.bar(
            plot_df,
            x="attrition_rate_pct",
            y=category_col,
            orientation="h",
            text="label_text",
            color="attrition_rate_pct",
            color_continuous_scale=["#93C5FD", "#2563EB", "#EF4444"],
            custom_data=["employees_left", "total_employees", "workforce_share_pct"],
            title=title,
            labels={"attrition_rate_pct": "Attrition Rate (%)", category_col: ""},
        )
        fig.update_traces(
            textposition="outside",
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Attrition Rate: %{x:.2f}%<br>"
                "Left / Total: %{customdata[0]} / %{customdata[1]}<br>"
                "Workforce Share: %{customdata[2]:.1f}%<extra></extra>"
            ),
        )
        fig.update_coloraxes(showscale=False)
        max_x = max(float(plot_df["attrition_rate_pct"].max()) * 1.28, 25.0)
        fig.update_xaxes(range=[0, max_x])
        if overall_rate is not None:
            fig.add_vline(
                x=overall_rate,
                line_dash="dash",
                line_color="#0F172A",
                annotation_text=f"Overall: {overall_rate:.1f}%",
                annotation_position="top right",
            )
    else:
        fig = px.bar(
            plot_df,
            x=category_col,
            y="attrition_rate_pct",
            text="label_text",
            color="attrition_rate_pct",
            color_continuous_scale=["#93C5FD", "#2563EB", "#EF4444"],
            custom_data=["employees_left", "total_employees", "workforce_share_pct"],
            title=title,
            labels={"attrition_rate_pct": "Attrition Rate (%)", category_col: category_col},
        )
        fig.update_traces(
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Attrition Rate: %{y:.2f}%<br>"
                "Left / Total: %{customdata[0]} / %{customdata[1]}<br>"
                "Workforce Share: %{customdata[2]:.1f}%<extra></extra>"
            ),
        )
        fig.update_coloraxes(showscale=False)
        max_y = max(float(plot_df["attrition_rate_pct"].max()) * 1.28, 25.0)
        fig.update_yaxes(range=[0, max_y])
        if overall_rate is not None:
            fig.add_hline(
                y=overall_rate,
                line_dash="dash",
                line_color="#0F172A",
                annotation_text=f"Overall: {overall_rate:.1f}%",
                annotation_position="top right",
            )

    return style_plotly_figure(fig, height=height)


def render_ethics_footer() -> None:
    """Display responsible analytics reminder at the bottom of dashboard pages."""
    st.divider()
    st.caption(
        "IBM HR Analytics Historical Benchmark (n = 1,470) | Descriptive & Statistical Associations Only — "
        "Do not infer causality or use attributes for automated individual employment decisions."
    )
