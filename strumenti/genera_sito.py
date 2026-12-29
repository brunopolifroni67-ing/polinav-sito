# -*- coding: utf-8 -*-
"""Genera le pagine del sito polinav.it (GitHub Pages, solo pagine statiche).

Uso:  python3 strumenti/genera_sito.py /percorso/polinav-sito

Le pagine privacy.html, termini.html, elimina-account.html e cancella-account.html
NON vengono toccate (rimandano ai testi ufficiali sul server dell'app).

Per pubblicare il link di Google Play: impostare PLAY_URL e rilanciare.
Il QR viene creato in img/qr-google-play.svg (serve: pip install segno).
"""
import os
import sys
import html

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

# ---------------------------------------------------------------- impostazioni
AGGIORNATO = "29 dicembre 2026"
VERSIONE = "0.4"
PLAY_URL = None  # es. "https://play.google.com/store/apps/details?id=it.polinav.app"
EMAIL = "info@polinav.it"

# Numeri contati sui PDF finali (20/12/2026: 143 schede in «Corso PoliNav» + III.00.02 plotter e III.00.03 regolo)
NUMERI = {
    "schede": 148, "pagine": 447, "riquadri": "circa 2.200",
    "fogli": 72, "esercizi": "oltre 200",
    "guidati": 177, "guidati_ok": 177, "guidati_rev": 0,   # esercizi guidati: in tutto, approvati, in revisione
}

NAV = [
    ("index.html", "/", "Home"),
    ("app.html", "/app", "L'app"),
    ("argomenti.html", "/argomenti", "Argomenti"),
    ("video.html", "/video", "Video"),
    ("rotta.html", "/rotta", "Rotta"),
    ("docenti.html", "/docenti", "Docenti e studenti"),
    ("manuale.html", "/manuale", "Manuale"),
    ("domande.html", "/domande", "Domande"),
]

# ---------------------------------------------------------------- video
# file = nome comune di video/<file>.mp4 (1280x720), .jpg (copertina) e .vtt (sottotitoli); pubblico = compare sul sito
VIDEO = [
    ("Tempo e aria", [
        ("III.08", "01", "Il Sole è un orologio", "2:20", "iii08-01", "La Terra gira di 15° all'ora: così si passa dalla longitudine all'ora locale LMT.", False),
        ("III.08", "02", "Zulu: un'ora sola per tutti", "2:18", "iii08-02", "Fusi orari, ZT e UTC, seguendo un volo che cambia fuso.", False),
        ("III.09", "01", "Salendo, l'aria si dirada", "2:16", "iii09-01", "Temperatura, pressione e densità dell'aria tipo ISA, con un pacchetto di patatine.", False),
        ("III.09", "02", "Perché col caldo serve più pista", "2:12", "iii09-02", "La quota di densità, vista dal decollo di un C172 in inverno e in agosto.", False),
    ]),
    ("Quote", [
        ("III.10", "01", "Un aereo, tre quote", "2:22", "iii10-01", "QNH, QFE e QNE: la finestrella dell'altimetro gira e la lettura cambia.", False),
        ("III.10", "02", "Dal QNH al livello di volo", "2:31", "iii10-02", "Altitudine e livello di transizione, salendo e scendendo.", False),
        ("III.10", "03", "Quando comincio a scendere?", "2:20", "iii10-03", "Prima il tempo, poi la distanza: come si trova il TOD.", False),
    ]),
    ("Velocità e vento", [
        ("III.11", "01", "Perché l'aereo non va dove punta il muso", "2:03", "iii11-01", "La deriva e la correzione di deriva, da Reggio Calabria a Lamezia Terme.", True),
        ("III.11", "02", "Tre velocità per un solo aereo", "2:19", "iii11-02", "IAS, CAS e TAS: la lancetta è una, le velocità sono tre.", True),
        ("III.11", "03", "Il triangolo del vento, freccia per freccia", "2:32", "iii11-03", "Prua e velocità al suolo con matita, righello e compasso.", True),
        ("III.11 e NAV.III.00.03", "04", "Il regolo CR-3 in tre minuti", "2:33", "iii11-04", "Lo stesso volo del video precedente, risolto con il regolo circolare.", True),
    ]),
    ("Navigazione tattica", [
        ("IV.09", "01", "Come ti vede il radar: il moto relativo", "1:59", "iv09-01", "Rotta relativa e velocità relativa.", False),
        ("IV.09", "02", "Se il rilevamento non cambia, vi incontrate", "1:54", "iv09-02", "Tre aerei, tre rilevamenti.", False),
        ("IV.09", "03", "L'intercetto, freccia per freccia", "2:06", "iv09-03", "Rotta di intercettazione e ora di incontro.", False),
        ("IV.09", "04", "Intercettare con il vento", "2:06", "iv09-04", "Prima il vento, poi il compasso.", False),
        ("IV.09", "05", "Andata e ritorno: il vento non rende mai tutto", "1:59", "iv09-05", "Con il vento il volo completo dura sempre di più.", False),
        ("IV.09", "06", "Fin dove posso arrivare? ROA e PNR", "1:54", "iv09-06", "Raggio d'azione e punto di non ritorno.", False),
        ("IV.09", "07", "Quando la base si muove", "1:55", "iv09-07", "Tornare su una nave che intanto è andata avanti.", False),
        ("IV.09", "08", "Avanti o indietro? Il punto critico", "1:55", "iv09-08", "Il punto da cui i due aeroporti distano lo stesso tempo.", False),
        ("IV.09", "09", "Cercare in mare: il quadrato crescente", "2:18", "iv09-09", "Strisce che si toccano, tratti che si allungano.", False),
    ]),
]

# ---------------------------------------------------------------- icone (SVG)
def ico(name, cls="ico"):
    P = {
        "home": '<path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v10h5v-6h3v6h5V10"/>',
        "programma": '<circle cx="6" cy="18" r="2.2"/><circle cx="18" cy="6" r="2.2"/><path d="M8.2 18H14a3 3 0 0 0 0-6h-4a3 3 0 0 1 0-6h5.8"/>',
        "classi": '<circle cx="9" cy="8" r="3.2"/><circle cx="17.5" cy="9.5" r="2.4"/><path d="M3 20c0-3.4 2.7-6 6-6s6 2.6 6 6"/><path d="M15.5 14.6c2.9.2 5.5 2 5.5 5.4"/>',
        "cassetta": '<rect x="3" y="8" width="18" height="12" rx="2"/><path d="M8.5 8V5h7v3"/><path d="M3 13h18"/><path d="M10 12v3h4v-3"/>',
        "profilo": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="10" r="3.2"/><path d="M6.3 18.6c1.4-2.1 3.4-3.2 5.7-3.2s4.3 1.1 5.7 3.2"/>',
        "torre": '<path d="M9 21l1-9h4l1 9"/><path d="M7.5 12h9l-1-4h-7z"/><path d="M12 8V5"/><path d="M8 21h8"/>',
        "aereo": '<path d="M21 15.5v-2l-8-5V3.8a1.5 1.5 0 0 0-3 0v4.7l-8 5v2l8-2.5v5.3L8 19.5V21l3.5-1 3.5 1v-1.5l-2-1.2V13z"/>',
        "libro": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20"/><path d="M8 7h8M8 11h6"/>',
        "matita": '<path d="M4 20l1-4L16 5l3 3L8 19z"/><path d="M14 7l3 3"/>',
        "gioco": '<rect x="2.5" y="7" width="19" height="11" rx="5"/><path d="M7 11v3M5.5 12.5h3"/><circle cx="16" cy="11.5" r=".9"/><circle cx="18" cy="13.5" r=".9"/>',
        "radar": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><path d="M12 12l6-6"/>',
        "mela": '<path d="M12 7c-1-2.5 1-4.5 3-4.5"/><path d="M12 7.5c-2-1.3-6-1-6.5 3.5-.5 4.5 2.5 10 4.5 10 1 0 1.3-.6 2-.6s1 .6 2 .6c2 0 5-5.5 4.5-10-.5-4.5-4.5-4.8-6.5-3.5z"/>',
        "play": '<path d="M5 3.5v17l15-8.5z"/>',
        "posta": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5 12 13l8.5-6.5"/>',
        "bandiera": '<path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5"/>',
        "lucchetto": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    }
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{P[name]}</svg>')


