from __future__ import annotations

import csv
import html
import json
import math
import re
import textwrap
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


URL = "https://gisbi-kim.github.io/isparo-taxonomy-explorer/"
OUT_DIR = Path("outputs/isparo_role_eda")


def fetch_payload() -> dict:
    raw = urllib.request.urlopen(URL, timeout=30).read().decode("utf-8")
    match = re.search(
        r'<script\s+id="atlas-data"\s+type="application/json">(.*?)</script>',
        raw,
        flags=re.S,
    )
    if not match:
        raise RuntimeError("Could not find atlas-data JSON block.")
    return json.loads(html.unescape(match.group(1)))


def build_sentence_table(payload: dict) -> pd.DataFrame:
    rows_by_doi = {
        (row.get("doi") or "").lower(): row for row in payload.get("rows", [])
    }
    role_papers = payload.get("abstractRoles", {}).get("papers", {})
    records = []

    for doi, role_doc in role_papers.items():
        source = rows_by_doi.get(doi.lower(), {})
        sentences = role_doc.get("en") or []
        n_sent = len(sentences)
        for i, item in enumerate(sentences):
            role = item.get("role") or "background"
            rel_pos = i / (n_sent - 1) if n_sent > 1 else 0.0
            records.append(
                {
                    "doi": doi.lower(),
                    "title": source.get("title", ""),
                    "year": source.get("year", ""),
                    "cites": source.get("cites", 0),
                    "technical_phylum": source.get("technical_phylum", ""),
                    "technical_class": source.get("technical_class", ""),
                    "technical_order": source.get("technical_order", ""),
                    "strict_phylum": source.get("strict_phylum", ""),
                    "strict_class": source.get("strict_class", ""),
                    "strict_order": source.get("strict_order", ""),
                    "sentence_index": i + 1,
                    "sentence_count": n_sent,
                    "relative_position": rel_pos,
                    "position_quintile": min(5, int(rel_pos * 5) + 1),
                    "role": role,
                    "text": item.get("text", ""),
                }
            )
    return pd.DataFrame.from_records(records)


def pct(n: float, d: float) -> str:
    return f"{(100 * n / d):.1f}%" if d else "0.0%"


