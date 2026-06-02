#!/usr/bin/env python3
"""Generira dokumentaciju projekta (.docx) iz Algebra/Bernays predloška (hrvatski).

Struktura prati primjer kolege (Sažetak, Uvod, Razrada po 6 ishoda, Zaključak,
Literatura), footer sadrži ime autora + link na GitHub repo + broj stranice,
a mjesta za slike ostaju jasno označeni placeholderi.

Uporaba: python scripts/generate_doc.py <predlozak.docx> <izlaz.docx>
"""
import sys
import docx
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

AUTHOR = "Alen Čindrak"
REPO = "github.com/Acindr1/secure-event-ticketing-platform"

TEMPLATE = sys.argv[1] if len(sys.argv) > 1 else "project_template_algebra_bernays_EN_2025.docx"
OUTPUT = sys.argv[2] if len(sys.argv) > 2 else "Secure-Event-Ticketing-Dokumentacija.docx"

doc = docx.Document(TEMPLATE)

# ---- Očisti tijelo predloška, zadrži sectPr (margine/veličina). ----
body = doc.element.body
for child in list(body):
    if child.tag == qn('w:sectPr'):
        continue
    body.remove(child)

normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(11)
normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def _set_run_font(run, name='Times New Roman', size=11, bold=False, italic=False, mono=False, color=None):
    run.font.name = 'Courier New' if mono else name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    f = 'Courier New' if mono else name
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rfonts.set(qn(a), f)


def h1(text):
    doc.add_heading(text, level=1)


def h2(text):
    doc.add_heading(text, level=2)


def para(text, italic=False, size=11):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    _set_run_font(r, size=size, italic=italic)
    return p


def bullets(items):
    for it in items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run("•  " + it)
        _set_run_font(r, size=11)


def code(text):
    for line in text.strip("\n").split("\n"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        r = p.add_run(line if line else " ")
        _set_run_font(r, mono=True, size=9, color=RGBColor(0x1a, 0x1a, 0x1a))


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    _set_run_font(r, size=10, italic=True)
    return p


_fig = {"n": 0}


def figure(desc, howto):
    _fig["n"] += 1
    n = _fig["n"]
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"[ OVDJE UMETNI SLIKU {n} ]")
    _set_run_font(r, size=11, bold=True, color=RGBColor(0xB0, 0x00, 0x00))
    hp = doc.add_paragraph()
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hr = hp.add_run(f"(kako snimiti: {howto})")
    _set_run_font(hr, size=9, italic=True, color=RGBColor(0x80, 0x80, 0x80))
    caption(f"Slika {n}. {desc}")
    return n


def _add_borders(t):
    tblPr = t._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), '4')
        el.set(qn('w:space'), '0'); el.set(qn('w:color'), '000000')
        borders.append(el)
    tblPr.append(borders)


_tab = {"n": 0}


def table(headers, rows, cap):
    _tab["n"] += 1
    t = doc.add_table(rows=1, cols=len(headers))
    _add_borders(t)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htext in enumerate(headers):
        c = t.rows[0].cells[i]
        c.paragraphs[0].text = ""
        r = c.paragraphs[0].add_run(htext)
        _set_run_font(r, size=10, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].paragraphs[0].text = ""
            r = cells[i].paragraphs[0].add_run(str(val))
            _set_run_font(r, size=10)
    caption(f"Tablica {_tab['n']}. {cap}")
    doc.add_paragraph()


def spacer():
    doc.add_paragraph()


