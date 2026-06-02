#!/usr/bin/env python3
"""Generira dokumentaciju projekta (.docx) iz Algebra/Bernays predloška (hrvatski).

Otvara službeni predložak (nasljeđuje margine/sekciju/stilove), briše uputni
sadržaj i upisuje izvješće projekta. Mjesta za slike ostaju jasno označeni
placeholderi koje student popunjava svojim screenshotovima.

Uporaba:
    python scripts/generate_doc.py <predlozak.docx> <izlaz.docx>
"""
import sys
import docx
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---- Trivy rezultati iz stvarnog skeniranja (Faza B). ----
TRIVY = {
    "api":      {"base": "node:22-alpine", "crit": "0", "high": "0", "med": "0", "low": "0", "gate": "PROLAZ"},
    "worker":   {"base": "node:22-alpine", "crit": "0", "high": "0", "med": "0", "low": "0", "gate": "PROLAZ"},
    "frontend": {"base": "node:22-alpine", "crit": "0", "high": "0", "med": "0", "low": "0", "gate": "PROLAZ"},
}
CONFIG_SCAN = "informativno (CI ne pada na tome) — Trivy predlaže napredna ojačanja izvan opsega kolegija"
SECRET_SCAN = "0 pronađenih tajni"

TEMPLATE = sys.argv[1] if len(sys.argv) > 1 else "project_template_algebra_bernays_EN_2025.docx"
OUTPUT = sys.argv[2] if len(sys.argv) > 2 else "Secure-Event-Ticketing-Dokumentacija.docx"

doc = docx.Document(TEMPLATE)

# ---- Brisanje sadržaja predloška uz čuvanje svojstava sekcije (margine/veličina). ----
body = doc.element.body
for child in list(body):
    if child.tag == qn('w:sectPr'):
        continue
    body.remove(child)

# ---- Osnovni font: Times New Roman, prored single, obostrano poravnanje. ----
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


def screenshot(fig_no, desc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"[ OVDJE UMETNI SLIKU — Slika {fig_no} ]")
    _set_run_font(r, size=11, bold=True, color=RGBColor(0xB0, 0x00, 0x00))
    caption(f"Slika {fig_no}. {desc}")


def _add_borders(t):
    tblPr = t._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '4')
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '000000')
        borders.append(el)
    tblPr.append(borders)


def table(headers, rows, cap):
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
    caption(cap)
    doc.add_paragraph()


def spacer():
    doc.add_paragraph()


# ============================================================================
# NASLOV
# ============================================================================
title = doc.add_heading('', level=0)
tr = title.add_run('Secure Event Ticketing Platform')
_set_run_font(tr, size=26, bold=True)
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr = sub.add_run('DevSecOps isporuka: kontejnerizacija, CI/CD i orkestracija na Kubernetesu')
_set_run_font(sr, size=13, italic=True)
meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
mr = meta.add_run('Kolegij: Uvod u DevOps – DevSecOps · Sveučilište Algebra Bernays\nAutor: ____________________   Datum: ____________')
_set_run_font(mr, size=11)
spacer()

# ============================================================================
# SAŽETAK
# ============================================================================
h1('Sažetak')
para(
    "Ovaj projekt isporučuje sigurnu višeslojnu aplikaciju za prodaju ulaznica kroz cijeli "
    "DevSecOps životni ciklus. Aplikaciju čini pet servisa: web frontend, REST API, pozadinski "
    "worker, baza PostgreSQL i Redis red/cache. Svaki servis je kontejneriziran multi-stage "
    "gradnjom koja proizvodi minimalnu, non-root runtime sliku. Prvi dio isporuke je lokalno "
    "razvojno okruženje pokretljivo jednom naredbom kroz Podman/Docker Compose, s hot-reloadom, "
    "tajnama kroz varijable okruženja i trajnim volumenom baze. Drugi dio orkestrira istu "
    "aplikaciju na Kubernetesu uz ConfigMap i Secret objekte, liveness/readiness probe, zahtjeve i "
    "ograničenja resursa, Ingress, RBAC po načelu najmanjih ovlasti te segmentaciju mreže "
    "NetworkPolicy objektima, uz demonstraciju rolling updatea i rollbacka bez prekida rada. "
    "Sigurnost je pomaknuta ulijevo kroz GitHub Actions pipeline koji pokreće testove, lintanje "
    "Containerfilea, skeniranje slika Trivyjem kao quality gate koji ruši build, skeniranje "
    "pogrešnih konfiguracija i tajni, te tek potom objavljuje slike u registar. Rezultat je "
    "reproducibilan, nadziran i obranjiv proces isporuke koji zadovoljava svih šest ishoda učenja."
)