def markdown_table(df: pd.DataFrame, columns: list[str], max_rows: int = 20) -> str:
    subset = df.loc[:, columns].head(max_rows)
    lines = ["| " + " | ".join(columns) + " |"]
    lines.append("| " + " | ".join(["---"] * len(columns)) + " |")
    for _, row in subset.iterrows():
        vals = []
        for col in columns:
            val = row[col]
            if isinstance(val, float):
                val = f"{val:.3f}"
            vals.append(str(val).replace("|", "\\|"))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def save_bar_chart(freq: pd.DataFrame, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.barh(freq["role"], freq["sentences"], color="#16a34a")
    ax.invert_yaxis()
    ax.set_xlabel("Tagged sentences")
    ax.set_ylabel("Role")
    ax.set_title("Abstract sentence-role frequency")
    for y, value in enumerate(freq["sentences"]):
        ax.text(value + 2, y, str(int(value)), va="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def save_position_heatmap(heat: pd.DataFrame, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    data = heat.values
    im = ax.imshow(data, cmap="Greens", aspect="auto", vmin=0)
    ax.set_xticks(range(heat.shape[1]), heat.columns)
    ax.set_yticks(range(heat.shape[0]), heat.index)
    ax.set_xlabel("Abstract position quintile")
    ax.set_ylabel("Role")
    ax.set_title("Where each role appears within abstracts")
    for i in range(heat.shape[0]):
        for j in range(heat.shape[1]):
            val = data[i, j]
            ax.text(j, i, f"{val:.0f}%", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, label="Percent of role sentences")
    fig.tight_layout()
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def save_transition_heatmap(df: pd.DataFrame, roles: list[str], out_path: Path) -> pd.DataFrame:
    transitions = Counter()
    for _, group in df.sort_values(["doi", "sentence_index"]).groupby("doi"):
        seq = list(group["role"])
        for a, b in zip(seq, seq[1:]):
            transitions[(a, b)] += 1
    matrix = pd.DataFrame(0, index=roles, columns=roles, dtype=int)
    for (a, b), count in transitions.items():
        if a in matrix.index and b in matrix.columns:
            matrix.loc[a, b] = count

    fig, ax = plt.subplots(figsize=(9, 7.5))
    im = ax.imshow(matrix.values, cmap="Blues", aspect="auto", vmin=0)
    ax.set_xticks(range(len(roles)), roles, rotation=45, ha="right")
    ax.set_yticks(range(len(roles)), roles)
    ax.set_xlabel("Next role")
    ax.set_ylabel("Current role")
    ax.set_title("Role-to-role transitions")
    for i in range(len(roles)):
        for j in range(len(roles)):
            val = int(matrix.iat[i, j])
            if val:
                ax.text(j, i, str(val), ha="center", va="center", fontsize=7)
    fig.colorbar(im, ax=ax, label="Transition count")
    fig.tight_layout()
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return matrix


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = fetch_payload()
    (OUT_DIR / "atlas_payload_2026-05-09.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    df = build_sentence_table(payload)
    df.to_csv(OUT_DIR / "abstract_sentence_roles.csv", index=False, encoding="utf-8-sig")

    roles = payload["abstractRoles"]["role_order"]
    total_papers = len(payload.get("rows", []))
    role_docs = payload.get("abstractRoles", {}).get("papers", {})
    covered_papers = int(df["doi"].nunique())
    total_sentences = len(df)

    freq = (
        df.groupby("role")
        .agg(
            sentences=("role", "size"),
            papers=("doi", "nunique"),
            mean_relative_position=("relative_position", "mean"),
            median_relative_position=("relative_position", "median"),
            mean_sentence_index=("sentence_index", "mean"),
        )
        .reindex(roles)
        .fillna(0)
        .reset_index()
    )
    freq["sentence_share"] = freq["sentences"] / total_sentences
    freq["paper_share"] = freq["papers"] / covered_papers
    freq = freq.sort_values("sentences", ascending=False)
    freq.to_csv(OUT_DIR / "role_frequency.csv", index=False, encoding="utf-8-sig")

    first_role = (
        df.sort_values(["doi", "sentence_index"])
        .groupby("doi")
        .first()["role"]
        .value_counts()
        .rename_axis("role")
        .reset_index(name="first_sentence_papers")
    )
    last_role = (
        df.sort_values(["doi", "sentence_index"])
        .groupby("doi")
        .last()["role"]
        .value_counts()
        .rename_axis("role")
        .reset_index(name="last_sentence_papers")
    )

    heat_counts = pd.crosstab(df["role"], df["position_quintile"]).reindex(roles).fillna(0)
    for col in range(1, 6):
        if col not in heat_counts.columns:
            heat_counts[col] = 0
    heat_counts = heat_counts[[1, 2, 3, 4, 5]]
    heat_pct = heat_counts.div(heat_counts.sum(axis=1).replace(0, math.nan), axis=0) * 100
    heat_pct = heat_pct.fillna(0)
    heat_pct.columns = ["Q1 open", "Q2", "Q3", "Q4", "Q5 close"]
    heat_pct.to_csv(OUT_DIR / "role_position_quintiles_pct.csv", encoding="utf-8-sig")

    transition_matrix = save_transition_heatmap(
        df, roles, OUT_DIR / "role_transition_heatmap.png"
    )
    transitions_long = (
        transition_matrix.stack()
        .rename("count")
        .reset_index()
        .rename(columns={"level_0": "from_role", "level_1": "to_role"})
    )
    transitions_long = transitions_long[transitions_long["count"] > 0].sort_values(
        "count", ascending=False
    )
    transitions_long.to_csv(OUT_DIR / "role_transitions.csv", index=False, encoding="utf-8-sig")

    phylum_role_counts = pd.crosstab(df["technical_phylum"], df["role"])
    phylum_role_counts["total"] = phylum_role_counts.sum(axis=1)
    for role in ["method", "evaluation", "result", "implication", "future_work", "resource"]:
        if role not in phylum_role_counts.columns:
            phylum_role_counts[role] = 0
    phylum_role_counts["method_eval_result_share"] = (
        phylum_role_counts["method"]
        + phylum_role_counts["evaluation"]
        + phylum_role_counts["result"]
    ) / phylum_role_counts["total"]
    phylum_role_counts["late_closing_share"] = (
        phylum_role_counts["result"]
        + phylum_role_counts["implication"]
        + phylum_role_counts["future_work"]
        + phylum_role_counts["resource"]
    ) / phylum_role_counts["total"]
    phylum_role_counts.sort_values("total", ascending=False).to_csv(
        OUT_DIR / "role_by_technical_phylum.csv", encoding="utf-8-sig"
    )

    year_role_counts = pd.crosstab(df["year"], df["role"])
    year_role_counts["total"] = year_role_counts.sum(axis=1)
    year_role_shares = year_role_counts.div(year_role_counts["total"], axis=0)
    year_role_shares["total_sentences"] = year_role_counts["total"]
    year_role_shares.to_csv(OUT_DIR / "role_by_year_share.csv", encoding="utf-8-sig")

    save_bar_chart(freq, OUT_DIR / "role_frequency.png")
    save_position_heatmap(heat_pct.loc[freq["role"]], OUT_DIR / "role_position_heatmap.png")

    first_role["share"] = first_role["first_sentence_papers"] / covered_papers
    last_role["share"] = last_role["last_sentence_papers"] / covered_papers

    freq_for_md = freq.copy()
    freq_for_md["sentence_share"] = freq_for_md["sentence_share"].map(lambda x: f"{x:.1%}")
    freq_for_md["paper_share"] = freq_for_md["paper_share"].map(lambda x: f"{x:.1%}")
    freq_for_md["mean_relative_position"] = freq_for_md["mean_relative_position"].map(
        lambda x: f"{x:.2f}"
    )
    freq_for_md["median_relative_position"] = freq_for_md["median_relative_position"].map(
        lambda x: f"{x:.2f}"
    )

    first_for_md = first_role.copy()
    first_for_md["share"] = first_for_md["share"].map(lambda x: f"{x:.1%}")
    last_for_md = last_role.copy()
    last_for_md["share"] = last_for_md["share"].map(lambda x: f"{x:.1%}")

    trans_for_md = transitions_long.head(15).copy()

    method_like = df[df["role"].isin(["method", "key_idea", "evaluation", "result"])]
    late_roles = df[df["role"].isin(["result", "implication", "future_work", "limitation"])]

    report = f"""# iSpaRo Abstract Role EDA

Source: {URL}

Snapshot analyzed from the embedded `atlas-data` JSON in the public page.

## Dataset

- Papers in explorer: {total_papers}
- Papers with at least one English role-tagged abstract sentence: {covered_papers}
- Tagged English abstract sentences: {total_sentences}
- Mean sentences per tagged paper: {total_sentences / covered_papers:.2f}
- DOI entries in `abstractRoles.papers`: {len(role_docs)}

## Main Patterns

1. The dominant roles are `{freq.iloc[0]["role"]}`, `{freq.iloc[1]["role"]}`, and `{freq.iloc[2]["role"]}`. Together they account for {pct(freq.iloc[:3]["sentences"].sum(), total_sentences)} of all tagged sentences.
2. Method/evidence roles are the center of gravity: `method`, `key_idea`, `evaluation`, and `result` account for {pct(len(method_like), total_sentences)} of all tagged sentences.
3. Closing roles are concentrated near the end: `result`, `implication`, `future_work`, and `limitation` have {pct((late_roles["position_quintile"] == 5).sum(), len(late_roles))} of their sentences in the final quintile.
4. First sentences are not purely background; the most common first-sentence role is `{first_role.iloc[0]["role"]}` at {first_role.iloc[0]["share"]:.1%} of tagged papers.
5. Last sentences are most often `{last_role.iloc[0]["role"]}`, suggesting abstracts frequently close with contribution meaning, validation, or next-step framing rather than only raw results.

## Role Frequency

{markdown_table(freq_for_md, ["role", "sentences", "sentence_share", "papers", "paper_share", "mean_relative_position", "median_relative_position"], 20)}

## First Sentence Roles

{markdown_table(first_for_md, ["role", "first_sentence_papers", "share"], 15)}

## Last Sentence Roles

{markdown_table(last_for_md, ["role", "last_sentence_papers", "share"], 15)}

## Top Role Transitions

{markdown_table(trans_for_md, ["from_role", "to_role", "count"], 15)}

## Output Files

- `abstract_sentence_roles.csv`: one row per tagged sentence.
- `atlas_payload_2026-05-09.json`: raw embedded explorer payload snapshot.
- `role_frequency.csv`: role-level frequency and mean position.
- `role_position_quintiles_pct.csv`: role distribution over abstract position quintiles.
- `role_transitions.csv`: adjacent role-pair counts.
- `role_by_technical_phylum.csv`: role mix by technical taxonomy branch.
- `role_by_year_share.csv`: role shares by publication year.
- `role_frequency.png`: role-frequency chart.
- `role_position_heatmap.png`: role-by-position heatmap.
- `role_transition_heatmap.png`: adjacent role transition heatmap.
"""
    (OUT_DIR / "role_eda_report.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