# ---------------------------------------------------------------- argomenti
# stato: app = nell'app · pronta = scheda PoliNav pronta, da caricare · parte = coperto in parte · prep = in preparazione
# S = esercitazioni scritte previste, P = esercitazioni pratiche previste (programma 2026/27)
MATERIE = [
    ("STA", "Scienze e Tecnologie Applicate", [
        ("II", [
            ("01", "Galleggiare nell'aria: Archimede, palloni e dirigibili", "", "app"),
            ("02", "L'aria in movimento: Bernoulli, profili e portanza", "", "app"),
            ("03", "Le forze in volo: potenza, salita, planata e virata", "", "app"),
            ("04", "Ai comandi: cloche, pedali e circuito di traffico", "", "app"),
            ("05", "Equilibrio in volo: stabilità e baricentro", "", "app"),
            ("06", "Leggere il volo: altimetro, anemometro e giroscopi", "", "app"),
            ("07", "Partire e arrivare: decollo, atterraggio e carrelli", "", "app"),
            ("08", "Oltre il suono: Mach, onde d'urto e bang", "", "app"),
            ("09", "La spinta: pistoni, eliche e motori a getto", "", "app"),
            ("10", "Volare in verticale: rotore, comandi e autorotazione", "", "app"),
            ("11", "Il corpo in volo: ossigeno, sensi e accelerazioni", "", "app"),
            ("12", "Breve storia del volo: da Leonardo allo spazio", "", "app"),
            ("13", "Lo scheletro dell'aereo: travi, semiguscio e fatica", "", "app"),
        ]),
    ]),
    ("NAV", "Scienze della Navigazione aerea", [
        ("III", [
            ("00", "Unità di misura e conversioni", "", "app"),
            ("01", "Aerostatica, Fluidodinamica e Aerodinamica", "", "app"),
            ("02", "Gli aeromobili: categorie e impieghi", "", "app"),
            ("03", "Parti e funzioni di un aeromobile", "", "app"),
            ("04", "Strumenti di guida e pilotaggio", "", "app"),
            ("05", "Pesi e baricentro: il carico dell'aeromobile", "SP", "app"),
            ("06", "La Terra: forma, reticolato e coordinate", "SP", "app+"),
            ("07", "Orientarsi: nord, rotte e lossodromia", "SP", "app+"),
            ("08", "Il tempo in volo: LMT, ZT e UTC", "SP", "app+"),
            ("09", "L'atmosfera e l'aria tipo ISA", "", "app+"),
            ("10", "Altimetro e quote: salita e discesa", "SP", "app+"),
            ("11", "Velocità e vento: la navigazione stimata", "SP", "app+"),
            ("12", "Il traffico aereo 1: servizi ed enti ATS", "", "app"),
            ("13", "Parlare in radio 1: fraseologia", "SP", "app"),
        ]),
        ("IV", [
            ("01", "Il traffico aereo 2: servizi ed enti ATS", "", "app"),
            ("02", "Gli spazi aerei: classi, regioni e rotte", "", "app"),
            ("03", "AIS: AIP, NOTAM e informazioni aeronautiche", "", "app"),
            ("04", "Radioaiuti: NDB, VOR, DME e ILS", "P", "app"),
            ("05", "L'avvicinamento: servizio APP e procedure", "", "app"),
            ("06", "Circuito di attesa", "P", "app"),
            ("07", "Le telecomunicazioni aeronautiche: reti e servizi", "", "app"),
            ("08", "Volare secondo le regole: SERA e piano di volo", "SP", "app+"),
            ("09", "Intercetti, raggio d'azione e PNR", "SP", "app+"),
            ("10", "Nubi, pioggia e ghiaccio: come nascono le idrometeore", "", "app"),
            ("11", "Venti, fronti e masse d'aria", "SP", "app"),
            ("12", "Uso delle Strip per voli VFR", "P", "app"),
            ("13", "Parlare in radio 2: fraseologia", "P", "app"),
        ]),
        ("V", [
            ("01", "Complementi di radionavigazione", "P", "app"),
            ("02", "METAR, TAF e carte: il meteo per il volo", "", "app+"),
            ("03", "Meteo pericoloso: temporali, turbolenza e ghiaccio", "", "app"),
            ("04", "Le carte aeronautiche: Mercatore, Lambert e polari", "SP", "app+"),
            ("05", "Il cerchio massimo: rotte ortodromiche", "SP", "app+"),
            ("06", "Il controllo in rotta: ACC e separazioni", "", "app"),
            ("07", "Radar primario e secondario nel controllo", "P", "app"),
            ("08", "Giroscopi e piattaforme inerziali", "", "app"),
            ("09", "Navigazione satellitare", "S", "app+"),
            ("10", "Data link: CPDLC, ADS e ACARS", "", "app"),
            ("11", "Safety, Security e Human factors", "P", "app"),
            ("12", "Uso delle strip per voli IFR", "P", "app"),
            ("13", "Parlare in radio 3: fraseologia", "P", "app"),
        ]),
    ]),
    ("LOG", "Logistica generale e aeroportuale", [
        ("III", [
            ("01", "Che cos'è la logistica: storia e definizioni", "", "app"),
            ("02", "Magazzino e scorte: la logistica dei materiali", "P", "app"),
            ("03", "Spedire le merci: sistemi e scelta del trasporto", "", "app"),
            ("04", "Mezzi, imballaggi e pallet", "", "app"),
            ("05", "Chi fa la logistica: operatori e costi", "P", "app+"),
            ("06", "Lavorare bene e sicuri: produttività e prevenzione", "", "app+"),
            ("07", "Nodi intermodali e Incoterms", "", "app+"),
            ("08", "Affidare la logistica: outsourcing, contratti e assicurazioni", "", "app"),
            ("09", "Logistica digitale: codifica, tracciabilità e gestionali", "", "app+"),
            ("10", "Navi e aerei cargo: mezzi e unità di carico", "P", "app"),
        ]),
        ("IV", [
            ("01", "Aeroporti e infrastrutture", "P", "app"),
            ("02", "Segnaletica e sistemi luminosi aeroportuali", "P", "app"),
            ("03", "Gestione dei bagagli in ambito aeroportuale", "P", "app"),
            ("04", "La gestione delle merci in ambito aeronautico", "P", "app"),
            ("05", "Mezzi, attrezzature e unità di carico", "", "app"),
            ("06", "Caricamento e stivaggio delle merci", "P", "app"),
            ("07", "Assistenza a terra e gestione dei piazzali", "", "app"),
            ("08", "Soccorso, antincendio e certificazione dei prestatori", "", "app"),
            ("09", "Ruolo e compiti del gestore aeroportuale", "", "app"),
            ("10", "AWB, responsabilità e tariffe del cargo aereo", "", "app+"),
        ]),
    ]),
]

# schede di teoria e pagine A3 per anno (contate sui PDF finali il 13/12/2026)
PAGINE = {("STA", "II"): (13, 37), ("NAV", "III"): (16, 82), ("NAV", "IV"): (13, 74), ("NAV", "V"): (14, 70), ("LOG", "III"): (10, 33), ("LOG", "IV"): (10, 32)}

STATI = {
    "app": ("Nell'app", "st-app"),
    "app+": ("Nell'app + esercizi guidati", "st-app"),
    "pronta": ("Scheda pronta", "st-pronta"),
    "parte": ("In parte", "st-parte"),
    "prep": ("In preparazione", "st-prep"),
}


def legenda_stati():
    usati = {a[3] for _, _, anni in MATERIE for _, args in anni for a in args}
    desc = {"app": "disponibile nell'app", "app+": "con esercizi guidati dell'Autopilota",
            "pronta": "scheda PoliNav prodotta, da caricare", "parte": "trattato dentro altre schede",
            "prep": ""}
    return " · ".join(f'<span class="etichetta {STATI[k][1]}">{STATI[k][0]}</span> {desc[k]}'
                      for k in ["app", "app+", "pronta", "parte", "prep"] if k in usati)


def conteggi():
    tot = {"app": 0, "pronta": 0, "parte": 0, "prep": 0, "tutti": 0}
    for _, _, anni in MATERIE:
        for _, args in anni:
            for a in args:
                k = "app" if a[3].startswith("app") else a[3]
                tot[k] += 1
                tot["tutti"] += 1
    return tot


# ---------------------------------------------------------------- impaginazione
def pagina(file, titolo, descrizione, corpo, canon):
    voci = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if f == file else ""}>{html.escape(lbl)}</a>'
        for f, href, lbl in NAV)
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titolo)}</title>
<meta name="description" content="{html.escape(descrizione)}">
<link rel="canonical" href="https://polinav.it{canon}">
<meta property="og:title" content="{html.escape(titolo)}">
<meta property="og:description" content="{html.escape(descrizione)}">
<meta property="og:image" content="https://polinav.it/img/icona-app.png">
<meta property="og:locale" content="it_IT">
<meta name="theme-color" content="#0b2350">
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="stylesheet" href="/stile.css">
</head>
<body>
<a class="salta" href="#contenuto">Vai al contenuto</a>
<header class="testata">
  <div class="wrap">
    <a class="marchio" href="/">
      <img src="/img/ritratto-testata.png" alt="">
      <span><b>Poli<span>Nav</span></b><small>FLIGHT TRAINING NOTES</small></span>
    </a>
    <nav aria-label="Menu principale">{voci}</nav>
  </div>
</header>
{corpo}
<footer>
  <div class="wrap">
    <span>© 2026 PoliNav · Bruno Polifroni</span>
    <a href="/privacy">Privacy</a>
    <a href="/termini">Condizioni d'uso</a>
    <a href="/elimina-account">Elimina account</a>
    <a href="/note-legali">Note legali</a>
    <a href="mailto:{EMAIL}">{EMAIL}</a>
    <span class="destra">Nessun cookie, nessun tracciamento · aggiornato {'l’' if AGGIORNATO.split()[0] in ('8', '11') else 'il '}{AGGIORNATO}</span>
    <p class="nota-piede">Strumento didattico: non usare per pianificare o condurre voli reali; fanno fede AIP, manuali di volo e strumenti approvati. Contenuti originali PoliNav: vietata la riproduzione, anche parziale, senza autorizzazione scritta (<a href="/note-legali">note legali</a>).</p>
  </div>
</footer>
</body>
</html>
"""


def intestazione(occhiello, titolo, sotto):
    return f"""<section class="intesta">
  <div class="wrap">
    <p class="occhiello">{occhiello}</p>
    <h1>{titolo}</h1>
    <p>{sotto}</p>
  </div>
</section>"""


def riquadro(titolo, corpo, cls=""):
    return f'<section class="riquadro {cls}"><h2>{titolo}</h2><div class="corpo">{corpo}</div></section>'


# ---------------------------------------------------------------- Google Play / iOS
def blocco_installa():
    if PLAY_URL:
        try:
            import segno
            segno.make(PLAY_URL, error="m").save(os.path.join(OUT, "img", "qr-google-play.svg"),
                                                  scale=6, border=2, dark="#0b2350")
        except ImportError:
            print("ATTENZIONE: manca segno (pip install segno), QR non generato")
        android = f"""<div class="store attivo">
        {ico("play", "ico grande")}
        <div><b>Android – Google Play</b>
        <p>Inquadra il QR con il telefono oppure tocca il pulsante.</p>
        <a class="pulsante" href="{PLAY_URL}" rel="noopener">Apri PoliNav su Google Play</a></div>
        <img class="qr" src="/img/qr-google-play.svg" alt="QR per aprire PoliNav su Google Play" width="150" height="150">
      </div>"""
    else:
        android = f"""<div class="store">
        {ico("play", "ico grande")}
        <div><b>Android – Google Play</b>
        <p>PoliNav è in <b>test chiuso</b> su Google Play: per partecipare chiedi al tuo docente o scrivi a {EMAIL}. Appena l'app sarà disponibile per tutti, qui troverai il link e il QR per installarla direttamente.</p>
        <span class="etichetta st-pronta">Test chiuso su Google Play</span></div>
        <div class="qr vuoto" aria-hidden="true">QR</div>
      </div>"""
    ios = f"""<div class="store">
        {ico("mela", "ico grande")}
        <div><b>iPhone e iPad – App Store</b>
        <p>PoliNav è in <b>prova</b> con TestFlight, l'app gratuita di Apple per le versioni in anteprima (iOS o iPadOS 16.4 o successivo). Per partecipare chiedi al tuo docente o scrivi a {EMAIL}. Appena sarà sull'App Store, qui troverai il link.</p>
        <span class="etichetta st-pronta">In prova con TestFlight</span></div>
      </div>"""
    return f"""<div class="installa">{android}{ios}</div>
    <p class="piccolo">Il sito non distribuisce file di installazione: l'app si installa solo dagli store ufficiali.</p>"""


