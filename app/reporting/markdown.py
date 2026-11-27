"""Presentation-only renderer extracted from the existing Gradio UI.

Formats an existing report; never generates analysis or calculates metrics.
"""

NOT_COVERED = "Not covered in this phase."

SECTION_TITLES_ZH = {
    "market_analysis": "市场概况",
    "financial_analysis": "财务分析",
    "technical_analysis": "技术分析",
    "news_analysis": "新闻动态",
    "valuation_analysis": "估值分析",
    "risk_analysis": "风险提示",
}
SECTION_TITLES_EN = {
    "market_analysis": "Market",
    "financial_analysis": "Financials",
    "technical_analysis": "Technical",
    "news_analysis": "News",
    "valuation_analysis": "Valuation",
    "risk_analysis": "Risk",
}


def report_to_markdown(report, lang="en", *, disclaimer=None):
    zh = lang == "zh"
    titles = SECTION_TITLES_ZH if zh else SECTION_TITLES_EN
    L = []
    disc = disclaimer if disclaimer is not None else "For research and educational purposes only. Not financial advice."
    L.append(disc)
    L.append("")
    L.append(f"# {report.ticker} " + ("研究报告" if zh else "Research Report"))
    if getattr(report, "generated_at", None):
        L.append(("_生成时间_" if zh else "_Generated at_") + f"：{report.generated_at}")
    L.append("")
    if report.summary:
        L.append(("## 摘要" if zh else "## Summary") + "\n" + report.summary + "")
    for key, title in titles.items():
        text = getattr(report, key, "") or ""
        if text and text.strip() != NOT_COVERED:
            L.append(f"## {title}\n{text}")
    def bullets(title, items):
        items = [i for i in (items or []) if i]
        if items:
            L.append(f"## {title}\n" + "\n".join(f"- {i}" for i in items))
    if zh:
        bullets("看多理由", report.bull_case)
        bullets("看空理由", report.bear_case)
        bullets("不确定性", report.uncertainty)
        if report.conclusion:
            L.append("## 结论\n" + report.conclusion)
    else:
        bullets("Bull case", report.bull_case)
        bullets("Bear case", report.bear_case)
        bullets("Uncertainties", report.uncertainty)
        if report.conclusion:
            L.append("## Conclusion\n" + report.conclusion)
    return "\n\n".join(L)
