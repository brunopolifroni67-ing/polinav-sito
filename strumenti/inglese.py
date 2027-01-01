# -*- coding: utf-8 -*-
"""La versione inglese del sito e del manuale (cartella en/ e polinav-manual.pdf).

Il testo si scrive una volta sola, in italiano, in genera_sito.py e manuale.py. Qui ci sono le traduzioni:
genera_sito.py passa ogni pagina finita a traduci(), che cerca ogni frase nel dizionario FRASI.

Se una frase manca (testo nuovo o cambiato) la generazione si ferma e la stampa: aggiungerla in FRASI e rilanciare.
Non serve toccare FRASI quando cambiano solo le date o i numeri (schede, esercizi, durate): si aggiornano da soli.

Parole fisse, le stesse dell'app in inglese (polinav-app/frontend/src/i18n.tsx): Torre = Tower, Comandante = Captain,
Cadetto = Cadet, Programma = Syllabus, Cassetta = Toolbox, scheda = sheet, riquadro = panel, imbarco = boarding.
"""
import html
import re

MESI = dict(zip("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(),
                "January February March April May June July August September October November December".split()))
DATA_IT = re.compile(r"\b(\d{1,2})[  ](" + "|".join(MESI) + r")[  ](\d{4})\b")
DATA_EN = re.compile(r"\b\d{1,2} (?:" + "|".join(MESI.values()) + r") \d{4}\b")
NUMERO = re.compile(r"\d+")

# ---------------------------------------------------------------- dividere la pagina in frasi
IN_LINEA = {"a", "b", "i", "strong", "em", "span", "br", "code", "sub", "sup", "small", "u", "kbd", "q", "s"}
TAG = re.compile(r"(<!--.*?-->|<!DOCTYPE[^>]*>|<script\b.*?</script>|<style\b.*?</style>|<svg\b.*?</svg>|<[^>]+>)", re.S)
ATTRIBUTI = re.compile(r'\b(alt|aria-label|content|label)="([^"]*)"')
A_PARTE = re.compile(r'class="(?:tag |sigla|etichetta |pulsante|scheda-link|entra|badge|convideo|n")')


def _tag(t):
    m = re.match(r"</?([a-zA-Z0-9]+)", t)
    return m.group(1).lower() if m else ""


def _lettere(s):
    return re.search(r"[A-Za-zÀ-ÿ]{2,}", re.sub(r"<[^>]+>", "", html.unescape(s)))


def _figli(b):
    """Gli elementi di primo livello: [(è un elemento?, [pezzi])], None se i tag non sono bilanciati."""
    out, livello, cur = [], 0, []
    for x in b:
        if x.startswith(("<svg", "<br")):
            if livello:
                cur.append(x)
            else:
                out.append((x.startswith("<svg"), [x]))
        elif x.startswith("</"):
            cur.append(x)
            livello -= 1
            if livello == 0:
                out.append((True, cur))
                cur = []
        elif x.startswith("<"):
            if livello == 0:
                cur = []
            cur.append(x)
            livello += 1
        elif livello:
            cur.append(x)
        else:
            out.append((False, [x]))
    return out if livello == 0 else None


def frasi(pagina):
    """Divide l'HTML in [(da tradurre?, testo)]; unendo i testi si riottiene la pagina com'era."""
    out, buf = [], []

    def segmenta(b):
        pre, post = [], []
        while b and not _lettere(b[0]) and (not b[0].strip() or b[0].startswith("<svg")):
            pre.append(b.pop(0))
        while b and not _lettere(b[-1]) and (not b[-1].strip() or b[-1].startswith("<svg")):
            post.insert(0, b.pop())
        while len(b) > 2 and b[0].startswith("<") and not b[0].startswith("<svg") and b[-1] == f"</{_tag(b[0])}>":
            f = _figli(b)      # un solo elemento che avvolge tutto: si traduce il suo interno
            if not f or len(f) != 1:
                break
            pre.append(b.pop(0))
            post.insert(0, b.pop())
            while b and (not b[0].strip() or b[0].startswith("<svg")):
                pre.append(b.pop(0))
            while b and not b[-1].strip():
                post.insert(0, b.pop())
        f = _figli(b) if len(b) > 1 else None
        if f and len(f) > 1:
            solo_elementi = sum(e for e, _ in f) > 1 and not any(not e and re.search(r"[A-Za-zÀ-ÿ]", "".join(x)) for e, x in f)
            if solo_elementi or any(e and (A_PARTE.search(x[0]) or x[0].startswith("<svg")) for e, x in f):
                out.append((False, "".join(pre)))
                gruppo = []
                for e, x in f:
                    if e and (solo_elementi or A_PARTE.search(x[0]) or x[0].startswith("<svg")):
                        if gruppo:
                            segmenta(gruppo)
                            gruppo = []
                        if x[0].startswith("<svg"):
                            out.append((False, "".join(x)))
                        else:
                            segmenta(list(x))
                    else:
                        gruppo += x
                if gruppo:
                    segmenta(gruppo)
                out.append((False, "".join(post)))
                return
        s = "".join(b)
        if s and _lettere(s):
            a, z = len(s) - len(s.lstrip()), len(s.rstrip())
            out.extend([(False, "".join(pre) + s[:a]), (True, s[a:z]), (False, s[z:] + "".join(post))])
        else:
            out.append((False, "".join(pre) + s + "".join(post)))

    for t in TAG.split(pagina):
        if not t:
            continue
        if t.startswith("<") and not t.startswith("<svg") and _tag(t) not in IN_LINEA:
            if buf:
                segmenta(buf)
                buf = []
            out.append((False, t))
        else:
            buf.append(t)
    if buf:
        segmenta(buf)
    return out


# ---------------------------------------------------------------- tradurre una frase
UGUALI = re.compile(r"^(?:(?:STA|NAV|LOG)(?:\.[IVX]+[\w.]*|(?: [IVX]+)?)|TWR ·.*|QR|IT|EN|English|Home|Vertice|© 2026 PoliNav · Bruno Polifroni|[\w.+-]+@[\w.-]+|polinav\.it(?:/\w+)?"
                    r"|Android – Google Play|0\.1 · Hangar|0\.3 · Home|[\d.,\s:+–-]+|Poli<span>Nav</span>|FLIGHT TRAINING NOTES|<span><b>Poli<span>Nav</span></b>.*)$")
VIDEO = re.compile(r"^▶ (\d+) video( nell'app)?$")


def _norma(s):
    return DATA_IT.sub("{data}", " ".join(html.unescape(s.replace("&#x27;", "'")).split()) if "<" not in s and "&" in s
                       else " ".join(s.replace("&#x27;", "'").split()))


def _scheletro(s):
    return NUMERO.sub("#", s)


def frase(it, mancanti):
    """La frase inglese; se non c'è, la aggiunge a `mancanti` e lascia l'italiano."""
    k = _norma(it)
    if k == "{data}":
        g, m, a = DATA_IT.search(it).groups()
        return f"{g} {MESI[m]} {a}"
    if UGUALI.match(k):
        return it
    m = VIDEO.match(k)
    if m:
        return f"▶ {m[1]} video{'s' if m[1] != '1' else ''}{' in the app' if m[2] else ''}"
    en = _DIZ.get(k)
    if en is None:
        for k0, e0 in _PER_SCHELETRO.get(_scheletro(k), []):
            if NUMERO.findall(k0) == NUMERO.findall(e0):      # stessi numeri nello stesso ordine: si aggiornano
                nuovi = iter(NUMERO.findall(k))
                en = NUMERO.sub(lambda _: next(nuovi), e0)
                break
    if en is None:
        mancanti.append(k)
        return it
    date = iter(DATA_IT.findall(it))
    en = re.sub(r"\{data\}", lambda _: "{} {} {}".format(*(lambda d: (d[0], MESI[d[1]], d[2]))(next(date))), en)
    return html.escape(html.unescape(en)) if "<" not in en else en


def data(it):
    """30 dicembre 2026 -> 30 December 2026"""
    return DATA_IT.sub(lambda m: f"{m[1]} {MESI[m[2]]} {m[3]}", it)


# ---------------------------------------------------------------- tradurre una pagina
IN_INGLESE = {"/", "/app", "/argomenti", "/video", "/rotta", "/docenti", "/manuale", "/domande", "/note-legali", "/pc"}


def _indirizzo(m):
    """I collegamenti interni portano alla pagina inglese, se c'è."""
    prima, percorso, resto = m[1], m[2], m[3]
    return f'{prima}/en{percorso if percorso != "/" else "/"}{resto}' if percorso in IN_INGLESE else m[0]


def _righe_in_ordine(m):
    """La tabella «dalla A alla Z» torna in ordine alfabetico anche in inglese."""
    righe = re.findall(r"<tr>.*?</tr>", m[2], re.S)
    nome = lambda r: re.sub(r"<[^>]+>", "", re.search(r"<td>(.*?)</td>", r, re.S)[1]).lower()
    return m[1] + "".join(sorted(righe, key=nome)) + m[3]


def traduci(pagina, dove):
    """La pagina inglese a partire da quella italiana già finita. `dove` serve solo per i messaggi."""
    mancanti, out = [], []
    for da_tradurre, s in frasi(pagina):
        if da_tradurre:
            out.append(frase(s, mancanti))
            continue

        def attributi(t):
            t = t[0]
            if any(x in t for x in ('name="viewport"', "theme-color", "og:image", "og:url", "og:type", "utf-8")):
                return t
            return ATTRIBUTI.sub(lambda a: f'{a[1]}="{frase(a[2], mancanti)}"' if _lettere(a[2]) else a[0], t)
        out.append(re.sub(r"<(?!!|script|style|svg)[a-zA-Z][^>]*>", attributi, s) if not s.startswith(("<svg", "<script", "<style")) else s)
    if mancanti:
        raise SystemExit(f"\n{dove}: {len(mancanti)} frasi senza traduzione in strumenti/inglese.py\n"
                         + "\n".join(f"    {m!r}: \"\"," for m in dict.fromkeys(mancanti)))
    t = "".join(out)
    t = t.replace('<html lang="it">', '<html lang="en">', 1)
    t = re.sub(r'(href="(?:https://polinav\.it)?)(/[a-z-]*)((?:#[^"]*)?")', _indirizzo, t)
    t = re.sub(r'(<table[^>]*>\s*<thead><tr><th>Feature</th>.*?<tbody>)(.*?)(</tbody>)', _righe_in_ordine, t, flags=re.S)
    return t