# ---------------------------------------------------------------- telefono illustrativo
def telefono():
    schede = [("home", "Home", True), ("programma", "Programma", False), ("classi", "Classi", False),
              ("cassetta", "Cassetta", False), ("profilo", "Profilo", False)]
    barra = "".join(f'<span class="{"on" if on else ""}">{ico(i)}<i>{l}</i></span>' for i, l, on in schede)
    return f"""<figure class="telefono" aria-label="Schema illustrativo della schermata Home dell'app">
  <div class="schermo">
    <div class="tw">{ico("radar", "ico mini")} TWR · 118.700 MHz · ONLINE</div>
    <div class="saluto"><img src="/img/bruno-polinav.jpg" alt=""><div><b>Buongiorno, Luca</b><span class="ruolo">Cadetto</span><span class="piano">Piano Scuola</span></div></div>
    <div class="riprendi"><small>RIPRENDI DA DOVE ERI</small><b>Orientarsi: nord, rotte e lossodromia</b><em>Scheda · NAV.III.07</em><span class="vai">▶ Continua</span></div>
    <div class="scorciatoie"><span>{ico("programma")}Programma</span><span>{ico("cassetta")}Cassetta</span><span>{ico("classi")}Classi</span><span>{ico("profilo")}Profilo</span></div>
    <div class="barra">{barra}</div>
  </div>
  <figcaption>Schema illustrativo della Home (nome e contenuti di esempio)</figcaption>
</figure>"""


# ---------------------------------------------------------------- pagine
def p_home():
    c = conteggi()
    corpo = f"""<main id="contenuto" class="senza-padding">
<section class="apertura">
  <div class="wrap">
    <div>
      <h1>L'app PoliNav<br><span>per studiare il volo</span></h1>
      <p>Schede, esercizi guidati e classi per lo studio della <b>navigazione aerea</b>, delle <b>scienze e tecnologie applicate</b> e della <b>logistica aeroportuale</b> negli istituti aeronautici.</p>
      <p><b>Gratuita</b>, <b>senza pubblicità</b>, in <b>fase sperimentale</b> con le prime classi.</p>
      <div class="azioni">
        <a class="pulsante arancio" href="/app">Scopri l'app</a>
        <a class="pulsante chiaro" href="/video">Guarda i video</a>
        <a class="pulsante chiaro" href="/argomenti">Gli argomenti</a>
      </div>
      <span class="badge">✈ Versione {VERSIONE} · in prova su Android, iPhone e iPad</span>
    </div>
    <img class="ritratto" src="/img/bruno-polinav.jpg" alt="L'istruttore PoliNav">
  </div>
</section>

<section class="cruscotto">
  <div class="wrap">
    <div class="dato"><b>{c['tutti']}</b><span>argomenti · 3 materie, dal II al V anno</span></div>
    <div class="dato"><b>{NUMERI['schede']}</b><span>schede nell'app · {NUMERI['pagine']} pagine A3</span></div>
    <div class="dato"><b>200+</b><span>esercizi in {NUMERI['fogli']} fogli di esercitazione</span></div>
    <div class="dato"><b>{NUMERI['guidati']}</b><span>esercizi guidati con l'Autopilota</span></div>
  </div>
</section>

<div class="wrap corpo-pagina">
  <section class="evidenza">
    <a class="copertina" href="/video#iii11-01" aria-label="Guarda il video: Perché l'aereo non va dove punta il muso"><img src="/video/iii11-01.jpg" alt="" width="1280" height="720">{ico("play", "ico")}</a>
    <div>
      <p class="occhiello">NOVITÀ</p>
      <h2>I primi video di PoliNav</h2>
      <p>Due minuti, un'idea sola: perché l'aereo non va dove punta il muso, le tre velocità, il triangolo del vento con matita e compasso, il regolo CR-3. Si guardano qui; schede ed esercizi per provare sono nell'app.</p>
      <div class="azioni"><a class="pulsante arancio" href="/video">Guarda i video</a><a class="pulsante" href="/app">Scopri l'app</a></div>
    </div>
  </section>
  <div class="griglia tre">
    <a class="scheda-link" href="/app">{ico("aereo", "ico grande")}<b>L'app e i suoi menu</b><span>Versione attuale, schema delle cinque schede, ruoli Torre, Comandante e Cadetto.</span></a>
    <a class="scheda-link" href="/argomenti">{ico("libro", "ico grande")}<b>Gli argomenti</b><span>I {c['tutti']} argomenti di Navigazione, Logistica e STA, anno per anno.</span></a>
    <a class="scheda-link" href="/rotta">{ico("radar", "ico grande")}<b>Rotta di sviluppo</b><span>Le versioni già fatte, le prossime tappe e il diario di bordo.</span></a>
    <a class="scheda-link" href="/docenti">{ico("classi", "ico grande")}<b>Docenti e studenti</b><span>Come si crea una classe e come si sale a bordo con il codice d'imbarco.</span></a>
    <a class="scheda-link" href="/domande">{ico("bandiera", "ico grande")}<b>Domande frequenti</b><span>Costi, dispositivi, dati personali, segnalazioni di errori.</span></a>
    <a class="scheda-link" href="mailto:{EMAIL}">{ico("posta", "ico grande")}<b>Contatti</b><span>Per informazioni o per usare PoliNav con le tue classi: {EMAIL}</span></a>
  </div>

  {riquadro("Installa l'app", blocco_installa(), "spazio")}

  <div class="griglia">
    {riquadro("Le materie", f'''<ul class="pulita">
      <li><span class="sigla">STA</span>Scienze e Tecnologie Applicate – II anno</li>
      <li><span class="sigla">NAV</span>Scienze della Navigazione aerea – III, IV e V anno</li>
      <li><span class="sigla">LOG</span>Logistica generale e aeroportuale – III e IV anno</li></ul>
      <p>Per gli istituti Trasporti e Logistica, articolazione «Conduzione del mezzo», opzione «Conduzione del mezzo aereo»: l'indirizzo aeronautico.</p>''')}
    {riquadro("Chi c'è dietro", f'''<p><b>Bruno Polifroni</b>, docente di Scienze della Navigazione, Struttura e Conduzione del mezzo aereo, di Logistica e di Scienze e Tecnologie Applicate, pilota PPL(A).</p>
      <p>Le schede nascono dalle sue lezioni e dalle infografiche PoliNav – Flight Training Notes.</p>''')}
  </div>

  {riquadro("Documenti e contatti", f'''<div class="collegamenti">
        <a class="pulsante" href="/privacy">Informativa privacy</a>
        <a class="pulsante" href="/termini">Condizioni d'uso</a>
        <a class="pulsante" href="/elimina-account">Elimina account</a>
        <a class="pulsante arancio" href="mailto:{EMAIL}">{EMAIL}</a></div>''', "spazio")}
</div>
</main>"""
    return pagina("index.html", "PoliNav – App didattica di navigazione aerea e logistica",
                  "PoliNav è un'app didattica gratuita per lo studio della navigazione aerea, delle scienze e tecnologie applicate e della logistica negli istituti aeronautici. In fase sperimentale, senza pubblicità.",
                  corpo, "/")


def schema_menu():
    colonne = [
        ("home", "Home", "Il punto di partenza", [
            ("Saluto con ruolo e piano", "tutti"),
            ("Riprendi da dove eri: l'ultima scheda o l'ultimo esercizio aperto", "tutti"),
            ("Scorciatoie verso Programma, Classi, Cassetta, Profilo", "tutti"),
            ("Avvisi: richieste d'imbarco, richieste di accesso, segnalazioni", "docenti"),
        ]),
        ("programma", "Programma", "Il piano di volo", [
            ("Scelta della materia: STA, Navigazione o Logistica", "tutti"),
            ("Scelta dell'anno: II, III, IV, V", "tutti"),
            ("Elenco degli argomenti: pronti o in arrivo", "tutti"),
            ("Pagina dell'argomento: Teoria, Esercitazioni scritte, Esercitazioni pratiche, Collegati", "tutti"),
            ("Problemi completi e verifiche: il riepilogo di ogni anno, con le prove d'esame del V anno", "tutti"),
            ("Materiali docente", "docenti"),
            ("Sostituisci PDF sulla scheda", "torre"),
        ]),
        ("classi", "Classi", "Gli equipaggi", [
            ("Chiedi l'imbarco con il codice della classe", "studenti"),
            ("Crea classe: nome, anno di corso, materie → codice d'imbarco", "docenti"),
            ("Anno in corso / Archivio; su ogni classe il nome del Comandante", "docenti"),
            ("Gestione della classe: modifica, nuovo codice, archivio e ripristino, eliminazione", "docenti"),
            ("Richieste d'imbarco: autorizza o respingi", "docenti"),
            ("Equipaggio della classe", "docenti"),
            ("Argomenti pubblicati: interruttori, Attiva tutti / Disattiva tutti", "docenti"),
            ("Docenti abilitati", "torre"),
        ]),
        ("cassetta", "Cassetta", "Gli strumenti di bordo", [
            ("Alfabeto fonetico ICAO", "tutti"),
            ("Conversioni di unità di misura", "tutti"),
            ("Formulari", "tutti"),
            ("Calcolatori: coordinate, lossodromia, latitudini crescenti, ortodromia, vento, quote, orari, carburante, carico e centraggio", "tutti"),
        ]),
        ("profilo", "Profilo", "La licenza di volo", [
            ("Piano e ruolo", "tutti"),
            ("Lingua dell'interfaccia: italiano, English o lingua del telefono", "tutti"),
            ("Segnalazioni: suggerimenti per l'app, le mie segnalazioni", "tutti"),
            ("Accessi: in attesa, autorizzati, previsti, sospesi, rifiutati", "torre"),
            ("Segnalazioni ricevute", "torre"),
            ("Informativa privacy e condizioni d'uso", "tutti"),
            ("Atterra ed esci · Elimina account", "tutti"),
        ]),
    ]
    tag = {"tutti": ("Tutti", "t-tutti"), "docenti": ("Docenti", "t-doc"),
           "studenti": ("Studenti", "t-stu"), "torre": ("Torre", "t-torre")}
    out = []
    for i, nome, motto, voci in colonne:
        li = "".join(f'<li>{html.escape(v)} <span class="tag {tag[r][1]}">{tag[r][0]}</span></li>' for v, r in voci)
        out.append(f'<div class="ramo"><div class="nodo">{ico(i)}<b>{nome}</b><small>{motto}</small></div><ul>{li}</ul></div>')
    return f"""<div class="schema">
  <div class="radice">{ico("torre")}<b>Accesso</b><small>schermata TWR · «Decolla con Google», «Entra con email e password» o, su iPhone e iPad, «Accedi con Apple» · ogni nuovo account chiede l'autorizzazione alla Torre</small></div>
  <div class="rami">{''.join(out)}</div>
</div>
<p class="legenda"><span class="tag t-tutti">Tutti</span> tutti gli utenti · <span class="tag t-stu">Studenti</span> Cadetti · <span class="tag t-doc">Docenti</span> Comandanti e Torre · <span class="tag t-torre">Torre</span> solo amministratore</p>"""


