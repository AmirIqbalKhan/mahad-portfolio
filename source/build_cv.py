"""Generate the public PDF from the same content as the web CV. Requires reportlab."""
from html import escape
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from content import NAME, EMAIL, CITY, EXPERIENCE, EDUCATION, SKILLS, LANGUAGES, WORKSHOPS, ACTIVITIES, INTERESTS

output = Path(__file__).resolve().parents[1] / "assets/Mahad-Ali-Khan-CV.pdf"
doc = SimpleDocTemplate(str(output), pagesize=A4, leftMargin=46, rightMargin=46, topMargin=35, bottomMargin=32,
                        title=f"{NAME} — Curriculum Vitae", author=NAME)
body = []
def line(text, size=10, leading=13.5, bold=False, before=0, after=0, color="#252b25"):
    style=ParagraphStyle("line",fontName="Helvetica-Bold" if bold else "Helvetica",fontSize=size,
                         leading=leading,spaceBefore=before,spaceAfter=after,textColor=colors.HexColor(color))
    body.append(Paragraph(text,style))
def section(name):
    body.append(Spacer(1,17))
    body.append(HRFlowable(width="100%",thickness=.5,color=colors.HexColor("#aeb7a4"),spaceAfter=5))
    line(name.upper(),9,12,True,after=3,color="#4e6045")

line(NAME,33,39,True)
line("Architecture student",13,17,after=2)
line(f'{CITY}, Pakistan &nbsp; / &nbsp; <link href="mailto:{EMAIL}">{EMAIL}</link>',10,14)
section("Experience")
for date,firm,note in EXPERIENCE:
    line(f"{escape(firm)} &nbsp; · &nbsp; {date}",10,13,True,before=3)
    line(escape(note),10.5,15,after=2)
section("Education")
for date,degree,institution in EDUCATION:
    line(f"<b>{degree}</b> &nbsp; · &nbsp; {institution} &nbsp; · &nbsp; {date}",10.5,17)
for title,entries in [("Software",SKILLS),("Languages",LANGUAGES),("Workshops",WORKSHOPS),("Activities",ACTIVITIES),("Interests",INTERESTS)]:
    section(title)
    line(" &nbsp; · &nbsp; ".join(escape(v) for v in entries),10.5,16)
doc.build(body)