# ============================================================================
# UVOD (odgovara na 5 obaveznih pitanja)
# ============================================================================
h1('Uvod')
para(
    "1. Koji problem rješavamo? Moderni timovi moraju brzo i sigurno isporučiti višeservisnu "
    "aplikaciju s istim ponašanjem na razvojnom računalu i u produkciji. Zadatak je kontejnerizirati "
    "aplikaciju Secure Event Ticketing Platform i isporučiti je kroz cjeloviti DevOps/DevSecOps "
    "ciklus: lokalni razvoj uz kontejnere, automatizirani CI/CD proces i orkestraciju na Kubernetesu, "
    "uz ugrađene sigurnosne kontrole."
)
para(
    "2. Kako je problem već rješavan? Industrijski standard je kontejnerizacija. U odnosu na "
    "pokretanje servisa izravno na domaćinu ili u teškim virtualnim strojevima, kontejneri dijele "
    "kernel domaćina i pakiraju samo aplikaciju i njezine ovisnosti, što daje brzo pokretanje, "
    "visoku gustoću i reproducibilne slike. Ustaljeni gradbeni blokovi su OCI slike (Docker/Podman), "
    "Compose za lokalni višekontejnerski razvoj, registri slika za distribuciju, Kubernetes za "
    "produkcijsku orkestraciju te skeneri poput Trivyja za upravljanje ranjivostima. Projekt "
    "primjenjuje upravo te ustaljene prakse [1][2][3][4]."
)
para(
    "3. Što sam napravio da riješim problem? Izradio sam multi-stage Containerfile datoteke za svaki "
    "servis, Compose datoteku za lokalno okruženje, potpuni skup Kubernetes manifesta i GitHub "
    "Actions CI/CD pipeline sa sigurnosnim provjerama. Konfiguracija i tajne su izdvojene; slike su "
    "ojačane i skenirane; deployment je ojačan probama, ograničenjima resursa, RBAC-om i "
    "segmentacijom mreže."
)
para(
    "4. Koji su rezultati i tehnička rješenja? Cijeli stack se lokalno pokreće jednom naredbom i "
    "prolazi funkcionalnu validaciju (health endpointi i tok kupnje). Ista aplikacija se deploya na "
    "Kubernetes i podržava rolling update i rollback. Trivy quality gate drži HIGH/CRITICAL "
    "ranjivosti izvan objavljenih slika. Rezultati su detaljno opisani u poglavljima 3 i 4."
)
para(
    "5. Koji su sljedeći koraci? Prirodna proširenja su horizontalno automatsko skaliranje (HPA), "
    "potpisivanje slika i SBOM (cosign/syft), centralizirana observabilnost (Prometheus/Grafana, "
    "strukturirani logovi i tracing) te upravljanje tajnama vanjskim spremištem. O tome govori "
    "poglavlje 5."
)

# ============================================================================
# RAZRADA
# ============================================================================
h1('Razrada — što je napravljeno')