def p_app():
    corpo = f"""{intestazione("L'APP", "PoliNav <span>versione " + VERSIONE + "</span>", "In prova su Android, iPhone e iPad. Gratuita, senza pubblicità, in fase sperimentale.")}
<main id="contenuto">
<div class="wrap">
  <div class="due-col">
    <div>
      {riquadro("1. Versione attuale: " + VERSIONE, f'''<p>La versione 0.4 è su Google Play (test chiuso) dal 16 dicembre 2026 e si aggiorna da sola. Contiene:</p>
        <ul>
          <li><b>Video nelle schede</b>: brevi video animati che si aprono alla pagina giusta, con sottotitoli e l'esercizio finale da provare con l'Autopilota (per ora su Android);</li>
          <li><b>Notifiche sul telefono</b>: richieste di accesso, segnalazioni prese in carico e risolte, passaggi d'anno;</li>
          <li><b>Calcolatori</b> nella Cassetta, con «Mostra i passaggi»: coordinate, lossodromia (lunghe distanze su sfera ed ellissoide di Hayford), <b>latitudini crescenti</b> (gli stessi numeri delle tavole XI e XII del formulario), ortodromia (sfera ed ellissoide WGS-84), vento, salita e discesa, velocità, altimetria, orari, carburante e PNR, <b>carico e centraggio</b> con il diagramma dell'inviluppo, conversioni; il docente può spegnerli durante le verifiche;</li>
          <li><b>Formulario di navigazione</b> nella Cassetta, per argomento, collegato ai calcolatori;</li>
          <li><b>Cerca</b> in tutta l'app, anche nel testo delle schede e nel formulario, e <b>Glossario delle sigle</b>;</li>
          <li>schede che si aprono subito e si possono <b>salvare sul telefono</b> per leggerle senza rete, una alla volta o tutte quelle di un argomento;</li>
          <li><b>Passaggio d'anno</b> della classe, chiesto dal docente e approvato dalla Torre;</li>
          <li><b>Accessi</b> autorizzati dalla Torre, <b>email e password</b> per chi non ha un account Google, gestione completa delle classi;</li>
          <li>pagina intera in orizzontale girando il telefono, con il pulsante <b>Ruota</b> per tenerla ferma;</li>
          <li><b>classi condivise</b> con un collega (ITP, sostegno…), che gestisce imbarchi, pubblicazioni e calcolatori;</li>
          <li><b>segnalazioni</b> con risposta in due momenti: «presa in carico» e «risolta».</li>
        </ul>
        <p>Come si usa, passo passo: <a href="/manuale">manuale d'uso</a>.</p>
        <div class="nota">Nell'app oggi: <b>{NUMERI['schede']} schede</b> ({NUMERI['pagine']} pagine A3, {NUMERI['riquadri']} riquadri) tra teoria, esercitazioni, problemi completi, prove d'esame e attività pratiche, e <b>{NUMERI['guidati_ok']} esercizi guidati</b>: Navigazione del III, IV e V anno (coordinate, lossodromia, orari, atmosfera e Mach, altimetria, vento, pianificazione VFR, intercetti e PNR, carte, ortodromia, satelliti, METAR e TAF) e Logistica (scorte, costi, Incoterms, trasporto aereo).</div>''')}
    </div>
    <div class="centro">{telefono()}<img class="icona-app" src="/img/icona-app.png" alt="Icona dell'app PoliNav: torre di controllo, radar e aereo" width="128" height="128"></div>
  </div>

  {riquadro("2. Schema dei menu", '<p>In basso ci sono sempre cinque schede. Ognuno vede solo le voci previste per il suo ruolo.</p>' + schema_menu(), "spazio")}

  <div class="griglia">
    {riquadro("3. I ruoli", '''<ul class="ruoli">
      <li>{t}<div><b>Torre</b> – l'amministratore: autorizza ogni nuovo accesso, abilita i docenti, legge le segnalazioni, carica le schede.</div></li>
      <li>{c}<div><b>Comandante</b> – il docente abilitato: crea le sue classi, autorizza gli studenti, pubblica gli argomenti al ritmo delle sue lezioni.</div></li>
      <li>{k}<div><b>Cadetto</b> – lo studente: sale a bordo della classe con il codice d'imbarco e studia gli argomenti pubblicati.</div></li></ul>'''.format(t=ico("torre", "ico grande"), c=ico("classi", "ico grande"), k=ico("aereo", "ico grande")))}
    {riquadro("4. Com'è fatto un argomento", '''<ul class="ruoli">
      <li>{l}<div><b>Teoria</b> – le schede PoliNav: pagina A3 intera con zoom e riquadri da scorrere uno alla volta.</div></li>
      <li>{m}<div><b>Esercitazioni scritte</b> – fogli di esercitazione ed esercizi guidati passo passo con l'Autopilota.</div></li>
      <li>{g}<div><b>Esercitazioni pratiche</b> – attività pratiche di Logistica; simulazioni interattive in arrivo.</div></li>
      <li>{r}<div><b>Problemi completi e verifiche</b> – nel riepilogo di ogni anno: problemi completi e, al V anno, prove d'esame.</div></li>
      <li>{p}<div><b>Materiali docente</b> – visibili solo a Comandanti e Torre.</div></li></ul>'''.format(l=ico("libro", "ico grande"), m=ico("matita", "ico grande"), g=ico("gioco", "ico grande"), p=ico("lucchetto", "ico grande"), r=ico("bandiera", "ico grande")))}
    {riquadro("5. L'Autopilota", '''<p>Gli esercizi guidati funzionano senza intelligenza artificiale: ogni indizio è preparato e approvato dal docente.</p>
      <ul><li>la risposta viene verificata e gli errori più comuni vengono riconosciuti;</li>
      <li>si possono chiedere fino a tre indizi;</li>
      <li>dopo alcuni tentativi si apre la soluzione passo passo.</li></ul>''')}
    {riquadro("6. Segnalazioni e lingua", '''<p>Su ogni scheda e su ogni esercizio c'è il pulsante <b>Segnala</b>: un errore trovato da uno studente arriva direttamente alla Torre, che riceve anche un avviso via email e, ogni sera, il riepilogo delle segnalazioni aperte. Dal Profilo si possono inviare suggerimenti sull'app.</p>
      <p>L'interfaccia è in <b>italiano</b> o in <b>inglese</b>; schede ed esercizi restano in italiano.</p>''')}
  </div>

  {riquadro("Installa l'app", blocco_installa(), "spazio")}
</div>
</main>"""
    return pagina("app.html", "L'app PoliNav – versione attuale e schema dei menu",
                  "Versione attuale dell'app PoliNav, schema dei menu, ruoli Torre, Comandante e Cadetto, struttura degli argomenti ed esercizi guidati.",
                  corpo, "/app")


def video_di(sigla, anno, n):
    """Video di un argomento, nella tabella degli argomenti: con il rimando se sono pubblici, altrimenti «nell'app»."""
    k = [v for _, g in VIDEO for v in g if sigla == "NAV" and v[0].split(" ")[0] == f"{anno}.{n}"]
    if not k:
        return ""
    if k[0][6]:
        return f' <a class="convideo" href="/video#{k[0][4]}">▶ {len(k)} video</a>'
    return f' <span class="convideo">▶ {len(k)} video nell\'app</span>'


def p_argomenti():
    c = conteggi()
    blocchi = []
    for sigla, nome, anni in MATERIE:
        for anno, args in anni:
            righe = []
            for n, titolo, es, st in args:
                lbl, cls = STATI[st]
                s = '<span class="es" title="Esercitazioni scritte">S</span>' if "S" in es else ""
                p = '<span class="es" title="Esercitazioni pratiche">P</span>' if "P" in es else ""
                righe.append(f'<tr><td class="cod">{sigla}.{anno}.{n}</td><td>{html.escape(titolo)}{video_di(sigla, anno, n)}</td>'
                             f'<td class="esx">{s}{p}</td><td><span class="etichetta {cls}">{lbl}</span></td></tr>')
            pronti = sum(1 for a in args if a[3].startswith("app"))
            ns, np_ = PAGINE.get((sigla, anno), (None, None))
            info = f"{ns} schede · {np_} pagine A3" if ns else f"{pronti} di {len(args)} nell'app"
            blocchi.append(f'''<section class="riquadro spazio" id="{sigla.lower()}-{anno.lower()}">
  <h2>{sigla} · {html.escape(nome)} – {anno} anno <small>{info}</small></h2>
  <div class="corpo tabella"><table>
    <colgroup><col class="c1"><col><col class="c3"><col class="c4"></colgroup>
    <thead><tr><th>Codice</th><th>Argomento</th><th>Esercitazioni</th><th>Stato</th></tr></thead>
    <tbody>{''.join(righe)}</tbody></table></div></section>''')
    indice = " · ".join(f'<a href="#{s.lower()}-{a.lower()}">{s} {a}</a>' for s, _, anni in MATERIE for a, _ in anni)
    corpo = f"""{intestazione("ARGOMENTI", f"Il programma <span>in {c['tutti']} argomenti</span>", "Scienze e Tecnologie Applicate (II anno), Scienze della Navigazione aerea (III, IV, V anno) e Logistica (III e IV anno), con le schede PoliNav di ogni argomento.")}
<main id="contenuto">
<div class="wrap">
  <div class="riquadro spazio"><div class="corpo">
    <p class="indice"><b>Vai a:</b> {indice}</p>
    <p class="legenda">
      {legenda_stati()}<br>
      <span class="es">S</span> esercitazioni scritte previste · <span class="es">P</span> esercitazioni pratiche previste dal programma
    </p>
    <p class="piccolo">Nell'app ogni docente pubblica gli argomenti per la sua classe, man mano che li spiega: gli altri restano visibili come «in arrivo».
    Problemi completi e prove d'esame del V anno stanno in «Problemi completi e verifiche», il riepilogo di ogni anno.</p>
  </div></div>
  {''.join(blocchi)}
</div>
</main>"""
    return pagina("argomenti.html", "Argomenti PoliNav – Navigazione aerea e Logistica",
                  "I 73 argomenti PoliNav di Scienze e Tecnologie Applicate, Scienze della Navigazione aerea e Logistica, per anno, con schede ed esercitazioni.",
                  corpo, "/argomenti")