# ---- Footer: ime + repo (lijevo/sredina) + broj stranice (desno), s linijom. ----
def build_footer():
    section = doc.sections[0]
    footer = section.footer
    footer.is_linked_to_previous = False
    # Ukloni sve postojeće paragrafe footera iz predloška (npr. stari broj stranice).
    for extra in list(footer.paragraphs)[1:]:
        extra._p.getparent().remove(extra._p)
    p = footer.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pPr = p._p.get_or_add_pPr()
    # gornji obrub (linija iznad footera)
    pBdr = OxmlElement('w:pBdr')
    top = OxmlElement('w:top')
    top.set(qn('w:val'), 'single'); top.set(qn('w:sz'), '4')
    top.set(qn('w:space'), '4'); top.set(qn('w:color'), '000000')
    pBdr.append(top); pPr.append(pBdr)
    # tab stopovi: sredina i desno
    tabs = OxmlElement('w:tabs')
    for val, pos in (('center', '4536'), ('right', '9072')):
        tb = OxmlElement('w:tab'); tb.set(qn('w:val'), val); tb.set(qn('w:pos'), pos)
        tabs.append(tb)
    pPr.append(tabs)
    r1 = p.add_run(AUTHOR); _set_run_font(r1, size=9)
    p.add_run('\t')
    r2 = p.add_run(REPO); _set_run_font(r2, size=9)
    p.add_run('\t')
    # PAGE polje
    rp = p.add_run(); _set_run_font(rp, size=9)
    fb = OxmlElement('w:fldChar'); fb.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' PAGE '
    fe = OxmlElement('w:fldChar'); fe.set(qn('w:fldCharType'), 'end')
    rp._r.append(fb); rp._r.append(it); rp._r.append(fe)


# ============================================================================
# NASLOVNA
# ============================================================================
title = doc.add_heading('', level=0)
tr = title.add_run('Secure Event Ticketing Platform')
_set_run_font(tr, size=26, bold=True)
sub = doc.add_paragraph(); sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr = sub.add_run('Sigurna i ponovljiva isporuka višeslojne aplikacije primjenom DevOps/DevSecOps praksi')
_set_run_font(sr, size=13, italic=True)
meta = doc.add_paragraph(); meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
mr = meta.add_run(f'Kolegij: Uvod u DevOps – DevSecOps · Sveučilište Algebra Bernays\nAutor: {AUTHOR}    Repozitorij: {REPO}    Datum: ____________')
_set_run_font(mr, size=11)
spacer()

# ============================================================================
# SAŽETAK
# ============================================================================
h1('Sažetak')
para(
    "Tema ovog projekta je sigurna i ponovljiva isporuka višeslojne aplikacije za prodaju ulaznica "
    "primjenom DevOps i DevSecOps praksi. Aplikaciju čini pet servisa — web sučelje, REST API, "
    "pozadinski worker, PostgreSQL baza i Redis — koji zajedno obrađuju kupnju karata. Svaki je "
    "servis pretvoren u kontejnersku sliku izrađenu multi-stage postupkom te se pokreće pod non-root "
    "korisnikom radi manje površine napada."
)
para(
    "Isporuka je podijeljena u dvije faze. Lokalno se cijeli sustav podiže jednom naredbom kroz "
    "Podman/Docker Compose, s tajnama izdvojenima u zasebnu datoteku i trajnom pohranom baze u "
    "volumenu. Za produkciju je ista aplikacija opisana Kubernetes manifestima koji za svaki servis "
    "definiraju konfiguraciju, tajne, provjere zdravlja, ograničenja resursa, vanjski pristup i "
    "mrežnu segmentaciju."
)
para(
    "Sigurnosne su provjere ugrađene u automatizirani CI/CD proces (GitHub Actions) koji gradi slike, "
    "skenira ih alatom Trivy i objavljuje tek ako nema visokih ili kritičnih ranjivosti. Uz priložen "
    "runbook za incidente, krajnji je rezultat standardiziran, ponovljiv i otporniji način isporuke "
    "aplikacije, neovisan o okruženju u kojem se pokreće."
)