# ---- 3.1 Arhitektura i odabir servisa (I1) ----
h2('Arhitektura i odabir servisa')
para(
    "Platforma je razložena na pet servisa, svaki s jednom odgovornošću. Frontend poslužuje "
    "korisničko sučelje i mali /config endpoint; API izlaže REST endpointe za evente, kupnju "
    "ulaznica i provjere zdravlja/spremnosti; worker asinkrono obrađuje narudžbe iz reda i trajno ih "
    "pohranjuje; PostgreSQL trajno čuva narudžbe; Redis pruža red narudžbi. Tok kupnje je namjerno "
    "asinkron: API validira zahtjev i gura ga u Redis red (vraća 202 Accepted), a worker prazni red "
    "i upisuje u PostgreSQL. Time se obrada odvaja od posluživanja zahtjeva i sustav podnosi nalete."
)
table(
    ["Servis", "Tehnologija", "Odgovornost", "Port"],
    [
        ["frontend", "Node.js / Express", "Statički web UI + /config", "3000"],
        ["api", "Node.js / Express", "REST API: eventi, narudžbe, health", "8080"],
        ["worker", "Node.js", "Prazni Redis red, upisuje u bazu", "—"],
        ["postgres", "PostgreSQL 16", "Trajna pohrana narudžbi", "5432"],
        ["redis", "Redis 7", "Red narudžbi / cache", "6379"],
    ],
    "Tablica 1. Servisi, tehnologije i odgovornosti.",
)
para(
    "Zašto kontejneri umjesto virtualnih strojeva? Oboje izoliraju radna opterećenja, ali kontejneri "
    "dijele kernel domaćina umjesto da virtualiziraju hardver, što ih čini znatno lakšima i bržima "
    "za pokretanje te idealnima za mnogo malih, neovisno isporučivih servisa. Virtualni strojevi "
    "pružaju jaču izolaciju i mogu pokretati različite kernele/operacijske sustave, po cijenu "
    "veličine i vremena pokretanja. Za horizontalno skaliran, često redeployan mikroservisni stack "
    "kontejneri su bolji izbor; usporedba je sažeta u Tablici 2."
)
table(
    ["Svojstvo", "Kontejneri", "Virtualni strojevi"],
    [
        ["Granica izolacije", "Dijeljeni kernel (namespace/cgroup)", "Cijeli gost OS na hipervizoru"],
        ["Veličina slike", "Desetci MB", "Više GB"],
        ["Vrijeme pokretanja", "Manje od sekunde do sekunde", "Desetci sekundi do minute"],
        ["Gustoća na domaćinu", "Vrlo visoka", "Niža"],
        ["Snaga izolacije", "Dobra (na razini kernela)", "Jača (na razini hardvera)"],
        ["Najbolje ovdje", "Mnogo malih, redeployanih servisa", "Jaka višekorisnička izolacija"],
    ],
    "Tablica 2. Kontejneri naspram virtualnih strojeva za ovo opterećenje.",
)

# ---- 3.2 Slike i ojačavanje (I2) ----
h2('Kontejnerske slike i ojačavanje (hardening)')
para(
    "Svaki servis se isporučuje kao OCI slika izgrađena iz multi-stage Containerfilea. Bazni stage "
    "kopira samo manifeste pa se sloj ovisnosti kešira dok se oni ne promijene; deps stage "
    "reproducibilno instalira produkcijske ovisnosti naredbom npm ci iz potvrđenog package-lock.json; "
    "zasebni dev stage dodaje nodemon za hot-reload (koristi ga samo Compose); a minimalni runtime "
    "stage na node:22-alpine kopira samo produkcijske node_modules i izvorni kod, radi kao non-root "
    "korisnik node (uid 1000) i deklarira HEALTHCHECK. Izbacivanje razvojnih alata iz runtime slike i "
    "polazak od male Alpine baze smanjuje površinu napada."
)
code(
    "FROM node:22-alpine AS base\n"
    "WORKDIR /app\n"
    "COPY package.json package-lock.json ./\n"
    "\n"
    "FROM base AS deps\n"
    "RUN npm ci --omit=dev && npm cache clean --force\n"
    "\n"
    "FROM node:22-alpine AS runtime\n"
    "ENV NODE_ENV=production\n"
    "WORKDIR /app\n"
    "COPY --chown=node:node --from=deps /app/node_modules ./node_modules\n"
    "COPY --chown=node:node package.json ./\n"
    "COPY --chown=node:node src ./src\n"
    "RUN rm -rf /usr/local/lib/node_modules/npm   # uklanja npm iz runtimea\n"
    "USER node\n"
    "EXPOSE 8080\n"
    'CMD ["node", "src/server.js"]'
)
para("Prakse sigurnosti primijenjene pri izradi slika:")
bullets([
    "Multi-stage gradnja drži razvojne alate izvan runtime slike.",
    "Minimalna node:22-alpine baza; samo produkcijske ovisnosti (npm ci --omit=dev).",
    "Uklonjeni npm/npx iz runtime slike (uklanja HIGH CVE iz priloženog npm-a).",
    "Non-root runtime korisnik (node, uid 1000); datoteke kopirane s --chown.",
    "Reproducibilne gradnje iz potvrđenog package-lock.json.",
    ".dockerignore izbacuje .env, .git i lokalni node_modules iz konteksta gradnje.",
])