def p_rotta():
    tappe = [
        ("fatto", "0.1", "Hangar", "Struttura dei 60 argomenti, caricamento delle schede (pagina intera e riquadri), Cassetta degli attrezzi."),
        ("fatto", "0.2", "Rullaggio", "Classi per anno scolastico, docenti abilitati, imbarco con codice e conferme, pubblicazione degli argomenti per classe, esercizi guidati con l'Autopilota, segnalazioni."),
        ("fatto", "0.2.3", "Verso lo store", "Accesso con Google con scelta dell'account, eliminazione dell'account dall'app, aggiornamenti senza reinstallare."),
        ("fatto", "0.3", "Home", "Home dopo l'accesso, accesso d'istituto approvato dalla Torre, attivazione in blocco degli argomenti, sospensione degli utenti, nuova icona."),
        ("fatto", "0.4", "Accessi e classi", "Richieste di accesso alla Torre per ogni nuovo utente, accessi previsti, email e password, email da info@polinav.it, gestione e archivio delle classi, Sostituisci PDF; caricate tutte le 143 schede, STA compresa."),
        ("fatto", "0.4.x", "Aggiornamenti al volo", "Anteprime immediate, schede da salvare sul telefono (anche tutte insieme), calcolatori con «Mostra i passaggi» compreso carico e centraggio, passaggio d'anno delle classi, glossario e ricerca, esercizi guidati di Logistica."),
        ("corso", "", "Google Play e prove con le classi", "Test chiuso su Google Play attivo: dal 17 dicembre 12 tester, 14 giorni prima di chiedere la pubblicazione. Giro di prova con studenti e docenti."),
        ("poi", "", "Decollo e salita", "Missioni e consegne, quiz, calendario e promemoria; esercizi guidati estesi a tutti gli argomenti."),
        ("poi", "", "Crociera", "Simulazioni interattive: strip VFR, piano di volo, segnaletica aeroportuale."),
        ("poi", "", "Fraseologia e meteo", "Fraseologia aeronautica con audio, lettura di METAR e TAF."),
        ("corso", "", "iPhone e iPad", "In prova con TestFlight dal 28 dicembre 2026; poi la pubblicazione sull'App Store."),
        ("poi", "1.0", "Atterraggio", "Stabilità, promozione delle classi a fine anno scolastico, esercizi guidati e simulazioni per tutti gli argomenti."),
    ]
    stato = {"fatto": ("Fatto", "st-app"), "corso": ("In corso", "st-pronta"), "poi": ("Prossima tappa", "st-prep")}
    li = "".join(f'''<li class="{k}"><div class="punto"></div><div class="testo">
      <span class="etichetta {stato[k][1]}">{stato[k][0]}</span>
      <h3>{(v + " · ") if v else ""}{html.escape(n)}</h3><p>{html.escape(d)}</p></div></li>''' for k, v, n, d in tappe)
    diario = [
        ("29 dicembre 2026", "Nove nuovi video animati nell'app, dentro la scheda IV.09: moto relativo, intercetti con e senza vento, raggio d'azione e punto di non ritorno, base mobile, punto critico e ricerca in mare a quadrato crescente. Con loro nove esercizi guidati: ora sono 177."),
        ("28 dicembre 2026", "Aggiornamenti al volo 0.4.18 e 0.4.19: i video si aprono direttamente dalle schede, alla pagina giusta, e il Programma dice quali argomenti ne hanno. Alla fine di ogni video, «Prova l'esercizio» o «Torna alla scheda»."),
        ("28 dicembre 2026", "Nuova pagina «Video»: i primi quattro video animati di Navigazione del III anno, dedicati a velocità e vento. Due minuti ciascuno, con sottotitoli e un esercizio finale."),
        ("28 dicembre 2026", "Aggiornamento al volo 0.4.17: per la Torre, il pulsante «Assegna classe» accanto a ogni studente già autorizzato."),
        ("28 dicembre 2026", "Nuovi contenuti di Navigazione: al V anno la scheda V.09.02 «Procedure RNAV e RNP» (8 pagine, con Malpensa, Bergamo e Reggio Calabria) e due fogli di esercizi svolti, «Anticipo di virata su waypoint fly-by» e «Rateo di discesa e tempo sul finale RNP». Aggiornate anche V.09 e le schede sulle strip IV.12 e V.12, con la strip arancione dei veicoli sull’area di manovra."),
        ("28 dicembre 2026", "PoliNav arriva su iPhone e iPad: versione di prova approvata da Apple per TestFlight, con accesso Google, Apple o email e password."),
        ("27 dicembre 2026", "Aggiornamento al volo 0.4.16: nuovo calcolatore «Latitudini crescenti» (sfera ed ellissoide di Hayford); la lossodromia sulle lunghe distanze usa Hayford, come il formulario. Formulario rev. 1.4 con l'appendice «Tavole»: tavole XI e XII delle latitudini crescenti, passo 1′ da 0° a 80°, calcolate con le formule."),
        ("26 dicembre 2026", "Aggiornamento al volo 0.4.15: con una pagina aperta lo schermo ruota davvero girando il telefono. Preparato il codice della versione per iPhone e iPad."),
        ("21 dicembre 2026", "Aggiornamento al volo 0.4.14, dalle segnalazioni dei tester: negli esercizi guidati pedici e apici veri (GMT del TOC, φ e λ dei punti, grandezze di salita e discesa) e tastiera che non copre più il campo della risposta. Glossario: definizioni di BKN e FEW riscritte."),
        ("20 dicembre 2026", "Contenuti rinnovati: titoli nuovi per 54 argomenti di Navigazione, Logistica e STA, schede controllate e aggiornate, esercizi con dati e scenari nuovi (aeroporti del Sud, aerei reali). 133 esercizi guidati di Navigazione, anche del V anno, approvati. Formulario di navigazione nell'app (rev. 1.3), con le tavole VIII, IX e X ricalcolate."),
        ("18 dicembre 2026", "Aggiornamento al volo 0.4.11: pulsante Ruota per la pagina intera, classi condivise con un collega, segnalazioni con risposta in due momenti."),
        ("17 dicembre 2026", "Raggiunti i 12 tester del test chiuso su Google Play. Nuove schede III.00.02 «Il plotter PJ-1» e III.00.03 «Il regolo CR-3», con le foto degli strumenti. Calcolatore di carico e centraggio, 24 esercizi guidati di Logistica, «Scarica tutte» le schede di un argomento."),
        ("16 dicembre 2026", "Versione 0.4.0 su Google Play (test chiuso). Aggiornamenti al volo 0.4.1–0.4.4: anteprime immediate, schede salvate sul telefono, calcolatori, passaggio d'anno, glossario e ricerca. Online il manuale d'uso."),
        ("13 dicembre 2026", "Caricate nell'app tutte le 143 schede finite, STA del II anno compreso. Versione 0.4, parti 1 e 2. Attive le email da info@polinav.it. Nella scheda III.00 due pagine nuove sul regolo circolare (Jeppesen CR-3/CR-5)."),
        ("8 dicembre 2026", "Prima prova completa su un telefono Android: accesso con Google riuscito. Caricate le 14 schede di teoria di Navigazione III. Chiusa la versione 0.3. Online il sito polinav.it."),
        ("6 dicembre 2026", "Accesso con Google («Decolla con Google»)."),
        ("3 dicembre 2026", "Il server dell'app è online."),
        ("28 novembre 2026", "Segnalazioni di errori e suggerimenti dall'app."),
        ("25 novembre 2026", "Autopilota: 24 esercizi guidati su Forma della Terra e coordinate geografiche."),
        ("24 novembre 2026", "Versione 0.2 «Rullaggio»: classi, imbarco, pubblicazione per classe."),
        ("23 novembre 2026", "Versione 0.1 «Hangar»."),
        ("18 novembre 2026", "Definita la struttura: 60 argomenti, sezioni fisse, piano delle versioni."),
        ("17 novembre 2026", "Avvio del progetto dell'app PoliNav."),
    ]
    dd = "".join(f"<dt>{d}</dt><dd>{html.escape(t)}</dd>" for d, t in diario)
    corpo = f"""{intestazione("ROTTA", "Rotta <span>di sviluppo</span>", "Le versioni si aggiungono a piccoli passi. I contenuti (schede ed esercizi) arrivano nell'app anche senza nuove versioni.")}
<main id="contenuto">
<div class="wrap">
  <div class="griglia larga">
    {riquadro("Le tappe", f'<ol class="rotta">{li}</ol><p class="piccolo">Le tappe future indicano la direzione, non date garantite: l\'ordine può cambiare in base alle prove con le classi.</p>')}
    {riquadro("Diario di bordo", f'<dl class="diario">{dd}</dl>')}
  </div>
</div>
</main>"""
    return pagina("rotta.html", "Rotta di sviluppo dell'app PoliNav",
                  "Versioni dell'app PoliNav già completate, prossime tappe (Google Play, iOS, simulazioni) e diario di bordo del progetto.",
                  corpo, "/rotta")


def p_docenti():
    corpo = f"""{intestazione("DOCENTI E STUDENTI", "Si sale <span>a bordo</span>", "Le classi PoliNav funzionano come un equipaggio: il docente crea la classe, gli studenti salgono a bordo con il codice d'imbarco.")}
<main id="contenuto">
<div class="wrap">
  <div class="avviso"><b>Fase sperimentale.</b> Per ora l'app è in prova con un numero limitato di classi. Per partecipare scrivi a <a href="mailto:{EMAIL}">{EMAIL}</a>.</div>
  <div class="griglia">
    {riquadro("Per i docenti (Comandanti)", f'''<ol class="passi">
      <li>Scrivi a <a href="mailto:{EMAIL}">{EMAIL}</a> dal tuo indirizzo istituzionale.</li>
      <li>La Torre ti abilita come <b>Comandante</b> e può inserire la tua email tra gli <b>accessi previsti</b>: così al primo accesso entri subito.</li>
      <li>Entra nell'app con <b>Decolla con Google</b> oppure con <b>email e password</b>, usando l'indirizzo abilitato.</li>
      <li>In <b>Classi</b> crea la classe (nome, anno di corso, materie): ricevi un <b>codice d'imbarco</b> da dare agli studenti, anche alla lavagna.</li>
      <li>Autorizza le <b>richieste d'imbarco</b> che arrivano.</li>
      <li>Pubblica gli argomenti man mano che li spieghi, uno alla volta o tutti insieme.</li></ol>''')}
    {riquadro("Per gli studenti (Cadetti)", f'''<ol class="passi">
      <li>Installa l'app: durante la prova si installa su invito, poi basterà Google Play.</li>
      <li>Entra con <b>Decolla con Google</b>, con l'account che ti indica il docente (di solito quello della scuola), oppure con <b>email e password</b>: ti arriva un codice di conferma via email.</li>
      <li>Al primo accesso la tua richiesta va alla Torre: attendi l'autorizzazione.</li>
      <li>In <b>Classi</b> tocca <b>Chiedi l'imbarco</b> e scrivi il codice della classe.</li>
      <li>Quando il docente ti autorizza, in <b>Programma</b> trovi gli argomenti pubblicati per la tua classe.</li>
      <li>Hai trovato un errore? Tocca <b>Segnala</b> sulla scheda o sull'esercizio.</li></ol>''')}
  </div>
  {riquadro("Installa l'app", blocco_installa(), "spazio")}
</div>
</main>"""
    return pagina("docenti.html", "PoliNav per docenti e studenti – classi e codice d'imbarco",
                  "Come usare PoliNav in classe: abilitazione dei docenti, creazione delle classi, codice d'imbarco per gli studenti.",
                  corpo, "/docenti")