# ============================================================================
# UVOD
# ============================================================================
h1('Uvod')
para(
    "Ovaj projekt rješava praktičan zadatak: kako aplikaciju sastavljenu od više servisa dovesti od "
    "programerova računala do produkcije tako da svugdje radi jednako i sigurno. U klasičnom razvoju "
    "tu nastaje poznat problem — softver radi na razvojnom računalu, a na poslužitelju zakaže zbog "
    "drukčije konfiguracije ili ovisnosti. DevOps pristup to rješava automatizacijom i "
    "standardizacijom cijelog puta isporuke, uz sigurnost ugrađenu u svaki korak umjesto kao naknadnu "
    "provjeru (DevSecOps)."
)
para(
    "Ranije se izolacija aplikacija postizala virtualnim strojevima, no oni su zahtjevni: svaki sa "
    "sobom nosi operacijski sustav, dugo se podiže i troši puno resursa. Kontejneri postižu sličnu "
    "izolaciju dijeljenjem jezgre domaćina pa su znatno manji, brži i prenosivi. Zato su kontejneri "
    "(Podman), njihova orkestracija u Kubernetesu i automatizacija isporuke (CI/CD) postali uobičajen "
    "način rada za ovakve, na servise podijeljene aplikacije."
)
para(
    "Rješenje je izvedeno u dvije faze. U prvoj je cijela aplikacija kontejnerizirana i pokrenuta "
    "lokalno jednom naredbom (Compose), a u drugoj prenesena u Kubernetes pomoću deklarativnih "
    "manifesta. Sigurnost pritom nije smanjena: slike se grade minimalne i bez root ovlasti, "
    "automatski se skeniraju tijekom isporuke, a tajne se drže izvan izvornog koda. Razrada koja "
    "slijedi organizirana je po ishodima učenja (I1–I6)."
)

# ============================================================================
# RAZRADA
# ============================================================================
h1('Razrada')

# ---- ISHOD 1 ----
h2('Arhitektura aplikacije i usporedba s virtualnim strojevima (Ishod 1)')
para(
    "Secure Event Ticketing Platform sastoji se od pet servisa, od kojih svaki ima jednu jasno "
    "definiranu odgovornost. Frontend (vrata 3000) servira HTML/JS sučelje. API (vrata 8080) prima "
    "zahtjeve za kupnju, validira ih i gura narudžbe u Redis red čekanja. Worker čita iz tog reda i "
    "upisuje obrađene narudžbe u PostgreSQL. Takva podjela namjerno razdvaja HTTP zahtjev od obrade: "
    "API odmah vraća potvrdu korisniku, a worker obrađuje narudžbe u pozadini. Tablica 1 prikazuje "
    "servise i njihove uloge."
)
table(
    ["Servis", "Tehnologija", "Uloga", "Vrata"],
    [
        ["frontend", "Node.js / Express", "Servira web sučelje i /config", "3000"],
        ["api", "Node.js / Express", "REST API: eventi, kupnja, health/ready", "8080"],
        ["worker", "Node.js", "Čita Redis red, upisuje u bazu", "—"],
        ["postgres", "PostgreSQL 16", "Trajna pohrana narudžbi", "5432"],
        ["redis", "Redis 7", "Red narudžbi / cache", "6379"],
    ],
    "Odabir servisa i njihove uloge",
)
para(
    "Tok podataka je sljedeći: korisnik šalje HTTP POST /tickets/purchase, API validira zahtjev i "
    "gura JSON narudžbu na Redis listu ticket_orders te odmah vraća potvrdu sa statusom „queued“. "
    "Worker blokira na BRPOP, čita narudžbu i upisuje je u PostgreSQL sa statusom „processed“; status "
    "se može provjeriti kroz GET /tickets/orders izravno iz baze. Servisi se pronalaze po imenu — "
    "lokalno preko zajedničke Compose mreže, a u produkciji preko DNS-a Kubernetes servisa. Aplikacija "
    "u radu prikazana je na Slici 1."
)
figure("Aplikacija u radu — kupnja ulaznice u web sučelju i JSON odgovor s orderId",
       "u pregledniku otvori http://localhost:3000, odaberi event i klikni Purchase; snimi karticu s odgovorom (Win+Shift+S)")