# ---- 3.3 Lokalno okruženje / Compose (1. dio) ----
h2('1. dio — Lokalno razvojno okruženje (Podman/Docker Compose)')
para(
    "Prva isporuka je standardizirano lokalno okruženje definirano u compose.yaml. Cijeli stack se "
    "pokreće jednom naredbom. Podaci PostgreSQL-a perzistiraju u imenovanom volumenu, a shema se "
    "automatski kreira pri prvom pokretanju iz infra/postgres/init.sql. Aplikacijski servisi koriste "
    "dev stage slike s nodemonom i read-only bind mountom svog izvornog direktorija, što omogućuje "
    "hot-reload. Ovisnosti su uređene uvjetima health-checkova pa API i worker kreću tek kad su "
    "PostgreSQL i Redis zdravi. Sva konfiguracija i lokalne tajne dolaze iz .env datoteke izvedene iz "
    "potvrđenog .env.example; stvarni .env je izuzet iz gita."
)
code(
    "cp .env.example .env\n"
    "podman compose up --build -d        # ili: docker compose up --build -d\n"
    "podman compose logs -f\n"
    "podman compose down                 # dodaj -v za brisanje volumena podataka"
)
para("Funkcionalna validacija pokrenutog stacka:")
code(
    'curl http://localhost:8080/healthz       # {"status":"ok","service":"api"}\n'
    'curl http://localhost:8080/readyz        # {"status":"ready"}\n'
    'curl -X POST http://localhost:8080/tickets/purchase \\\n'
    '  -H "Content-Type: application/json" \\\n'
    '  -d \'{"eventId":"evt-1001","customerEmail":"student@example.com","quantity":2}\'\n'
    'curl http://localhost:8080/tickets/orders   # narudžba prisutna, status "processed"'
)
spacer()
screenshot(1, "Stack pokrenut kroz Compose (podman compose ps / podman ps) — svih pet servisa radi i zdravi su.")
spacer()
screenshot(2, "Web sučelje na http://localhost:3000 — kupnja ulaznice i JSON odgovor s generiranim orderId.")
spacer()
screenshot(3, "API endpointi u pregledniku: /healthz i /tickets/orders s obrađenom narudžbom (status processed).")