def p_domande():
    qa = [
        ("Che cos'è PoliNav?", "Un'app didattica per lo studio della navigazione aerea e della logistica negli istituti aeronautici: schede di teoria, esercizi guidati e classi gestite dai docenti. Le schede nascono dalle infografiche PoliNav – Flight Training Notes."),
        ("Quanto costa?", "Niente. L'app è gratuita perché è in fase sperimentale, e non contiene pubblicità."),
        ("Chi può usarla?", f"Durante la prova, le classi e i docenti che partecipano alla sperimentazione: ogni nuovo account viene autorizzato dalla Torre. Se sei un docente e vuoi provarla con le tue classi, scrivi a <a href=\"mailto:{EMAIL}\">{EMAIL}</a>."),
        ("Su quali telefoni funziona?", "Su Android e, in prova con TestFlight, su iPhone e iPad con iOS o iPadOS 16.4 o successivo."),
        ("Quando sarà su Google Play?", "Su Google Play c'è già, ma in test chiuso: la installa chi è nell'elenco dei tester. Appena l'app sarà disponibile per tutti, il link e il QR per installarla compariranno su questo sito."),
        ("Come si entra?", "Con il proprio account Google, toccando «Decolla con Google» (l'app chiede ogni volta quale account usare), oppure, per chi non ha un account Google, con «Entra con email e password» (su iPhone e iPad anche con «Accedi con Apple»): un codice di conferma arriva via email e la password dimenticata si può recuperare."),
        ("Riceverò email da PoliNav?", f"Solo da <a href=\"mailto:{EMAIL}\">{EMAIL}</a> e solo quando servono: il codice di conferma per chi entra con email e password e il recupero della password dimenticata."),
        ("Che cos'è l'Autopilota?", "È la guida degli esercizi: verifica la risposta, riconosce gli errori più comuni, offre fino a tre indizi e, dopo alcuni tentativi, mostra la soluzione passo passo. Non usa intelligenza artificiale: gli indizi sono scritti e approvati dal docente."),
        ("Ho trovato un errore in una scheda. Cosa faccio?", f"Tocca <b>Segnala</b> sulla scheda o sull'esercizio. In alternativa scrivi a <a href=\"mailto:{EMAIL}\">{EMAIL}</a>."),
        ("In che lingua è l'app?", "L'interfaccia è in italiano o in inglese, a scelta nel Profilo. Schede ed esercizi sono in italiano."),
        ("Quali dati raccoglie l'app?", "Lo spiega l'<a href=\"/privacy\">informativa privacy</a>. Le regole d'uso sono nelle <a href=\"/termini\">condizioni d'uso</a>."),
        ("Come elimino il mio account?", "Dall'app: Profilo → Elimina account. Oppure segui le istruzioni della pagina <a href=\"/elimina-account\">Elimina account</a>."),
        ("Questo sito usa cookie?", "No. Il sito non usa cookie né strumenti di tracciamento e non raccoglie dati."),
    ]
    items = "".join(f'<details><summary>{html.escape(q)}</summary><p>{a}</p></details>' for q, a in qa)
    corpo = f"""{intestazione("DOMANDE", "Domande <span>frequenti</span>", "Le risposte veloci. Per tutto il resto: " + EMAIL)}
<main id="contenuto">
<div class="wrap stretto">
  <div class="faq">{items}</div>
</div>
</main>"""
    return pagina("domande.html", "Domande frequenti su PoliNav",
                  "Costi, dispositivi supportati, accesso, Autopilota, segnalazioni, privacy ed eliminazione dell'account nell'app PoliNav.",
                  corpo, "/domande")


# ---------------------------------------------------------------- manuale d'uso (dal 16/12/2026)
# Schermate catturate dall'app con dati di esempio inventati: polinav-app/tools/e2e/cattura_manuale.py
def fig(nome, didascalia):
    return (f'<figure class="schermata"><img src="/img/manuale/{nome}.jpg" alt="{html.escape(didascalia)}" '
            f'width="300" height="650" loading="lazy"><figcaption>{didascalia}</figcaption></figure>')


def passo(titolo, figure, testo, ancora=""):
    figs = "".join(fig(n, d) for n, d in figure)
    return (f'<section class="passo"{f" id={chr(34)}{ancora}{chr(34)}" if ancora else ""}><div class="testo"><h3>{titolo}</h3>{testo}</div>'
            f'<div class="figure">{figs}</div></section>')


