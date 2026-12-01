"""Regenerate the static portfolio with Python 3. No runtime framework required."""
import json
from html import escape
from pathlib import Path
from content import (ACTIVITIES, CITY, EDUCATION, EMAIL, EXPERIENCE, INTERESTS, LANGUAGES,
                     NAME, PROJECTS, SKILLS, WORKSHOPS)

ROOT = Path(__file__).resolve().parents[1]
MEDIA = json.loads((ROOT / "source/media.json").read_text())
PDF = "assets/Mahad-Ali-Khan-CV.pdf"
ARROW = '<span class="arrow" aria-hidden="true">↗</span>'
RIGHT = '<span aria-hidden="true">→</span>'
DOWNLOAD = '<span aria-hidden="true">↓</span>'

def src(key, prefix="", width=None):
    width = width or MEDIA[key]["sizes"][-1]
    return f"{prefix}assets/media/{key}-{width}.webp"

def image(key, label, prefix="", sizes="(max-width: 700px) 96vw, 47vw", eager=False):
    meta = MEDIA[key]
    choices = ", ".join(f"{src(key,prefix,w)} {w}w" for w in meta["sizes"])
    load = 'fetchpriority="high" loading="eager"' if eager else 'loading="lazy"'
    return (f'<img src="{src(key,prefix,meta["sizes"][0])}" srcset="{choices}" sizes="{sizes}" '
            f'width="{meta["width"]}" height="{meta["height"]}" alt="{escape(label)}" {load} decoding="async">')

def label_for(p,key):
    return next((entry[1] for entry in p["images"] + p["sheets"] if entry[0] == key), p["title"])

def header(prefix, active):
    homepage = f"{prefix}index.html"
    work = "#work" if active == "Work" and not prefix else homepage + "#work"
    links = []
    for name, href in [("Work", work), ("Profile", f"{prefix}profile.html"), ("Contact", "#contact")]:
        current = (' aria-current="location"' if prefix else ' aria-current="page"') if active == name else ""
        count = f'<sup aria-hidden="true">{len(PROJECTS):02}</sup>' if name == "Work" else ""
        css = "nav-link contact-link" if name == "Contact" else "nav-link"
        arrow = "↘" if href.startswith("#") or name == "Work" else "→"
        links.append(f'<a class="{css}" href="{href}"{current}><span>{name}{count}</span><i aria-hidden="true">{arrow}</i></a>')
    return f'''<header class="site-header shell"><div class="mast">
      <a class="identity" href="{homepage}"><span class="identity-mark" aria-hidden="true"></span>
        <span class="identity-name"><strong>{NAME}</strong><small>Architecture portfolio</small></span></a>
      <button class="nav-toggle" type="button" aria-controls="primary-nav" aria-expanded="false" hidden>
        <span class="nav-toggle-label">Menu</span><span class="nav-glyph" aria-hidden="true"></span></button>
      <nav id="primary-nav" aria-label="Main navigation">{''.join(links)}</nav>
    </div></header>'''

def footer(prefix):
    return f'''<footer id="contact" class="shell portfolio-footer" tabindex="-1" aria-labelledby="footer-name">
      <div class="footer-sheet">
        <div class="footer-contact"><p class="eyebrow">Contact</p><h2 id="footer-name">{NAME}</h2>
          <p class="footer-city">{CITY}, Pakistan</p>
          <a class="email" href="mailto:{EMAIL}">{EMAIL} {ARROW}</a></div>
        <a class="footer-drawing" href="{prefix}work/tradescape.html" aria-label="Explore TradeScape, shown in west elevation">
          <figure><img src="{prefix}assets/media/thesis-west-footer.webp" alt="" loading="lazy" decoding="async" width="1080" height="457">
            <figcaption><strong>TradeScape</strong><span>West elevation {ARROW}</span></figcaption></figure></a>
        <div class="footer-tools"><a href="{prefix}{PDF}" download>Download CV <small>PDF</small>{DOWNLOAD}</a>
          <a href="#top">Back to top <span aria-hidden="true">↑</span></a></div>
      </div></footer>'''