# ---- 3.4 Produkcija / Kubernetes (2. dio, I6) ----
h2('2. dio — Produkcijski deployment (Kubernetes)')
para(
    "Druga isporuka orkestrira istu aplikaciju na Kubernetesu. Manifesti u mapi k8s/ su numerirani i "
    "primjenjuju se jednom naredbom (kubectl apply -f k8s/). Dizajn zadovoljava produkcijske zahtjeve "
    "kako slijedi:"
)
bullets([
    "Konfiguracija i tajne: ConfigMap drži ne-osjetljive postavke, a Secret lozinku baze. Nijedna lozinka nije hardkodirana u kodu; kontejneri čitaju vrijednosti iz okruženja.",
    "Probe: API i frontend koriste HTTP liveness (/healthz) i readiness (/readyz) probe; PostgreSQL i Redis koriste exec probe (pg_isready, redis-cli ping); worker koristi exec probu nad procesom.",
    "Resursi: svaki kontejner deklarira zahtjeve i ograničenja CPU-a/memorije za predvidljivo raspoređivanje.",
    "Vanjski pristup: Ingress usmjerava '/' na frontend i '/api' na API (koji uklanja prefiks).",
    "Najmanje ovlasti: radna opterećenja rade pod namjenskim ServiceAccountom s isključenim automatskim umetanjem tokena; zasebna read-only Role/RoleBinding daje pristup za troubleshooting.",
    "Segmentacija mreže: default-deny ingress NetworkPolicy uz eksplicitna allow pravila osiguravaju da PostgreSQL i Redis primaju promet samo od API-ja i workera.",
    "Non-root kontejneri: svi servisi rade kao non-root korisnik (aplikacijske slike kroz USER node / uid 1000, PostgreSQL i Redis kao uid 999).",
])
para(
    "Isporuka bez prekida rada je ugrađena. API, worker i frontend koriste RollingUpdate strategiju s "
    "maxUnavailable: 0 pa neispravna nova verzija nikad ne oduzima kapacitet pokrenutoj. Update i "
    "rollback su rutinske operacije:"
)
code(
    "kubectl apply -f k8s/\n"
    "kubectl -n ticketing rollout status deploy/api\n"
    "\n"
    "# Rolling update na novu sliku, zatim rollback po potrebi\n"
    "kubectl -n ticketing set image deploy/api api=ticketing-api:v2\n"
    "kubectl -n ticketing rollout status deploy/api\n"
    "kubectl -n ticketing rollout undo deploy/api"
)
spacer()
screenshot(4, "kubectl -n ticketing get pods — postgres, redis, api (2), worker i frontend (2) u stanju Running/Ready.")
spacer()
screenshot(5, "Rolling update u tijeku i povijest (kubectl rollout status / history) — demonstracija updatea bez prekida i rollbacka.")
spacer()
screenshot(6, "Aplikacija dostupna kroz Ingress (kubectl get ingress / pristup na http://ticketing.local).")

# ---- 3.5 CI/CD i DevSecOps (I3, I4) ----
h2('CI/CD pipeline i DevSecOps kontrole')
para(
    "Isporuka je automatizirana GitHub Actions workflowom koji pomiče sigurnost ulijevo. Pri svakom "
    "pushu i pull requestu izvodi, redom: jedinične/sintaktičke testove i npm audit ovisnosti za "
    "svaki servis; gradnju svake runtime slike pa Trivy "
    "skeniranje ranjivosti koje ruši build na HIGH ili CRITICAL nalazima koji imaju popravak "
    "(quality gate); Trivy skeniranje konfiguracije Kubernetes manifesta i Containerfilea; te Trivy "
    "skeniranje tajni u repozitoriju. Tek nakon prolaska tih provjera, i samo na pushu u main ili "
    "tagovima, slike se objavljuju u GitHub Container Registry. Trivy rezultati se i učitavaju kao "
    "SARIF u GitHub Security karticu radi praćenja."
)
para(
    "Politika označavanja i objave slika: slike se označavaju nepromjenjivim commit SHA-om i "
    "pomičnim latest tagom; tagirana izdanja (v*) proizvode verzionirane slike. Objava se događa "
    "samo iz main grane / tagova nakon prolaska sigurnosnog gatea — nikad iz pull requesta. Tajne se "
    "nikad ne commitaju: prijava u registar koristi GITHUB_TOKEN workflowa, a aplikacijske tajne se "
    "u Kubernetesu daju kroz Secret objekte."
)
spacer()
screenshot(7, "GitHub Actions izvođenje — poslovi test, build-scan-push i iac/secret-scan uspješno prolaze.")