def p_manuale():
    indice = [("primi-passi", "Primi passi"), ("cadetto", "Per i Cadetti (studenti)"), ("comandante", "Per i Comandanti (docenti)"),
              ("torre", "Per la Torre (amministrazione)"), ("consigli", "Consigli e problemi frequenti")]
    voci = "".join(f'<a href="#{a}">{t}</a>' for a, t in indice)
    primi = (
        passo("1. Installare l'app", [], f"""<p>Su <b>Android</b> PoliNav è in <b>test chiuso</b> su Google Play: per installarla bisogna essere nell'elenco dei tester. Su <b>iPhone e iPad</b> è in prova con TestFlight (iOS o iPadOS 16.4 o successivo): serve il link d'invito del docente.</p>
        <ol><li>Chiedi al tuo docente (o scrivi a <a href="mailto:{EMAIL}">{EMAIL}</a>) di essere aggiunto ai tester, indicando l'account Google del telefono.</li>
        <li>Apri dal telefono il link d'invito che ricevi e tocca <b>Diventa un tester</b>.</li>
        <li>Installa PoliNav dal Play Store, con lo stesso account Google.</li></ol>
        <p class="piccolo">Se il Play Store dice «Elemento non trovato», di solito il telefono usa un account Google diverso da quello comunicato: controlla l'immagine del profilo in alto a destra nel Play Store.</p>"""),
        passo("2. Entrare", [("01-accesso", "La schermata di accesso"), ("01b-accesso-email", "Email e password")], """<ul>
        <li><b>Decolla con Google</b>: con l'account Google del telefono (anche quello d'istituto);</li>
        <li><b>Entra con email e password</b>: per chi non ha un account Google. Con <b>Nuovo account</b> si sceglie la password e arriva un codice di conferma via email; con <b>Password dimenticata?</b> se ne imposta una nuova con un codice.</li>
        <li><b>Accedi con Apple</b>: solo su iPhone e iPad.</li></ul>
        <p><b>Studenti</b>: chi ha un account Google della scuola entri con quello, anche su iPhone e iPad. Se si entra con Apple e si nasconde l'email, la Torre non può riconoscere l'istituto.</p>
        <p>Al primo accesso la richiesta arriva alla <b>Torre</b>, che la autorizza: appena autorizzato ricevi una notifica.</p>"""),
        passo("3. Salire a bordo della classe", [("15-imbarco", "Imbarco con il codice della classe")], """<p>Lo studente inserisce il <b>codice d'imbarco</b> di 6 lettere che gli dà il docente (Classi → codice). La richiesta va al Comandante della classe e, se serve, alla Torre per la conferma finale. Poi si vedono gli argomenti che il docente pubblica.</p>
        <p>Nella stessa schermata si vede lo stato delle richieste («In attesa del docente», «In attesa della Torre») e con <b>Ricontrolla</b> si aggiorna senza uscire.</p>
        <p>Il docente, invece, entra come <b>Comandante</b>: lo abilita la Torre indicando la sua email.</p>"""),
        passo("4. I piani", [], """<ul>
        <li><b>Base</b>: gli argomenti liberi, gli strumenti della Cassetta e le funzioni dell'app;</li>
        <li><b>Scuola</b>: per i docenti e per gli studenti dell'istituto, gratuito, dopo l'approvazione della Torre; vale fino all'estate dell'anno del diploma;</li>
        <li><b>Completo</b>: tutti gli argomenti, quando la classe ha la licenza completa.</li></ul>
        <p>Il piano in uso e la sua scadenza si leggono nel <b>Profilo</b>. Un argomento del piano Completo, per chi non ce l'ha, compare con il lucchetto.</p>"""),
    )
    cadetto = (
        passo("Home", [("02-home-cadetto", "Home del Cadetto")], """<ul>
        <li><b>Cerca</b>: argomenti, schede (anche nel testo delle pagine), sigle e calcolatori;</li>
        <li><b>Riprendi da dove eri</b>: l'ultima scheda o l'ultimo esercizio aperto;</li>
        <li>le scorciatoie verso Programma, Classi, Cassetta e Profilo, e gli <b>avvisi</b>.</li></ul>
        <p>Dopo ogni aggiornamento compare una volta il foglio <b>Novità della versione</b>.</p>"""),
        passo("Programma e argomenti", [("03-programma", "Il Programma per materia e anno"), ("04-argomento", "Un argomento: teoria ed esercitazioni")], """<p>Il <b>Programma</b> elenca gli argomenti per materia e anno. Quelli ancora «in arrivo» non sono stati pubblicati dal docente per la tua classe.</p>
        <p>Dentro ogni argomento: <b>Teoria</b> (le schede PoliNav), <b>Esercitazioni scritte</b> (fogli ed esercizi guidati) ed <b>Esercitazioni pratiche</b>.</p>
        <p>In cima all'argomento, <b>Scarica tutte</b> salva sul telefono tutte le sue schede in una volta, per studiarle senza rete: l'app dice quante sono già salvate e quanto spazio occupano. Meglio farlo con il Wi-Fi.</p>"""),
        passo("Leggere una scheda", [("05-scheda-riquadri", "Riquadri da scorrere"), ("06-scheda-pagina", "Pagina intera"), ("07-scheda-zoom", "Ingrandimento")], """<ul>
        <li><b>Riquadri</b>: la scheda A3 divisa nei suoi pannelli, da scorrere uno alla volta: la lettura più comoda sul telefono;</li>
        <li><b>Pagina intera</b>: tocca una pagina per ingrandirla; con due dita si fa lo zoom, con un doppio tocco si ingrandisce; gira il telefono e lo schermo ruota da solo; il pulsante <b>Ruota</b> la tiene ferma in orizzontale o in verticale;</li>
        <li>la scheda compare subito con un'anteprima che diventa nitida in un attimo;</li>
        <li><b>Salva per leggerla senza rete</b>: la scheda resta sul telefono e si apre anche in volo o senza campo (Home → Schede salvate); in ogni argomento <b>Scarica tutte</b> salva insieme tutte le sue schede. Le copie si aggiornano quando la scheda cambia e si cancellano se per 14 giorni l'app non si collega;</li>
        </ul>"""),
        passo("Segnalare un errore", [("17-segnala", "Segnalare un errore o un suggerimento")], """<p>Su ogni scheda e su ogni esercizio guidato c'è <b>Segnala</b>: scegli Errore, Suggerimento o Altro, descrivi in poche parole e invia. La segnalazione arriva alla Torre con il riferimento preciso; ricevi una notifica quando viene presa in carico e quando è risolta. Le tue segnalazioni sono in Profilo → Le mie segnalazioni.</p>"""),
        passo("Esercizi guidati con l'Autopilota", [("08-esercizi-guidati", "Le serie di esercizi guidati"), ("08b-esercizio", "Un esercizio con più risultati")], """<p>Ogni serie propone esercizi da risolvere passo passo: l'app verifica la risposta, riconosce gli errori più comuni, offre gli <b>indizi</b> uno alla volta e, dopo alcuni tentativi, la <b>soluzione</b> completa. Gli indizi sono scritti dal docente: nessuna intelligenza artificiale.</p>
        <p>Negli esercizi più lunghi si inseriscono più risultati (per esempio rotta, distanza e tempo di volo), ognuno con la sua tolleranza. Ci sono esercizi guidati di Navigazione per il III, IV e V anno e di Logistica (scorte, costi, Incoterms, peso tassabile).</p>
        <ol><li>leggi il testo e scrivi i risultati (decimali con la virgola, orari come 14:33:18, durate come 1h05m44s);</li>
        <li>tocca <b>Verifica</b>: ogni campo diventa verde se è giusto, altrimenti compare un consiglio mirato;</li>
        <li><b>Chiedi un indizio</b> quando sei bloccato: fino a tre, uno alla volta;</li>
        <li>dopo alcuni tentativi, o dopo tutti gli indizi, si apre la <b>soluzione passo passo</b>.</li></ol>
        <p>Nessun voto: gli esercizi servono ad allenarsi.</p>"""),
        passo("Cassetta: formulario, glossario e calcolatori", [("09-cassetta", "La Cassetta degli attrezzi"), ("10-glossario", "Glossario delle sigle"), ("11-calcolatori", "I calcolatori")], """<ul>
        <li><b>Formulario di navigazione</b>: le formule del corso, una sezione per argomento con la notazione usata in classe; si cerca, si filtra per anno, si ingrandisce e porta al calcolatore giusto. È in costruzione e si aggiorna da solo;</li>
        <li><b>Glossario delle sigle</b>: QNH, TAS, VOR, METAR e molte altre, con la forma inglese e il significato;</li>
        <li><b>Calcolatori</b>: differenza di coordinate, lossodromia (piccole e lunghe distanze, sfera ed ellissoide di Hayford, con e senza vento), <b>latitudini crescenti</b> (φ → φc sulla sfera e sull'ellissoide di Hayford, con la differenza: gli stessi numeri delle tavole XI e XII del formulario), ortodromia con vertice e waypoint, vento, salita e discesa, velocità e atmosfera, altimetria e livelli, orari, carburante e PNR, <b>carico e centraggio</b> (con il diagramma dell'inviluppo), conversioni;</li>
        <li>alfabeto ICAO, conversioni rapide e formulari.</li></ul>
        <p>Angoli sempre in gradi, primi e secondi; distanze in NM, quote in ft. Durante una verifica il Comandante può spegnere i calcolatori alla classe.</p>"""),
        passo("Un calcolatore da vicino", [("12-calcolatore-vento", "Il vento con «Mostra i passaggi»")], """<p>I risultati compaiono mentre scrivi i dati. <b>Mostra i passaggi</b> riporta le formule nello stesso ordine degli esercizi, con i numeri: serve a capire e a controllare lo svolgimento, non solo il risultato.</p>"""),
        passo("Carico e centraggio", [("12b-centraggio", "Foglio di carico e inviluppo")], """<p>Il calcolatore usa il Cessna 172S della scheda III.05: si inseriscono le masse sui sedili e nei bagagliai e i litri di carburante (imbarcato e consumato). L'app dà massa e baricentro al decollo e all'atterraggio, il foglio di carico con i momenti e il <b>diagramma dell'inviluppo</b> con i punti D e A. Se qualcosa supera i limiti (MTOM, baricentro, bagagliai, serbatoi) compare un avviso.</p>"""),
        passo("Schede salvate e notifiche", [], """<ul>
        <li><b>Home → Schede salvate</b>: l'elenco delle schede sul telefono, con lo spazio occupato; da lì si aprono senza rete e si tolgono una alla volta o tutte;</li>
        <li>le copie si aggiornano quando il docente cambia la scheda e si cancellano se per 14 giorni l'app non si collega, oppure se la scheda non è più disponibile per te;</li>
        <li><b>notifiche</b> sul telefono: accesso autorizzato, segnalazioni prese in carico e risolte (per i docenti anche i passaggi d'anno). Si attivano da Profilo → Notifiche.</li></ul>"""),
        passo("Cerca e Profilo", [("13-cerca", "La ricerca"), ("14-profilo", "Il Profilo")], """<p><b>Cerca</b> trova sigle, calcolatori, argomenti e schede; dalle pagine trovate si apre la scheda proprio lì.</p>
        <p>Nel <b>Profilo</b>: piano, lingua dell'interfaccia (italiano o inglese), notifiche, suggerimenti per l'app, le mie segnalazioni, informativa privacy, uscita ed eliminazione dell'account.</p>"""),
    )
    comandante = (
        passo("Le classi", [("20-classi", "Le classi del docente")], """<p>In <b>Classi</b> il Comandante crea le sue classi (nome, anno, materie) e ne vede gli imbarchi da autorizzare. Le classi dell'anno scolastico in corso sono in primo piano; quelle passate sono nell'Archivio. Una classe si può <b>condividere</b> con un collega (ITP, sostegno…), che gestisce imbarchi, pubblicazioni e calcolatori.</p>"""),
        passo("La scheda della classe", [("21-classe", "Codice d'imbarco"), ("22-classe-calcolatori", "Calcolatori e richieste d'imbarco")], """<ul>
        <li><b>Codice d'imbarco</b> da dare agli studenti (si può rigenerare);</li>
        <li><b>Calcolatori dei Cadetti</b>: spegnili durante una verifica per 1 ora, 2 ore o finché non li riaccendi;</li>
        <li><b>Richieste d'imbarco</b> da autorizzare o respingere, ed <b>Equipaggio</b>.</li></ul>"""),
        passo("Esercizi da approvare", [("26-esercizi-proposta", "Serie con esercizi da approvare")], """<p>Il Comandante vede anche gli esercizi guidati non ancora approvati, con l'etichetta <b>Da approvare</b>: può provarli come uno studente e segnalare errori prima che diventino visibili alle classi.</p>"""),
        passo("Pubblicare gli argomenti", [("23-classe-argomenti", "Argomenti pubblicati")], """<p>Gli studenti vedono solo gli argomenti che il docente attiva, al ritmo delle sue lezioni. <b>Attiva tutti</b> e <b>Disattiva tutti</b> agiscono su un'intera materia.</p>"""),
        passo("Gestione e passaggio d'anno", [("24-classe-gestione", "Gestione della classe"), ("25-passaggio", "Passaggio all'anno successivo")], """<ul>
        <li><b>Passaggio d'anno</b>: crea la classe dell'anno successivo (es. 3B → 4B) con i Cadetti scelti, già a bordo. Il Comandante invia la richiesta e la Torre la approva; arriva una notifica a entrambi;</li>
        <li>le materie che non proseguono non passano: <b>Logistica non c'è al V anno</b> e i suoi argomenti non restano consultabili; gli argomenti delle materie che proseguono restano;</li>
        <li><b>Modifica</b> nome, anno e materie; <b>Archivia</b> (si può ripristinare) o <b>Elimina</b> la classe: gli studenti restano iscritti all'app.</li></ul>"""),
    )
    torre = (
        passo("Home della Torre", [("30-home-torre", "Avvisi della Torre")], """<p>Gli <b>avvisi</b> portano direttamente alle richieste di accesso, agli imbarchi da confermare, ai passaggi d'anno da approvare e alle segnalazioni da leggere. Per ognuno arriva anche una notifica sul telefono.</p>"""),
        passo("Accessi e segnalazioni", [("31-accessi", "Richieste di accesso"), ("32-segnalazioni", "Segnalazioni ricevute")], """<p><b>Accessi</b>: richieste in attesa, accessi autorizzati, previsti (si può autorizzare in anticipo un'email), sospesi e rifiutati. Sospendendo un docente si sospendono anche i suoi studenti.</p>
        <p>Negli autorizzati, <b>Assegna classe</b> (o <b>Cambia classe</b>) inserisce uno studente in una classe o lo sposta, senza codice d'imbarco. Chi non ne ha ancora una ha l'etichetta «Senza classe».</p>
        <p><b>Segnalazioni</b>: errori e suggerimenti con la scheda o l'esercizio di riferimento; la risposta arriva in due momenti, «presa in carico» e «risolta», ognuno con il suo messaggio e una notifica a chi ha segnalato.</p>"""),
        passo("Passaggi d'anno e schede", [("33-passaggi", "Approvare un passaggio d'anno"), ("34-strumenti-torre", "Strumenti della Torre su una scheda")], """<p><b>Passaggi d'anno</b>: approva o no le richieste dei Comandanti, con una nota facoltativa.</p>
        <p>Su ogni scheda, gli <b>Strumenti Torre</b>: riquadri automatici o a griglia, titolo, argomenti collegati, <b>Sostituisci PDF</b> (la scheda resta la stessa, con le sue segnalazioni) ed eliminazione.</p>"""),
    )
    consigli = """<div class="faq">
      <details><summary>Non ricevo le notifiche</summary><p>Profilo → Notifiche deve essere «Attive»; se il telefono le ha bloccate, il pulsante apre le impostazioni del telefono.</p></details>
      <details><summary>Non vedo un argomento</summary><p>Il docente non l'ha ancora pubblicato per la tua classe, oppure non sei ancora a bordo: controlla in Classi lo stato della richiesta d'imbarco.</p></details>
      <details><summary>I calcolatori sono spenti</summary><p>Il Comandante li ha spenti per una verifica: si riaccendono da soli all'ora indicata oppure quando li riaccende lui.</p></details>
      <details><summary>Una scheda salvata sul telefono è sparita</summary><p>Le copie si cancellano quando esci dall'account, quando la scheda non è più disponibile per la tua classe e se per 14 giorni l'app non riesce a collegarsi: basta riscaricarle con la rete.</p></details>
      <details><summary>Ho cambiato telefono</summary><p>Installa PoliNav e rientra con lo stesso account (Google o email e password): ritrovi classi e piano. Le schede salvate vanno riscaricate.</p></details>
      <details><summary>Non ho un account Google</summary><p>Usa «Entra con email e password» → Nuovo account: arriva un codice di conferma via email.</p></details>
      <details><summary>All'avvio non c'è rete</summary><p>L'app resta aperta con il tuo account: le schede salvate si leggono lo stesso. Il resto si aggiorna appena torna la rete.</p></details>
      <details><summary>L'app non si aggiorna</summary><p>Molti aggiornamenti arrivano da soli all'apertura dell'app; quelli più grandi passano dal Play Store (Gestisci app e dispositivo → Aggiornamenti disponibili).</p></details>
    </div>"""
    corpo = f"""{intestazione("MANUALE", "Manuale <span>d'uso</span>", "Le funzioni principali dell'app, aggiornate alla versione " + VERSIONE + ". Le schermate usano nomi e dati di esempio.")}
<main id="contenuto">
<div class="wrap manuale">
  <nav class="indice" aria-label="Indice del manuale">{voci}</nav>
  <h2 class="capitolo" id="primi-passi">Primi passi</h2>{"".join(primi)}
  <h2 class="capitolo" id="cadetto">Per i Cadetti (studenti)</h2>{"".join(cadetto)}
  <h2 class="capitolo" id="comandante">Per i Comandanti (docenti)</h2>{"".join(comandante)}
  <h2 class="capitolo" id="torre">Per la Torre (amministrazione)</h2>{"".join(torre)}
  <h2 class="capitolo" id="consigli">Consigli e problemi frequenti</h2>{consigli}
  <p class="piccolo">Non trovi una risposta? Scrivi a <a href="mailto:{EMAIL}">{EMAIL}</a> oppure usa Profilo → Suggerimenti per l'app.</p>
</div>
</main>"""
    return pagina("manuale.html", "Manuale d'uso dell'app PoliNav",
                  "Come si usa l'app PoliNav: accesso, piani, schede e schede salvate, esercizi guidati, calcolatori e carico e centraggio, glossario, ricerca, classi, passaggio d'anno, accessi e segnalazioni.",
                  corpo, "/manuale")