para(
    "Budući da su svi servisi stateless Node.js procesi koji ne trebaju vlastiti operacijski sustav "
    "ni hardversku izolaciju, umjesto virtualnih strojeva koriste se kontejneri. Tablica 2 uspoređuje "
    "ta dva pristupa."
)
table(
    ["Svojstvo", "Virtualni strojevi", "Kontejneri"],
    [
        ["Izolacija", "Cijeli gost OS na hipervizoru", "Dijeljena jezgra domaćina (namespace/cgroup)"],
        ["Veličina", "Više GB", "Desetci do par stotina MB"],
        ["Pokretanje", "Desetci sekundi do minute", "Manje od sekunde do sekunde"],
        ["Gustoća / resursi", "Niža, veća potrošnja", "Visoka, mala potrošnja"],
        ["Prenosivost", "Ovisi o hipervizoru", "Ista OCI slika svugdje radi jednako"],
    ],
    "Usporedba virtualnih strojeva i kontejnera",
)
para(
    "Najvrjednija prednost u praksi je identičnost okruženja: ista OCI slika koja se lokalno pokreće "
    "Podmanom ide i na Kubernetes, što virtualni stroj ne jamči jer ovisi o konfiguraciji hipervizora. "
    "Kao container engine odabran je Podman jer radi bez pozadinskog procesa i bez root ovlasti, čime "
    "se smanjuje površina napada. To odgovara ciljevima sigurnosti i ograničenim resursima razvojnog "
    "računala. Tehnološki stack aplikacije prikazuje Tablica 3."
)
table(
    ["Sloj", "Tehnologija"],
    [
        ["Aplikacija", "Node.js 22, Express"],
        ["Pristup podacima", "pg (PostgreSQL klijent), redis"],
        ["Baza / red", "PostgreSQL 16, Redis 7"],
        ["Kontejnerizacija", "Podman / Docker, multi-stage Containerfile"],
        ["Lokalno okruženje", "Podman/Docker Compose"],
        ["Orkestracija", "Kubernetes (minikube)"],
        ["CI/CD i sigurnost", "GitHub Actions, Trivy"],
    ],
    "Tehnološki stack aplikacije",
)

# ---- ISHOD 2 ----
h2('Sigurno upravljanje kontejnerskim slikama (Ishod 2)')
para(
    "Tri vlastite slike (frontend, API i worker) grade se po istim sigurnosnim načelima. Svaka koristi "
    "multi-stage build: u prvoj se fazi dohvaćaju samo produkcijske ovisnosti (npm ci iz fiksiranog "
    "package-lock.json), a u drugu, minimalnu fazu kopira se isključivo gotov kod i moduli bez build "
    "alata. Bazna slika je fiksirana (node:22-alpine), a .dockerignore izuzima .env, .git i "
    "node_modules iz konteksta gradnje. Containerfile API servisa prikazan je na Slici 2."
)
figure("Containerfile API servisa (multi-stage, non-root)",
       "otvori datoteku api/Containerfile u editoru (ili `cat api/Containerfile` u WSL-u) i snimi sadržaj")
para(
    "Slika se pokreće kao ugrađeni neprivilegirani korisnik node (UID 1000) umjesto roota, čime se "
    "ograničava šteta u slučaju proboja; datoteke se kopiraju s --chown=node:node, a NODE_ENV=production "
    "isključuje razvojne ovisnosti. Dodatno je iz runtime sloja uklonjen npm jer nije potreban za "
    "pokretanje aplikacije. Minimalnu veličinu slike i pokretanje kao neprivilegirani korisnik "
    "potvrđuje Slika 3."
)
figure("Minimalna slika i non-root korisnik",
       "u WSL-u: `podman images | grep ticketing` (veličina) i `podman run --rm ticketing-api:local id` (uid=1000 node); snimi terminal")
