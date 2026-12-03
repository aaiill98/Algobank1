"""
Builds the project knowledge that the assistant reads before answering.

It collects, automatically:
  - markdown + short text outputs from every notebook in notebooks/ (so 06, 07 ... are picked up when added)
  - docs/*.md and docs/*.txt (cleaning_log.md, bank-names.txt)
  - small CSV result tables in reports/ (model metrics, threshold analysis, ...)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # AlgoBank/
NOTEBOOKS = ROOT / "notebooks"
DOCS = ROOT / "docs"
REPORTS = ROOT / "reports"
CLEAN_CSV = ROOT / "data" / "processed" / "bank_clean.csv"
# CatBoost (primary model) result tables: the dashboard's copy and the repo's models/catboost folder
MLP_DIRS = [ROOT / "dashboard" / "outputs" / "catboost", ROOT / "models" / "catboost", ROOT / "models" / "catboost" / "metrics"]
MLP_SKIP = ("test_predictions",)          # customer-level rows: too large, and not shared with the assistant
MLP_NOTE = (
    "## Model roles in this project\n\n"
    "CatBoost (a gradient-boosted trees model) is the PRIMARY model: it predicts each customer's probability of subscribing to the "
    "term deposit and ranks customers from most to least likely, so the campaign knows who to call first. "
    "Logistic Regression is the baseline. The dashboard shows these two models only. On the time-ordered test CatBoost has ROC-AUC 0.689 and PR-AUC 0.453 against 0.647 and 0.422 for Logistic Regression; calling the top 20% reaches 30.6% of subscribers (1.53 times random, about 48 subscribers per 100 calls) against 29.5% (1.47 times, about 46.5 per 100) for Logistic Regression. "
    "The main test is time-ordered (train on earlier records, test on the last 20%); the call budget is 20% (proposed). "
    "Use the rank, not the score: calibrated probabilities do not carry over to later campaigns."
)

DASHBOARD_NOTE = (
    "## The dashboard (how the team and the bank owner use it)\n\n"
    "Pages: Home (idea, key numbers, a slider to try different call budgets); About the Project (the idea, how it works, plain-English terms, the two models); "
    "Who to Call (the ranked customer list, payoff by call budget, fixed cut-off vs top-k); Business Impact (the reader enters list size, call budget, "
    "cost per call and value per subscriber, and sees subscribers, calls saved and profit; the starting numbers are examples); "
    "Campaign Insights (who says yes, by month, previous outcome, age, job, number of calls); Model Results (CatBoost compared with Logistic Regression on the same test); Explainability & Fairness (what drives CatBoost, fairness by group); "
    "AI Assistant (this chat). "
    "Headline message: calling the top 20% of customers on CatBoost's ranked list reaches about 31% of all subscribers, about 1.5 times better than random calling. "
    "These numbers come from the time-ordered test period, where the yes-rate (about 31.6%) is higher than the overall 11.7%, so read them as a ranking benefit, not as a forecast of the exact yes-rate. "
    "Calibrated probabilities do not carry over to later campaigns: use the rank, not the score."
)

MAX_OUTPUT_CHARS = 500      # per cell output
MAX_CSV_CHARS = 3000        # per reports CSV
MAX_KNOWLEDGE_CHARS = 80_000  # hard cap (~20k tokens). The prompt is cached and warmed up in the background, so this stays fast
CODE_CHARS = 200            # notebook code is only a short hint; the markdown and outputs carry the story


def _notebook_text(path: Path) -> str:
    nb = json.loads(path.read_text(encoding="utf-8"))
    parts = []
    for cell in nb.get("cells", []):
        src = "".join(cell.get("source", "")).strip()
        if not src:
            continue
        if cell["cell_type"] == "markdown":
            parts.append(src)
            continue
        # code: keep the code (short) and its text output, skip images
        parts.append(f"```python\n{src[:CODE_CHARS]}\n```")
        for out in cell.get("outputs", []):
            text = out.get("text") or out.get("data", {}).get("text/plain")
            if text:
                text = "".join(text).strip()[:MAX_OUTPUT_CHARS]
                parts.append(f"Output:\n```\n{text}\n```")
    return "\n\n".join(parts)


def build_knowledge() -> str:
    sections = []

    for nb in sorted(NOTEBOOKS.glob("*.ipynb")):
        sections.append(f"## Notebook: {nb.name}\n\n{_notebook_text(nb)}")

    if DOCS.exists():
        seen_docs = set()
        for doc in sorted(list(DOCS.glob("*.md")) + list(DOCS.glob("*.txt"))):
            body = doc.read_text(encoding="utf-8")[:8000]
            if body in seen_docs:                       # the same document saved twice under two names
                continue
            seen_docs.add(body)
            sections.append(f"## Document: {doc.name}\n\n{body}")

    if REPORTS.exists():
        for csv in sorted(REPORTS.glob("*.csv")):
            sections.append(f"## Result table: reports/{csv.name}\n\n```\n"
                            f"{csv.read_text(encoding='utf-8')[:MAX_CSV_CHARS]}\n```")

    sections.insert(0, DASHBOARD_NOTE)
    sections.insert(0, MLP_NOTE)
    for d in (ROOT / "dashboard" / "outputs" / "customer_prioritization",):
        if d.exists():
            for csv in sorted(d.glob("*.csv")):
                if csv.name != "customer_ranking.csv":
                    sections.append(f"## Customer prioritization result: {csv.name}\n\n```\n"
                                    f"{csv.read_text(encoding='utf-8')[:MAX_CSV_CHARS]}\n```")
    cmp_csv = ROOT / "dashboard" / "outputs" / "model_comparison_test.csv"
    if cmp_csv.exists():
        sections.append(f"## Model comparison on the time-ordered test set (CatBoost and Logistic Regression, 20% call budget)\n\n```\n"
                        f"{cmp_csv.read_text(encoding='utf-8')[:MAX_CSV_CHARS]}\n```")
    seen = set()
    for d in MLP_DIRS:
        if d.exists():
            for csv in sorted(d.glob("catboost_*.csv")):
                if csv.name in seen or any(k in csv.name for k in MLP_SKIP):
                    continue
                seen.add(csv.name)
                sections.append(f"## CatBoost result table: {csv.name}\n\n```\n"
                                f"{csv.read_text(encoding='utf-8')[:MAX_CSV_CHARS]}\n```")

    # Most useful first (role note, dashboard guide, model tables, docs), notebooks last. When the total is over the cap,
    # every notebook gets an equal share of what is left, so no notebook is dropped completely.
    notebooks = [x for x in sections if x.startswith("## Notebook:")]
    others = [x for x in sections if not x.startswith("## Notebook:")]
    sep = "\n\n---\n\n"
    room = MAX_KNOWLEDGE_CHARS - len(sep.join(others)) - len(sep) * len(notebooks)
    if notebooks and room < sum(len(n) for n in notebooks):
        share = max(room // len(notebooks), 1500)
        notebooks = [n if len(n) <= share else n[:share] + "\n[...notebook shortened...]" for n in notebooks]
    text = sep.join(others + notebooks)
    if len(text) > MAX_KNOWLEDGE_CHARS + 6000:          # safety net only
        text = text[:MAX_KNOWLEDGE_CHARS + 6000] + "\n\n[Project knowledge truncated to keep answers fast.]"
    return text

if __name__ == "__main__":
    text = build_knowledge()
    print(text[:3000])
    print(f"\n... total {len(text):,} characters")
