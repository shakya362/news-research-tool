"""CSV and PDF export utilities."""
from io import BytesIO, StringIO
import csv
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from xml.sax.saxutils import escape


def build_csv(articles, sentiment_results=None):
    sentiment_by_url = {x.get("url", ""): x for x in (sentiment_results or [])}
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Title", "Description", "Publisher", "Published At", "URL", "Sentiment", "Rationale"])
    for a in articles:
        s = sentiment_by_url.get(a.get("url", ""), {})
        writer.writerow([
            a.get("title", ""), a.get("description", ""), a.get("source", ""),
            a.get("published_at", ""), a.get("url", ""),
            s.get("sentiment", ""), s.get("rationale", ""),
        ])
    return output.getvalue().encode("utf-8-sig")


def build_pdf_report(query, articles, summary="", sentiment=None):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=17*mm, leftMargin=17*mm,
        topMargin=17*mm, bottomMargin=17*mm,
        title="Equity Research News Report",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], textColor=colors.HexColor("#16324F"), fontSize=20, leading=24, alignment=TA_LEFT))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], textColor=colors.HexColor("#1769AA"), spaceBefore=10, spaceAfter=5))
    styles.add(ParagraphStyle(name="SmallBody", parent=styles["BodyText"], fontSize=8.5, leading=12, spaceAfter=4))
    story = [
        Paragraph("Equity Research News Report", styles["ReportTitle"]),
        Paragraph(f"Research topic: {escape(query or 'Not specified')}", styles["Heading3"]),
        Paragraph(f"Articles retrieved: {len(articles)}", styles["SmallBody"]),
        Spacer(1, 5*mm),
    ]
    story.append(Paragraph("AI Research Summary", styles["Section"]))
    summary_text = summary.strip() or "No AI summary generated. Use the Overview tab to generate one."
    for paragraph in summary_text.splitlines():
        line = paragraph.strip()
        if not line:
            story.append(Spacer(1, 2*mm))
        else:
            safe = escape(line)
            if safe.startswith("### "):
                story.append(Paragraph(safe[4:], styles["Heading3"]))
            elif safe.startswith("## "):
                story.append(Paragraph(safe[3:], styles["Heading2"]))
            elif safe.startswith("# "):
                story.append(Paragraph(safe[2:], styles["Heading2"]))
            else:
                story.append(Paragraph(safe, styles["SmallBody"]))
    if sentiment:
        story.append(Paragraph("Article Sentiment", styles["Section"]))
        counts = {}
        for item in sentiment:
            counts[item.get("sentiment", "neutral")] = counts.get(item.get("sentiment", "neutral"), 0) + 1
        story.append(Paragraph(" · ".join(f"{k.title()}: {v}" for k, v in counts.items()), styles["SmallBody"]))
    story.append(Paragraph("Retrieved Articles", styles["Section"]))
    for i, a in enumerate(articles, 1):
        content = [
            Paragraph(f"<b>{i}. {escape(a.get('title',''))}</b>", styles["SmallBody"]),
            Paragraph(f"{escape(a.get('source',''))} · {escape(a.get('published_at',''))}", styles["SmallBody"]),
            Paragraph(escape(a.get("description","")), styles["SmallBody"]),
            Paragraph(f"URL: {escape(a.get('url',''))}", styles["SmallBody"]),
            Spacer(1, 2*mm),
        ]
        story.append(KeepTogether(content))
    doc.build(story)
    return buffer.getvalue()