para(
    "Skeniranje ranjivosti i evidencija: slike i konfiguracija provjeravaju se alatom Trivy na tri "
    "razine — konfiguracija Containerfilea, ranjivosti slike i procurene tajne u kodu. Rezultati su "
    "sažeti u Tablici 4, a potpuno se izvješće čuva u repozitoriju (docs/security/image-scan-report.md) [4]. "
    "Skeniranje slike bez visokih i kritičnih ranjivosti prikazuje Slika 4."
)
table(
    ["Slika", "Bazna slika", "CRITICAL", "HIGH", "Gate"],
    [
        ["ticketing-api", "node:22-alpine", "0", "0", "PROLAZ"],
        ["ticketing-worker", "node:22-alpine", "0", "0", "PROLAZ"],
        ["ticketing-frontend", "node:22-alpine", "0", "0", "PROLAZ"],
    ],
    "Rezultati sigurnosnog skeniranja (Trivy, nakon remediacije)",
)
figure("Trivy skeniranje slike — 0 HIGH/CRITICAL ranjivosti",
       "u WSL-u: `trivy image --severity HIGH,CRITICAL ticketing-api:local` (ili otvori docs/security/trivy-api.txt); snimi terminal")
para(
    "U prvom je prolazu skeniranje otkrilo dva nalaza: HIGH ranjivost (ReDoS) u alatu npm priloženom "
    "uz baznu sliku te MEDIUM ranjivost u biblioteci uuid. Oba su otklonjena — npm je uklonjen iz "
    "runtime sloja, a uuid nadograđen na verziju 11.1.1 — nakon čega skeniranje prijavljuje nula "
    "visokih i kritičnih ranjivosti. Iste se naredbe izvode i u CI/CD pipelineu kao quality gate prije "
    "objave slike. Slike se označavaju nepromjenjivim git SHA tagom i pomičnim latest tagom; latest se "
    "u produkciji ne koristi, a objava u registar slijedi tek nakon uspješnog skeniranja."
)

# ---- ISHOD 3 ----
h2('Ubrzana isporuka aplikacije (Ishod 3)')
para(
    "Isporuka je automatizirana kroz CI/CD pipeline u GitHub Actionsima koji se pokreće na svaki push "
    "u granu main, na verzijske tagove i na pull requestove. Za svaki servis (api, frontend, worker) "
    "pipeline prolazi iste korake: instalacija ovisnosti i provjera koda, sigurnosno skeniranje, "
    "izgradnja slike te objava u registar [6]. Prije toga, lokalno razvojno okruženje omogućuje "
    "pokretanje cijelog stacka jednom naredbom (Slika 5)."
)
figure("Lokalni stack pokrenut kroz Compose (svih pet servisa, health-checkovi)",
       "u WSL-u: `cd .../secure-event-ticketing && podman ps`; snimi terminal sa svih 5 kontejnera (healthy)")
para(
    "Standardiziran i ponovljiv deployment: ista OCI slika koja prođe pipeline koristi se "
    "nepromijenjena u svim okruženjima — lokalno kroz Compose, a u produkciji kroz Kubernetes "
    "manifeste (kubectl apply -f k8s/). Bazne su slike fiksirane, build je determinističan kroz "
    "multi-stage Containerfile i fiksirani package-lock.json, a Trivy zaustavlja objavu u slučaju "
    "visokih/kritičnih ranjivosti — neispravna slika nikad ne dospije u registar. Uspješan prolaz "
    "pipelinea prikazan je na Slici 6, a objavljene slike u registru na Slici 7."
)
figure("Uspješan CI/CD pipeline (test, build, Trivy skeniranje i objava)",
       "na GitHubu otvori karticu Actions → zadnje (zeleno) izvođenje; snimi popis poslova")
figure("Objavljene slike u GitHub Container Registryju (GHCR)",
       "na GitHubu: profil → Packages → ticketing-api/worker/frontend; snimi popis paketa")
table(
    ["Faza", "Radnja", "Rezultat"],
    [
        ["Test", "npm ci, provjera koda, npm audit (prod)", "Ispravan i provjeren kod"],
        ["Build", "Multi-stage izgradnja runtime slike", "Minimalna OCI slika"],
        ["Skeniranje (gate)", "Trivy: ranjivosti slike (HIGH/CRITICAL)", "Objava samo ako je čisto"],
        ["Objava", "Push u GHCR (SHA + latest)", "Sljedive, nepromjenjive slike"],
        ["IaC/tajne", "Trivy config + secret scan", "Provjera manifesta i tajni"],
    ],
    "Faze CI/CD pipelinea i rezultati",
)