# ---- 3.6 Rezultati skeniranja slika (I2) ----
h2('Rezultati skeniranja slika')
para(
    "Tri runtime slike skenirane su Trivyjem (OS paketi i aplikacijske biblioteke, popravljivi "
    "HIGH/CRITICAL). Početno skeniranje otkrilo je dva nalaza koja su sanirana i ponovno skenirana na "
    "nulu: HIGH ReDoS u priloženom npm-u (uklonjen npm iz runtime slike) i MEDIUM u biblioteci uuid "
    "(nadograđena na 11.1.1). Završno stanje prikazuje Tablica 3; isto skeniranje radi i CI quality gate."
)
table(
    ["Slika", "Baza", "CRITICAL", "HIGH", "MEDIUM", "LOW", "Gate"],
    [
        ["ticketing-api", TRIVY["api"]["base"], TRIVY["api"]["crit"], TRIVY["api"]["high"], TRIVY["api"]["med"], TRIVY["api"]["low"], TRIVY["api"]["gate"]],
        ["ticketing-worker", TRIVY["worker"]["base"], TRIVY["worker"]["crit"], TRIVY["worker"]["high"], TRIVY["worker"]["med"], TRIVY["worker"]["low"], TRIVY["worker"]["gate"]],
        ["ticketing-frontend", TRIVY["frontend"]["base"], TRIVY["frontend"]["crit"], TRIVY["frontend"]["high"], TRIVY["frontend"]["med"], TRIVY["frontend"]["low"], TRIVY["frontend"]["gate"]],
    ],
    "Tablica 3. Sažetak Trivy skeniranja slika (popravljivi nalazi, nakon remediacije).",
)
para(f"Skeniranje konfiguracije (trivy config): {CONFIG_SCAN}. Skeniranje tajni (trivy fs --scanners secret): {SECRET_SCAN}.")
spacer()
screenshot(8, "Trivy izlaz za aplikacijske slike te skeniranje konfiguracije i tajni (0 HIGH/CRITICAL, 0 tajni).")

# ---- 3.7 Rješavanje problema / runbook (I5) ----
h2('Rješavanje problema i incidentni runbook')
para(
    "Sažeti runbook dokumentira najvjerojatnije incidente isporuke i sustavnu metodu "
    "Promatraj → Dijagnosticiraj → Popravi → Validiraj. Pokriveni scenariji uključuju pad baze, loš "
    "image tag ili neuspjeli rollout, neispravan ili nedostajući Secret, nedostupan Ingress te "
    "narudžbe koje su u redu ali nikad obrađene. Primjerice, kod lošeg image taga rollout nikad ne "
    "postane Ready (maxUnavailable: 0 drži staru verziju u radu), a popravak je trenutni "
    "'kubectl rollout undo'. Budući da se narudžbe spremaju u Redis red, prolazni pad baze ne uzrokuje "
    "gubitak podataka: worker isprazni zaostatak čim PostgreSQL ponovno postane zdrav. Svaki scenarij "
    "navodi točne dijagnostičke naredbe i korak validacije."
)

# ============================================================================
# REZULTATI
# ============================================================================
h1('Rezultati i tehnička rješenja')
para(
    "Izrađeni su i validirani svi traženi artefakti: izvorni kod svih servisa, multi-stage "
    "Containerfile datoteke, Compose datoteka za lokalni razvoj, Kubernetes manifesti, CI/CD "
    "pipeline, izvješće o skeniranju slika i runbook za troubleshooting. Lokalni stack se pokreće "
    "jednom naredbom i prolazi funkcionalnu validaciju (health endpointi i cjeloviti tok kupnje). "
    "Kubernetes deployment podiže sve servise s probama i ograničenjima resursa te podržava rolling "
    "update i rollback bez prekida rada. Trivy quality gate sprječava dolazak HIGH/CRITICAL "
    "ranjivosti u objavljene slike (završno: 0 nalaza). Tablica 4 mapira isporuke na šest ishoda učenja."
)
table(
    ["Ishod", "Demonstrirano kroz"],
    [
        ["I1 — Kontejneri naspram alternativa", "Razlaganje na servise (Tablica 1) i analiza kontejneri/VM (Tablica 2)."],
        ["I2 — Sigurno upravljanje slikama", "Multi-stage non-root slike, Trivy skeniranje + gate, SHA politika označavanja."],
        ["I3 — Ubrzana isporuka", "GitHub Actions CI, objava u registar, jedna naredba za Compose i kubectl apply -f."],
        ["I4 — DevSecOps metodologija", "Sigurnosni gateovi u CI-ju (Trivy image/config/secret), bez hardkodiranih tajni."],
        ["I5 — Rješavanje problema isporuke", "Incidentni runbook s dijagnostikom, popravcima i validacijom."],
        ["I6 — Orkestracija u složenom scenariju", "K8s manifesti, probe/resursi, Ingress, RBAC, NetworkPolicy, rolling update/rollback."],
    ],
    "Tablica 4. Mapiranje isporuka na ishode učenja.",
)

