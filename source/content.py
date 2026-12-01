"""Portfolio copy and media, in project index order."""
NAME = "Mahad Ali Khan"
EMAIL = "mahadali4472@gmail.com"
CITY = "Peshawar"
EDUCATION = [
    ("2022–2027", "B. Architecture", "UET Peshawar, Abbottabad Campus"),
    ("2019–2021", "Intermediate", "Islamia College Peshawar"),
    ("2015–2019", "Matriculation", "Warsak Model School and College, Peshawar"),
]
EXPERIENCE = [
    ("Dec 2023 – Feb 2024", "Arteffect Consultants, Peshawar",
     "Assisted with architectural drafting in AutoCAD, Revit and SketchUp. Prepared 3D models and presentation renders, organized project documentation, and studied construction and site details."),
    ("Dec 2022 – Feb 2023", "Arteffect Consultants, Peshawar",
     "Assisted with AutoCAD drawings, organized project files and plans, and studied construction techniques and site details."),
]
SKILLS = ["AutoCAD", "Revit", "SketchUp", "Lumion", "Adobe Photoshop"]
LANGUAGES = ["English", "Urdu", "Pashto"]
WORKSHOPS = ["Analyze, Transform and Translate", "Junk Art Competition"]
ACTIVITIES = ["Youth Impact alumnus", "Markhor ’24 participant", "Member, Qalb Welfare Society", "Member, Character Building Society"]
INTERESTS = ["Travel and exploration", "Hiking", "Swimming", "Sketching"]

PROJECTS = [
 dict(slug="tradescape",title="TradeScape",category="Architecture",kind="Mini thesis",cover="thesis-exterior",
      summary="A curved façade of vertical fins wraps a central atrium. In plan, the café and administration spaces meet at its edge. In section, the floors step outward toward the roof.",
      credit="Architecture, drawings and visualization by Mahad Ali Khan.",focus="Atrium and façade",
      images=[("thesis-exterior","Entrance at dusk"),("thesis-angle","Oblique exterior"),("thesis-front","Front elevation at dusk"),("thesis-atrium","Inside the atrium")],
      sheets=[("thesis-ground","Ground floor","The atrium sits between the café and administration."),("thesis-section","Building section A","The upper floors extend beyond the lower floors on each side of the central space."),("thesis-first","First floor",""),("thesis-second","Second floor",""),("thesis-third","Third floor",""),("thesis-fourth","Fourth floor",""),("thesis-section2","Building section B",""),("thesis-south","South elevation",""),("thesis-west","West elevation","")]),
 dict(slug="montessori-school",title="Montessori School",category="Architecture",kind="Hand drawing",cover="school-axon",
      summary="Circular teaching spaces stack above a curved plinth. Hand-colored plans trace the rooms and connecting paths, while an isometric drawing shows how the volumes fit together.",
      focus="Learning spaces",images=[("school-axon","Hand-drawn isometric")],
      sheets=[("school-plan3","Level 3 plan","Color separates rooms and circulation around the stair."),("school-plan4","Level 4 plan",""),("school-plan1","Floor plan study",""),("school-section1","Hand-drawn section A",""),("school-section2","Hand-drawn section B","")]),
 dict(slug="twin-towers",title="Twin Towers",category="Architecture",kind="High-rise study",cover="tower-day",
      summary="Two rounded towers meet at a lower podium. The drawing set follows the project from its parking layout through the service level to the rooftop.",
      focus="Tower and podium",images=[("tower-day","Twin towers at street level"),("tower-night","Towers after dark"),("tower-podium","Podium and approach")],
      sheets=[("tower-master","Site plan",""),("tower-floor","Floor plate",""),("tower-parking","Parking level",""),("tower-service","Service floor",""),("tower-roof","Roof plan","")]),
 dict(slug="zanshin-oasis",title="Zanshin Oasis",category="Landscape",kind="Garden design",cover="garden-bridge",
      summary="A Japanese garden study for F‑14, Islamabad. Paths cross water, turn through planted courts and open onto pavilions. The aerial view sets these smaller spaces within the whole garden.",
      focus="Water and movement",images=[("garden-bridge","Stone bridge and pavilion"),("garden-aerial","Aerial view of the garden"),("garden-water","Planted water garden"),("garden-walk","Timber walk"),("garden-plan","Garden viewed from above")],sheets=[]),
 dict(slug="salon-interior",title="Salon Interior",category="Interiors",kind="Interior visualization",cover="interior-wide",
      summary="A sequence of mirrors, illuminated shelving and seating defines the salon. The Enscape views follow the space from the glazed storefront to the waiting area and workstations.",
      focus="Material and light",images=[("interior-wide","Salon and waiting area"),("interior-entry","Entrance and shelving"),("interior-street","Storefront and circulation"),("interior-palette","Seating and finishes")],sheets=[]),
 dict(slug="hema-hospital",title="Hema Hospital",category="Architecture",kind="Healthcare study",cover="health-front",
      summary="A planted courtyard separates the white building wings. The entrance and ground-floor plan show how pathways and clinical spaces meet at the center.",
      focus="Healthcare and circulation",images=[("health-front","Courtyard entrance"),("health-approach","Street approach"),("health-court","Terraced courtyard")],
      sheets=[("health-ground","Ground floor",""),("health-section","Building section",""),("health-first","First floor",""),("health-elevation","Elevation","")]),
 dict(slug="architecture-museum",title="Architecture Museum",category="Architecture",kind="Museum study",cover="museum-view",
      summary="Galleries radiate from an octagonal center. The master plan, floor plans and two sections explain the layout behind the steep roofs and pointed arches.",
      focus="Galleries and geometry",images=[("museum-view","Oblique exterior"),("museum-front","Museum entrance")],
      sheets=[("museum-board","Master plan and architectural drawings","The board brings the gallery arrangement, site approach, elevations and sections together.")]),
 dict(slug="daycare-documentation",title="Daycare Documentation",category="Technical",kind="Revit drawing set",cover="revit-5",
      summary="A twelve-sheet Revit set records a daycare from general arrangement to foundation details. The plans locate the classrooms and double-height lobby, followed by elevations, sections and structural sheets.",
      focus="BIM documentation",images=[],
      sheets=[(f"revit-{i}",t,"") for i,t in enumerate(["Ground floor","First floor","Elevations","Sections","3D views","Schedules","Isometric views","Lower structure","First-floor structure","Top structure","Structural section","Foundation detail"],1)]),
]