def viewer():
    return '''<dialog id="viewer" aria-labelledby="viewer-title"><div class="viewer-shell">
    <div class="viewer-head"><div><small class="eyebrow" id="viewer-count"></small><h2 id="viewer-title" aria-live="polite">Drawing</h2></div>
    <button type="button" class="round" id="viewer-close" aria-label="Close viewer" autofocus>×</button></div>
    <div class="viewer-stage" tabindex="0" aria-label="Image viewing area"><img alt="" id="viewer-image"></div>
    <div class="viewer-tools"><div class="control-set"><button class="round" id="view-prev" aria-label="Previous sheet or image">←</button><button class="round" id="view-next" aria-label="Next sheet or image">→</button></div>
    <div class="control-set"><button class="round" id="zoom-out" aria-label="Zoom out">−</button><button class="fit" id="fit-view">Fit</button><button class="round" id="zoom-in" aria-label="Zoom in">+</button></div>
    </div></div></dialog>'''

def document(title, desc, main, prefix="", active="Work", cover="thesis-exterior", has_viewer=False, feature=False):
    feature_script = '<script defer src="assets/feature.js"></script>' if feature else ''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{escape(title)} — {NAME}</title><meta name="description" content="{escape(desc)}">
    <meta property="og:title" content="{escape(title)} — {NAME}"><meta property="og:description" content="{escape(desc)}">
    <meta property="og:image" content="{src(cover,prefix)}"><meta name="theme-color" content="#f7f8f8">
    <link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
    <link rel="preload" href="{prefix}assets/fonts/dm-sans.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="{prefix}assets/style.css"><script defer src="{prefix}assets/site.js"></script>{feature_script}</head>
    <body id="top"><a class="skip" href="#main">Skip to content</a>{header(prefix,active)}
    <main id="main">{main}</main>{footer(prefix)}{viewer() if has_viewer else ""}</body></html>'''

def portrait():
    return ('<img class="portrait" src="assets/media/mahad-portrait-216.webp" '
            'srcset="assets/media/mahad-portrait-216.webp 216w, assets/media/mahad-portrait-367.webp 367w" '
            'sizes="(max-width: 720px) 94px, 124px" width="367" height="481" '
            'alt="Portrait of Mahad Ali Khan" decoding="async">')

def introduction():
    field_tiles = []
    for key, label, position in [
        ("thesis-ground", "Ground floor", "plan"),
        ("thesis-exterior", "Entrance at dusk", "origin"),
        ("thesis-atrium", "Atrium", "atrium"),
        ("thesis-section", "Section A", "section"),
    ]:
        if position in ("plan", "section"):
            img = f'<img src="assets/media/{key}-study.webp" width="{MEDIA[key]["width"]}" height="{MEDIA[key]["height"]}" alt="">'
        else:
            img = image(key, "", sizes="(max-width: 740px) 48vw, 28vw", eager=(position == "origin"))
        field_tiles.append(f'<a class="field-tile field-{position}" data-study="{key}" href="{src(key)}" aria-label="View {label}"><figure><div class="tile-crop">{img}</div><figcaption>{label}</figcaption></figure></a>')
    return f'''<section class="intro" aria-labelledby="intro-name">
    <div class="shell intro-shell">
      <div class="intro-copy">
        <p class="intro-kicker">Architecture student <span aria-hidden="true">/</span> {CITY}, Pakistan</p>
        <h1 id="intro-name">Mahad<br> Ali Khan<span aria-hidden="true">.</span></h1>
        <div class="intro-bio">
          {portrait()}
          <div>
            <p>I study architecture at UET Peshawar’s Abbottabad Campus. At Arteffect Consultants, I helped draft plans and prepare 3D models for client presentations.</p>
            <a href="profile.html" class="bio-link">Profile & experience {ARROW}</a>
          </div>
        </div>
        <div class="intro-actions">
          <a class="line-action" href="#featured">View featured work <span class="line-arrow" aria-hidden="true"></span></a>
          <a class="cv-action" href="{PDF}" download>Download CV {DOWNLOAD}</a>
        </div>
      </div>
      <div class="field" role="group" aria-label="TradeScape study images">
        <div class="field-credit"><strong>TradeScape</strong><span>Mini thesis</span></div>
        <div class="field-surface">{''.join(field_tiles)}</div>
      </div>
    </div></section>'''

def featured_project(p):
    plates = [
        ("thesis-exterior", "Exterior", "Façade at dusk", "Vertical fins follow the curved edge of each floor, opening around the entrance.", False),
        ("thesis-ground", "Ground floor", "Around the atrium", "The café and administration spaces face one another across the planted center.", True),
        ("thesis-section", "Section A", "Stepping outward", "Read from the ground up. Each floor projects farther beyond the one below it.", True),
        ("thesis-atrium", "Atrium", "Inside the atrium", "Gallery edges trace the opening above a planted court. The roof brings light into its center.", False),
    ]
    slides, tabs, drawings = [], [], []
    for i, (key, label, title, caption, drawing) in enumerate(plates):
        slides.append(dict(key=key, title=title, caption=caption, alt=label_for(p, key), paper=drawing, src=src(key),
                           srcset=", ".join(f"{src(key,width=w)} {w}w" for w in MEDIA[key]["sizes"])))
        tabs.append(f'<button type="button" data-plate="{i}" aria-pressed="{str(i == 0).lower()}"><small aria-hidden="true">{i + 1:02}</small>{label}</button>')
        if drawing:
            drawings.append(f'<a hidden data-drawing="{i}" data-view data-title="{label_for(p, key)}" href="{src(key)}">Enlarge drawing {ARROW}</a>')
    first = slides[0]
    return f'''<section id="featured" aria-labelledby="hero-name" data-feature>
      <div class="story-frame">
        <figure class="elevation-underlay" aria-hidden="true"><figcaption>South elevation</figcaption>
          {image("thesis-south", "", sizes="(max-width: 740px) 100vw, 75vw")}
        </figure>
        <div class="plate">
          <div class="hero-picture" data-index="0">{image(p["cover"], first["alt"], sizes="100vw")}</div>
          <header class="plate-mast"><div><p class="eyebrow">Featured mini thesis</p><h2 id="hero-name">{p["title"]}</h2></div>
            <div class="transport" hidden><span id="slide-number">01 / 04</span><button id="play-plates" type="button" aria-label="Pause automatic views"><span aria-hidden="true"></span></button></div>
          </header>
          <div class="plate-notes"><div class="plate-type"><h3 id="slide-name">{first["title"]}</h3></div><div class="plate-detail"><p id="slide-caption">{first["caption"]}</p>{''.join(drawings)}</div></div>
        </div>
      </div>
      <div class="feature-foot shell">
        <div class="chapters" role="group" aria-label="TradeScape views" hidden>{''.join(tabs)}</div>
        <div class="slide-controls" hidden><button type="button" class="round" id="slide-prev" aria-label="Previous project view">←</button><button type="button" class="round" id="slide-next" aria-label="Next project view">→</button></div>
        <a class="line-action" href="work/{p["slug"]}.html">Explore project <span class="line-arrow" aria-hidden="true"></span></a>
      </div>
      <span class="sr-only" role="status" id="plate-status"></span>
      <script type="application/json" id="slide-data">{json.dumps(slides)}</script>
    </section>'''

def homepage():
    cards = []
    for i,p in enumerate(PROJECTS,1):
        key = "thesis-angle" if i==1 else p["cover"]
        cards.append(f'''<article class="project-card" data-category="{p["category"]}">
        <a href="work/{p["slug"]}.html"><div class="card-media">{image(key,label_for(p,key))}</div>
        <div class="card-caption"><div class="card-type">{p["kind"]}</div><div class="card-title"><h3>{p["title"]}</h3>{ARROW}</div></div></a></article>''')
    filters="".join(f'<button type="button" class="filter" data-filter="{f}" aria-pressed="{str(f=="All").lower()}">{f}</button>' for f in ["All","Architecture","Interiors","Landscape","Technical"])
    gallery=f'''<section class="shell work-section" id="work" tabindex="-1"><div class="work-top"><h2>Selected work<span class="total" id="project-count">08</span></h2>
    <div class="layout-controls" aria-label="Project layout"><button id="grid" aria-label="Grid view" aria-pressed="true"><i class="grid-icon"></i></button><button id="list" aria-label="List view" aria-pressed="false"><i class="list-icon"></i></button></div></div>
    <div class="filters" aria-label="Filter projects">{filters}</div><span class="sr-only" id="filter-status" role="status"></span>
    <div class="project-grid">{"".join(cards)}</div></section>'''
    story = '<div class="motion-story">' + introduction() + featured_project(PROJECTS[0]) + '</div>'
    return document("Architecture Portfolio", "Architecture portfolio of Mahad Ali Khan in Peshawar. Explore architecture, landscape, interiors and technical drawings.",story+gallery, has_viewer=True, feature=True)

def view_link(key,title,inner, cls=""):
    return f'<a class="{cls}" data-view href="{src(key,"../")}" data-title="{escape(title)}" aria-label="Enlarge {escape(title)}">{inner}</a>'

def sheet_gallery(sheets):
    if not sheets:return ""
    first=[]
    for key,title,caption in sheets[:2]:
        preview=image(key,title,"../")
        link=view_link(key,title,preview+'<span class="enlarge" aria-hidden="true">⤢</span>',"drawing")
        first.append(f'<figure>{link}<figcaption><strong>{title}</strong><span>{caption}</span></figcaption></figure>')
    more=[]
    for key,title,_ in sheets[2:]:
        more.append(view_link(key,title,f'<span>{title}</span><span aria-hidden="true">↗</span>',"sheet-link"))
    return f'''<section class="case-block"><div class="section-title"><h2>Drawings</h2><span class="total">{len(sheets):02}</span></div>
    <div class="drawings">{"".join(first)}</div><div class="sheets">{"".join(more)}</div></section>'''

def project_page(p,i):
    key=p["cover"]
    top=f'''<div class="shell case-top"><a class="back" href="../index.html#work">← &nbsp; All work</a><div class="case-heading"><div><p class="eyebrow"><i class="pip"></i>{p["kind"]}</p><h1>{p["title"]}</h1></div><span class="case-no">Project {i+1:02} / {len(PROJECTS):02}</span></div>
    <div class="case-cover {'paper' if p['category']=='Technical' else ''}">{image(key,label_for(p,key),"../",sizes="96vw",eager=True)}</div>
    <div class="case-intro"><div><p class="eyebrow">Project overview</p><p class="project-text">{p["summary"]}</p></div>
    <dl><dt>Discipline</dt><dd>{p["category"]}</dd><dt>Focus</dt><dd>{p["focus"]}</dd>'''
    if p.get("credit"):top+=f'<dt>Project credit</dt><dd>{p["credit"]}</dd>'
    top+='</dl></div>'
    figures=[]
    for key,title in p["images"][1:]:
        figures.append(f'<figure>{view_link(key,title,image(key,title,"../"),"gallery-img")}<figcaption>{title}</figcaption></figure>')
    gallery = ('<section class="case-block"><div class="section-title"><h2>Project views</h2></div><div class="views">'+''.join(figures)+'</div></section>') if figures else ''
    other=PROJECTS[(i+1)%len(PROJECTS)]
    end=f'''<div class="case-end"><a class="next-project" href="{other["slug"]}.html"><span class="eyebrow">Next project</span><strong>{other["title"]} {RIGHT}</strong></a><a class="text-link" href="../profile.html">Profile & CV {ARROW}</a></div></div>'''
    return document(p["title"],p["summary"],top+sheet_gallery(p["sheets"])+gallery+end,"../",cover=p["cover"],has_viewer=True)

def cv_group(title, body):
    return f'<section class="cv-group"><h2>{title}</h2><div>{body}</div></section>'

def profile():
    intro=f'''<div class="shell profile"><div class="profile-head"><p class="eyebrow"><i class="pip"></i> Profile & CV</p><div class="profile-identity">{portrait()}<h1>{NAME}</h1></div>
    <p class="lead">Architecture student based in Peshawar, working across architectural design, drawing and visualization.</p>
    <div class="profile-actions"><a class="primary" href="{PDF}" download>Download CV {DOWNLOAD}</a><a class="text-link" href="mailto:{EMAIL}">{EMAIL} {ARROW}</a></div></div>'''
    exp=''.join(f'<div class="resume-row"><small>{dates}</small><h3>{firm}</h3><p>{text}</p></div>' for dates,firm,text in EXPERIENCE)
    edu=''.join(f'<div class="resume-row"><small>{dates}</small><h3>{degree}</h3><p>{school}</p></div>' for dates,degree,school in EDUCATION)
    def items(values):return '<ul class="plain-list">'+''.join(f'<li>{v}</li>' for v in values)+'</ul>'
    groups=''.join(cv_group(t,v) for t,v in [('Experience',exp),('Education',edu),('Software',items(SKILLS)),('Languages',items(LANGUAGES)),('Workshops',items(WORKSHOPS)),('Activities',items(ACTIVITIES)),('Interests',items(INTERESTS))])
    return document("Profile & CV","Education, work experience and contact details for Mahad Ali Khan, architecture student in Peshawar.",intro+groups+'</div>',active="Profile")

if __name__ == "__main__":
    (ROOT/"index.html").write_text(homepage())
    (ROOT/"profile.html").write_text(profile())
    for i,project in enumerate(PROJECTS):
        (ROOT/"work"/(project["slug"]+".html")).write_text(project_page(project,i))