# ---- ISHOD 4 ----
h2('Primjena DevSecOps metodologije (Ishod 4)')
para(
    "DevSecOps znači da su sigurnosne provjere ugrađene u sam proces isporuke, a ne provedene "
    "naknadno. Najvažnija je kontrola quality gate: ako bilo koja provjera nađe ozbiljan problem, "
    "pipeline pada i slika se ne objavljuje. U pipeline su ugrađene tri razine skeniranja alatom "
    "Trivy — provjera konfiguracije Containerfilea i manifesta, skeniranje izvornog koda na procurene "
    "tajne te skeniranje ranjivosti izgrađene slike. Sve se izvode automatski na svaki push i pull "
    "request, prije objave slike."
)
para(
    "Tajne i konfiguracija bez hardcodinga: lozinke i tajne nikada nisu u kodu ni u slikama. Lokalno "
    "dolaze iz .env datoteke koja je u .gitignore, u CI-ju se koristi ugrađeni GITHUB_TOKEN umjesto "
    "osobnih ključeva, a u produkciji Kubernetes Secret objekti. Da prava .env datoteka nije završila "
    "na GitHubu vidljivo je na Slici 8."
)
figure("Tajne nisu u repozitoriju (u gitu samo .env.example, .env je ignoriran)",
       "na GitHubu pokaži da postoji .env.example ali ne .env, te .gitignore koji sadrži .env; snimi")
para(
    "Obrazloženje alata i praksi: kao DevSecOps alat odabran je Trivy jer je otvorenog koda, brz i "
    "jednim alatom pokriva tri vrste provjera (konfiguracija, tajne, ranjivosti). GitHub Actions "
    "koristi se kao CI/CD platforma jer je izravno integriran s repozitorijem. Primijenjena su i "
    "načela najmanjih ovlasti (namjenski ServiceAccount) te nepromjenjivih oznaka slika. Svaki je "
    "nalaz skeniranja zabilježen i otklonjen te ponovno provjeren; nalaze i korektivne mjere sažima "
    "Tablica 6."
)
table(
    ["Nalaz", "Težina", "Korektivna mjera", "Status"],
    [
        ["picomatch ReDoS (uz npm u baznoj slici)", "HIGH", "Uklonjen npm iz runtime sloja", "Riješeno (0)"],
        ["uuid 10.0.0 (CVE-2026-41907)", "MEDIUM", "Nadogradnja na uuid 11.1.1", "Riješeno (0)"],
    ],
    "Nalazi sigurnosnih provjera i korektivne mjere",
)

# ---- ISHOD 5 ----
h2('Rješavanje problema isporuke (Ishod 5)')
para(
    "Pri isporuci se redovito javljaju problemi koje treba brzo dijagnosticirati i otkloniti. "
    "Primijenjen je sustavan troubleshooting postupak: provjera zdravlja (/healthz, /readyz), provjera "
    "stanja servisa (kubectl get pods, podman ps), pregled logova, lokalizacija uzroka, korektivna "
    "mjera te validacija. Postupak i scenariji dokumentirani su u runbooku (docs/runbook.md u "
    "repozitoriju), prikazanom na Slici 9."
)
figure("Runbook za incidente (docs/runbook.md) na GitHubu",
       "na GitHubu otvori docs/runbook.md; snimi prikaz s incidentnim scenarijima")
