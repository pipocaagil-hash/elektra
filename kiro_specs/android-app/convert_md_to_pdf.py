import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter


def parse_markdown_line(line, styles):
    line = line.strip()

    if not line:
        return Spacer(1, 10)

    # Headings
    if line.startswith("# "):
        return Paragraph(f"<b><font size=18>{line[2:]}</font></b>", styles["Normal"])
    elif line.startswith("## "):
        return Paragraph(f"<b><font size=16>{line[3:]}</font></b>", styles["Normal"])
    elif line.startswith("### "):
        return Paragraph(f"<b><font size=14>{line[4:]}</font></b>", styles["Normal"])

    # Bullet list
    if line.startswith("- "):
        return Paragraph(f"• {line[2:]}", styles["Normal"])

    return Paragraph(line, styles["Normal"])


def md_to_pdf(md_path, pdf_path):
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(pdf_path, pagesize=letter)

    story = []

    with open(md_path, "r", encoding="utf-8") as f:
        for line in f:
            story.append(parse_markdown_line(line, styles))

    doc.build(story)


def convert_all_md_in_folder(folder_path):
    for filename in os.listdir(folder_path):
        if filename.endswith(".md"):
            md_path = os.path.join(folder_path, filename)

            # Replace .md with .pdf
            pdf_filename = os.path.splitext(filename)[0] + ".pdf"
            pdf_path = os.path.join(folder_path, pdf_filename)

            print(f"Converting: {filename} → {pdf_filename}")
            md_to_pdf(md_path, pdf_path)


# Example usage
convert_all_md_in_folder("./")  # current folder
