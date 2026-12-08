from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib import colors
from xml.sax.saxutils import escape

def render_pdf(paper):
    buffer=BytesIO()
    doc=SimpleDocTemplate(buffer,pagesize=A4,rightMargin=22*mm,leftMargin=22*mm,topMargin=18*mm,bottomMargin=20*mm)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ExamTitle",parent=styles["Title"],fontSize=16,leading=20,alignment=TA_CENTER,textColor=colors.HexColor("#15243a"),spaceAfter=8))
    styles.add(ParagraphStyle(name="ExamQuestion",parent=styles["BodyText"],fontSize=10,leading=15,spaceAfter=7))
    styles.add(ParagraphStyle(name="ExamSection",parent=styles["Heading2"],fontSize=12,leading=16,textColor=colors.HexColor("#15243a"),spaceBefore=12,spaceAfter=7))
    story=[Paragraph("EXAMINATION",styles["ExamTitle"]),Paragraph(escape(paper.title),styles["Heading2"]),Paragraph(f"<b>Subject:</b> {escape(paper.blueprint.subject)} &nbsp;&nbsp; <b>Course:</b> {escape(paper.course_code or '—')}",styles["BodyText"]),Paragraph(f"<b>Time:</b> {paper.duration_minutes} minutes &nbsp;&nbsp; <b>Maximum Marks:</b> {paper.total_marks}",styles["BodyText"]),Spacer(1,10),Paragraph("<b>Instructions:</b> Answer questions as directed. Marks are indicated in brackets.",styles["BodyText"]),Spacer(1,8)]
    current=None; seen=set()
    for entry in paper.questions:
        if entry.section!=current:
            current=entry.section; story.append(Paragraph(current,styles["ExamSection"]))
        q=entry.question
        marker=f"Question {entry.question_number}. "
        if entry.choice_label=="OR": marker="OR<br/>"
        story.append(Paragraph(f"{marker}{escape(q.question_text)} <b>[{entry.marks}]</b>",styles["ExamQuestion"]))
    def footer(canvas,doc):
        canvas.saveState(); canvas.setFont("Helvetica",8); canvas.setFillColor(colors.grey); canvas.drawCentredString(A4[0]/2,10*mm,f"ExamForge · Page {doc.page}"); canvas.restoreState()
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return buffer.getvalue()