para(
    "Aplikacija je projektirana otpornom na prolazne kvarove. Endpoint /readyz aktivno provjerava "
    "bazu i Redis te pri njihovom kvaru vraća 503 not-ready, čime ga Kubernetes prestaje slati promet "
    "dok se servis ne oporavi. Budući da se narudžbe spremaju u Redis red, prolazni pad baze ne "
    "uzrokuje gubitak podataka — worker isprazni zaostatak čim PostgreSQL ponovno postane zdrav. Uz "
    "to, rolling update s parametrom maxUnavailable=0 sprječava da neispravno novo izdanje obori "
    "uslugu (vidi Ishod 6). Glavni incidentni scenariji sažeti su u Tablici 7 i u runbooku slijede "
    "jedinstven obrazac: simptom, dijagnostika, vjerojatni uzrok, korektivna mjera i validacija."
)
table(
    ["Incident", "Dijagnostika", "Korektivna mjera"],
    [
        ["Pad baze podataka", "kubectl logs, /readyz 503", "Oporavak baze; narudžbe čekaju u redu, bez gubitka"],
        ["Loš image tag", "kubectl describe (ImagePull/CrashLoop)", "kubectl rollout undo (povratak na prethodnu)"],
        ["Neispravan Secret", "logovi: auth failed", "Ispravak Secreta + rollout restart"],
        ["Ingress nedostupan", "kubectl get ingress, /etc/hosts", "Provjera ingress kontrolera i NetworkPolicy"],
        ["Narudžbe se ne obrađuju", "logovi workera, redis LLEN", "Restart/popravak workera"],
    ],
    "Incidentni scenariji isporuke i njihovo rješavanje",
)

# ---- ISHOD 6 ----
h2('Orkestracija u Kubernetes okruženju (Ishod 6)')
para(
    "Druga faza projekta isporučuje istu aplikaciju u orkestrirano Kubernetes okruženje. Svi su "
    "servisi opisani deklarativnim manifestima (mapa k8s/) i postavljaju se jednom naredbom "
    "(kubectl apply -f k8s/). Aplikacija je deployana na lokalni klaster (minikube) gdje su svi podovi "
    "u stanju Running/Ready (Slika 10) [3]."
)
figure("Svi servisi deployani na Kubernetes (podovi Running/Ready)",
       "u WSL-u: `kubectl -n ticketing get pods`; snimi terminal (postgres, redis, api×2, worker, frontend×2)")
para(
    "Za servise su definirane provjere živosti (liveness) i spremnosti (readiness) — API i frontend "
    "preko HTTP točaka /healthz i /readyz, baza i Redis preko exec provjera — pa Kubernetes sam "
    "ponovno pokreće nezdrave podove i šalje promet samo spremnima. Svaki kontejner ima i resource "
    "requests te limite CPU-a i memorije, čime se sprječava da jedan servis iscrpi klaster (Slika 11)."
)
figure("Liveness/readiness probe i resource zahtjevi/limiti",
       "u WSL-u: `kubectl -n ticketing describe deploy api | grep -A3 -E 'Liveness|Readiness|Limits|Requests'`; snimi")
para(
    "Vanjski pristup omogućen je kroz Ingress (nginx): putanja / vodi na frontend, a /api na API "
    "servis. Time je prema van izložen samo jedan kontrolirani ulaz, dok baza i Redis ostaju dostupni "
    "isključivo unutar klastera (Slika 12)."
)
figure("Vanjski pristup kroz Ingress",
       "u WSL-u: `kubectl -n ticketing get ingress` i `curl -H \"Host: ticketing.local\" http://$(minikube ip):<nodeport>/api/healthz`; snimi")
para(
    "Sigurnosni minimum produkcije: lozinka baze čuva se u Kubernetes Secret objektu (nije u kodu), "
    "podovi koriste namjenski ServiceAccount s minimalnim ovlastima i bez montiranja API tokena "
    "(least-privilege), a NetworkPolicy pravila segmentiraju promet tako da bazi i Redisu smiju "
    "pristupiti samo API i worker (Slika 13)."
)
figure("Secret, ServiceAccount i NetworkPolicy segmentacija",
       "u WSL-u: `kubectl -n ticketing get secret,serviceaccount,networkpolicy`; snimi terminal")