def p_note_legali():
    corpo = f"""{intestazione("NOTE LEGALI", "Avvertenze e <span>diritti</span>", "Che cosa è PoliNav, come si possono usare i suoi contenuti e come chiedere un'autorizzazione.")}
<main id="contenuto">
<div class="wrap stretto documento">
  <h2>Uno strumento di studio</h2>
  <p>PoliNav (app e sito) è uno strumento didattico per le classi dell'indirizzo aeronautico. Schede, esercizi guidati, tavole, formulario e calcolatori servono a studiare e a esercitarsi: <b>non vanno usati per pianificare o condurre un volo reale</b>. Per il volo fanno fede soltanto le pubblicazioni ufficiali (AIP, NOTAM, normativa in vigore), i manuali di volo degli aeromobili e gli strumenti approvati.</p>
  <p>Correggiamo gli errori appena ci vengono segnalati, ma i contenuti sono offerti senza garanzia di completezza o di assenza di errori.</p>

  <h2>Contenuti originali</h2>
  <p>Schede, video, esercizi e loro svolgimenti, tavole, formulario, grafica, testi, schermate e codice di PoliNav sono opera originale di Bruno Polifroni, © 2026, salvo dove indicato diversamente. Abbiamo scritto, disegnato e calcolato da noi ogni contenuto, rifacendo da zero dati, tracce, tavole e figure, proprio per rispettare il lavoro di autori ed editori.</p>
  <p><b>Chiediamo a tutti lo stesso rispetto.</b> Non è consentito copiare, riprodurre, pubblicare, distribuire o modificare i contenuti di PoliNav, anche in parte e anche gratuitamente, senza autorizzazione scritta. Resta libero:</p>
  <ul>
    <li>l'uso personale di studio, nell'app e sul sito;</li>
    <li>l'uso in classe da parte dei docenti abilitati in PoliNav, con i propri studenti;</li>
    <li>la citazione di brevi parti con l'indicazione della fonte «PoliNav – polinav.it», nei limiti previsti dalla legge sul diritto d'autore.</li>
  </ul>
  <p>Per ogni altro uso, per esempio pubblicare una scheda o una tavola su un altro sito, in un libro o in un corso, scrivi a <a href="mailto:{EMAIL}">{EMAIL}</a>: valutiamo volentieri ogni richiesta.</p>

  <h2>Contenuti di terzi</h2>
  <p>Le tracce ministeriali degli esami di Stato sono atti ufficiali; i loro svolgimenti in PoliNav sono originali. I marchi citati (per esempio nomi di strumenti o di aeromobili) appartengono ai rispettivi titolari e sono usati solo per identificarli.</p>
  <p>Se ritieni che un contenuto di PoliNav violi un tuo diritto, scrivi a <a href="mailto:{EMAIL}">{EMAIL}</a> indicando di quale contenuto si tratta: lo verifichiamo subito e, se serve, lo correggiamo o lo togliamo.</p>

  <p class="piccolo">Per l'uso dell'app valgono anche le <a href="/termini">Condizioni d'uso</a> e l'<a href="/privacy">Informativa sulla privacy</a>.</p>
</div>
</main>"""
    return pagina("note-legali.html", "PoliNav – Note legali", "Avvertenze sull'uso didattico di PoliNav e diritti sui contenuti originali.", corpo, "/note-legali")


NUM_LETTERE = {1: "Un", 2: "Due", 3: "Tre", 4: "Quattro", 5: "Cinque", 6: "Sei", 7: "Sette", 8: "Otto", 9: "Nove", 10: "Dieci"}


def p_video():
    n = sum(v[6] for _, g in VIDEO for v in g)
    gruppi = ""
    for titolo, g in VIDEO:
        carte = "".join(f'''<article class="video" id="{f}">
      <video controls controlslist="nodownload" preload="none" playsinline width="1280" height="720" poster="/video/{f}.jpg" aria-label="{html.escape(t)}">
        <source src="/video/{f}.mp4" type="video/mp4">
        <track kind="subtitles" src="/video/{f}.vtt" srclang="it" label="Italiano">
        Il tuo browser non mostra i video.
      </video>
      <div class="testo"><h3>{html.escape(t)}</h3><p>{html.escape(d)}</p>
      <p class="piccolo">{f"{dur} · " if dur else ""}Nell'app: <a href="/app">scheda NAV.{sch}</a> ed esercizi guidati</p></div></article>''' for sch, num, t, dur, f, d, pub in g if pub)
        if carte:
            gruppi += f'<h2 class="gruppo-video">{html.escape(titolo)}</h2><div class="griglia video-griglia">{carte}</div>'
    corpo = f"""{intestazione("I VIDEO DI POLINAV", "Un'idea sola, <span>due minuti</span>", f"{NUM_LETTERE.get(n, n)} brevi video animati di Scienze della Navigazione, III anno. Accompagnano le schede: ogni video finisce con un esercizio da provare.")}
<main id="contenuto"><div class="wrap">
  {gruppi}
  <section class="nellapp">
    <div><h2>Il resto è nell'app</h2>
    <p>Questi video sono un assaggio. Nell'<b>app PoliNav</b> trovi le schede a cui si riferiscono, gli esercizi guidati con l'Autopilota per provare subito e i calcolatori. Lì, dentro le schede, ci sono già altri {sum(not v[6] for _, g in VIDEO for v in g)} video per chi ha accesso: tempo, atmosfera e quote per il III anno; radar, intercetti, raggio d'azione, punto critico e ricerche in mare per il IV.</p></div>
    <div class="azioni"><a class="pulsante arancio" href="/app">Scopri l'app</a><a class="pulsante chiaro" href="/docenti">Per docenti e classi</a></div>
  </section>
  <p class="piccolo spazio">I video partono solo quando premi il pulsante e stanno su questo sito: niente cookie, niente tracciamento. Testi controllati e approvati da Bruno Polifroni; la voce e il ritratto sono i suoi, riprodotti con strumenti di intelligenza artificiale. Sono materiale didattico: non usarli per la navigazione. Jeppesen e CR-3 sono marchi di Jeppesen; PoliNav non è affiliato a Jeppesen.</p>
</div></main>"""
    return pagina("video.html", "PoliNav – I video", "Brevi video animati di Scienze della Navigazione aerea. Due minuti, un'idea sola, un esercizio finale.", corpo, "/video")


def p_404():
    corpo = f"""{intestazione("ERRORE 404", "Fuori <span>rotta</span>", "La pagina che cerchi non esiste o è stata spostata.")}
<main id="contenuto"><div class="wrap stretto"><div class="collegamenti">
  <a class="pulsante" href="/">Torna alla Home</a><a class="pulsante" href="/argomenti">Argomenti</a><a class="pulsante" href="/domande">Domande</a></div></div></main>"""
    return pagina("404.html", "PoliNav – Pagina non trovata", "Pagina non trovata.", corpo, "/404")


def scrivi(nome, testo):
    with open(os.path.join(OUT, nome), "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)


if __name__ == "__main__":
    scrivi("index.html", p_home())
    scrivi("app.html", p_app())
    scrivi("argomenti.html", p_argomenti())
    scrivi("video.html", p_video())
    scrivi("rotta.html", p_rotta())
    scrivi("docenti.html", p_docenti())
    scrivi("domande.html", p_domande())
    scrivi("manuale.html", p_manuale())
    scrivi("note-legali.html", p_note_legali())
    scrivi("404.html", p_404())
    urls = ["/", "/app", "/argomenti", "/video", "/rotta", "/docenti", "/manuale", "/domande", "/privacy", "/termini", "/elimina-account", "/note-legali"]
    scrivi("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "".join(f"  <url><loc>https://polinav.it{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    scrivi("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: https://polinav.it/sitemap.xml\n")
    print("ok", conteggi())
