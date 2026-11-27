"""
Komponen Visualisasi Grafik Plotly untuk EVENTFIND
Menyediakan grafik interaktif untuk evaluasi model IR, distribusi dataset,
dan visualisasi perbandingan skor algoritma.
Kelompok 10 - Penelusuran Informasi
"""

from typing import Any, Dict, List
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def create_evaluation_bar_chart(summary: Dict[str, Any]) -> go.Figure:
    """Membuat grafik perbandingan metrik evaluasi utama (MAP, Precision, Recall, F1)."""
    cos = summary["cosine"]
    jac = summary["jaccard"]

    metrics = ["MAP", "Mean Precision@10", "Mean Recall@10", "Mean F1@10"]
    cos_vals = [cos["map"], cos["mean_precision"], cos["mean_recall"], cos["mean_f1"]]
    jac_vals = [jac["map"], jac["mean_precision"], jac["mean_recall"], jac["mean_f1"]]

    fig = go.Figure(
        data=[
            go.Bar(
                name="Cosine Similarity (TF-IDF)",
                x=metrics,
                y=cos_vals,
                marker_color="#4F46E5",
                text=[f"{v:.3f}" for v in cos_vals],
                textposition="auto",
            ),
            go.Bar(
                name="Jaccard Similarity",
                x=metrics,
                y=jac_vals,
                marker_color="#EC4899",
                text=[f"{v:.3f}" for v in jac_vals],
                textposition="auto",
            ),
        ]
    )

    fig.update_layout(
        title="<b>Perbandingan Metrik Evaluasi: Cosine vs Jaccard</b>",
        barmode="group",
        yaxis=dict(title="Skor Metrik (0.0 - 1.0)", range=[0, 1.05]),
        xaxis=dict(title="Metrik Pengujian IR"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_white",
        margin=dict(l=40, r=40, t=60, b=40),
        height=400,
    )
    return fig


def create_per_query_ap_chart(detailed_results: List[Dict[str, Any]]) -> go.Figure:
    """Membuat grafik perbandingan Average Precision per query pengujian."""
    queries = [item["query"] for item in detailed_results]
    cos_aps = [item["cosine"]["average_precision"] for item in detailed_results]
    jac_aps = [item["jaccard"]["average_precision"] for item in detailed_results]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Cosine AP@10",
            x=queries,
            y=cos_aps,
            marker_color="#4F46E5",
            text=[f"{v:.3f}" for v in cos_aps],
            textposition="auto",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Jaccard AP@10",
            x=queries,
            y=jac_aps,
            marker_color="#EC4899",
            text=[f"{v:.3f}" for v in jac_aps],
            textposition="auto",
        )
    )

    fig.update_layout(
        title="<b>Average Precision (AP@10) per Query Evaluasi</b>",
        barmode="group",
        yaxis=dict(title="Average Precision", range=[0, 1.05]),
        xaxis=dict(title="Query"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_white",
        margin=dict(l=40, r=40, t=60, b=60),
        height=400,
    )
    return fig


def create_sources_donut_chart(by_source: Dict[str, int]) -> go.Figure:
    """Membuat grafik Donut distribusi dokumen berdasarkan sumber website."""
    labels = list(by_source.keys())
    values = list(by_source.values())

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.55,
                marker=dict(colors=["#4F46E5", "#06B6D4", "#F59E0B", "#10B981"]),
                textinfo="label+value+percent",
                hoverinfo="label+value",
            )
        ]
    )

    fig.update_layout(
        title="<b>Distribusi Dokumen per Sumber Website</b>",
        template="plotly_white",
        margin=dict(l=20, r=20, t=50, b=20),
        height=320,
    )
    return fig


def create_categories_bar_chart(by_category: Dict[str, int], top_n: int = 8) -> go.Figure:
    """Membuat grafik batang kategori event teratas."""
    # Urutkan kategori berdasarkan jumlah terbanyak
    sorted_cats = sorted(by_category.items(), key=lambda x: x[1], reverse=True)[:top_n]
    cats = [c[0] for c in sorted_cats]
    counts = [c[1] for c in sorted_cats]

    fig = go.Figure(
        data=[
            go.Bar(
                x=counts[::-1],
                y=cats[::-1],
                orientation="h",
                marker_color="#6366F1",
                text=counts[::-1],
                textposition="auto",
            )
        ]
    )

    fig.update_layout(
        title=f"<b>Top {len(cats)} Kategori Event Terbanyak</b>",
        xaxis=dict(title="Jumlah Dokumen"),
        yaxis=dict(title=""),
        template="plotly_white",
        margin=dict(l=20, r=20, t=50, b=40),
        height=320,
    )
    return fig


def create_comparison_score_chart(comparison_table: List[Dict[str, Any]], top_n: int = 8) -> go.Figure:
    """Membuat grafik perbandingan skor kemiripan untuk dokumen hasil perankingan."""
    rows = comparison_table[:top_n]
    titles = [r["title"][:25] + "..." if len(r["title"]) > 25 else r["title"] for r in rows]
    cos_scores = [r["cosine_score"] for r in rows]
    jac_scores = [r["jaccard_score"] for r in rows]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Skor Cosine",
            x=titles,
            y=cos_scores,
            marker_color="#4F46E5",
            text=[f"{s:.3f}" for s in cos_scores],
            textposition="auto",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Skor Jaccard",
            x=titles,
            y=jac_scores,
            marker_color="#EC4899",
            text=[f"{s:.3f}" for s in jac_scores],
            textposition="auto",
        )
    )

    fig.update_layout(
        title="<b>Perbandingan Skor Kemiripan pada Dokumen Teratas</b>",
        barmode="group",
        yaxis=dict(title="Skor Kemiripan"),
        xaxis=dict(title="Dokumen Event", tickangle=-20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_white",
        margin=dict(l=20, r=20, t=50, b=80),
        height=380,
    )
    return fig