para(
    "Ažuriranje je bez prekida rada (rolling update): Kubernetes zamjenjuje podove postupno uz "
    "maxUnavailable=0. U slučaju lošeg izdanja stari podovi nastavljaju posluživati promet, a izdanje "
    "se jednom naredbom vraća na prethodno (rollback). Slika 14 prikazuje rolling update i rollback, a "
    "Tablica 8 povezuje Kubernetes objekte s pojedinim zahtjevima produkcijskog okruženja."
)
figure("Rolling update i rollback (kubectl rollout status / history / undo)",
       "u WSL-u: `kubectl -n ticketing set image deploy/api api=ticketing-api:v2`, `kubectl -n ticketing rollout status deploy/api`, `kubectl -n ticketing rollout history deploy/api`, `kubectl -n ticketing rollout undo deploy/api`; snimi")
table(
    ["Zahtjev produkcije", "Kubernetes objekt / mehanizam"],
    [
        ["Konfiguracija i tajne", "ConfigMap + Secret (bez hardcodinga)"],
        ["Provjere zdravlja", "liveness/readiness probe (HTTP i exec)"],
        ["Ograničenja resursa", "resources.requests i resources.limits"],
        ["Vanjski pristup", "Ingress (/ → frontend, /api → API)"],
        ["Najmanje ovlasti", "ServiceAccount + RBAC, bez automount tokena"],
        ["Segmentacija mreže", "NetworkPolicy (default-deny + allow)"],
        ["Isporuka bez prekida", "RollingUpdate (maxUnavailable=0) + rollback"],
    ],
    "Kubernetes objekti po zahtjevima produkcije",
)
para(
    "Time je aplikacija u produkciji orkestrirana uz provjere zdravlja, ograničenja resursa, "
    "kontrolirani vanjski pristup, upravljanje tajnama, segmentaciju mreže te siguran postupak "
    "ažuriranja i povrata na prethodnu verziju."
)

# ============================================================================
# ZAKLJUČAK
# ============================================================================
h1('Zaključak')
para(
    "U projektu je izrađena i isporučena sigurna višeslojna aplikacija kroz cijeli DevOps/DevSecOps "
    "ciklus. Opisano je pet servisa i njihove uloge, tok podataka i međuservisna komunikacija te je "
    "obrazložen odabir kontejnerskog pristupa u odnosu na virtualne strojeve. Izrađene su sigurne "
    "kontejnerske slike — multi-stage, minimalne i bez root ovlasti — uz skeniranje alatom Trivy i "
    "definiranu politiku tagiranja i objave. Isporuka je automatizirana CI/CD pipelineom koji gradi, "
    "skenira i objavljuje slike samo kad nema visokih i kritičnih ranjivosti, čime su sigurnosne "
    "kontrole ugrađene u sam proces (DevSecOps). Aplikacija je zatim orkestrirana na Kubernetesu uz "
    "provjere zdravlja, ograničenja resursa, kontrolirani vanjski pristup kroz Ingress, upravljanje "
    "tajnama, RBAC i mrežnu segmentaciju te demonstrirano ažuriranje bez prekida rada i povrat na "
    "prethodnu verziju. Krajnji je rezultat standardiziran, ponovljiv i sigurniji način isporuke "
    "aplikacije, neovisan o okruženju u kojem se pokreće."
)

# ============================================================================
# LITERATURA
# ============================================================================
h1('Literatura')
refs = [
    "[1]  Sveučilište Algebra Bernays. Uvod u DevOps – DevSecOps (predavanja: kontejneri, slike, Kubernetes, probe, mreža).",
    "[2]  Podman Documentation. Dostupno na: https://docs.podman.io/",
    "[3]  Kubernetes Documentation. Dostupno na: https://kubernetes.io/docs",
    "[4]  Trivy Documentation (Aqua Security). Dostupno na: https://trivy.dev/",
    "[5]  Open Container Initiative (OCI). Dostupno na: https://opencontainers.org/",
    "[6]  GitHub Actions Documentation. Dostupno na: https://docs.github.com/en/actions",
    "[7]  Sveučilište Algebra Bernays. Projekt — Secure Event Ticketing Platform (projektni zadatak).",
]
for r in refs:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(r); _set_run_font(run, size=11)

build_footer()
doc.save(OUTPUT)
print("Spremljeno:", OUTPUT, "| slika:", _fig["n"], "| tablica:", _tab["n"])
