"""Build the studio application portfolio from the site and original drawing sets."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json

import fitz
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as ReportFont
from reportlab.pdfgen import canvas

from content import CITY, EMAIL, EXPERIENCE, NAME, PROJECTS, SKILLS, LANGUAGES

ROOT = Path(__file__).resolve().parents[1]
MEDIA = json.loads((ROOT / "source/media.json").read_text())
OUTPUT = ROOT / "assets/Mahad-Ali-Khan-Architecture-Portfolio.pdf"
W, H = landscape(A4)
M = 35
EDGE = W - M
INK, GRAY, LIGHT, WHITE = "#181c1a", "#505b55", "#b6c0b6", "#ffffff"
PAPER, RULE, CARAMEL = "#f4f3ed", "#c4cac1", "#dfba94"
REG, BOLD, MONO = "PortfolioSans", "PortfolioSansBold", "Courier"
# Page numbers are also the destinations printed in the clickable project index.
STARTS = [4, 7, 9, 11, 13, 14, 16, 18]
INDEX_IMAGES = ["thesis-angle", "school-axon", "tower-podium", "garden-bridge",
                "interior-wide", "health-front", "museum-view", "revit-1"]


def register_type():
    for weight, name in [(400, REG), (700, BOLD)]:
        font = TTFont(ROOT / "assets/fonts/dm-sans.woff2")
        instantiateVariableFont(font, {"wght": weight}, inplace=True)
        font.flavor = None
        for record in font["name"].names:
            if record.nameID == 6:
                record.string = ("DMSans-Regular" if weight == 400 else "DMSans-Bold").encode(record.getEncoding())
        data = BytesIO()
        font.save(data)
        data.seek(0)
        pdfmetrics.registerFont(ReportFont(name, data))


class Book:
    def __init__(self, filename):
        self.c = canvas.Canvas(str(filename), pagesize=(W, H), pageCompression=1)
        self.c.setTitle(f"{NAME} | Architecture portfolio")
        self.c.setAuthor(NAME)
        self.c.setSubject("Selected architecture, landscape, interior and documentation projects")
        self.number = 0
        self.drawings = []
        self.links = []

    def page(self, section="", context="", dark=False, folio=True):
        if self.number:
            self.c.showPage()
        self.number += 1
        self.fill(0, 0, W, H, INK if dark else WHITE)
        if section:
            self.fill(M, 28, 17, 2, CARAMEL if dark else "#946f52")
            self.label(M + 26, 32, section, LIGHT if dark else GRAY)
            self.label(EDGE, 32, context, LIGHT if dark else GRAY, align="right")
        if folio:
            self.rule(M, 554, EDGE, "#535b55" if dark else RULE)
            color = LIGHT if dark else GRAY
            self.text(M, 575, "Project index", 10, color=color)
            self.links.append((self.number, (M-2, 558, M+80, 584), 3))
            self.label(EDGE, 575, f"{self.number:02d}", color, align="right")

    def fill(self, x, y, w, h, color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x, H-y-h, w, h, stroke=0, fill=1)

    def rule(self, x1, y, x2, color=RULE):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(.6)
        self.c.line(x1, H-y, x2, H-y)

    def text(self, x, baseline, words, size=12, face=REG, color=INK, track=0, align="left"):
        width = pdfmetrics.stringWidth(words, face, size) + max(0, len(words)-1) * track
        if align == "right":
            x -= width
        if x < -.5 or x + width > W + .5:
            raise ValueError(f"Text outside page {self.number}: {words}")
        obj = self.c.beginText(x, H-baseline)
        obj.setFont(face, size)
        obj.setFillColor(HexColor(color))
        obj.setCharSpace(track)
        obj.textOut(words)
        self.c.drawText(obj)
        return width

    def label(self, x, baseline, words, color=GRAY, align="left"):
        self.text(x, baseline, words.upper(), 8.7, MONO, color, .28, align)

    def title(self, x, baseline, words, size=46, color=INK):
        self.text(x, baseline, words, size, BOLD, color, -size*.048)

    def paragraph(self, x, baseline, width, words, size=12.2, leading=17, color=INK):
        line = ""
        for word in words.split():
            trial = (line+" "+word).strip()
            if line and pdfmetrics.stringWidth(trial, REG, size) > width:
                self.text(x, baseline, line, size, color=color)
                baseline += leading
                line = word
            else:
                line = trial
        if line:
            self.text(x, baseline, line, size, color=color)
        return baseline + leading

    def photo(self, key, x, y, w, h, mode="cover", focus=(.5,.5), crop=None):
        meta = MEDIA[key]
        source = ROOT / "assets/media" / f'{key}-{meta["sizes"][-1]}.webp'
        if key == "museum-board" and crop:
            original = ROOT.parent / meta["source"]
            if original.is_file():
                source = original
        with Image.open(source) as original:
            im = original.convert("RGB")
        if crop:
            im = im.crop(tuple(round(n*s) for n,s in zip(crop, (im.width,im.height)*2)))
        if mode == "contain":
            scale = min(w/im.width, h/im.height)
            actual_w, actual_h = im.width*scale, im.height*scale
            x += (w-actual_w)/2
            y += (h-actual_h)/2
            w, h = actual_w, actual_h
        else:
            # Crop original pixels before encoding so the PDF never embeds hidden image areas.
            r = w/h
            cw, ch = min(im.width, im.height*r), min(im.height, im.width/r)
            left, top = (im.width-cw)*focus[0], (im.height-ch)*focus[1]
            im = im.crop((round(left), round(top), round(left+cw), round(top+ch)))
        im.thumbnail((max(1, round(w*2.55)), max(1, round(h*2.55))), Image.Resampling.LANCZOS)
        encoded = BytesIO()
        im.save(encoded, "JPEG", quality=88, optimize=True, subsampling=0 if crop else 2)
        encoded.seek(0)
        self.c.drawImage(ImageReader(encoded), x, H-y-h, w, h)

    def cad(self, key, x, y, w, h, crop=None):
        self.drawings.append((self.number, key, fitz.Rect(x,y,x+w,y+h), crop))

    def mail(self, x, y, x2, y2):
        self.links.append((self.number,(x,y,x2,y2),"mailto:"+EMAIL))


def profile_and_index(b):
    b.page(dark=True, folio=False)
    b.photo("thesis-exterior", 360, 0, W-360, H-36, focus=(.62,.5))
    b.label(M, 47, "Architecture portfolio", LIGHT)
    b.title(M-3, 235, "Mahad", 80, PAPER)
    b.title(M-3, 306, "Ali Khan", 80, PAPER)
    b.rule(M, 336, 327, "#566057")
    b.text(M, 364, "Architecture student", 15, color=PAPER)
    b.text(M, 386, f"{CITY}, Pakistan", 13, color=LIGHT)
    b.text(M, 565, EMAIL, 13, color=PAPER)
    b.mail(M, 544, 287, 578)
    b.label(EDGE, H-15, "TradeScape  /  Entrance at dusk", LIGHT, "right")

    b.page("Profile", "Peshawar, Pakistan")
    b.title(M, 105, NAME, 56)
    b.photo("mahad-portrait", M, 142, 152, 191, mode="contain")
    b.label(M, 374, "Contact")
    b.text(M, 395, EMAIL, 12)
    b.mail(M, 378, 234, 404)
    b.label(M, 447, "Languages")
    b.paragraph(M, 468, 167, ", ".join(LANGUAGES), 12)
    x = 231
    b.paragraph(x, 158, 555, "I study architecture at UET Peshawar’s Abbottabad Campus. In the studio I work between hand drawings, plans and sections, and 3D views.", 19, 25)
    b.rule(x, 228, EDGE)
    b.label(x, 251, "Education")
    b.text(x, 276, "Bachelor of Architecture", 17, BOLD, track=-.45)
    b.text(EDGE, 276, "2022–2027", 12, color=GRAY, align="right")
    b.text(x, 296, "UET Peshawar, Abbottabad Campus", 12)
    b.label(x, 332, "Experience")
    b.text(x, 355, "Arteffect Consultants, Peshawar", 17, BOLD, track=-.45)
    notes = ["Assisted with drafting and prepared 3D models and renders for presentations. I also organized project documentation and studied site details.",
             "Assisted with AutoCAD drawings, organized plans and project files, and studied construction techniques."]
    for i, ((dates, _, _), note) in enumerate(zip(EXPERIENCE, notes)):
        y = 381 + i*48
        b.text(x, y, dates, 10.5, BOLD)
        b.paragraph(x+148, y, 414, note, 11.3, 15)
    b.rule(x, 479, EDGE)
    b.label(x, 502, "Software")
    b.text(x, 525, "  /  ".join(SKILLS), 12.3)

    b.page("Portfolio", "Contents", folio=False)
    b.title(M, 105, "Selected work", 59)
    for i, (p, start, key) in enumerate(zip(PROJECTS, STARTS, INDEX_IMAGES)):
        col, row = divmod(i, 4)
        x, y = M + col*397, 140 + row*93
        right = x+374
        b.rule(x, y, right)
        b.photo(key, x, y+13, 80, 58, mode="contain" if key=="revit-1" else "cover")
        b.label(x+93, y+29, p["kind"])
        b.text(x+93, y+55, p["title"], 18.5, BOLD, track=-.75)
        end = STARTS[i+1]-1 if i+1<len(STARTS) else 19
        b.text(right, y+29, f"{start:02}" if start==end else f"{start:02}–{end:02}", 9.4, color=GRAY, align="right")
        b.links.append((3,(x,y,right,y+80),start))
    b.rule(M, 554, EDGE)
    b.text(M,575,NAME,10,color=GRAY)
    b.label(EDGE,575,"03",GRAY,"right")


def tradescape(b):
    b.page("Mini thesis", "Architecture")
    b.title(M, 100, "TradeScape", 59)
    b.photo("thesis-angle", M, 123, EDGE-M, 321, focus=(.5,.54))
    b.label(M, 465, "Oblique exterior")
    b.paragraph(M, 492, 471, "Vertical fins wrap the curved floor plates. At the center, the building opens around a planted atrium.", 15, 20)
    b.label(546, 465, "Individual project")
    b.paragraph(546, 489, 256, "Architecture, drawings and visualization by Mahad Ali Khan.", 12.5, 17)

    b.page("TradeScape", "Plans")
    b.title(M, 95, "Around the atrium", 44)
    b.cad("thesis-ground", M, 122, 483, 369)
    b.label(M, 519, "Ground floor")
    b.cad("thesis-first", 555, 118, 248, 180)
    b.label(555, 317, "First floor")
    b.rule(547, 337, EDGE)
    b.paragraph(547, 363, 257, "On the ground floor, the café counter and administration desks sit on opposite sides of the atrium.", 13.2, 18)
    b.paragraph(547, 453, 255, "Upstairs, market observation and student discussion areas occupy the two side wings. The central opening is visible on both plans.", 12.2, 17)

    b.page("TradeScape", "Section and interior")
    b.title(M, 95, "The atrium in section", 44)
    b.cad("thesis-section", M, 132, 412, 141)
    b.label(M, 288, "Building section A")
    b.rule(M, 305, 447)
    b.cad("thesis-south", M, 319, 412, 119)
    b.label(M, 453, "South elevation")
    b.paragraph(M, 485, 403, "The upper floors project beyond the levels below. In the atrium, the inner edges of the galleries curve around the roof opening.", 12.6, 17)
    b.photo("thesis-atrium", 473, 122, 334, 374, focus=(.51,.5))
    b.label(473, 518, "Planted court and gallery edges")


def school_and_towers(b):
    b.page("Hand drawing", "Architecture")
    b.title(M, 95, "Montessori School", 49)
    b.photo("school-axon", M, 122, 490, 365, mode="contain")
    b.label(M, 512, "Hand-drawn isometric")
    b.photo("school-section2", 555, 126, 250, 187, mode="contain")
    b.label(555, 335, "Section A–A")
    b.rule(555, 352, EDGE)
    b.paragraph(555, 380, 244, "The isometric shows how the curved rooms sit on the plinth. Small circles of color mark the openings across the upper walls.", 13.4, 18.5)
    b.paragraph(555, 475, 246, "In section, the stair and changes of level give the form its depth.", 12.4, 17)

    b.page("Montessori School", "Hand-drawn plans")
    b.title(M, 95, "Two levels of the school", 44)
    for x, key, title, note in [
        (M,"school-plan3","Level 3","Reception and administration open onto a double-height lobby. The curved ramp continues towards the capsule lift."),
        (433,"school-plan4","Level 6","The principal’s office, washroom and rest room follow the curved outer wall. The stair lobby occupies the other side of the plan.")]:
        b.photo(key, x, 125, 373, 281, mode="contain")
        b.rule(x, 426, x+373)
        b.text(x, 455, title, 22, BOLD, track=-.8)
        b.paragraph(x, 483, 367, note, 12.5, 17)

    b.page("High-rise study", "Architecture")
    b.title(M, 100, "Twin Towers", 58)
    b.photo("tower-podium", M, 122, 548, 335, mode="contain")
    b.label(M, 479, "Podium and approach")
    b.photo("tower-night", 603, 122, 204, 175)
    b.label(603, 317, "After dark")
    b.rule(603, 338, EDGE)
    b.paragraph(603, 365, 201, "Two glazed drums rise to different heights above a shared podium. From the street, the lower volume follows the curve of the tower at its end.", 13.2, 18.2)
    b.paragraph(M, 505, 535, "The floor drawings on the following page show where the shared base divides into two circular cores.", 12.5, 16.5)

    b.page("Twin Towers", "Floor plates")
    b.title(M, 95, "A shared podium", 45)
    b.cad("tower-floor", M, 118, 770, 230)
    b.label(M, 364, "Podium plan")
    b.rule(M, 382, EDGE)
    b.cad("tower-service", M, 395, 267, 111)
    b.label(M, 526, "Service floor")
    b.cad("tower-roof", 324, 395, 231, 111)
    b.label(324, 526, "Roof plan")
    b.paragraph(580, 413, 225, "At podium level, shops occupy the perimeter and the triple-height lobby connects the two cores. The service and roof drawings retain the paired circular outlines.", 12, 16)


def landscape_and_interiors(b):
    b.page("Garden design", "F-14, Islamabad")
    b.title(M, 98, "Zanshin Oasis", 56)
    b.photo("garden-plan", M, 124, 534, 343, mode="contain")
    b.label(M, 491, "Overhead view of the garden")
    b.photo("garden-aerial", 594, 127, 212, 150)
    b.label(594, 299, "Pavilions and water")
    b.rule(594, 316, EDGE)
    b.paragraph(594, 345, 209, "A rectangular pool and paved courts occupy one end of the garden. Beyond them, the path bends into a looser arrangement of rocks, trees and water.", 13.1, 18.2)
    b.paragraph(M, 520, 530, "The aerial views locate the bridge and timber structures along this route.", 12.5, 16)

    b.page("Zanshin Oasis", "Paths and thresholds")
    b.title(M, 95, "Crossing the water", 45)
    b.photo("garden-bridge", M, 120, 492, 333, focus=(.54,.5))
    b.label(M, 475, "Stone bridge")
    b.paragraph(M, 505, 485, "Steps lift the path over the pond. The pavilion roof is visible across the water before the path reaches it.", 13.1, 18)
    b.photo("garden-walk", 550, 120, 256, 155)
    b.label(550, 296, "Timber walk")
    b.photo("garden-water", 550, 324, 256, 155)
    b.label(550, 500, "Planted water garden")

    b.page("Interior visualization", "Interiors")
    b.title(M, 95, "Salon Interior", 52)
    b.photo("interior-wide", M, 122, 491, 291, focus=(.5,.52))
    b.label(M, 434, "Workstations and waiting area")
    b.paragraph(M, 467, 478, "The mirrors line up with the styling chairs. A bench faces the product shelves at the entrance, and the rear display wall frames a pink sofa.", 13.1, 18.5)
    b.photo("interior-street", 549, 122, 257, 158)
    b.label(549, 300, "View towards the storefront")
    b.photo("interior-palette", 549, 324, 257, 154)
    b.label(549, 499, "Waiting area and display shelves")


def hospital_and_museum(b):
    b.page("Healthcare study", "Architecture")
    b.title(M, 98, "Hema Hospital", 54)
    b.photo("health-front", M, 120, 771, 287, focus=(.5,.55))
    b.label(M, 428, "Courtyard entrance")
    b.paragraph(M, 466, 360, "Two wings face a planted courtyard. At the approach, the entrance canopy marks the turn from the street into the building.", 15, 20.5)
    b.photo("health-court", 422, 421, 178, 107, focus=(.55,.48))
    b.paragraph(616, 453, 186, "At the courtyard, planted terraces and balcony edges step down towards the water.", 11.8, 16)

    b.page("Hema Hospital", "Plan and section")
    b.title(M, 95, "The clinical floor", 45)
    b.cad("health-ground", M, 115, 770, 260)
    b.label(M, 392, "Ground floor")
    b.rule(M, 409, EDGE)
    b.cad("health-section", M, 417, 364, 104)
    b.label(M, 544, "Building section")
    b.paragraph(433, 444, 365, "One end of the ground floor groups the wards, triage and resuscitation room. Consultation rooms are set around the lobby in the opposite wing. The central link joins the two.", 13.2, 18)

    b.page("Museum study", "Architecture", dark=True)
    b.title(M, 100, "Architecture Museum", 53, PAPER)
    b.paragraph(M, 137, 735, "Galleries extend in four directions from an octagonal center. Steep roofs rise over the wings and gather around the taller middle volume.", 15.1, 20, PAPER)
    b.photo("museum-front", M, 190, 771, 317, mode="contain")
    b.label(M, 530, "Entrance front", LIGHT)

    b.page("Architecture Museum", "Master plan and architectural drawings")
    b.title(M, 94, "From site to gallery", 44)
    # These regions come from the original 9000-pixel presentation board.
    b.photo("museum-board", M, 126, 262, 280, mode="contain", crop=(.016,.118,.388,.662))
    b.photo("museum-board", 313, 126, 206, 258, mode="contain", crop=(.423,.078,.635,.400))
    b.photo("museum-board", 541, 125, 264, 125, mode="contain", crop=(.668,.014,.930,.221))
    b.photo("museum-board", 541, 275, 264, 126, mode="contain", crop=(.656,.478,.987,.704))
    for x, width, title, copy in [
        (M,260,"Master plan","The road runs along the west edge. Parking sits between the road and the four-wing building."),
        (313,204,"Ground floor","Four wings meet at the central hall. The board identifies galleries, a library and a studio among the spaces."),
        (541,265,"Elevation and sections","The roof steps down on either side of the entrance. Two sections trace the floor levels through the wings.")]:
        b.rule(x, 419, x+width)
        b.text(x, 447, title, 16.5, BOLD, track=-.5)
        b.paragraph(x, 473, width-4, copy, 12, 16.5)


def documentation_and_contact(b):
    b.page("Revit drawing set", "Syed Sudais Shah  /  Daycare")
    b.title(M, 94, "Daycare Documentation", 43)
    b.paragraph(M, 126, 753, "The two floor plans locate the classrooms around a double-height lobby. The upper plan shows where the mezzanine, indoor play area and terrace meet this opening.", 13, 18)
    b.cad("revit-1", M, 176, 375, 277, crop=(.14,.285,.64,.832))
    b.cad("revit-2", 433, 176, 374, 277, crop=(.275,.26,.659,.834))
    b.rule(M, 470, 410)
    b.rule(433, 470, EDGE)
    b.text(M, 493, "A1   Ground floor", 16.5, BOLD, track=-.5)
    b.text(433, 493, "A2   First floor", 16.5, BOLD, track=-.5)
    b.text(M, 533, "Sheet credits, A1–A2     Drawn by CHAUDHARY     /     Checked by MAHAD ALI", 11, color=GRAY)

    b.page("Daycare Documentation", "Structural drawings")
    b.title(M, 94, "Frame and footing", 44)
    b.cad("revit-11", M, 132, 383, 210, crop=(.223,.345,.759,.69))
    b.label(M, 364, "A11  /  Structural section")
    b.rule(M, 390, 417)
    b.paragraph(M, 420, 363, "The columns follow the lettered grid from A to I. The footing detail shows how a column continues below the ground line beside the internal slab.", 13, 18)
    b.cad("revit-12", 442, 126, 364, 344, crop=(.269,.264,.702,.874))
    b.label(442, 491, "A12  /  Foundation detail")
    b.text(M, 533, "Sheet credits, A11–A12     Drawn by CHAUDARY     /     Checked by MAHAD ALI", 11, color=GRAY)

    b.page(dark=True, folio=False)
    b.fill(M, 44, 19, 2, CARAMEL)
    b.label(M+28, 48, "Contact", LIGHT)
    b.label(EDGE, 48, "Architecture portfolio", LIGHT, "right")
    local, domain = EMAIL.split("@")
    b.title(M-3, 259, local, 87, PAPER)
    b.title(M-3, 338, "@"+domain, 87, LIGHT)
    b.mail(M, 179, 635, 360)
    b.rule(M, 491, EDGE, "#526057")
    b.text(M, 524, NAME, 19, BOLD, PAPER, -.6)
    b.text(M, 547, f"{CITY}, Pakistan", 13, color=LIGHT)
    b.text(EDGE, 525, "Project index", 12, color=PAPER, align="right")
    b.links.append((20,(EDGE-96,502,EDGE,546),3))


def ink_bounds(page):
    """Find the plotted area after normalizing the original CAD sheet rotation."""
    scale = 1000 / max(page.rect.width, page.rect.height)
    px = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csGRAY, alpha=False)
    im = Image.frombytes("L", (px.width, px.height), px.samples)
    box = im.point(lambda v: 255 if v < 217 else 0).getbbox()
    if not box:
        return page.rect
    left, top, right, bottom = (v/scale for v in box)
    pad = .017*max(right-left,bottom-top)
    return fitz.Rect(left-pad,top-pad,right+pad,bottom+pad) & page.rect


def finish(b, base_pdf, output):
    b.c.save()
    sources = {}
    with fitz.open(base_pdf) as doc:
        try:
            for number, key, dest, region in b.drawings:
                info = MEDIA[key]
                source = ROOT.parent / info["source"]
                if source not in sources:
                    sources[source] = fitz.open(source)
                original = sources[source]
                idx = info["page"]-1
                sheet = original[idx]
                if sheet.rotation:
                    sheet.remove_rotation()
                if region:
                    r = sheet.rect
                    clip = fitz.Rect(*(v*s for v,s in zip(region,(r.width,r.height)*2)))
                else:
                    clip = ink_bounds(sheet)
                doc[number-1].show_pdf_page(dest, original, idx, clip=clip)
            doc.set_toc([[1,"Cover",1],[1,"Profile",2],[1,"Project index",3]] +
                        [[1,p["title"],start] for p,start in zip(PROJECTS, STARTS)] +
                        [[1,"Contact",20]])
            for number, rect, target in b.links:
                link = dict(kind=fitz.LINK_URI, uri=target) if isinstance(target,str) else dict(kind=fitz.LINK_GOTO,page=target-1,to=fitz.Point(0,0))
                doc[number-1].insert_link(dict(link, **{"from":fitz.Rect(rect)}))
            doc.set_metadata(dict(doc.metadata, title=f"{NAME} — Architecture portfolio", author=NAME,
                                  subject="Eight selected architecture, landscape, interior and technical projects"))
            doc.save(output, garbage=4, deflate=True, deflate_fonts=True, use_objstms=1)
        finally:
            for source in sources.values():
                source.close()


if __name__ == "__main__":
    register_type()
    with TemporaryDirectory(dir=OUTPUT.parent) as temporary:
        base = Path(temporary) / "layout.pdf"
        book = Book(base)
        profile_and_index(book)
        tradescape(book)
        school_and_towers(book)
        landscape_and_interiors(book)
        hospital_and_museum(book)
        documentation_and_contact(book)
        assert book.number == 20
        final = Path(temporary) / "portfolio.pdf"
        finish(book, base, final)
        final.replace(OUTPUT)
    print(f"{OUTPUT.name}: {book.number} pages, {OUTPUT.stat().st_size / 1_000_000:.1f} MB")
