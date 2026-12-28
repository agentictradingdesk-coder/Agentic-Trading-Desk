"""Question-first score report."""
import pandas as pd


def write_report(destination, scores, tables, metadata, columns):
    headline=scores[(scores.month=="ALL")&(scores.coin=="ALL")]
    if "k_primary" in metadata:
        headline=headline[headline.k.eq(metadata["k_primary"])]
    def cell(v):
        return "unavailable" if pd.isna(v) else f"{v:.5g}" if isinstance(v,float) else str(v)
    lines=[metadata["question"],"","# Score report","",f"Scored {metadata['units']:,} units. "+metadata["selection"],"",
           "| "+" | ".join(columns)+" |","|"+"|".join(["---"]*len(columns))+"|"]
    for row in headline[columns].itertuples(index=False,name=None):
        lines.append("| "+" | ".join(map(cell,row))+" |")
    if "PROBABILITY" in tables:
        lines.extend(["","Probability comparisons at k=5 on event histories shared by all three methods:","",
                      "| forecast | scored / open minutes | one-minute log loss | five-minute Brier |",
                      "|---|---:|---:|---:|"])
        probs=tables["PAIRED_PROBABILITY"]
        for row in probs[(probs.month=="ALL")&(probs.coin=="ALL")&(probs.k==5)].itertuples():
            lines.append(f"| {row.policy} | {row.scored_minutes} / {row.open_minutes} | {cell(row.hazard_logloss)} | {cell(row.brier_k)} |")
        lines.extend(["","PROBABILITY.tsv also reports each method on its full available roster. Matched policies use attainable retrospective false-event rates. Prior policies use thresholds fixed from earlier resolved negative events. Inspect supported_events and achieved rates before comparing. cap_5pct records achieved burden, including abstention. matched_5pct excludes unsupported policy-months. paired_5pct compares all three on identical eligible months. Check the supported counts and achieved burden for each result. A missing literal comparison means the requested burden could not be matched."])
    lines.extend(["","SCORES.tsv includes the pooled, monthly, coin and month-by-coin counts.",""])
    with (destination/"REPORT.md").open("x") as f:
        f.write("\n".join(lines))