# ---------------------------------------------------------------- le frasi
FRASI = {
    "PoliNav – App didattica di navigazione aerea e logistica":
        "PoliNav – Learning app for air navigation and logistics",
    "PoliNav è un'app didattica gratuita per lo studio della navigazione aerea, delle scienze e tecnologie applicate e della logistica negli istituti aeronautici. In fase sperimentale, senza pubblicità.":
        "PoliNav is a free learning app for studying air navigation, applied science and technology, and logistics in Italian aeronautical high schools. Experimental phase, no advertising.",
    "it_IT": "en_GB",
    "Vai al contenuto": "Skip to content",
    "Menu principale": "Main menu",
    "L'app": "The app",
    "Argomenti": "Topics",
    "Rotta": "Roadmap",
    "Docenti e studenti": "Teachers and students",
    "Manuale": "Manual",
    "Domande": "FAQ",
    "Entra": "Sign in",
    "L'app PoliNav<br><span>per studiare il volo</span>": "The PoliNav app<br><span>to study flight</span>",
    "Schede, esercizi guidati e classi per lo studio della <b>navigazione aerea</b>, delle <b>scienze e tecnologie applicate</b> e della <b>logistica aeroportuale</b> negli istituti aeronautici.":
        "Sheets, guided exercises and classes for studying <b>air navigation</b>, <b>applied science and technology</b> and <b>airport logistics</b> in Italian aeronautical high schools.",
    "<b>Gratuita</b>, <b>senza pubblicità</b>, in <b>fase sperimentale</b> con le prime classi.":
        "<b>Free</b>, <b>no advertising</b>, in an <b>experimental phase</b> with its first classes.",
    "Scopri l'app": "Discover the app",
    "Guarda i video": "Watch the videos",
    "Gli argomenti": "The topics",
    "✈ Versione 0.4 · in prova su Android, iPhone, iPad e computer":
        "✈ Version 0.4 · being tested on Android, iPhone, iPad and computer",
    "L'istruttore PoliNav": "The PoliNav instructor",
    "argomenti · 3 materie, dal II al V anno": "topics · 3 subjects, Years II to V",
    "schede nell'app · 447 pagine A3": "sheets in the app · 447 A3 pages",
    "esercizi in 72 fogli di esercitazione": "exercises in 72 worksheets",
    "esercizi guidati con l'Autopilota": "guided exercises with the Autopilot",
    "Guarda il video: Perché l'aereo non va dove punta il muso":
        "Watch the video: Why the aircraft doesn't go where its nose points",
    "NOVITÀ": "NEW",
    "I primi video di PoliNav": "The first PoliNav videos",
    "Due minuti, un'idea sola: perché l'aereo non va dove punta il muso, le tre velocità, il triangolo del vento con matita e compasso, il regolo CR-3. Si guardano qui; schede ed esercizi per provare sono nell'app.":
        "Two minutes, one idea: why the aircraft doesn't go where its nose points, the three airspeeds, the wind triangle with pencil and compasses, the CR-3 flight computer. Watch them here; the sheets and exercises to practise with are in the app.",
    "L'app e i suoi menu": "The app and its menus",
    "Versione attuale, schema delle cinque schede, ruoli Torre, Comandante e Cadetto.":
        "Current version, a map of the five tabs, the Tower, Captain and Cadet roles.",
    "I 73 argomenti di Navigazione, Logistica e STA, anno per anno.":
        "The 73 topics of Navigation, Logistics and STA, year by year.",
    "Rotta di sviluppo": "Development roadmap",
    "Le versioni già fatte, le prossime tappe e il diario di bordo.":
        "The versions already released, the next steps and the logbook.",
    "Come si crea una classe e come si sale a bordo con il codice d'imbarco.":
        "How to create a class and how to get on board with the boarding code.",
    "Domande frequenti": "Frequently asked questions",
    "Costi, dispositivi, dati personali, segnalazioni di errori.": "Costs, devices, personal data, reporting errors.",
    "Contatti": "Contacts",
    "Per informazioni o per usare PoliNav con le tue classi: info@polinav.it":
        "For information, or to use PoliNav with your classes: info@polinav.it",
    "Installa l'app": "Install the app",
    "PoliNav è in <b>test chiuso</b> su Google Play: per partecipare chiedi al tuo docente o scrivi a info@polinav.it. Appena l'app sarà disponibile per tutti, qui troverai il link e il QR per installarla direttamente.":
        "PoliNav is in <b>closed testing</b> on Google Play: to take part, ask your teacher or write to info@polinav.it. As soon as the app is available to everyone, you will find the link and the QR code to install it here.",
    "Test chiuso su Google Play": "Closed testing on Google Play",
    "iPhone e iPad – App Store": "iPhone and iPad – App Store",
    "PoliNav è in <b>prova</b> con TestFlight, l'app gratuita di Apple per le versioni in anteprima (iOS o iPadOS 16.4 o successivo). Per partecipare chiedi al tuo docente o scrivi a info@polinav.it. Appena sarà sull'App Store, qui troverai il link.":
        "PoliNav is being <b>tested</b> with TestFlight, Apple's free app for preview versions (iOS or iPadOS 16.4 or later). To take part, ask your teacher or write to info@polinav.it. As soon as it is on the App Store, you will find the link here.",
    "In prova con TestFlight": "Being tested with TestFlight",
    "Computer – Chrome o Edge": "Computer – Chrome or Edge",
    "Niente da scaricare: apri <a href=\"/pc\">polinav.it/pc</a>, entra con lo stesso account del telefono, poi <b>Profilo → Installa su questo computer</b>. PoliNav avrà la sua icona e si aggiornerà da sola. <a href=\"/manuale#computer\">Come si fa, passo passo</a>.":
        "Nothing to download: open <a href=\"/pc\">polinav.it/pc</a>, sign in with the same account you use on your phone, then <b>Profile → Install on this computer</b>. PoliNav will have its own icon and will update by itself. <a href=\"/manuale#computer\">Step-by-step instructions</a>.",
    "In prova, prima per i docenti": "Being tested, teachers first",
    "Apri PoliNav": "Open PoliNav",
    "Il sito non distribuisce file di installazione: sui telefoni l'app si installa dagli store ufficiali, sul computer dal browser.":
        "This site does not distribute installation files: on phones the app is installed from the official stores, on computers from the browser.",
    "Le materie": "The subjects",
    "Scienze e Tecnologie Applicate – II anno": "Applied Science and Technology – Year II",
    "Scienze della Navigazione aerea – III, IV e V anno": "Air Navigation Science – Years III, IV and V",
    "Logistica generale e aeroportuale – III e IV anno": "General and airport logistics – Years III and IV",
    "Per gli istituti Trasporti e Logistica, articolazione «Conduzione del mezzo», opzione «Conduzione del mezzo aereo»: l'indirizzo aeronautico.":
        "For Italian Transport and Logistics high schools, in the “Conduzione del mezzo aereo” (aircraft operation) programme: the aeronautical track.",
    "Chi c'è dietro": "Who is behind it",
    "<b>Bruno Polifroni</b>, docente di Scienze della Navigazione, Struttura e Conduzione del mezzo aereo, di Logistica e di Scienze e Tecnologie Applicate, pilota PPL(A).":
        "<b>Bruno Polifroni</b>, teacher of Navigation Science, Aircraft Structure and Operation, Logistics, and Applied Science and Technology, PPL(A) pilot.",
    "Le schede nascono dalle sue lezioni e dalle infografiche PoliNav – Flight Training Notes.":
        "The sheets come from his lessons and from the PoliNav – Flight Training Notes infographics.",
    "Documenti e contatti": "Documents and contacts",
    "Informativa privacy": "Privacy policy (in Italian)",
    "Condizioni d'uso": "Terms of use (in Italian)",
    "Elimina account": "Delete account (in Italian)",
    "Privacy": "Privacy (in Italian)",
    "Note legali": "Legal notes",
    "Nessun cookie, nessun tracciamento · aggiornato il 30 dicembre 2026":
        "No cookies, no tracking · updated 30 December 2026",
    "Strumento didattico: non usare per pianificare o condurre voli reali; fanno fede AIP, manuali di volo e strumenti approvati. Contenuti originali PoliNav: vietata la riproduzione, anche parziale, senza autorizzazione scritta (<a href=\"/note-legali\">note legali</a>).":
        "Teaching tool: do not use it to plan or conduct real flights; rely on the AIP, flight manuals and approved instruments. Original PoliNav content: reproduction, even in part, is forbidden without written permission (<a href=\"/note-legali\">legal notes</a>).",
    "L'app PoliNav – versione attuale e schema dei menu": "The PoliNav app – current version and menu map",
    "Versione attuale dell'app PoliNav, schema dei menu, ruoli Torre, Comandante e Cadetto, struttura degli argomenti ed esercizi guidati.":
        "Current version of the PoliNav app, menu map, Tower, Captain and Cadet roles, structure of the topics and guided exercises.",
    "L'APP": "THE APP",
    "PoliNav <span>versione 0.4</span>": "PoliNav <span>version 0.4</span>",
    "In prova su Android, iPhone, iPad e computer. Gratuita, senza pubblicità, in fase sperimentale.":
        "Being tested on Android, iPhone, iPad and computer. Free, no advertising, in an experimental phase.",
    "1. Versione attuale: 0.4": "1. Current version: 0.4",
    "La versione 0.4 è su Google Play (test chiuso) dal 16 dicembre 2026 e si aggiorna da sola. Contiene:":
        "Version 0.4 has been on Google Play (closed testing) since 16 December 2026 and updates by itself. It includes:",
    "<b>Video nelle schede</b>: brevi video animati che si aprono alla pagina giusta, con sottotitoli e l'esercizio finale da provare con l'Autopilota (per ora su Android e dal computer);":
        "<b>Videos in the sheets</b>: short animated videos that open at the right page, with subtitles and a final exercise to try with the Autopilot (for now on Android and on computers);",
    "<b>PoliNav sul computer</b>: la stessa app da Chrome o Edge, su <a href=\"/pc\">polinav.it/pc</a>, da installare con la sua icona;":
        "<b>PoliNav on your computer</b>: the same app in Chrome or Edge, at <a href=\"/pc\">polinav.it/pc</a>, installable with its own icon;",
    "<b>Notifiche sul telefono</b>: richieste di accesso, segnalazioni prese in carico e risolte, passaggi d'anno;":
        "<b>Phone notifications</b>: access requests, reports taken up and resolved, moves to the next school year;",
    "<b>Calcolatori</b> nella Cassetta, con «Mostra i passaggi»: coordinate, lossodromia (lunghe distanze su sfera ed ellissoide di Hayford), <b>latitudini crescenti</b> (gli stessi numeri delle tavole XI e XII del formulario), ortodromia (sfera ed ellissoide WGS-84), vento, salita e discesa, velocità, altimetria, orari, carburante e PNR, <b>carico e centraggio</b> con il diagramma dell'inviluppo, conversioni; il docente può spegnerli durante le verifiche;":
        "<b>Calculators</b> in the Toolbox, with “Show the steps”: coordinates, rhumb line (long distances on the sphere and on the Hayford ellipsoid), <b>meridional parts</b> (the same numbers as Tables XI and XII of the formula book), great circle (sphere and WGS-84 ellipsoid), wind, climb and descent, speeds, altimetry, times, fuel and PNR, <b>weight and balance</b> with the envelope diagram, conversions; the teacher can switch them off during tests;",
    "<b>Formulario di navigazione</b> nella Cassetta, per argomento, collegato ai calcolatori;":
        "<b>Navigation formula book</b> in the Toolbox, by topic, linked to the calculators;",
    "<b>Cerca</b> in tutta l'app, anche nel testo delle schede e nel formulario, e <b>Glossario delle sigle</b>;":
        "<b>Search</b> across the whole app, including the text of the sheets and the formula book, and a <b>glossary of abbreviations</b>;",
    "schede che si aprono subito e si possono <b>salvare sul telefono</b> per leggerle senza rete, una alla volta o tutte quelle di un argomento;":
        "sheets that open instantly and can be <b>saved on the phone</b> to read offline, one at a time or a whole topic at once;",
    "<b>Passaggio d'anno</b> della classe, chiesto dal docente e approvato dalla Torre;":
        "<b>Move to the next year</b> for a class, requested by the teacher and approved by the Tower;",
    "<b>Accessi</b> autorizzati dalla Torre, <b>email e password</b> per chi non ha un account Google, gestione completa delle classi;":
        "<b>Access</b> authorised by the Tower, <b>email and password</b> for those without a Google account, full class management;",
    "pagina intera in orizzontale girando il telefono, con il pulsante <b>Ruota</b> per tenerla ferma;":
        "full page in landscape when you turn the phone, with the <b>Rotate</b> button to lock it;",
    "<b>classi condivise</b> con un collega (ITP, sostegno…), che gestisce imbarchi, pubblicazioni e calcolatori;":
        "<b>classes shared</b> with a colleague (lab teacher, support teacher…), who can manage boarding, publishing and calculators;",
    "<b>segnalazioni</b> con risposta in due momenti: «presa in carico» e «risolta».":
        "<b>reports</b> answered in two stages: “taken up” and “resolved”.",
    "Come si usa, passo passo: <a href=\"/manuale\">manuale d'uso</a>.":
        "How to use it, step by step: <a href=\"/manuale\">user manual</a>.",
    "Nell'app oggi: <b>148 schede</b> (447 pagine A3, circa 2.200 riquadri) tra teoria, esercitazioni, problemi completi, prove d'esame e attività pratiche, e <b>195 esercizi guidati</b>: Navigazione del III, IV e V anno (coordinate, lossodromia, orari, atmosfera e Mach, altimetria, vento, pianificazione VFR, intercetti e PNR, carte, ortodromia, satelliti, METAR e TAF) e Logistica (scorte, costi, Incoterms, trasporto aereo).":
        "In the app today: <b>148 sheets</b> (447 A3 pages, about 2,200 panels) covering theory, worksheets, complete problems, past exam papers and practical activities, and <b>195 guided exercises</b>: Navigation for Years III, IV and V (coordinates, rhumb line, times, atmosphere and Mach, altimetry, wind, VFR planning, intercepts and PNR, charts, great circle, satellites, METAR and TAF) and Logistics (stocks, costs, Incoterms, air transport).",
    "Schema illustrativo della schermata Home dell'app": "Illustrative diagram of the app's Home screen",
    "Buongiorno, Luca": "Good morning, Luca",
    "Cadetto": "Cadet",
    "Piano Scuola": "School plan",
    "RIPRENDI DA DOVE ERI": "PICK UP WHERE YOU LEFT OFF",
    "Orientarsi: nord, rotte e lossodromia": "Finding your way: norths, tracks and the rhumb line",
    "Scheda · NAV.III.07": "Sheet · NAV.III.07",
    "▶ Continua": "▶ Continue",
    "Programma": "Syllabus",
    "Cassetta": "Toolbox",
    "Classi": "Classes",
    "Profilo": "Profile",
    "Schema illustrativo della Home (nome e contenuti di esempio)":
        "Illustrative diagram of the Home screen (sample name and content)",
    "Icona dell'app PoliNav: torre di controllo, radar e aereo": "PoliNav app icon: control tower, radar and aircraft",
    "2. Schema dei menu": "2. Menu map",
    "In basso ci sono sempre cinque schede. Ognuno vede solo le voci previste per il suo ruolo.":
        "There are always five tabs at the bottom. Everyone sees only the items meant for their role.",
    "Accesso": "Sign-in",
    "schermata TWR · «Decolla con Google», «Entra con email e password» o, su iPhone e iPad, «Accedi con Apple» · ogni nuovo account chiede l'autorizzazione alla Torre":
        "TWR screen · “Take off with Google”, “Sign in with email and password” or, on iPhone and iPad, “Sign in with Apple” · every new account asks the Tower for clearance",
    "Il punto di partenza": "The starting point",
    "Saluto con ruolo e piano": "Greeting with role and plan",
    "Tutti": "Everyone",
    "Riprendi da dove eri: l'ultima scheda o l'ultimo esercizio aperto":
        "Pick up where you left off: the last sheet or exercise you opened",
    "Scorciatoie verso Programma, Classi, Cassetta, Profilo": "Shortcuts to Syllabus, Classes, Toolbox, Profile",
    "Avvisi: richieste d'imbarco, richieste di accesso, segnalazioni":
        "Notices: boarding requests, access requests, reports",
    "Docenti": "Teachers",
    "Il piano di volo": "The flight plan",
    "Scelta della materia: STA, Navigazione o Logistica": "Choose the subject: STA, Navigation or Logistics",
    "Scelta dell'anno: II, III, IV, V": "Choose the year: II, III, IV, V",
    "Elenco degli argomenti: pronti o in arrivo": "List of topics: ready or coming soon",
    "Pagina dell'argomento: Teoria, Esercitazioni scritte, Esercitazioni pratiche, Collegati":
        "Topic page: Theory, Written exercises, Practical exercises, Related",
    "Problemi completi e verifiche: il riepilogo di ogni anno, con le prove d'esame del V anno":
        "Complete problems and tests: the review of each year, with the Year V exam papers",
    "Materiali docente": "Teacher materials",
    "Sostituisci PDF sulla scheda": "Replace the PDF of a sheet",
    "Torre": "Tower",
    "Gli equipaggi": "The crews",
    "Chiedi l'imbarco con il codice della classe": "Request boarding with the class code",
    "Studenti": "Students",
    "Crea classe: nome, anno di corso, materie → codice d'imbarco":
        "Create a class: name, year, subjects → boarding code",
    "Anno in corso / Archivio; su ogni classe il nome del Comandante":
        "Current year / Archive; each class shows its Captain's name",
    "Gestione della classe: modifica, nuovo codice, archivio e ripristino, eliminazione":
        "Class management: edit, new code, archive and restore, delete",
    "Richieste d'imbarco: autorizza o respingi": "Boarding requests: clear or reject",
    "Equipaggio della classe": "The class crew",
    "Argomenti pubblicati: interruttori, Attiva tutti / Disattiva tutti":
        "Published topics: switches, Turn all on / Turn all off",
    "Docenti abilitati": "Enabled teachers",
    "Gli strumenti di bordo": "The on-board tools",
    "Alfabeto fonetico ICAO": "ICAO phonetic alphabet",
    "Conversioni di unità di misura": "Unit conversions",
    "Formulari": "Formula sheets",
    "Calcolatori: coordinate, lossodromia, latitudini crescenti, ortodromia, vento, quote, orari, carburante, carico e centraggio":
        "Calculators: coordinates, rhumb line, meridional parts, great circle, wind, altitudes, times, fuel, weight and balance",
    "La licenza di volo": "The pilot licence",
    "Piano e ruolo": "Plan and role",
    "Lingua dell'interfaccia: italiano, English o lingua del telefono":
        "Interface language: Italiano, English or the phone's language",
    "Segnalazioni: suggerimenti per l'app, le mie segnalazioni": "Reports: suggestions for the app, my reports",
    "Accessi: in attesa, autorizzati, previsti, sospesi, rifiutati":
        "Access: waiting, authorised, planned, suspended, rejected",
    "Segnalazioni ricevute": "Received reports",
    "Informativa privacy e condizioni d'uso": "Privacy policy and terms of use",
    "Atterra ed esci · Elimina account": "Land and sign out · Delete account",
    "tutti gli utenti ·": "all users ·",
    "Cadetti ·": "Cadets ·",
    "Comandanti e Torre ·": "Captains and Tower ·",
    "solo amministratore": "administrator only",
    "3. I ruoli": "3. The roles",
    "<b>Torre</b> – l'amministratore: autorizza ogni nuovo accesso, abilita i docenti, legge le segnalazioni, carica le schede.":
        "<b>Tower</b> – the administrator: authorises every new access, enables teachers, reads the reports, uploads the sheets.",
    "<b>Comandante</b> – il docente abilitato: crea le sue classi, autorizza gli studenti, pubblica gli argomenti al ritmo delle sue lezioni.":
        "<b>Captain</b> – the enabled teacher: creates classes, clears students, publishes topics at the pace of the lessons.",
    "<b>Cadetto</b> – lo studente: sale a bordo della classe con il codice d'imbarco e studia gli argomenti pubblicati.":
        "<b>Cadet</b> – the student: boards the class with the boarding code and studies the published topics.",
    "4. Com'è fatto un argomento": "4. How a topic is built",
    "<b>Teoria</b> – le schede PoliNav: pagina A3 intera con zoom e riquadri da scorrere uno alla volta.":
        "<b>Theory</b> – the PoliNav sheets: full A3 page with zoom, and panels to scroll one at a time.",
    "<b>Esercitazioni scritte</b> – fogli di esercitazione ed esercizi guidati passo passo con l'Autopilota.":
        "<b>Written exercises</b> – worksheets and step-by-step guided exercises with the Autopilot.",
    "<b>Esercitazioni pratiche</b> – attività pratiche di Logistica; simulazioni interattive in arrivo.":
        "<b>Practical exercises</b> – practical Logistics activities; interactive simulations coming soon.",
    "<b>Problemi completi e verifiche</b> – nel riepilogo di ogni anno: problemi completi e, al V anno, prove d'esame.":
        "<b>Complete problems and tests</b> – in each year's review: complete problems and, for Year V, exam papers.",
    "<b>Materiali docente</b> – visibili solo a Comandanti e Torre.":
        "<b>Teacher materials</b> – visible only to Captains and the Tower.",
    "5. L'Autopilota": "5. The Autopilot",
    "Gli esercizi guidati funzionano senza intelligenza artificiale: ogni indizio è preparato e approvato dal docente.":
        "Guided exercises work without artificial intelligence: every hint is prepared and approved by the teacher.",
    "la risposta viene verificata e gli errori più comuni vengono riconosciuti;":
        "your answer is checked and the most common mistakes are recognised;",
    "si possono chiedere fino a tre indizi;": "you can ask for up to three hints;",
    "dopo alcuni tentativi si apre la soluzione passo passo.": "after a few attempts the step-by-step solution opens.",
    "6. Segnalazioni e lingua": "6. Reports and language",
    "Su ogni scheda e su ogni esercizio c'è il pulsante <b>Segnala</b>: un errore trovato da uno studente arriva direttamente alla Torre, che riceve anche un avviso via email e, ogni sera, il riepilogo delle segnalazioni aperte. Dal Profilo si possono inviare suggerimenti sull'app.":
        "Every sheet and every exercise has a <b>Report</b> button: an error found by a student goes straight to the Tower, which also gets an email notice and, every evening, a summary of the open reports. Suggestions about the app can be sent from the Profile.",
    "Argomenti PoliNav – Navigazione aerea e Logistica": "PoliNav topics – Air navigation and Logistics",
    "I 73 argomenti PoliNav di Scienze e Tecnologie Applicate, Scienze della Navigazione aerea e Logistica, per anno, con schede ed esercitazioni.":
        "The 73 PoliNav topics of Applied Science and Technology, Air Navigation Science and Logistics, by year, with sheets and exercises.",
    "ARGOMENTI": "TOPICS",
    "Il programma <span>in 73 argomenti</span>": "The syllabus <span>in 73 topics</span>",
    "Scienze e Tecnologie Applicate (II anno), Scienze della Navigazione aerea (III, IV, V anno) e Logistica (III e IV anno), con le schede PoliNav di ogni argomento.":
        "Applied Science and Technology (Year II), Air Navigation Science (Years III, IV, V) and Logistics (Years III and IV), with the PoliNav sheets for each topic. The sheets are in Italian.",
    "Vai a:": "Go to:",
    "Nell'app": "In the app",
    "disponibile nell'app ·": "available in the app ·",
    "Nell'app + esercizi guidati": "In the app + guided exercises",
    "con esercizi guidati dell'Autopilota<br> <span class=\"es\">S</span> esercitazioni scritte previste · <span class=\"es\">P</span> esercitazioni pratiche previste dal programma":
        "with guided Autopilot exercises<br> <span class=\"es\">S</span> written exercises planned · <span class=\"es\">P</span> practical exercises planned in the syllabus",
    "Nell'app ogni docente pubblica gli argomenti per la sua classe, man mano che li spiega: gli altri restano visibili come «in arrivo». Problemi completi e prove d'esame del V anno stanno in «Problemi completi e verifiche», il riepilogo di ogni anno.":
        "In the app each teacher publishes the topics for their class as they are taught: the others stay visible as “coming soon”. Complete problems and the Year V exam papers are in “Complete problems and tests”, the review of each year.",
    "STA · Scienze e Tecnologie Applicate – II anno <small>13 schede · 37 pagine A3</small>":
        "STA · Applied Science and Technology – Year II <small>13 sheets · 37 A3 pages</small>",
    "Codice": "Code",
    "Argomento": "Topic",
    "Esercitazioni": "Exercises",
    "Stato": "Status",
    "Galleggiare nell'aria: Archimede, palloni e dirigibili": "Floating in the air: Archimedes, balloons and airships",
    "L'aria in movimento: Bernoulli, profili e portanza": "Air in motion: Bernoulli, aerofoils and lift",
    "Le forze in volo: potenza, salita, planata e virata": "The forces in flight: power, climb, glide and turn",
    "Ai comandi: cloche, pedali e circuito di traffico": "At the controls: stick, pedals and traffic circuit",
    "Equilibrio in volo: stabilità e baricentro": "Balance in flight: stability and centre of gravity",
    "Leggere il volo: altimetro, anemometro e giroscopi": "Reading the flight: altimeter, airspeed indicator and gyros",
    "Partire e arrivare: decollo, atterraggio e carrelli": "Departing and arriving: take-off, landing and landing gear",
    "Oltre il suono: Mach, onde d'urto e bang": "Beyond sound: Mach, shock waves and sonic boom",
    "La spinta: pistoni, eliche e motori a getto": "Thrust: piston engines, propellers and jet engines",
    "Volare in verticale: rotore, comandi e autorotazione": "Flying vertically: rotor, controls and autorotation",
    "Il corpo in volo: ossigeno, sensi e accelerazioni": "The body in flight: oxygen, senses and accelerations",
    "Breve storia del volo: da Leonardo allo spazio": "A short history of flight: from Leonardo to space",
    "Lo scheletro dell'aereo: travi, semiguscio e fatica": "The aircraft's skeleton: beams, semi-monocoque and fatigue",
    "NAV · Scienze della Navigazione aerea – III anno <small>16 schede · 82 pagine A3</small>":
        "NAV · Air Navigation Science – Year III <small>16 sheets · 82 A3 pages</small>",
    "Unità di misura e conversioni": "Units of measurement and conversions",
    "Gli aeromobili: categorie e impieghi": "Aircraft: categories and uses",
    "Esercitazioni scritte": "Written exercises",
    "Esercitazioni pratiche": "Practical exercises",
    "NAV · Scienze della Navigazione aerea – IV anno <small>13 schede · 74 pagine A3</small>":
        "NAV · Air Navigation Science – Year IV <small>13 sheets · 74 A3 pages</small>",
    "Il traffico aereo 2: servizi ed enti ATS": "Air traffic 2: ATS services and units",
    "Gli spazi aerei: classi, regioni e rotte": "Airspace: classes, regions and routes",
    "AIS: AIP, NOTAM e informazioni aeronautiche": "AIS: AIP, NOTAM and aeronautical information",
    "L'avvicinamento: servizio APP e procedure": "The approach: APP service and procedures",
    "Le telecomunicazioni aeronautiche: reti e servizi": "Aeronautical telecommunications: networks and services",
    "Volare secondo le regole: SERA e piano di volo": "Flying by the rules: SERA and the flight plan",
    "Uso delle Strip per voli VFR": "Using strips for VFR flights",
    "Parlare in radio 2: fraseologia": "Talking on the radio 2: phraseology",
    "NAV · Scienze della Navigazione aerea – V anno <small>14 schede · 70 pagine A3</small>":
        "NAV · Air Navigation Science – Year V <small>14 sheets · 70 A3 pages</small>",
    "Complementi di radionavigazione": "Further radio navigation",
    "METAR, TAF e carte: il meteo per il volo": "METAR, TAF and charts: weather for flying",
    "Meteo pericoloso: temporali, turbolenza e ghiaccio": "Hazardous weather: thunderstorms, turbulence and icing",
    "Le carte aeronautiche: Mercatore, Lambert e polari": "Aeronautical charts: Mercator, Lambert and polar",
    "Il cerchio massimo: rotte ortodromiche": "The great circle: orthodromic routes",
    "Il controllo in rotta: ACC e separazioni": "En-route control: ACC and separation",
    "Radar primario e secondario nel controllo": "Primary and secondary radar in air traffic control",
    "Giroscopi e piattaforme inerziali": "Gyroscopes and inertial platforms",
    "Navigazione satellitare": "Satellite navigation",
    "Data link: CPDLC, ADS e ACARS": "Data link: CPDLC, ADS and ACARS",
    "Safety, Security e Human factors": "Safety, Security and Human factors",
    "Uso delle strip per voli IFR": "Using strips for IFR flights",
    "Parlare in radio 3: fraseologia": "Talking on the radio 3: phraseology",
    "LOG · Logistica generale e aeroportuale – III anno <small>10 schede · 33 pagine A3</small>":
        "LOG · General and airport logistics – Year III <small>10 sheets · 33 A3 pages</small>",
    "Che cos'è la logistica: storia e definizioni": "What logistics is: history and definitions",
    "Magazzino e scorte: la logistica dei materiali": "Warehouse and stocks: materials logistics",
    "Spedire le merci: sistemi e scelta del trasporto": "Shipping goods: transport systems and how to choose them",
    "Mezzi, imballaggi e pallet": "Vehicles, packaging and pallets",
    "Chi fa la logistica: operatori e costi": "Who does logistics: operators and costs",
    "Lavorare bene e sicuri: produttività e prevenzione": "Working well and safely: productivity and prevention",
    "Nodi intermodali e Incoterms": "Intermodal hubs and Incoterms",
    "Affidare la logistica: outsourcing, contratti e assicurazioni": "Outsourcing logistics: contracts and insurance",
    "Logistica digitale: codifica, tracciabilità e gestionali":
        "Digital logistics: coding, traceability and management software",
    "Navi e aerei cargo: mezzi e unità di carico": "Cargo ships and aircraft: vehicles and load units",
    "LOG · Logistica generale e aeroportuale – IV anno <small>10 schede · 32 pagine A3</small>":
        "LOG · General and airport logistics – Year IV <small>10 sheets · 32 A3 pages</small>",
    "Aeroporti e infrastrutture": "Airports and infrastructure",
    "Segnaletica e sistemi luminosi aeroportuali": "Airport signs and lighting systems",
    "Gestione dei bagagli in ambito aeroportuale": "Baggage handling at airports",
    "La gestione delle merci in ambito aeronautico": "Cargo handling in aviation",
    "Mezzi, attrezzature e unità di carico": "Vehicles, equipment and unit load devices",
    "Caricamento e stivaggio delle merci": "Loading and stowing cargo",
    "Assistenza a terra e gestione dei piazzali": "Ground handling and apron management",
    "Soccorso, antincendio e certificazione dei prestatori": "Rescue, firefighting and handler certification",
    "Ruolo e compiti del gestore aeroportuale": "Role and duties of the airport operator",
    "AWB, responsabilità e tariffe del cargo aereo": "AWB, liability and air cargo rates",
    "PoliNav – I video": "PoliNav – Videos",
    "Brevi video animati di Scienze della Navigazione aerea. Due minuti, un'idea sola, un esercizio finale.":
        "Short animated videos on Air Navigation Science, in Italian. Two minutes, one idea, one final exercise.",
    "I VIDEO DI POLINAV": "POLINAV VIDEOS",
    "Un'idea sola, <span>due minuti</span>": "One idea, <span>two minutes</span>",
    "Quattro brevi video animati di Scienze della Navigazione, III anno. Accompagnano le schede: ogni video finisce con un esercizio da provare.":
        "Four short animated videos on Navigation Science, Year III, spoken in Italian with Italian subtitles. They go with the sheets: every video ends with an exercise to try.",
    "Velocità e vento": "Airspeed and wind",
    "Perché l'aereo non va dove punta il muso": "Why the aircraft doesn't go where its nose points",
    "Italiano": "Italian",
    "Il tuo browser non mostra i video.": "Your browser does not show the videos.",
    "La deriva e la correzione di deriva, da Reggio Calabria a Lamezia Terme.":
        "Drift and the wind correction angle, from Reggio Calabria to Lamezia Terme.",
    "2:03 · Nell'app: <a href=\"/app\">scheda NAV.III.11</a> ed esercizi guidati":
        "2:03 · In the app: <a href=\"/app\">sheet NAV.III.11</a> and guided exercises",
    "Tre velocità per un solo aereo": "Three airspeeds for a single aircraft",
    "IAS, CAS e TAS: la lancetta è una, le velocità sono tre.": "IAS, CAS and TAS: one needle, three speeds.",
    "Il triangolo del vento, freccia per freccia": "The wind triangle, arrow by arrow",
    "Prua e velocità al suolo con matita, righello e compasso.":
        "Heading and ground speed with pencil, ruler and compasses.",
    "Il regolo CR-3 in tre minuti": "The CR-3 flight computer in three minutes",
    "Lo stesso volo del video precedente, risolto con il regolo circolare.":
        "The same flight as the previous video, solved with the circular flight computer.",
    "2:33 · Nell'app: <a href=\"/app\">scheda NAV.III.11 e NAV.III.00.03</a> ed esercizi guidati":
        "2:33 · In the app: <a href=\"/app\">sheets NAV.III.11 and NAV.III.00.03</a> and guided exercises",
    "Il resto è nell'app": "The rest is in the app",
    "Questi video sono un assaggio. Nell'<b>app PoliNav</b> trovi le schede a cui si riferiscono, gli esercizi guidati con l'Autopilota per provare subito e i calcolatori. Lì, dentro le schede, ci sono già altri 39 video per chi ha accesso: l'aereo e i suoi comandi, la Terra e le rotte, il tempo, l'atmosfera e le quote, gli enti e la radio per il III anno; l'NDB, il VOR e l'ILS, le attese, le nubi, il föhn, il vento e i fronti, radar, intercetti, raggio d'azione, punto critico e ricerche in mare per il IV.":
        "These videos are a taste. In the <b>PoliNav app</b> you will find the sheets they refer to, guided exercises with the Autopilot to practise straight away, and the calculators. Inside the sheets there are already 39 more videos for those who have access: the aircraft and its controls, the Earth and routes, time, the atmosphere and altitudes, ATS units and radio for Year III; NDB, VOR and ILS, holding, clouds, the foehn, wind and fronts, radar, intercepts, radius of action, critical point and sea searches for Year IV.",
    "Per docenti e classi": "For teachers and classes",
    "I video partono solo quando premi il pulsante e stanno su questo sito: niente cookie, niente tracciamento. Testi controllati e approvati da Bruno Polifroni; la voce e il ritratto sono i suoi, riprodotti con strumenti di intelligenza artificiale. Sono materiale didattico: non usarli per la navigazione. Jeppesen e CR-3 sono marchi di Jeppesen; PoliNav non è affiliato a Jeppesen.":
        "The videos start only when you press the button and are hosted on this site: no cookies, no tracking. Scripts checked and approved by Bruno Polifroni; the voice and the portrait are his, reproduced with artificial intelligence tools. They are teaching material: do not use them for navigation. Jeppesen and CR-3 are trademarks of Jeppesen; PoliNav is not affiliated with Jeppesen.",
    "Rotta di sviluppo dell'app PoliNav": "PoliNav app development roadmap",
    "Versioni dell'app PoliNav già completate, prossime tappe (Google Play, iOS, simulazioni) e diario di bordo del progetto.":
        "PoliNav app versions already completed, next steps (Google Play, iOS, simulations) and the project logbook.",
    "ROTTA": "ROADMAP",
    "Rotta <span>di sviluppo</span>": "Development <span>roadmap</span>",
    "Le versioni si aggiungono a piccoli passi. I contenuti (schede ed esercizi) arrivano nell'app anche senza nuove versioni.":
        "Versions build up in small steps. Content (sheets and exercises) reaches the app even without a new version.",
    "Le tappe": "The legs",
    "Fatto": "Done",
    "Struttura dei 60 argomenti, caricamento delle schede (pagina intera e riquadri), Cassetta degli attrezzi.":
        "Structure of the 60 topics, sheet upload (full page and panels), Toolbox.",
    "0.2 · Rullaggio": "0.2 · Taxi",
    "Classi per anno scolastico, docenti abilitati, imbarco con codice e conferme, pubblicazione degli argomenti per classe, esercizi guidati con l'Autopilota, segnalazioni.":
        "Classes by school year, enabled teachers, boarding with a code and confirmations, publishing topics by class, guided exercises with the Autopilot, reports.",
    "0.2.3 · Verso lo store": "0.2.3 · Towards the store",
    "Accesso con Google con scelta dell'account, eliminazione dell'account dall'app, aggiornamenti senza reinstallare.":
        "Google sign-in with account choice, account deletion from the app, updates without reinstalling.",
    "Home dopo l'accesso, accesso d'istituto approvato dalla Torre, attivazione in blocco degli argomenti, sospensione degli utenti, nuova icona.":
        "Home after sign-in, school access approved by the Tower, bulk activation of topics, user suspension, new icon.",
    "0.4 · Accessi e classi": "0.4 · Access and classes",
    "Richieste di accesso alla Torre per ogni nuovo utente, accessi previsti, email e password, email da info@polinav.it, gestione e archivio delle classi, Sostituisci PDF; caricate tutte le 143 schede, STA compresa.":
        "Access requests to the Tower for every new user, planned access, email and password, emails from info@polinav.it, class management and archive, Replace PDF; all 143 sheets uploaded, STA included.",
    "0.4.x · Aggiornamenti al volo": "0.4.x · Over-the-air updates",
    "Anteprime immediate, schede da salvare sul telefono (anche tutte insieme), calcolatori con «Mostra i passaggi» compreso carico e centraggio, passaggio d'anno delle classi, glossario e ricerca, esercizi guidati di Logistica.":
        "Instant previews, sheets to save on the phone (also all at once), calculators with “Show the steps” including weight and balance, moving classes to the next year, glossary and search, guided Logistics exercises.",
    "In corso": "In progress",
    "Google Play e prove con le classi": "Google Play and trials with the classes",
    "Test chiuso su Google Play attivo: dal 17 dicembre 12 tester, 14 giorni prima di chiedere la pubblicazione. Giro di prova con studenti e docenti.":
        "Closed testing on Google Play active: 12 testers since 17 December, 14 days before requesting publication. Trial round with students and teachers.",
    "Prossima tappa": "Next leg",
    "Decollo e salita": "Take-off and climb",
    "Missioni e consegne, quiz, calendario e promemoria; esercizi guidati estesi a tutti gli argomenti.":
        "Missions and assignments, quizzes, calendar and reminders; guided exercises extended to all topics.",
    "Crociera": "Cruise",
    "Simulazioni interattive: strip VFR, piano di volo, segnaletica aeroportuale.":
        "Interactive simulations: VFR strips, flight plan, airport signs.",
    "Fraseologia e meteo": "Phraseology and weather",
    "Fraseologia aeronautica con audio, lettura di METAR e TAF.":
        "Aeronautical phraseology with audio, reading METAR and TAF.",
    "0.4.21 · PoliNav sul computer": "0.4.21 · PoliNav on your computer",
    "La stessa app da Chrome o Edge, da installare con la sua icona. In prova dal 29 dicembre 2026: prima i docenti, poi tutti.":
        "The same app in Chrome or Edge, installable with its own icon. Being tested since 29 December 2026: teachers first, then everyone.",
    "iPhone e iPad": "iPhone and iPad",
    "In prova con TestFlight dal 28 dicembre 2026; poi la pubblicazione sull'App Store.":
        "Being tested with TestFlight since 28 December 2026; then publication on the App Store.",
    "1.0 · Atterraggio": "1.0 · Landing",
    "Stabilità, promozione delle classi a fine anno scolastico, esercizi guidati e simulazioni per tutti gli argomenti.":
        "Stability, moving classes up at the end of the school year, guided exercises and simulations for all topics.",
    "Le tappe future indicano la direzione, non date garantite: l'ordine può cambiare in base alle prove con le classi.":
        "Future legs show the direction, not guaranteed dates: the order may change depending on the trials with the classes.",
    "Diario di bordo": "Logbook",
    "Quattro nuovi video animati nell'app per il IV anno: il VOR e le radiali, le tre entrate nel circuito di attesa, come nasce una nube, fronte caldo e fronte freddo. Quattro esercizi guidati in più: ora sono 195.":
        "Four new animated videos in the app for Year IV: the VOR and radials, the three holding entries, how a cloud forms, warm and cold fronts. Four more guided exercises: there are now 195.",
    "Otto nuovi video animati nell'app: perché un'ala vola, lo stallo, i comandi di volo, il circuito di traffico, il Pitot tappato, il baricentro, gli enti del traffico aereo e il readback. Con questi il programma dei video del III anno è completo. Otto esercizi guidati in più: ora sono 191.":
        "Eight new animated videos in the app: why a wing flies, the stall, the flight controls, the traffic circuit, the blocked Pitot tube, the centre of gravity, ATS units and the readback. With these, the Year III video programme is complete. Eight more guided exercises: there are now 191.",
    "Sei nuovi video animati nell'app, dentro le schede III.06 e III.07: latitudine e longitudine, miglio nautico, Δφ e Δλ, nord vero, magnetico e bussola, navigazione per parallelo, lossodromia e ortodromia. Con loro sei esercizi guidati: ora sono 183.":
        "Six new animated videos in the app, inside sheets III.06 and III.07: latitude and longitude, the nautical mile, Δφ and Δλ, true, magnetic and compass north, parallel sailing, rhumb line and great circle. With them come six guided exercises: there are now 183.",
    "PoliNav arriva sul computer: si apre da polinav.it/pc con Chrome o Edge, con lo stesso account del telefono, e si installa con la sua icona. In prova, prima per i docenti. Con l'aggiornamento 0.4.21 la ricerca segue subito le schede sostituite e i titoli hanno la punteggiatura giusta.":
        "PoliNav comes to the computer: open it at polinav.it/pc with Chrome or Edge, with the same account as on the phone, and install it with its own icon. Being tested, teachers first. With update 0.4.21 the search immediately follows replaced sheets, and titles have the right punctuation.",
    "Manuale d'uso rifatto: tutte le funzioni dell'app, con 40 schermate nuove, i video, il formulario, le classi condivise e una tabella dalla A alla Z. Si scarica anche in PDF, sempre aggiornato insieme al sito.":
        "User manual rewritten: all the app's features, with 40 new screenshots, the videos, the formula book, shared classes and an A–Z table. It can also be downloaded as a PDF, always updated together with the site.",
    "Nove nuovi video animati nell'app, dentro la scheda IV.09: moto relativo, intercetti con e senza vento, raggio d'azione e punto di non ritorno, base mobile, punto critico e ricerca in mare a quadrato crescente. Con loro nove esercizi guidati: ora sono 177.":
        "Nine new animated videos in the app, inside sheet IV.09: relative motion, intercepts with and without wind, radius of action and point of no return, moving base, critical point and expanding square search at sea. With them come nine guided exercises: there are now 177.",
    "Aggiornamenti al volo 0.4.18 e 0.4.19: i video si aprono direttamente dalle schede, alla pagina giusta, e il Programma dice quali argomenti ne hanno. Alla fine di ogni video, «Prova l'esercizio» o «Torna alla scheda».":
        "Over-the-air updates 0.4.18 and 0.4.19: videos open directly from the sheets, at the right page, and the Syllabus shows which topics have them. At the end of each video: “Try the exercise” or “Back to the sheet”.",
    "Nuova pagina «Video»: i primi quattro video animati di Navigazione del III anno, dedicati a velocità e vento. Due minuti ciascuno, con sottotitoli e un esercizio finale.":
        "New “Videos” page: the first four animated videos on Year III Navigation, about airspeed and wind. Two minutes each, with subtitles and a final exercise.",
    "Aggiornamento al volo 0.4.17: per la Torre, il pulsante «Assegna classe» accanto a ogni studente già autorizzato.":
        "Over-the-air update 0.4.17: for the Tower, an “Assign class” button next to every student already authorised.",
    "Nuovi contenuti di Navigazione: al V anno la scheda V.09.02 «Procedure RNAV e RNP» (8 pagine, con Malpensa, Bergamo e Reggio Calabria) e due fogli di esercizi svolti, «Anticipo di virata su waypoint fly-by» e «Rateo di discesa e tempo sul finale RNP». Aggiornate anche V.09 e le schede sulle strip IV.12 e V.12, con la strip arancione dei veicoli sull’area di manovra.":
        "New Navigation content: for Year V, sheet V.09.02 “RNAV and RNP procedures” (8 pages, with Malpensa, Bergamo and Reggio Calabria) and two worksheets with solutions, “Turn anticipation at fly-by waypoints” and “Rate of descent and time on RNP final”. V.09 and the strip sheets IV.12 and V.12 were also updated, with the orange strip for vehicles on the manoeuvring area.",
    "PoliNav arriva su iPhone e iPad: versione di prova approvata da Apple per TestFlight, con accesso Google, Apple o email e password.":
        "PoliNav comes to iPhone and iPad: test version approved by Apple for TestFlight, with Google, Apple or email and password sign-in.",
    "Aggiornamento al volo 0.4.16: nuovo calcolatore «Latitudini crescenti» (sfera ed ellissoide di Hayford); la lossodromia sulle lunghe distanze usa Hayford, come il formulario. Formulario rev. 1.4 con l'appendice «Tavole»: tavole XI e XII delle latitudini crescenti, passo 1′ da 0° a 80°, calcolate con le formule.":
        "Over-the-air update 0.4.16: new “Meridional parts” calculator (sphere and Hayford ellipsoid); the rhumb line over long distances uses Hayford, like the formula book. Formula book rev. 1.4 with the “Tables” appendix: Tables XI and XII of meridional parts, 1′ step from 0° to 80°, calculated from the formulas.",
    "Aggiornamento al volo 0.4.15: con una pagina aperta lo schermo ruota davvero girando il telefono. Preparato il codice della versione per iPhone e iPad.":
        "Over-the-air update 0.4.15: with a page open, the screen really rotates when you turn the phone. Code for the iPhone and iPad version prepared.",
    "Aggiornamento al volo 0.4.14, dalle segnalazioni dei tester: negli esercizi guidati pedici e apici veri (GMT del TOC, φ e λ dei punti, grandezze di salita e discesa) e tastiera che non copre più il campo della risposta. Glossario: definizioni di BKN e FEW riscritte.":
        "Over-the-air update 0.4.14, from the testers' reports: real subscripts and superscripts in the guided exercises (GMT at TOC, φ and λ of the points, climb and descent quantities) and a keyboard that no longer covers the answer field. Glossary: BKN and FEW definitions rewritten.",
    "Contenuti rinnovati: titoli nuovi per 54 argomenti di Navigazione, Logistica e STA, schede controllate e aggiornate, esercizi con dati e scenari nuovi (aeroporti del Sud, aerei reali). 133 esercizi guidati di Navigazione, anche del V anno, approvati. Formulario di navigazione nell'app (rev. 1.3), con le tavole VIII, IX e X ricalcolate.":
        "Content renewed: new titles for 54 topics of Navigation, Logistics and STA, sheets checked and updated, exercises with new data and scenarios (airports in southern Italy, real aircraft). 133 guided Navigation exercises approved, Year V included. Navigation formula book in the app (rev. 1.3), with Tables VIII, IX and X recalculated.",
    "Aggiornamento al volo 0.4.11: pulsante Ruota per la pagina intera, classi condivise con un collega, segnalazioni con risposta in due momenti.":
        "Over-the-air update 0.4.11: Rotate button for the full page, classes shared with a colleague, reports answered in two stages.",
    "Raggiunti i 12 tester del test chiuso su Google Play. Nuove schede III.00.02 «Il plotter PJ-1» e III.00.03 «Il regolo CR-3», con le foto degli strumenti. Calcolatore di carico e centraggio, 24 esercizi guidati di Logistica, «Scarica tutte» le schede di un argomento.":
        "The 12 testers for closed testing on Google Play reached. New sheets III.00.02 “The PJ-1 plotter” and III.00.03 “The CR-3 flight computer”, with photos of the instruments. Weight and balance calculator, 24 guided Logistics exercises, “Download all” for the sheets of a topic.",
    "Versione 0.4.0 su Google Play (test chiuso). Aggiornamenti al volo 0.4.1–0.4.4: anteprime immediate, schede salvate sul telefono, calcolatori, passaggio d'anno, glossario e ricerca. Online il manuale d'uso.":
        "Version 0.4.0 on Google Play (closed testing). Over-the-air updates 0.4.1–0.4.4: instant previews, sheets saved on the phone, calculators, moving to the next year, glossary and search. User manual online.",
    "Caricate nell'app tutte le 143 schede finite, STA del II anno compreso. Versione 0.4, parti 1 e 2. Attive le email da info@polinav.it. Nella scheda III.00 due pagine nuove sul regolo circolare (Jeppesen CR-3/CR-5).":
        "All 143 finished sheets uploaded to the app, including STA for Year II. Version 0.4, parts 1 and 2. Emails from info@polinav.it active. Two new pages on the circular flight computer (Jeppesen CR-3/CR-5) in sheet III.00.",
    "Prima prova completa su un telefono Android: accesso con Google riuscito. Caricate le 14 schede di teoria di Navigazione III. Chiusa la versione 0.3. Online il sito polinav.it.":
        "First full trial on an Android phone: Google sign-in successful. The 14 theory sheets of Navigation III uploaded. Version 0.3 completed. The polinav.it site goes online.",
    "Accesso con Google («Decolla con Google»).": "Google sign-in (“Take off with Google”).",
    "Il server dell'app è online.": "The app's server is online.",
    "Segnalazioni di errori e suggerimenti dall'app.": "Error reports and suggestions from the app.",
    "Autopilota: 24 esercizi guidati su Forma della Terra e coordinate geografiche.":
        "Autopilot: 24 guided exercises on the shape of the Earth and geographic coordinates.",
    "Versione 0.2 «Rullaggio»: classi, imbarco, pubblicazione per classe.":
        "Version 0.2 “Taxi”: classes, boarding, publishing by class.",
    "Versione 0.1 «Hangar».": "Version 0.1 “Hangar”.",
    "Definita la struttura: 60 argomenti, sezioni fisse, piano delle versioni.":
        "Structure defined: 60 topics, fixed sections, version plan.",
    "Avvio del progetto dell'app PoliNav.": "The PoliNav app project begins.",
    "PoliNav per docenti e studenti – classi e codice d'imbarco":
        "PoliNav for teachers and students – classes and boarding code",
    "Come usare PoliNav in classe: abilitazione dei docenti, creazione delle classi, codice d'imbarco per gli studenti.":
        "How to use PoliNav in class: enabling teachers, creating classes, boarding code for students.",
    "DOCENTI E STUDENTI": "TEACHERS AND STUDENTS",
    "Si sale <span>a bordo</span>": "Getting <span>on board</span>",
    "Le classi PoliNav funzionano come un equipaggio: il docente crea la classe, gli studenti salgono a bordo con il codice d'imbarco.":
        "PoliNav classes work like a crew: the teacher creates the class, the students get on board with the boarding code.",
    "<b>Fase sperimentale.</b> Per ora l'app è in prova con un numero limitato di classi. Per partecipare scrivi a <a href=\"mailto:info@polinav.it\">info@polinav.it</a>.":
        "<b>Experimental phase.</b> For now the app is being tested with a limited number of classes. To take part, write to <a href=\"mailto:info@polinav.it\">info@polinav.it</a>.",
    "Per i docenti (Comandanti)": "For teachers (Captains)",
    "Scrivi a <a href=\"mailto:info@polinav.it\">info@polinav.it</a> dal tuo indirizzo istituzionale.":
        "Write to <a href=\"mailto:info@polinav.it\">info@polinav.it</a> from your school email address.",
    "La Torre ti abilita come <b>Comandante</b> e può inserire la tua email tra gli <b>accessi previsti</b>: così al primo accesso entri subito.":
        "The Tower enables you as a <b>Captain</b> and can add your email to the <b>planned access</b> list, so you get in straight away at your first sign-in.",
    "Entra nell'app con <b>Decolla con Google</b> oppure con <b>email e password</b>, usando l'indirizzo abilitato.":
        "Sign in to the app with <b>Take off with Google</b> or with <b>email and password</b>, using the enabled address.",
    "In <b>Classi</b> crea la classe (nome, anno di corso, materie): ricevi un <b>codice d'imbarco</b> da dare agli studenti, anche alla lavagna.":
        "In <b>Classes</b> create the class (name, year, subjects): you get a <b>boarding code</b> to give your students, even on the blackboard.",
    "Autorizza le <b>richieste d'imbarco</b> che arrivano.": "Clear the <b>boarding requests</b> as they arrive.",
    "Pubblica gli argomenti man mano che li spieghi, uno alla volta o tutti insieme.":
        "Publish the topics as you teach them, one at a time or all together.",
    "Per gli studenti (Cadetti)": "For students (Cadets)",
    "Installa l'app: durante la prova si installa su invito, poi basterà Google Play.":
        "Install the app: during the trial it is installed by invitation; later Google Play will be enough.",
    "Entra con <b>Decolla con Google</b>, con l'account che ti indica il docente (di solito quello della scuola), oppure con <b>email e password</b>: ti arriva un codice di conferma via email.":
        "Sign in with <b>Take off with Google</b>, using the account your teacher tells you (usually the school one), or with <b>email and password</b>: you will receive a confirmation code by email.",
    "Al primo accesso la tua richiesta va alla Torre: attendi l'autorizzazione.":
        "At your first sign-in your request goes to the Tower: wait for clearance.",
    "In <b>Classi</b> tocca <b>Chiedi l'imbarco</b> e scrivi il codice della classe.":
        "In <b>Classes</b> tap <b>Request boarding</b> and enter the class code.",
    "Quando il docente ti autorizza, in <b>Programma</b> trovi gli argomenti pubblicati per la tua classe.":
        "When the teacher clears you, you will find the topics published for your class in <b>Syllabus</b>.",
    "Hai trovato un errore? Tocca <b>Segnala</b> sulla scheda o sull'esercizio.":
        "Found an error? Tap <b>Report</b> on the sheet or the exercise.",
    "Domande frequenti su PoliNav": "PoliNav frequently asked questions",
    "Costi, dispositivi supportati, accesso, Autopilota, segnalazioni, privacy ed eliminazione dell'account nell'app PoliNav.":
        "Costs, supported devices, sign-in, Autopilot, reports, privacy and account deletion in the PoliNav app.",
    "DOMANDE": "FAQ",
    "Domande <span>frequenti</span>": "Frequently asked <span>questions</span>",
    "Le risposte veloci. Per tutto il resto: info@polinav.it": "The quick answers. For everything else: info@polinav.it",
    "Che cos'è PoliNav?": "What is PoliNav?",
    "Un'app didattica per lo studio della navigazione aerea e della logistica negli istituti aeronautici: schede di teoria, esercizi guidati e classi gestite dai docenti. Le schede nascono dalle infografiche PoliNav – Flight Training Notes.":
        "A learning app for studying air navigation and logistics in Italian aeronautical high schools: theory sheets, guided exercises and classes run by the teachers. The sheets come from the PoliNav – Flight Training Notes infographics.",
    "Quanto costa?": "How much does it cost?",
    "Niente. L'app è gratuita perché è in fase sperimentale, e non contiene pubblicità.":
        "Nothing. The app is free because it is in an experimental phase, and it has no advertising.",
    "Chi può usarla?": "Who can use it?",
    "Durante la prova, le classi e i docenti che partecipano alla sperimentazione: ogni nuovo account viene autorizzato dalla Torre. Se sei un docente e vuoi provarla con le tue classi, scrivi a <a href=\"mailto:info@polinav.it\">info@polinav.it</a>.":
        "During the trial, the classes and teachers taking part in it: every new account is authorised by the Tower. If you are a teacher and want to try it with your classes, write to <a href=\"mailto:info@polinav.it\">info@polinav.it</a>.",
    "Su quali dispositivi funziona?": "Which devices does it work on?",
    "Su Android; in prova con TestFlight, su iPhone e iPad con iOS o iPadOS 16.4 o successivo; in prova anche sul computer, dal browser.":
        "On Android; being tested with TestFlight, on iPhone and iPad with iOS or iPadOS 16.4 or later; being tested on computers too, from the browser.",
    "Come si usa sul computer?": "How do I use it on a computer?",
    "Apri <a href=\"/pc\">polinav.it/pc</a> con Chrome o Edge ed entra con lo stesso account del telefono. Poi, da Profilo → «Installa su questo computer», PoliNav prende la sua icona come un programma. È in prova e si apre un po' alla volta, prima ai docenti. <a href=\"/manuale#computer\">Istruzioni complete</a>.":
        "Open <a href=\"/pc\">polinav.it/pc</a> with Chrome or Edge and sign in with the same account as on your phone. Then, from Profile → “Install on this computer”, PoliNav gets its own icon like a program. It is being tested and opens up gradually, teachers first. <a href=\"/manuale#computer\">Full instructions</a>.",
    "Quando sarà su Google Play?": "When will it be on Google Play?",
    "Su Google Play c'è già, ma in test chiuso: la installa chi è nell'elenco dei tester. Appena l'app sarà disponibile per tutti, il link e il QR per installarla compariranno su questo sito.":
        "It is already on Google Play, but in closed testing: only people on the testers' list can install it. As soon as the app is available to everyone, the link and the QR code to install it will appear on this site.",
    "Come si entra?": "How do I sign in?",
    "Con il proprio account Google, toccando «Decolla con Google» (l'app chiede ogni volta quale account usare), oppure, per chi non ha un account Google, con «Entra con email e password» (su iPhone e iPad anche con «Accedi con Apple»): un codice di conferma arriva via email e la password dimenticata si può recuperare.":
        "With your Google account, by tapping “Take off with Google” (the app asks every time which account to use), or, if you don't have a Google account, with “Sign in with email and password” (on iPhone and iPad also with “Sign in with Apple”): a confirmation code arrives by email, and a forgotten password can be recovered.",
    "Riceverò email da PoliNav?": "Will I receive emails from PoliNav?",
    "Solo da <a href=\"mailto:info@polinav.it\">info@polinav.it</a> e solo quando servono: il codice di conferma per chi entra con email e password e il recupero della password dimenticata.":
        "Only from <a href=\"mailto:info@polinav.it\">info@polinav.it</a> and only when needed: the confirmation code for those who sign in with email and password, and the recovery of a forgotten password.",
    "Che cos'è l'Autopilota?": "What is the Autopilot?",
    "È la guida degli esercizi: verifica la risposta, riconosce gli errori più comuni, offre fino a tre indizi e, dopo alcuni tentativi, mostra la soluzione passo passo. Non usa intelligenza artificiale: gli indizi sono scritti e approvati dal docente.":
        "It is the guide for the exercises: it checks your answer, recognises the most common mistakes, offers up to three hints and, after a few attempts, shows the step-by-step solution. It does not use artificial intelligence: the hints are written and approved by the teacher.",
    "Ho trovato un errore in una scheda. Cosa faccio?": "I found an error in a sheet. What do I do?",
    "Tocca <b>Segnala</b> sulla scheda o sull'esercizio. In alternativa scrivi a <a href=\"mailto:info@polinav.it\">info@polinav.it</a>.":
        "Tap <b>Report</b> on the sheet or the exercise. Or write to <a href=\"mailto:info@polinav.it\">info@polinav.it</a>.",
    "In che lingua è l'app?": "What language is the app in?",
    "L'interfaccia è in italiano o in inglese, a scelta nel Profilo. Schede ed esercizi sono in italiano.":
        "The interface is in Italian or English, as you choose in the Profile. Sheets and exercises are in Italian.",
    "Quali dati raccoglie l'app?": "What data does the app collect?",
    "Lo spiega l'<a href=\"/privacy\">informativa privacy</a>. Le regole d'uso sono nelle <a href=\"/termini\">condizioni d'uso</a>.":
        "The <a href=\"/privacy\">privacy policy</a> explains it. The rules for use are in the <a href=\"/termini\">terms of use</a>. Both are in Italian.",
    "Come elimino il mio account?": "How do I delete my account?",
    "Dall'app: Profilo → Elimina account. Oppure segui le istruzioni della pagina <a href=\"/elimina-account\">Elimina account</a>.":
        "From the app: Profile → Delete account. Or follow the instructions on the <a href=\"/elimina-account\">Delete account</a> page (in Italian).",
    "Questo sito usa cookie?": "Does this site use cookies?",
    "No. Il sito non usa cookie né strumenti di tracciamento e non raccoglie dati.":
        "No. The site uses no cookies or tracking tools and collects no data.",
    "PoliNav – Note legali": "PoliNav – Legal notes",
    "Avvertenze sull'uso didattico di PoliNav e diritti sui contenuti originali.":
        "Notes on the educational use of PoliNav and rights to its original content.",
    "NOTE LEGALI": "LEGAL NOTES",
    "Avvertenze e <span>diritti</span>": "Notices and <span>rights</span>",
    "Che cosa è PoliNav, come si possono usare i suoi contenuti e come chiedere un'autorizzazione.":
        "What PoliNav is, how its content may be used and how to ask for permission.",
    "Uno strumento di studio": "A study tool",
    "PoliNav (app e sito) è uno strumento didattico per le classi dell'indirizzo aeronautico. Schede, esercizi guidati, tavole, formulario e calcolatori servono a studiare e a esercitarsi: <b>non vanno usati per pianificare o condurre un volo reale</b>. Per il volo fanno fede soltanto le pubblicazioni ufficiali (AIP, NOTAM, normativa in vigore), i manuali di volo degli aeromobili e gli strumenti approvati.":
        "PoliNav (app and site) is a teaching tool for classes on the aeronautical track. Sheets, guided exercises, tables, formula book and calculators are for studying and practising: <b>they must not be used to plan or conduct a real flight</b>. For flying, rely only on the official publications (AIP, NOTAM, regulations in force), the aircraft flight manuals and approved instruments.",
    "Correggiamo gli errori appena ci vengono segnalati, ma i contenuti sono offerti senza garanzia di completezza o di assenza di errori.":
        "We correct errors as soon as they are reported to us, but the content is offered without any guarantee that it is complete or free of errors.",
    "Contenuti originali": "Original content",
    "Schede, video, esercizi e loro svolgimenti, tavole, formulario, grafica, testi, schermate e codice di PoliNav sono opera originale di Bruno Polifroni, © 2026, salvo dove indicato diversamente. Abbiamo scritto, disegnato e calcolato da noi ogni contenuto, rifacendo da zero dati, tracce, tavole e figure, proprio per rispettare il lavoro di autori ed editori.":
        "PoliNav's sheets, videos, exercises and their solutions, tables, formula book, graphics, texts, screenshots and code are the original work of Bruno Polifroni, © 2026, except where stated otherwise. We wrote, drew and calculated all the content ourselves, remaking data, problems, tables and figures from scratch, precisely to respect the work of authors and publishers.",
    "<b>Chiediamo a tutti lo stesso rispetto.</b> Non è consentito copiare, riprodurre, pubblicare, distribuire o modificare i contenuti di PoliNav, anche in parte e anche gratuitamente, senza autorizzazione scritta. Resta libero:":
        "<b>We ask everyone for the same respect.</b> PoliNav content may not be copied, reproduced, published, distributed or modified, even in part and even free of charge, without written permission. The following remain free:",
    "l'uso personale di studio, nell'app e sul sito;": "personal study use, in the app and on the site;",
    "l'uso in classe da parte dei docenti abilitati in PoliNav, con i propri studenti;":
        "classroom use by teachers enabled in PoliNav, with their own students;",
    "la citazione di brevi parti con l'indicazione della fonte «PoliNav – polinav.it», nei limiti previsti dalla legge sul diritto d'autore.":
        "quoting short parts with the source “PoliNav – polinav.it”, within the limits of copyright law.",
    "Per ogni altro uso, per esempio pubblicare una scheda o una tavola su un altro sito, in un libro o in un corso, scrivi a <a href=\"mailto:info@polinav.it\">info@polinav.it</a>: valutiamo volentieri ogni richiesta.":
        "For any other use, such as publishing a sheet or a table on another site, in a book or in a course, write to <a href=\"mailto:info@polinav.it\">info@polinav.it</a>: we are happy to consider every request.",
    "Contenuti di terzi": "Third-party content",
    "Le tracce ministeriali degli esami di Stato sono atti ufficiali; i loro svolgimenti in PoliNav sono originali. I marchi citati (per esempio nomi di strumenti o di aeromobili) appartengono ai rispettivi titolari e sono usati solo per identificarli.":
        "The ministry papers of the Italian State exam are official documents; their solutions in PoliNav are original. The trademarks mentioned (for example names of instruments or aircraft) belong to their respective owners and are used only to identify them.",
    "Se ritieni che un contenuto di PoliNav violi un tuo diritto, scrivi a <a href=\"mailto:info@polinav.it\">info@polinav.it</a> indicando di quale contenuto si tratta: lo verifichiamo subito e, se serve, lo correggiamo o lo togliamo.":
        "If you believe that any PoliNav content infringes a right of yours, write to <a href=\"mailto:info@polinav.it\">info@polinav.it</a> saying which content it is: we will check it at once and, if necessary, correct or remove it.",
    "Per l'uso dell'app valgono anche le <a href=\"/termini\">Condizioni d'uso</a> e l'<a href=\"/privacy\">Informativa sulla privacy</a>.":
        "Use of the app is also governed by the <a href=\"/termini\">Terms of use</a> and the <a href=\"/privacy\">Privacy policy</a> (both in Italian). This English version is a translation: if the two differ, the Italian text applies.",
    "PoliNav dal computer": "PoliNav on your computer",
    "Apri PoliNav dal computer con Chrome o Edge: niente da scaricare, stesso account del telefono.":
        "Open PoliNav on your computer with Chrome or Edge: nothing to download, same account as on your phone.",
    "ENTRA": "SIGN IN",
    "Entra in <span>PoliNav</span>": "Sign in to <span>PoliNav</span>",
    "Lo stesso account, dal telefono e dal computer.": "The same account, on your phone and on your computer.",
    "Dal telefono": "On your phone",
    "PoliNav ha la sua app: aprila dalla sua icona. Legge le schede anche senza rete e ti manda le notifiche. Se non l'hai ancora, ecco come si installa.":
        "PoliNav has its own app: open it from its icon. It reads the sheets even offline and sends you notifications. If you don't have it yet, here is how to install it.",
    "Dal computer": "On your computer",
    "Apri <b>polinav.it/pc</b> con Chrome o Edge: PoliNav parte da sola. Se resti su questa pagina, usa il pulsante.":
        "Open <b>polinav.it/pc</b> with Chrome or Edge: PoliNav starts by itself. If you stay on this page, use the button.",
    "PoliNav – Pagina non trovata": "PoliNav – Page not found",
    "Pagina non trovata.": "Page not found.",
    "ERRORE 404": "ERROR 404",
    "Fuori <span>rotta</span>": "Off <span>course</span>",
    "La pagina che cerchi non esiste o è stata spostata.":
        "The page you are looking for does not exist or has been moved.",
    "Torna alla Home": "Back to Home",
    "Manuale d'uso dell'app PoliNav": "PoliNav app user manual",
    "Tutte le funzioni dell'app PoliNav, con le schermate e il PDF da scaricare: accesso, schede, video, esercizi guidati, calcolatori, formulario, classi, passaggio d'anno e segnalazioni.":
        "All the features of the PoliNav app, with screenshots and a PDF to download: sign-in, sheets, videos, guided exercises, calculators, formula book, classes, moving to the next year and reports.",
    "MANUALE": "MANUAL",
    "Manuale <span>d'uso</span>": "User <span>manual</span>",
    "Il manuale in PDF": "The manual as a PDF",
    "Lo stesso testo, da tenere sul telefono o da stampare: 23 pagine A4, 4,1 MB. Aggiornato il 30 dicembre 2026, insieme a questa pagina.":
        "The same text, to keep on your phone or print: 23 A4 pages, 4.1 MB. Updated on 30 December 2026, together with this page.",
    "Scarica il PDF": "Download the PDF",
    "Indice del manuale": "Manual contents",
    "Primi passi": "First steps",
    "Per i Cadetti (studenti)": "For Cadets (students)",
    "Per i Comandanti (docenti)": "For Captains (teachers)",
    "Per la Torre (amministrazione)": "For the Tower (administration)",
    "Problemi frequenti": "Common problems",
    "Tutte le funzioni A–Z": "All features A–Z",
    "Dall'installazione al primo imbarco.": "From installation to your first boarding.",
    "Chi c'è a bordo": "Who is on board",
    "PoliNav usa le parole del volo. Ogni utente ha uno di questi ruoli:":
        "PoliNav uses the language of flight. Every user has one of these roles:",
    "<b>Cadetto</b>: lo studente. Legge le schede, guarda i video, si allena con gli esercizi, usa i calcolatori;":
        "<b>Cadet</b>: the student. Reads the sheets, watches the videos, practises with the exercises, uses the calculators;",
    "<b>Comandante</b>: il docente. Fa tutto quello che fa il Cadetto e in più gestisce le sue classi;":
        "<b>Captain</b>: the teacher. Does everything a Cadet does and also manages the classes;",
    "<b>Torre</b>: l'amministrazione dell'app. Autorizza gli accessi, carica le schede e risponde alle segnalazioni.":
        "<b>Tower</b>: the app's administration. Authorises access, uploads the sheets and replies to reports.",
    "In basso ci sono sempre le stesse cinque voci: <b>Home</b>, <b>Programma</b>, <b>Classi</b>, <b>Cassetta</b> e <b>Profilo</b>.":
        "The same five items are always at the bottom: <b>Home</b>, <b>Syllabus</b>, <b>Classes</b>, <b>Toolbox</b> and <b>Profile</b>.",
    "I piani": "The plans",
    "<b>Base</b>: gli argomenti liberi, gli strumenti della Cassetta e le funzioni dell'app;":
        "<b>Basic</b>: the free topics, the Toolbox and the app's features;",
    "<b>Scuola</b>: per i docenti e per gli studenti dell'istituto, gratuito, dopo l'approvazione della Torre; vale fino all'estate dell'anno del diploma;":
        "<b>School</b>: for the school's teachers and students, free, after the Tower's approval; valid until the summer of the graduation year;",
    "<b>Completo</b>: tutti gli argomenti, quando la classe ha la licenza completa.":
        "<b>Full</b>: all topics, when the class has the full licence.",
    "Il piano in uso e la sua scadenza si leggono nel <b>Profilo</b>. Chi non ha il piano Completo vede gli argomenti riservati con il lucchetto.":
        "Your current plan and its expiry date are in the <b>Profile</b>. Without the Full plan, reserved topics appear with a padlock.",
    "Installare l'app": "Installing the app",
    "Su <b>Android</b> PoliNav è in <b>test chiuso</b> su Google Play: per installarla bisogna essere nell'elenco dei tester. Su <b>iPhone e iPad</b> è in prova con TestFlight (iOS o iPadOS 16.4 o successivo): serve il link d'invito del docente.":
        "On <b>Android</b> PoliNav is in <b>closed testing</b> on Google Play: to install it you must be on the testers' list. On <b>iPhone and iPad</b> it is being tested with TestFlight (iOS or iPadOS 16.4 or later): you need the invitation link from your teacher.",
    "Chiedi al tuo docente (o scrivi a <a href=\"mailto:info@polinav.it\">info@polinav.it</a>) di essere aggiunto ai tester, indicando l'account Google del telefono.":
        "Ask your teacher (or write to <a href=\"mailto:info@polinav.it\">info@polinav.it</a>) to add you to the testers, giving the Google account used on your phone.",
    "Apri dal telefono il link d'invito che ricevi e tocca <b>Diventa un tester</b>.":
        "On your phone, open the invitation link you receive and tap <b>Become a tester</b>.",
    "Installa PoliNav dal Play Store, con lo stesso account Google.":
        "Install PoliNav from the Play Store, with the same Google account.",
    "Sul <b>computer</b> non c'è niente da scaricare: apri <b>polinav.it/pc</b> con Chrome o Edge. È spiegato in <a href=\"#apri-pc\">Dal computer</a>.":
        "On a <b>computer</b> there is nothing to download: open <b>polinav.it/pc</b> with Chrome or Edge. See <a href=\"#apri-pc\">On your computer</a>.",
    "Se il Play Store dice «Elemento non trovato», di solito il telefono usa un account Google diverso da quello comunicato: controlla l'immagine del profilo in alto a destra nel Play Store.":
        "If the Play Store says “Item not found”, your phone is usually using a different Google account from the one you gave: check the profile picture at the top right of the Play Store.",
    "Entrare": "Signing in",
    "<b>Decolla con Google</b>: con l'account Google del telefono, anche quello d'istituto;":
        "<b>Take off with Google</b>: with the Google account on your phone, including your school account;",
    "<b>Entra con email e password</b>: per chi non ha un account Google. Con <b>Nuovo account</b> scegli la password e ricevi un codice di conferma via email; con <b>Password dimenticata?</b> ne imposti una nuova, sempre con un codice;":
        "<b>Sign in with email and password</b>: for those without a Google account. With <b>New account</b> you choose a password and receive a confirmation code by email; with <b>Forgot your password?</b> you set a new one, again with a code;",
    "<b>Accedi con Apple</b>: solo su iPhone e iPad.": "<b>Sign in with Apple</b>: only on iPhone and iPad.",
    "Al primo accesso la richiesta arriva alla <b>Torre</b>. Appena ti autorizza ricevi una notifica.":
        "At your first sign-in the request goes to the <b>Tower</b>. As soon as it is authorised you get a notification.",
    "<b>Studenti</b>: chi ha un account Google della scuola usi quello, anche su iPhone e iPad. Se entri con Apple e nascondi l'email, la Torre non può riconoscere l'istituto.":
        "<b>Students</b>: if you have a school Google account, use that one, even on iPhone and iPad. If you sign in with Apple and hide your email, the Tower cannot recognise your school.",
    "La schermata di accesso": "The sign-in screen",
    "Email e password": "Email and password",
    "Salire a bordo della classe": "Boarding your class",
    "Il docente ti dà il <b>codice d'imbarco</b>, 6 fra lettere e numeri. Scrivilo e tocca <b>Chiedi l'imbarco</b>: la richiesta va al Comandante della classe e, se serve, alla Torre per la conferma finale.":
        "Your teacher gives you the <b>boarding code</b>, 6 letters and numbers. Enter it and tap <b>Request boarding</b>: the request goes to the class Captain and, if needed, to the Tower for final confirmation.",
    "Nella stessa schermata leggi a che punto è la richiesta («In attesa del docente», «In attesa della Torre»). <b>Ricontrolla</b> aggiorna senza uscire.":
        "The same screen shows the status of your request (“Waiting for the teacher”, “Waiting for the Tower”). <b>Check again</b> refreshes it without leaving the screen.",
    "Per salire anche su un'altra classe, il campo del codice è in <b>Classi</b>.":
        "To board another class as well, the code field is in <b>Classes</b>.",
    "Il docente non usa il codice: entra come <b>Comandante</b>, abilitato dalla Torre con la sua email.":
        "Teachers do not use the code: they sign in as <b>Captains</b>, enabled by the Tower with their email.",
    "Imbarco con il codice della classe": "Boarding with the class code",
    "La stessa app sullo schermo grande, con Chrome o Edge.": "The same app on the big screen, with Chrome or Edge.",
    "Aprire PoliNav dal browser": "Opening PoliNav in the browser",
    "Con <b>Chrome</b> o <b>Edge</b> apri <a href=\"/pc\">polinav.it/pc</a>. Non c'è niente da scaricare.":
        "With <b>Chrome</b> or <b>Edge</b>, open <a href=\"/pc\">polinav.it/pc</a>. There is nothing to download.",
    "Entra con lo <b>stesso account del telefono</b>: <b>Accedi con Google</b> oppure <b>Entra con email e password</b>.":
        "Sign in with the <b>same account as on your phone</b>: <b>Sign in with Google</b> or <b>Sign in with email and password</b>.",
    "Se il computer è tuo, spunta <b>Resta collegato su questo computer</b>. Su un PC della scuola lasciala vuota: chiudendo il browser esci dall'account.":
        "If the computer is yours, tick <b>Stay signed in on this computer</b>. On a school PC leave it unticked: closing the browser signs you out.",
    "Chi sul telefono usa «Accedi con Apple» dal computer entra con email e password: con <b>Password dimenticata?</b> se ne sceglie una.":
        "If you use “Sign in with Apple” on your phone, sign in on the computer with email and password: choose a password with <b>Forgot your password?</b>.",
    "L'accesso dal computer è in prova e si apre un po' alla volta, prima ai docenti. Se il tuo account non può ancora entrare, PoliNav te lo dice.":
        "Access from computers is being tested and opens up gradually, teachers first. If your account cannot sign in yet, PoliNav tells you so.",
    "L'accesso dal computer": "Signing in on a computer",
    "Installarla con la sua icona": "Installing it with its own icon",
    "In <b>Profilo → PoliNav sul computer</b> tocca <b>Installa su questo computer</b> e conferma nel browser. PoliNav avrà la sua icona e la sua finestra, e si aggiornerà da sola.":
        "In <b>Profile → PoliNav on your computer</b> tap <b>Install on this computer</b> and confirm in the browser. PoliNav will have its own icon and window, and will update by itself.",
    "Se il pulsante non c'è, usa il menu del browser:": "If the button is not there, use the browser menu:",
    "<b>Chrome</b>: i tre puntini in alto a destra → <b>Trasmetti, salva e condividi</b> → <b>Installa questa pagina come app</b>;":
        "<b>Chrome</b>: the three dots at the top right → <b>Cast, save and share</b> → <b>Install page as app</b>;",
    "<b>Edge</b>: i tre puntini in alto a destra → <b>App</b> → <b>Installa il sito come un'app</b>.":
        "<b>Edge</b>: the three dots at the top right → <b>Apps</b> → <b>Install this site as an app</b>.",
    "Per toglierla: apri PoliNav dalla sua icona, poi i tre puntini → <b>Disinstalla</b>.":
        "To remove it: open PoliNav from its icon, then the three dots → <b>Uninstall</b>.",
    "Il pulsante nel Profilo": "The button in the Profile",
    "Che cosa cambia rispetto al telefono": "What changes compared with the phone",
    "Le funzioni sono le stesse, anche per Comandanti e Torre. Con una pagina ingrandita:":
        "The features are the same, for Captains and the Tower too. With a page zoomed in:",
    "<b>frecce</b> della tastiera: pagina prima e dopo;": "<b>arrow keys</b>: previous and next page;",
    "<b>rotella</b> del mouse, oppure <b>+</b> e <b>−</b>: zoom;": "mouse <b>wheel</b>, or <b>+</b> and <b>−</b>: zoom;",
    "<b>0</b>: torna alla misura intera; <b>Esc</b>: chiude.": "<b>0</b>: back to full size; <b>Esc</b>: close.",
    "Tre cose restano sul telefono: salvare le schede per leggerle senza rete, ricevere le notifiche e girare lo schermo. Dal computer serve sempre la rete.":
        "Three things stay on the phone: saving sheets to read offline, receiving notifications and rotating the screen. A computer always needs a connection.",
    "Una scheda sullo schermo grande": "A sheet on the big screen",
    "Gli Strumenti Torre dal computer": "The Tower tools on a computer",
    "Studiare, guardare, allenarsi, calcolare. Vale anche per i docenti.":
        "Study, watch, practise, calculate. For teachers too.",
    "<b>Cerca</b>: argomenti, schede, formulario, sigle e calcolatori;":
        "<b>Search</b>: topics, sheets, formula book, abbreviations and calculators;",
    "<b>Riprendi da dove eri</b>: l'ultima scheda o l'ultimo esercizio aperto, con <b>Continua</b>;":
        "<b>Pick up where you left off</b>: the last sheet or exercise you opened, with <b>Continue</b>;",
    "<b>Schede salvate sul telefono</b>: quante sono; da qui si apre l'elenco;":
        "<b>Sheets saved on this phone</b>: how many there are; tap to open the list;",
    "le scorciatoie verso Programma, Classi, Cassetta e Profilo;":
        "shortcuts to Syllabus, Classes, Toolbox and Profile;",
    "gli <b>avvisi</b>.": "the <b>notices</b>.",
    "Dopo un aggiornamento compare una volta il foglio <b>Novità della versione</b>, con le cose cambiate.":
        "After an update, the <b>What's new</b> page appears once, listing what has changed.",
    "La Home del Cadetto": "The Cadet's Home",
    "Il Programma": "The Syllabus",
    "Scegli la materia (Scienze della Navigazione, Logistica, Scienze e Tecnologie Applicate) e l'anno. In alto leggi quanti argomenti sono pronti. Su ogni argomento un'etichetta dice che cosa c'è:":
        "Choose the subject (Navigation Science, Logistics, Applied Science and Technology) and the year. At the top you can see how many topics are ready. A label on each topic tells you what it holds:",
    "<b>1 scheda, 2 schede…</b>: l'argomento è aperto;": "<b>1 sheet, 2 sheets…</b>: the topic is open;",
    "<b>video</b>: dentro ci sono anche dei video;": "<b>video</b>: there are videos inside too;",
    "<b>In arrivo</b>: non è ancora pronto, oppure il docente non l'ha pubblicato per la tua classe;":
        "<b>Coming soon</b>: it is not ready yet, or your teacher has not published it for your class;",
    "<b>Versione completa</b>, con il lucchetto: serve il piano Completo.":
        "<b>Full version</b>, with a padlock: you need the Full plan.",
    "In fondo all'anno si trovano i <b>Problemi completi e verifiche</b>, che uniscono più argomenti.":
        "At the bottom of each year you will find <b>Complete problems and tests</b>, which bring several topics together.",
    "Gli argomenti per materia e anno": "Topics by subject and year",
    "Cercare": "Searching",
    "Scrivi una parola o una sigla: <b>Cerca</b> trova insieme sigle, sezioni del formulario, calcolatori, argomenti e schede.":
        "Type a word or an abbreviation: <b>Search</b> finds abbreviations, formula book sections, calculators, topics and sheets all at once.",
    "La ricerca guarda anche dentro il testo delle schede: accanto al risultato c'è il numero di pagina, e la scheda si apre proprio lì.":
        "The search also looks inside the text of the sheets: the page number is next to the result, and the sheet opens right there.",
    "Se compare <b>Aggiorna la ricerca</b> (solo per la Torre), qualche PDF è cambiato e il suo testo va riletto: basta un tocco.":
        "If <b>Update the search</b> appears (Tower only), some PDFs have changed and their text needs to be read again: one tap is enough.",
    "I risultati, divisi per tipo": "The results, grouped by type",
    "Dentro un argomento": "Inside a topic",
    "<b>Teoria</b>: le schede PoliNav;": "<b>Theory</b>: the PoliNav sheets;",
    "<b>Esercitazioni scritte</b>: fogli con esercizi svolti e, sotto, gli <b>esercizi guidati con l'Autopilota</b>. In Logistica la sezione si chiama <b>Attività pratiche</b>;":
        "<b>Written exercises</b>: worksheets with solutions and, below them, the <b>guided exercises with the Autopilot</b>. In Logistics this section is called <b>Practical activities</b>;",
    "<b>Esercitazioni pratiche</b>: simulazioni e fraseologia audio, in arrivo;":
        "<b>Practical exercises</b>: simulations and audio phraseology, coming soon;",
    "<b>Collegati</b>: schede di altri argomenti utili anche qui.":
        "<b>Related</b>: sheets from other topics that are useful here too.",
    "<b>Scarica tutte</b> salva sul telefono tutte le schede dell'argomento in una volta. L'app dice quante sono già salvate; meglio farlo con il Wi-Fi.":
        "<b>Download all</b> saves all the topic's sheets on your phone at once. The app tells you how many are already saved; it is best to use Wi-Fi.",
    "I docenti vedono anche i <b>Materiali docente</b>, che gli studenti non vedono.":
        "Teachers also see the <b>Teacher materials</b>, which students cannot see.",
    "Teoria, esercitazioni ed esercizi guidati": "Theory, worksheets and guided exercises",
    "Leggere una scheda": "Reading a sheet",
    "<b>Riquadri</b>: la scheda A3 divisa nei suoi pannelli, da scorrere uno dopo l'altro. È la lettura più comoda sul telefono;":
        "<b>Panels</b>: the A3 sheet split into its panels, to scroll one after the other. The most comfortable way to read on a phone;",
    "<b>Pagina intera</b>: le pagine come sono stampate.": "<b>Full page</b>: the pages as printed.",
    "Tocca un riquadro o una pagina per ingrandirla. Con due dita fai lo zoom, con un doppio tocco ingrandisci o torni indietro, con le frecce in basso cambi pagina. Se giri il telefono lo schermo ruota da solo; il pulsante <b>Ruota</b>, in alto, lo tiene fermo in orizzontale o in verticale.":
        "Tap a panel or a page to enlarge it. Pinch with two fingers to zoom, double-tap to zoom in or go back, use the arrows at the bottom to change page. If you turn the phone, the screen rotates by itself; the <b>Rotate</b> button, at the top, locks it in landscape or portrait.",
    "Riquadri da scorrere": "Panels to scroll",
    "Pagina intera": "Full page",
    "Pagina ingrandita": "Enlarged page",
    "Guardare i video": "Watching the videos",
    "I video durano circa due minuti e spiegano un'idea sola. Li trovi dentro la scheda, sotto la pagina di cui parlano: in cima leggi quanti sono e a quali pagine. Tocca <b>Guarda il video</b>.":
        "The videos last about two minutes and explain a single idea. They are inside the sheet, under the page they refer to: at the top you can see how many there are and on which pages. Tap <b>Watch the video</b>. They are spoken in Italian.",
    "il pulsante dei <b>sottotitoli</b> li accende e li spegne;": "the <b>subtitles</b> button turns them on and off;",
    "<b>Ruota</b> mostra il video in orizzontale; la <b>X</b> riporta alla scheda;":
        "<b>Rotate</b> shows the video in landscape; the <b>X</b> takes you back to the sheet;",
    "alla fine scegli <b>Prova l'esercizio</b>, <b>Torna alla scheda</b> o <b>Rivedi il video</b>.":
        "at the end choose <b>Try the exercise</b>, <b>Back to the sheet</b> or <b>Watch again</b>.",
    "Serve la rete: i video non si salvano sul telefono. Per ora si vedono su Android e dal computer. Alcuni sono aperti a tutti, altri a chi ha il piano Scuola o Completo.":
        "You need a connection: videos cannot be saved on the phone. For now they work on Android and on computers. Some are open to everyone, others to those with the School or Full plan.",
    "Il video è alla sua pagina": "The video is at its page",
    "Il video, con i sottotitoli": "The video, with subtitles",
    "Alla fine: «Ora tocca a te»": "At the end: “Now it's your turn”",
    "Leggere senza rete": "Reading offline",
    "Nella scheda tocca <b>Salva per leggerla senza rete</b>: resta sul telefono e si apre anche in volo o senza campo.":
        "In the sheet tap <b>Save to read offline</b>: it stays on your phone and opens even in flight or with no signal.",
    "Da <b>Home → Schede salvate</b> vedi l'elenco con lo spazio occupato, le apri e le togli una alla volta oppure tutte.":
        "From <b>Home → Saved sheets</b> you see the list with the space used, open them and remove them one at a time or all together.",
    "Se il docente cambia una scheda, la copia è segnata <b>Da aggiornare</b>;":
        "If the teacher changes a sheet, the copy is marked <b>Needs update</b>;",
    "le copie si cancellano quando esci dall'account, quando la scheda non è più disponibile per te e se per 14 giorni l'app non si collega.":
        "copies are deleted when you sign out, when the sheet is no longer available to you, and if the app does not connect for 14 days.",
    "Le schede salvate": "The saved sheets",
    "Esercizi guidati con l'Autopilota": "Guided exercises with the Autopilot",
    "Leggi il testo e scrivi i risultati. Alcuni esercizi ne chiedono più di uno.":
        "Read the problem and enter the results. Some exercises ask for more than one.",
    "Tocca <b>Verifica</b>: i campi giusti hanno la spunta verde, quelli sbagliati un consiglio.":
        "Tap <b>Check</b>: correct fields get a green tick, wrong ones get a tip.",
    "Se sei bloccato, <b>Chiedi un indizio</b>: fino a tre, uno alla volta.":
        "If you are stuck, <b>Ask for a hint</b>: up to three, one at a time.",
    "Dopo 3 tentativi, o dopo l'ultimo indizio, si apre la <b>soluzione passo passo</b>.":
        "After 3 attempts, or after the last hint, the <b>step-by-step solution</b> opens.",
    "Come si scrivono i risultati: gli angoli in gradi, primi e secondi; i decimali con la virgola; gli orari come 14:33:18; le durate come 1h05m44s. Ogni risultato ha la sua tolleranza, quindi un piccolo arrotondamento non è un errore.":
        "How to write the results: angles in degrees, minutes and seconds; decimals with a comma; times as 14:33:18; durations as 1h05m44s. Every result has its own tolerance, so a small rounding difference is not an error.",
    "Gli indizi sono scritti dal docente, senza intelligenza artificiale. Non ci sono voti: gli esercizi servono ad allenarsi.":
        "The hints are written by the teacher, without artificial intelligence. There are no marks: the exercises are for practice.",
    "Le serie di esercizi": "The exercise series",
    "Verifica e indizi": "Check and hints",
    "La Cassetta degli attrezzi": "The Toolbox",
    "<b>Alfabeto fonetico ICAO</b>: da Alfa a Zulu;": "<b>ICAO phonetic alphabet</b>: from Alfa to Zulu;",
    "<b>Conversioni</b>: quelle che servono più spesso, a colpo d'occhio;":
        "<b>Conversions</b>: the ones you need most often, at a glance;",
    "<b>Formulario di navigazione</b>;": "<b>Navigation formula book</b>;",
    "<b>Glossario delle sigle</b>;": "<b>Glossary of abbreviations</b>;",
    "<b>Calcolatori</b>;": "<b>Calculators</b>;",
    "<b>Formulari</b>: i PDF di formule caricati dalla Torre.":
        "<b>Formula sheets</b>: the formula PDFs uploaded by the Tower.",
    "La Cassetta è aperta a tutti, con qualsiasi piano. Solo i calcolatori possono essere spenti dal Comandante durante una verifica.":
        "The Toolbox is open to everyone, with any plan. Only the calculators can be switched off by the Captain during a test.",
    "Gli strumenti sempre a portata di mano": "The tools, always at hand",
    "Formulario e glossario": "Formula book and glossary",
    "Il <b>formulario</b> raccoglie le formule del corso, una sezione per argomento, con la notazione usata in classe. Si cerca per parola, si filtra per anno e si ingrandisce con un tocco. Sotto ogni formula ci sono il calcolatore giusto e gli argomenti a cui serve. È in costruzione e si aggiorna da solo.":
        "The <b>formula book</b> collects the course formulas, one section per topic, in the notation used in class. You can search by word, filter by year and enlarge with a tap. Under each formula you will find the right calculator and the topics it is used in. It is a work in progress and updates by itself.",
    "Il <b>glossario</b> spiega le sigle (QNH, TAS, VOR, METAR…) con il nome inglese per esteso e il significato in italiano. Bastano le prime lettere.":
        "The <b>glossary</b> explains abbreviations (QNH, TAS, VOR, METAR…) with the full English name and the meaning in Italian. The first few letters are enough.",
    "Il formulario di navigazione": "The navigation formula book",
    "Il glossario delle sigle": "The glossary of abbreviations",
    "I calcolatori": "The calculators",
    "Differenza di coordinate": "Difference of coordinates",
    "Δφ e Δλ fra due punti, oppure il punto B partendo da A": "Δφ and Δλ between two points, or point B starting from A",
    "Lossodromia": "Rhumb line",
    "rotta e distanza, oppure punto di arrivo; piccole e lunghe distanze, con e senza vento":
        "track and distance, or point of arrival; short and long distances, with and without wind",
    "Latitudini crescenti": "Meridional parts",
    "da φ a φc sulla sfera e sull'ellissoide di Hayford (tavole XI e XII)":
        "from φ to φc on the sphere and on the Hayford ellipsoid (Tables XI and XII)",
    "Ortodromia": "Great circle",
    "distanza, rotte iniziale e finale, vertice, waypoint, confronto con la lossodromia":
        "distance, initial and final tracks, vertex, waypoints, comparison with the rhumb line",
    "Vento": "Wind",
    "1° problema (WCA, TH, GS) e 2° problema (ricavare il vento)":
        "1st problem (WCA, TH, GS) and 2nd problem (finding the wind)",
    "Salita e discesa": "Climb and descent",
    "tempo, distanza di TOC e TOD, gradiente, profilo a 3°": "time, distance to TOC and TOD, gradient, 3° profile",
    "Velocità e atmosfera": "Speeds and atmosphere",
    "da CAS a TAS e a Mach; atmosfera ISA a una quota": "from CAS to TAS and Mach; ISA atmosphere at an altitude",
    "Altimetria e livelli": "Altimetry and levels",
    "QNH, QFE, quota vera; livelli di crociera semicircolari": "QNH, QFE, true altitude; semicircular cruising levels",
    "Orari": "Times",
    "UTC, LMT e ZT; ETA con il cambio di data; da arco a tempo": "UTC, LMT and ZT; ETA with change of date; arc to time",
    "Carburante e PNR": "Fuel and PNR",
    "tempo di volo, consumo, autonomia, punto di non ritorno e raggio d'azione":
        "flight time, consumption, endurance, point of no return and radius of action",
    "Conversioni": "Conversions",
    "distanza, quota, velocità, rateo, massa, carburante, pressione, temperatura":
        "distance, altitude, speed, rate, mass, fuel, pressure, temperature",
    "Carico e centraggio": "Weight and balance",
    "massa e baricentro del Cessna 172S, con l'inviluppo":
        "mass and centre of gravity of the Cessna 172S, with the envelope",
    "Angoli in gradi, primi e secondi; distanze in NM, quote in ft.":
        "Angles in degrees, minutes and seconds; distances in NM, altitudes in ft.",
    "L'elenco dei calcolatori": "The list of calculators",
    "Usare un calcolatore": "Using a calculator",
    "I risultati compaiono mentre scrivi i dati. <b>Mostra i passaggi</b> riporta le formule con i numeri, nello stesso ordine degli esercizi: serve a controllare lo svolgimento, non solo il risultato. <b>Azzera i dati</b> ricomincia da capo.":
        "The results appear as you enter the data. <b>Show the steps</b> gives the formulas with the numbers, in the same order as the exercises: it lets you check the working, not just the result. <b>Clear the data</b> starts again.",
    "<b>Carico e centraggio</b> usa il Cessna 172S della scheda III.05. Inserisci le masse sui sedili e nei bagagliai e i litri di carburante, imbarcato e consumato. Ottieni massa e baricentro al decollo e all'atterraggio, il foglio di carico con i momenti e il <b>diagramma dell'inviluppo</b> con i punti D e A. Se superi un limite (MTOM, baricentro, bagagliai, serbatoi) compare un avviso.":
        "<b>Weight and balance</b> uses the Cessna 172S from sheet III.05. Enter the masses on the seats and in the baggage areas and the litres of fuel, loaded and used. You get mass and centre of gravity at take-off and landing, the load sheet with the moments and the <b>envelope diagram</b> with points D and A. If you exceed a limit (MTOM, centre of gravity, baggage areas, tanks) a warning appears.",
    "Il vento con i passaggi": "Wind with the steps",
    "Segnalare un errore": "Reporting an error",
    "Su ogni scheda e su ogni esercizio c'è <b>Segnala</b>: scegli Errore, Suggerimento o Altro, scrivi poche parole e invia. La Torre riceve anche il riferimento preciso.":
        "Every sheet and every exercise has a <b>Report</b> button: choose Error, Suggestion or Other, write a few words and send. The Tower also receives the exact reference.",
    "Ti arriva una notifica quando la segnalazione è <b>presa in carico</b> e una quando è <b>risolta</b>. Le ritrovi in <b>Profilo → Le mie segnalazioni</b>.":
        "You get a notification when the report is <b>taken up</b> and another when it is <b>resolved</b>. You will find them in <b>Profile → My reports</b>.",
    "Per un'idea che riguarda tutta l'app usa <b>Profilo → Suggerimenti per l'app</b>.":
        "For an idea about the whole app use <b>Profile → Suggestions for the app</b>.",
    "Una nuova segnalazione": "A new report",
    "Le mie segnalazioni": "My reports",
    "Il Profilo": "The Profile",
    "<b>Piano</b>: quale hai e fino a quando;": "<b>Plan</b>: which one you have and until when;",
    "<b>Lingua</b>: quella del telefono, italiano o inglese. Schede ed esercizi restano in italiano;":
        "<b>Language</b>: your phone's language, Italian or English. Sheets and exercises stay in Italian;",
    "<b>Notifiche</b>: attive o spente. Se le ha bloccate il telefono, un pulsante apre le sue impostazioni;":
        "<b>Notifications</b>: on or off. If the phone has blocked them, a button opens its settings;",
    "<b>PoliNav sul computer</b>: il link da aprire con Chrome o Edge, e <b>Invia il link</b> per mandartelo. Compare quando il tuo account può entrare dal computer;":
        "<b>PoliNav on your computer</b>: the link to open with Chrome or Edge, and <b>Send the link</b> to send it to yourself. It appears when your account can sign in from a computer;",
    "<b>Segnalazioni</b>: suggerimenti per l'app e le mie segnalazioni;":
        "<b>Reports</b>: suggestions for the app and my reports;",
    "<b>Informazioni</b>: versione, informativa privacy e condizioni d'uso;":
        "<b>Information</b>: version, privacy policy and terms of use;",
    "<b>Atterra ed esci</b>: chiude la sessione e cancella le schede salvate sul telefono;":
        "<b>Land and sign out</b>: ends the session and deletes the sheets saved on the phone;",
    "<b>Elimina account</b>: cancella account e dati, dopo una conferma.":
        "<b>Delete account</b>: deletes your account and data, after a confirmation.",
    "Piano, lingua e notifiche": "Plan, language and notifications",
    "Notifiche e aggiornamenti": "Notifications and updates",
    "Le <b>notifiche</b> arrivano per: accesso autorizzato, inserimento in una classe da parte della Torre, segnalazione presa in carico o risolta; ai docenti anche per una classe condivisa e per l'esito di un passaggio d'anno.":
        "<b>Notifications</b> arrive for: access authorised, being added to a class by the Tower, a report taken up or resolved; for teachers also when a class is shared and for the outcome of a move to the next year.",
    "Schede, esercizi e formulario si aggiornano da soli. Anche molte novità dell'app arrivano da sole: si scaricano all'apertura e partono al riavvio successivo. Gli aggiornamenti più grandi passano dal Play Store o da TestFlight.":
        "Sheets, exercises and formula book update by themselves. Many new app features also arrive on their own: they download when you open the app and start the next time you launch it. Larger updates come through the Play Store or TestFlight.",
    "Le funzioni in più per chi gestisce le classi.": "The extra features for those who manage classes.",
    "Le classi": "The classes",
    "Con <b>Nuova</b> crei una classe: nome, anno e materie. Nell'elenco vedi quanti studenti sono a bordo e quanti aspettano l'autorizzazione.":
        "With <b>New</b> you create a class: name, year and subjects. The list shows how many students are on board and how many are waiting for clearance.",
    "<b>Anno in corso</b> mostra le classi di quest'anno, <b>Archivio</b> quelle passate. Le classi che un collega ha condiviso con te hanno l'etichetta «Condivisa con te».":
        "<b>Current year</b> shows this year's classes, <b>Archive</b> the past ones. Classes that a colleague has shared with you are labelled “Shared with you”.",
    "Le classi del docente": "The teacher's classes",
    "Imbarchi ed equipaggio": "Boarding and crew",
    "<b>Codice d'imbarco</b>: dallo agli studenti. <b>Nuovo codice</b> lo cambia, e quello vecchio smette di funzionare;":
        "<b>Boarding code</b>: give it to your students. <b>New code</b> changes it, and the old one stops working;",
    "<b>Richieste d'imbarco</b>: per ogni studente scegli <b>Autorizza</b> o <b>Respingi</b>;":
        "<b>Boarding requests</b>: for each student choose <b>Clear</b> or <b>Reject</b>;",
    "<b>Equipaggio</b>: gli studenti a bordo. L'icona accanto al nome toglie lo studente dalla classe.":
        "<b>Crew</b>: the students on board. The icon next to the name removes the student from the class.",
    "Codice, docenti, calcolatori, richieste": "Code, teachers, calculators, requests",
    "Condividere la classe con un collega": "Sharing the class with a colleague",
    "In <b>Docenti della classe</b> scrivi almeno tre lettere del nome o dell'email e tocca il collega (ITP, sostegno…): riceve una notifica e trova la classe fra le sue.":
        "In <b>Class teachers</b> type at least three letters of the name or email and tap the colleague (lab teacher, support teacher…): they get a notification and find the class among their own.",
    "Il collega può autorizzare gli imbarchi, pubblicare gli argomenti e spegnere i calcolatori. Nome della classe, codice, archivio ed eliminazione restano a te.":
        "Your colleague can clear boarding requests, publish topics and switch off the calculators. Class name, code, archive and deletion stay with you.",
    "Cercare un collega": "Finding a colleague",
    "Spegnere i calcolatori per una verifica": "Switching off the calculators for a test",
    "In <b>Calcolatori dei Cadetti</b> scegli <b>Spegni per 1 ora</b>, <b>Spegni per 2 ore</b> o <b>Spegni finché non li riaccendo</b>. Gli studenti di quella classe vedono un avviso, con l'orario in cui tornano se ne hai scelto uno.":
        "In <b>Cadets' calculators</b> choose <b>Off for 1 hour</b>, <b>Off for 2 hours</b> or <b>Off until I switch them on</b>. The students in that class see a notice, with the time they come back if you chose one.",
    "<b>Riaccendi</b> li rimette subito in funzione. A te restano sempre accesi.":
        "<b>Switch on</b> brings them back immediately. For you they always stay on.",
    "Calcolatori spenti fino a un orario": "Calculators off until a set time",
    "Pubblicare gli argomenti": "Publishing the topics",
    "Gli studenti aprono solo gli argomenti che attivi tu, al ritmo delle tue lezioni: gli altri restano «in arrivo». L'interruttore ha effetto subito.":
        "Students can open only the topics you switch on, at the pace of your lessons: the others stay “coming soon”. The switch takes effect immediately.",
    "<b>Attiva tutti</b> e <b>Disattiva tutti</b> agiscono su un'intera materia. Anche i <b>Problemi completi e verifiche</b> hanno il loro interruttore.":
        "<b>Turn all on</b> and <b>Turn all off</b> act on a whole subject. <b>Complete problems and tests</b> have their own switch too.",
    "Gli interruttori degli argomenti": "The topic switches",
    "Esercizi da approvare": "Exercises to approve",
    "Quando la Torre prepara nuovi esercizi guidati, i docenti li vedono per primi con l'etichetta <b>Da approvare</b>. Puoi provarli come uno studente e segnalare gli errori: i Cadetti li vedono solo dopo l'approvazione.":
        "When the Tower prepares new guided exercises, teachers see them first, labelled <b>To approve</b>. You can try them like a student and report errors: Cadets see them only after approval.",
    "Passaggio d'anno e archivio": "Moving to the next year and archive",
    "<b>Passaggio d'anno</b> crea la classe dell'anno dopo (per esempio da 3B a 4B) con i Cadetti che scegli, già a bordo. Tu invii la richiesta, la Torre la approva e ricevi una notifica.":
        "<b>Move to next year</b> creates next year's class (for example from 3B to 4B) with the Cadets you choose already on board. You send the request, the Tower approves it and you get a notification.",
    "Passano solo le materie che continuano. <b>Logistica non c'è al V anno</b>, quindi i suoi argomenti non restano consultabili.":
        "Only the subjects that continue move on. <b>There is no Logistics in Year V</b>, so its topics can no longer be consulted.",
    "<b>Modifica</b> cambia nome, anno e materie;": "<b>Edit</b> changes name, year and subjects;",
    "<b>Archivia</b> mette da parte la classe: si può ripristinare;":
        "<b>Archive</b> puts the class away: it can be restored;",
    "<b>Elimina</b> la cancella per sempre: gli studenti restano iscritti all'app.":
        "<b>Delete</b> removes it for good: the students keep their app account.",
    "Gestione della classe": "Class management",
    "La richiesta alla Torre": "The request to the Tower",
    "Accessi, contenuti e segnalazioni.": "Access, content and reports.",
    "Home e avvisi": "Home and notices",
    "Gli <b>avvisi</b> portano direttamente a ciò che aspetta una decisione: richieste di accesso, imbarchi da confermare, passaggi d'anno, segnalazioni da leggere. Nuove richieste di accesso, passaggi d'anno e segnalazioni arrivano anche come notifica.":
        "The <b>notices</b> take you straight to what needs a decision: access requests, boardings to confirm, moves to the next year, reports to read. New access requests, moves to the next year and reports also arrive as notifications.",
    "Nel <b>Profilo</b> la Torre ha in più: Accessi, Video nelle schede, Piano base e prova, Fine della prova, chi può entrare dal computer e Segnalazioni ricevute.":
        "In the <b>Profile</b> the Tower also has: Access, Videos in the sheets, Basic plan and trial, End of the trial, who can sign in from a computer, and Received reports.",
    "La Home della Torre": "The Tower's Home",
    "Accessi": "Access",
    "Per ogni richiesta: <b>Autorizza</b>, scegliendo il ruolo (Cadetto o Comandante) e la classe, oppure <b>Rifiuta</b>. <b>Autorizza tutti come Cadetti</b> chiude l'elenco in due tocchi. I filtri:":
        "For each request: <b>Clear</b>, choosing the role (Cadet or Captain) and the class, or <b>Reject</b>. <b>Authorise all as Cadets</b> clears the list in two taps. The filters:",
    "<b>In attesa</b> e <b>Istituto</b>: chi è entrato con l'account della scuola e aspetta il piano Scuola;":
        "<b>Waiting</b> and <b>School</b>: those who signed in with the school account and are waiting for the School plan;",
    "<b>Autorizzati</b>: con <b>Assegna classe</b> o <b>Cambia classe</b> si inserisce o si sposta uno studente senza codice; chi non ne ha una è segnato «Senza classe»;":
        "<b>Authorised</b>: with <b>Assign class</b> or <b>Change class</b> you add or move a student without a code; those without a class are marked “No class”;",
    "<b>Previsti</b>: email autorizzate in anticipo;": "<b>Planned</b>: emails authorised in advance;",
    "<b>Sospesi</b>: sospendendo un docente si sospendono anche i suoi studenti; <b>Riattiva</b> li riporta tutti;":
        "<b>Suspended</b>: suspending a teacher also suspends their students; <b>Reactivate</b> brings them all back;",
    "Rifiutati": "Rejected",
    "Con <b>Accesso libero</b> acceso, chi entra è subito Cadetto con il piano Base, senza aspettare.":
        "With <b>Open access</b> on, anyone who signs in is immediately a Cadet with the Basic plan, without waiting.",
    "In <b>Classi → Docenti abilitati</b> si aggiungono o si tolgono i Comandanti con la loro email.":
        "In <b>Classes → Enabled teachers</b> Captains are added or removed by email.",
    "Le richieste di accesso": "The access requests",
    "Caricare e sistemare le schede": "Uploading and arranging the sheets",
    "In ogni argomento <b>Carica PDF</b> aggiunge una scheda alla sezione. L'interruttore <b>Versione completa</b> decide se l'argomento è libero o riservato al piano Completo.":
        "In each topic, <b>Upload PDF</b> adds a sheet to the section. The <b>Full version</b> switch decides whether the topic is free or reserved for the Full plan.",
    "Dentro una scheda, l'icona in alto a destra apre gli <b>Strumenti Torre</b> (dal computer c'è il pulsante con la scritta):":
        "Inside a sheet, the icon at the top right opens the <b>Tower tools</b> (on a computer there is a button with the label):",
    "<b>Riquadri</b>: trovati da soli o a griglia;": "<b>Panels</b>: detected automatically or as a grid;",
    "Titolo": "Title",
    "Argomenti collegati": "Related topics",
    "<b>Sostituisci PDF</b>: la scheda resta la stessa, con posizione e segnalazioni;":
        "<b>Replace PDF</b>: the sheet stays the same, with its position and reports;",
    "<b>Elimina scheda</b>.": "<b>Delete sheet</b>.",
    "L'argomento visto dalla Torre": "The topic as seen by the Tower",
    "Gli strumenti su una scheda": "The tools on a sheet",
    "Licenza completa e video": "Full licence and videos",
    "<b>Licenza completa</b>, nella pagina della classe: tutti gli studenti hanno il piano Completo fino a fine anno, fino al diploma o senza scadenza. «Fino al diploma» segue la classe nel passaggio d'anno. Nella nota si scrivono istituto e fattura.":
        "<b>Full licence</b>, on the class page: all students have the Full plan until the end of the year, until graduation or with no expiry. “Until graduation” follows the class when it moves to the next year. School and invoice go in the note.",
    "<b>Profilo → Video nelle schede</b>: per i video di assaggio e per quelli riservati si sceglie chi li vede (solo la Torre, anche i Comandanti, anche chi ha il piano Scuola o Completo, tutti) e si controlla quali sono caricati.":
        "<b>Profile → Videos in the sheets</b>: for sample videos and for reserved videos you choose who sees them (Tower only, Captains too, School and Full plans too, everyone) and check which ones are uploaded.",
    "La licenza di una classe": "A class licence",
    "Chi vede i video": "Who sees the videos",
    "Segnalazioni e passaggi d'anno": "Reports and moves to the next year",
    "<b>Segnalazioni ricevute</b>: ognuna porta alla scheda o all'esercizio di cui parla. Si risponde due volte, con <b>Presa in carico</b> e con <b>Risolta</b>: chi ha segnalato riceve il messaggio come notifica, oppure via email se non ha le notifiche attive.":
        "<b>Received reports</b>: each one leads to the sheet or exercise it refers to. You reply twice, with <b>Taken up</b> and with <b>Resolved</b>: the sender gets the message as a notification, or by email if notifications are off.",
    "<b>Passaggi d'anno</b>: la Torre approva o no le richieste dei Comandanti, con una nota facoltativa. La Torre può anche fare un passaggio direttamente dalla pagina della classe.":
        "<b>Moves to the next year</b>: the Tower approves or declines the Captains' requests, with an optional note. The Tower can also move a class directly from the class page.",
    "Le segnalazioni ricevute": "The received reports",
    "Un passaggio da approvare": "A move to approve",
    "Chi può entrare dal computer": "Who can sign in from a computer",
    "In <b>Profilo → PoliNav sul computer</b> la Torre sceglie: <b>Solo la Torre</b>, <b>Anche i Comandanti</b> o <b>Tutti gli utenti</b>. La scelta vale subito, anche per chi è già entrato: alla riapertura chi non può più resta fuori. Sul telefono non cambia nulla.":
        "In <b>Profile → PoliNav on your computer</b> the Tower chooses: <b>Tower only</b>, <b>Captains too</b> or <b>All users</b>. The choice applies immediately, even to those already signed in: when they reopen it, anyone no longer allowed stays out. Nothing changes on the phone.",
    "Chi può entrare trova il link nel suo Profilo sul telefono e nell'email di accesso autorizzato.":
        "Those who can sign in find the link in their Profile on the phone and in the access email.",
    "Fine della prova": "End of the trial",
    "<b>Profilo → Fine della prova</b> chiude il periodo di test dell'app. La Torre sceglie quali docenti restano Comandanti e quali accessi concessi per la prova togliere. Classi, iscrizioni e segnalazioni restano. Per sicurezza bisogna scrivere la frase di conferma.":
        "<b>Profile → End of the trial</b> closes the app's test period. The Tower chooses which teachers remain Captains and which accesses granted for the trial to remove. Classes, memberships and reports remain. For safety you must type the confirmation phrase.",
    "Non ricevo le notifiche": "I don't get notifications",
    "In Profilo → Notifiche deve essere scelto «Attive»; se le ha bloccate il telefono, il pulsante apre le sue impostazioni.":
        "In Profile → Notifications, “On” must be selected; if the phone has blocked them, the button opens its settings.",
    "Non vedo un argomento": "I can't see a topic",
    "Il docente non l'ha ancora pubblicato per la tua classe, oppure non sei ancora a bordo: controlla in Classi lo stato della richiesta d'imbarco.":
        "Your teacher has not published it for your class yet, or you are not on board yet: check the status of your boarding request in Classes.",
    "Non vedo i video": "I can't see the videos",
    "Per ora i video si vedono su Android, con l'app aggiornata, e dal computer. Serve la rete. Alcuni sono riservati a chi ha il piano Scuola o Completo.":
        "For now the videos work on Android, with the app up to date, and on computers. You need a connection. Some are reserved for those with the School or Full plan.",
    "Dal computer non riesco a entrare": "I can't sign in from a computer",
    "Se leggi che la versione per PC è in prova, il tuo account non è ancora abilitato: usa l'app sul telefono. Se non funziona l'accesso con Google, entra con email e password.":
        "If you read that the PC version is being tested, your account is not enabled yet: use the app on your phone. If Google sign-in does not work, use email and password.",
    "Uso un computer della scuola": "I use a school computer",
    "Lascia vuota la casella «Resta collegato su questo computer»: chiudendo il browser esci. Se l'avevi spuntata, usa Profilo → Atterra ed esci.":
        "Leave “Stay signed in on this computer” unticked: closing the browser signs you out. If you had ticked it, use Profile → Land and sign out.",
    "I calcolatori sono spenti": "The calculators are off",
    "Li ha spenti il Comandante per una verifica: si riaccendono all'ora indicata oppure quando li riaccende lui.":
        "Your Captain switched them off for a test: they come back at the time shown or when the Captain switches them on.",
    "Una scheda salvata sul telefono è sparita": "A sheet saved on my phone has disappeared",
    "Le copie si cancellano quando esci dall'account, quando la scheda non è più disponibile per te e se per 14 giorni l'app non riesce a collegarsi: basta riscaricarle con la rete.":
        "Copies are deleted when you sign out, when the sheet is no longer available to you, and if the app cannot connect for 14 days: just download them again when you are online.",
    "Ho cambiato telefono": "I changed phone",
    "Installa PoliNav e rientra con lo stesso account (Google, Apple o email e password): ritrovi classi e piano. Le schede salvate vanno riscaricate.":
        "Install PoliNav and sign in again with the same account (Google, Apple or email and password): you will find your classes and plan. Saved sheets must be downloaded again.",
    "Non ho un account Google": "I don't have a Google account",
    "Usa «Entra con email e password» → Nuovo account: arriva un codice di conferma via email.":
        "Use “Sign in with email and password” → New account: a confirmation code arrives by email.",
    "Ho dimenticato la password": "I forgot my password",
    "Nella schermata Email e password tocca «Password dimenticata?»: ricevi un codice e ne scegli una nuova. Se il codice non arriva, guarda nella posta indesiderata.":
        "On the Email and password screen tap “Forgot your password?”: you receive a code and choose a new one. If the code does not arrive, check your spam folder.",
    "All'avvio non c'è rete": "There is no connection at start-up",
    "L'app resta aperta con il tuo account e le schede salvate si leggono lo stesso. Il resto si aggiorna appena torna la rete.":
        "The app stays open with your account and you can still read the saved sheets. Everything else updates as soon as the connection is back.",
    "L'app non si aggiorna": "The app does not update",
    "Chiudi e riapri l'app un paio di volte: molti aggiornamenti arrivano così. Quelli più grandi passano dal Play Store (Gestisci app e dispositivo → Aggiornamenti disponibili).":
        "Close and reopen the app a couple of times: many updates arrive this way. Larger ones come through the Play Store (Manage apps & device → Updates available).",
    "Tutte le funzioni, dalla A alla Z": "All features, from A to Z",
    "Tocca una funzione per leggere come si usa. La Torre può fare anche ciò che è segnato «Comandante».":
        "Tap a feature to read how to use it. The Tower can also do everything marked “Captain”.",
    "Funzione": "Feature",
    "Dove": "Where",
    "Chi": "Who",
    "Accesso con Google, Apple, email": "Sign-in with Google, Apple, email",
    "Schermata iniziale": "Start screen",
    "Accessi: autorizzare, rifiutare, sospendere": "Access: authorise, reject, suspend",
    "Profilo → Accessi": "Profile → Access",
    "Accesso libero": "Open access",
    "Aggiorna la ricerca": "Update the search",
    "Cerca": "Search",
    "Archiviare o eliminare una classe": "Archive or delete a class",
    "Classi → classe": "Classes → class",
    "Comandante": "Captain",
    "Argomenti pubblicati": "Published topics",
    "Assegnare o cambiare classe": "Assign or change class",
    "Accessi → Autorizzati": "Access → Authorised",
    "Calcolatori": "Calculators",
    "Cassetta → Calcolatori": "Toolbox → Calculators",
    "Calcolatori spenti per verifica": "Calculators off for a test",
    "Caricare una scheda": "Upload a sheet",
    "Programma → argomento": "Syllabus → topic",
    "Codice d'imbarco: usarlo": "Boarding code: use it",
    "Primo accesso o Classi": "First sign-in or Classes",
    "Codice d'imbarco: cambiarlo": "Boarding code: change it",
    "Computer: aprire PoliNav": "Computer: open PoliNav",
    "Computer: chi può entrare": "Computer: who can sign in",
    "Profilo → PoliNav sul computer": "Profile → PoliNav on your computer",
    "Computer: installare l'icona": "Computer: install the icon",
    "Condividere una classe": "Share a class",
    "Creare una classe": "Create a class",
    "Classi → Nuova": "Classes → New",
    "Eliminare l'account": "Delete the account",
    "Esercizi guidati (Autopilota)": "Guided exercises (Autopilot)",
    "Formulario di navigazione": "Navigation formula book",
    "Glossario delle sigle": "Glossary of abbreviations",
    "Imbarchi: autorizzare o respingere": "Boarding: clear or reject",
    "Licenza completa di una classe": "Full licence for a class",
    "Lingua": "Language",
    "Mostra i passaggi": "Show the steps",
    "In ogni calcolatore": "In every calculator",
    "Notifiche": "Notifications",
    "Novità della versione": "What's new",
    "Dopo un aggiornamento": "After an update",
    "Passaggio d'anno: chiederlo": "Move to next year: request it",
    "Passaggio d'anno: approvarlo": "Move to next year: approve it",
    "Home → Avvisi": "Home → Notices",
    "Piano e scadenza": "Plan and expiry",
    "Problemi completi e verifiche": "Complete problems and tests",
    "Riprendi da dove eri": "Pick up where you left off",
    "Riquadri, pagina intera, zoom": "Panels, full page, zoom",
    "Scheda": "Sheet",
    "Salvare una scheda": "Save a sheet",
    "Scarica tutte le schede": "Download all the sheets",
    "Schede salvate": "Saved sheets",
    "Scheda o esercizio": "Sheet or exercise",
    "Segnalazioni: rispondere": "Reports: reply",
    "Profilo → Segnalazioni ricevute": "Profile → Received reports",
    "Sostituire un PDF": "Replace a PDF",
    "Scheda → Strumenti Torre": "Sheet → Tower tools",
    "Suggerimenti per l'app": "Suggestions for the app",
    "Versione libera o completa di un argomento": "Free or full version of a topic",
    "Video: guardarli": "Videos: watch them",
    "Video: chi li vede": "Videos: who sees them",
    "Profilo → Video nelle schede": "Profile → Videos in the sheets",
    "Non trovi una risposta? Scrivi a <a href=\"mailto:info@polinav.it\">info@polinav.it</a> oppure usa Profilo → Suggerimenti per l'app.":
        "Can't find an answer? Write to <a href=\"mailto:info@polinav.it\">info@polinav.it</a> or use Profile → Suggestions for the app.",
    "Aerostatica, Fluidodinamica e Aerodinamica": "Aerostatics, fluid dynamics and aerodynamics",
    "Parti e funzioni di un aeromobile": "Parts of an aircraft and what they do",
    "Strumenti di guida e pilotaggio": "Flight and navigation instruments",
    "Pesi e baricentro: il carico dell'aeromobile": "Weight and balance: loading the aircraft",
    "La Terra: forma, reticolato e coordinate": "The Earth: shape, graticule and coordinates",
    "Il tempo in volo: LMT, ZT e UTC": "Time in flight: LMT, ZT and UTC",
    "L'atmosfera e l'aria tipo ISA": "The atmosphere and the ISA standard",
    "Altimetro e quote: salita e discesa": "Altimeter and altitudes: climb and descent",
    "Velocità e vento: la navigazione stimata": "Airspeed and wind: dead reckoning",
    "Radioaiuti: NDB, VOR, DME e ILS": "Radio aids: NDB, VOR, DME and ILS",
    "Circuito di attesa": "Holding pattern",
    "Intercetti, raggio d'azione e PNR": "Intercepts, radius of action and PNR",
    "Nubi, pioggia e ghiaccio: come nascono le idrometeore": "Clouds, rain and ice: how hydrometeors form",
    "Venti, fronti e masse d'aria": "Winds, fronts and air masses",
    "Il traffico aereo 1: servizi ed enti ATS": "Air traffic 1: ATS services and units",
    "Parlare in radio 1: fraseologia": "Talking on the radio 1: phraseology",
    "Pag.": "Page",
    "PoliNav – Manuale d'uso dell'app": "PoliNav – App user manual",
    "Manuale d'uso<br><span>dell'app</span>": "App<br><span>user manual</span>",
    "Tutte le funzioni, spiegate con le schermate: per studenti, docenti e amministrazione.":
        "All the features, explained with screenshots: for students, teachers and administration.",
    "Indice": "Contents",
    "Le voci si possono toccare. Le schermate usano nomi e dati inventati.":
        "The entries can be tapped. The screenshots use made-up names and data.",
    "Questo manuale si aggiorna insieme al sito: l'ultima versione è sempre su <a href=\"https://polinav.it/manuale\">polinav.it/manuale</a>. Su iPhone e iPad l'aspetto può cambiare un po'.<br><b>PoliNav è uno strumento didattico</b>: non usarlo per pianificare o condurre voli reali. Fanno fede AIP, manuali di volo e strumenti approvati.":
        "This manual is updated together with the site: the latest version is always at <a href=\"https://polinav.it/manuale\">polinav.it/en/manuale</a>. On iPhone and iPad the appearance may differ slightly. The app's sheets, videos and exercises are in Italian.<br><b>PoliNav is a teaching tool</b>: do not use it to plan or conduct real flights. Rely on the AIP, flight manuals and approved instruments.",
    "Con <b>Chrome</b> o <b>Edge</b> apri <a href=\"https://polinav.it/pc\">polinav.it/pc</a>. Non c'è niente da scaricare.":
        "With <b>Chrome</b> or <b>Edge</b>, open <a href=\"https://polinav.it/pc\">polinav.it/pc</a>. There is nothing to download.",
    "Non trovi una risposta? Scrivi a info@polinav.it oppure usa Profilo → Suggerimenti per l'app.":
        "Can't find an answer? Write to info@polinav.it or use Profile → Suggestions for the app.",
    "Dove si trovano, chi le può usare e a che pagina sono spiegate.":
        "Where they are, who can use them and the page that explains them.",
    "Il Comandante può fare anche tutto ciò che è segnato «Tutti»; la Torre può fare anche ciò che è segnato «Comandante».":
        "Captains can also do everything marked “Everyone”; the Tower can also do everything marked “Captain”.",
    "© 2026 PoliNav · Bruno Polifroni. Vietata la riproduzione, anche parziale, senza autorizzazione scritta.":
        "© 2026 PoliNav · Bruno Polifroni. Reproduction, even in part, is forbidden without written permission.",
    "Il sito e il manuale ora sono anche in inglese: il pulsante IT | EN è in alto, in ogni pagina, e il manuale inglese si scarica in PDF. Con l'aggiornamento al volo 0.4.22 è completa anche l'app in inglese. Schede, esercizi e video restano in italiano.":
        "The site and the manual are now in English too: the IT | EN button is at the top of every page, and the English manual can be downloaded as a PDF. With over-the-air update 0.4.22 the app is also fully available in English. Sheets, exercises and videos stay in Italian.",
    "L'interfaccia è in <b>italiano</b> o in <b>inglese</b>; schede, esercizi e video restano in italiano. Anche il sito e il <a href=\"/manuale\">manuale</a> sono in due lingue.":
        "The interface is in <b>Italian</b> or <b>English</b>; sheets, exercises and videos stay in Italian. The site and the <a href=\"/manuale\">manual</a> are in two languages too.",
    "Versione 0.4.23 · {data}": "Version 0.4.23 · {data}",
    "Tutte le funzioni dell'app, aggiornate alla versione 0.4.23. Le schermate usano nomi e dati inventati.":
        "All the app's features, updated to version 0.4.23. The screenshots use made-up names and data.",
    "Video": "Videos",
    "<b>Rifiutati</b> e <b>Tutti</b>.": "<b>Rejected</b> and <b>All</b>.",
    "<b>Titolo</b> e <b>Argomenti collegati</b>;": "<b>Title</b> and <b>Related topics</b>;",
    # 31/12/2026 – versione 0.4.23
    "Aggiornamento al volo 0.4.23: il Programma si apre anche a chi non è in una classe, con tutte le materie e tutti gli anni. Nel manuale una pagina nuova per la Torre: che cosa comprende il piano Base.":
        "Over-the-air update 0.4.23: the Syllabus now opens for users who are not in a class too, with all subjects and years. The manual has a new page for the Tower: what the Basic plan includes.",
    "<b>Completo</b>: tutti gli argomenti, quando la classe ha la licenza completa o la Torre l'ha assegnato alla persona.":
        "<b>Full</b>: all topics, when the class has a full licence or the Tower has given the plan to the person.",
    "<b>Chi non è in una classe</b> vede tutto il Programma: con il piano Base si aprono gli argomenti liberi, con il Completo tutti. <b>Dentro una classe</b> si aprono gli argomenti che il docente ha pubblicato.":
        "<b>Users who are not in a class</b> see the whole Syllabus: with the Basic plan the free topics open, with the Full plan all of them do. <b>Inside a class</b>, the topics published by the teacher open.",
    "<b>Versione completa</b>, con il lucchetto: serve il piano Completo;":
        "<b>Full version</b>, with a padlock: you need the Full plan;",
    "<b>La tua classe</b>: lo vede chi ha il piano Completo ed è anche in una classe, sugli argomenti pubblicati dal suo docente.":
        "<b>Your class</b>: shown to users who have the Full plan and are also in a class, on the topics published by their teacher.",
    "Piano base e prova":
        "Basic plan and trial",
    "Che cosa è compreso nel piano Base":
        "What the Basic plan includes",
    "<b>Profilo → Piano base e prova</b> raccoglie in una pagina che cosa vede chi ha il piano Base e non è in una classe. Un interruttore per ogni argomento e per ogni video: acceso, è nel piano Base; spento, serve il Completo. <b>Usa la proposta</b> applica in un colpo solo le voci con la stella.":
        "<b>Profile → Basic plan and trial</b> shows on one page what users with the Basic plan who are not in a class can see. There is a switch for each topic and each video: on, it is in the Basic plan; off, the Full plan is needed. <b>Use the proposal</b> applies all the items with a star in one go.",
    "<b>Tutto aperto</b> serve durante la prova: ogni utente autorizzato vede tutti gli argomenti e i video, anche dentro le classi. Finché è acceso, un avviso lo ricorda nella Home della Torre e l'Accesso libero non si può accendere. Si spegne qui oppure con <b>Fine della prova</b>.":
        "<b>Everything open</b> is for the trial: every authorised user sees all topics and videos, inside classes too. While it is on, an alert on the Tower's Home is a reminder and Open access cannot be switched on. It is switched off here or with <b>End of the trial</b>.",
    "Se sei in una classe, il docente non l'ha ancora pubblicato. Se ha il lucchetto, serve il piano Completo. Se aspetti di salire a bordo, controlla in Classi lo stato della richiesta d'imbarco.":
        "If you are in a class, your teacher has not published it yet. If it has a padlock, you need the Full plan. If you are waiting to board, check the status of your boarding request in Classes.",
    "Piano base: argomenti e video compresi":
        "Basic plan: topics and videos included",
    "Profilo → Piano base e prova":
        "Profile → Basic plan and trial",
}

_DIZ = {_norma(k): DATA_EN.sub("{data}", v) for k, v in FRASI.items()}
_PER_SCHELETRO = {}
for _k, _v in _DIZ.items():
    _PER_SCHELETRO.setdefault(_scheletro(_k), []).append((_k, _v))