# ============================================================================
# SLJEDEĆI KORACI
# ============================================================================
h1('Sljedeći koraci')
bullets([
    "Dodati horizontalno automatsko skaliranje (HPA) za API i worker prema CPU-u / dubini reda.",
    "Potpisivati slike i generirati SBOM (cosign + syft) te provjeravati potpise pri admissionu.",
    "Centralizirati observabilnost: Prometheus/Grafana metrike, strukturirani logovi i tracing.",
    "Upravljati tajnama vanjskim spremištem (Sealed Secrets / External Secrets Operator / Vault).",
    "Promovirati kroz okruženja (staging → produkcija) uz progresivnu isporuku (canary/blue-green).",
])

# ============================================================================
# ZAKLJUČAK
# ============================================================================
h1('Zaključak')
para(
    "Ovaj projekt provodi aplikaciju od pet servisa kroz cijeli DevSecOps životni ciklus. Svaki "
    "servis je kontejneriziran ojačanom, multi-stage, non-root slikom. Jedna Compose naredba daje "
    "reproducibilno lokalno okruženje s hot-reloadom, izdvojenim tajnama i trajnom bazom, dok "
    "potpuni skup Kubernetes manifesta orkestrira isti stack u produkciji uz ConfigMap i Secret "
    "objekte, liveness/readiness probe, ograničenja resursa, Ingress, RBAC po načelu najmanjih "
    "ovlasti i segmentaciju NetworkPolicy objektima, uz demonstrirani rolling update i rollback. "
    "Sigurnost je ugrađena u automatizirani GitHub Actions pipeline čiji Trivy gate blokira ranjive "
    "slike prije objave. Rezultat je reproducibilan, nadziran i obranjiv proces isporuke koji "
    "ispunjava sve postavljene zahtjeve i ishode učenja te se može proširiti automatskim skaliranjem, "
    "potpisivanjem slika i bogatijom observabilnošću."
)

# ============================================================================
# LITERATURA
# ============================================================================
h1('Literatura')
refs = [
    "[1]  Kubernetes Documentation. Overview, Dostupno na: https://kubernetes.io/docs/concepts/overview/ Pristupljeno: 2026-06-02",
    "[2]  Kubernetes Documentation. Secrets, Dostupno na: https://kubernetes.io/docs/concepts/configuration/secret/ Pristupljeno: 2026-06-02",
    "[3]  Kubernetes Documentation. Network Policies, Dostupno na: https://kubernetes.io/docs/concepts/services-networking/network-policies/ Pristupljeno: 2026-06-02",
    "[4]  Aqua Security. Trivy Documentation, Dostupno na: https://trivy.dev/latest/ Pristupljeno: 2026-06-02",
    "[5]  GitHub. GitHub Actions Documentation, Dostupno na: https://docs.github.com/en/actions Pristupljeno: 2026-06-02",
    "[6]  Podman. Podman Documentation, Dostupno na: https://docs.podman.io/ Pristupljeno: 2026-06-02",
]
for r in refs:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(r)
    _set_run_font(run, size=11)

doc.save(OUTPUT)
print("Spremljeno:", OUTPUT)
