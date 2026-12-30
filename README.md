# Sito polinav.it

Sito statico pubblicato con GitHub Pages (ramo `main`, cartella principale, dominio `polinav.it`).
Il codice dell'app è in un repository separato e privato.

## Pagine
| Indirizzo | File | Contenuto |
|---|---|---|
| `/` | `index.html` | Home: presentazione, numeri, installazione (Google Play / iOS), materie, contatti |
| `/app` | `app.html` | Versione attuale, schema dei menu, ruoli, struttura degli argomenti, Autopilota |
| `/argomenti` | `argomenti.html` | I 73 argomenti STA/NAV/LOG con lo stato delle schede |
| `/video` | `video.html` | I video pubblici: file leggeri in `video/` (mp4, copertina jpg, sottotitoli vtt) |
| `/rotta` | `rotta.html` | Versioni fatte, prossime tappe, diario di bordo |
| `/docenti` | `docenti.html` | Come funzionano classi e codice d'imbarco |
| `/manuale`, `/manuale-polinav.pdf` | `manuale.html`, `manuale-polinav.pdf` | Manuale d'uso: la pagina e il PDF nascono insieme dallo stesso testo |
| `/pc` | `pc.html` | L'indirizzo da dare per usare PoliNav dal computer: dal PC porta subito al server dell'app (`WEB_URL`), dal telefono spiega l'app |
| `/domande` | `domande.html` | Domande frequenti |
| `/privacy`, `/termini`, `/elimina-account` | pagine di rimando | rimandano ai testi ufficiali sul server dell'app (non generate) |

Ogni pagina ha la sua copia inglese in `en/` (`/en/`, `/en/app`, …, con il pulsante IT | EN in alto); il manuale inglese in PDF è
`/polinav-manual.pdf`. Privacy, condizioni d'uso ed eliminazione dell'account restano solo in italiano.

## Come si aggiornano
Le pagine principali, il manuale in PDF, `404.html`, `sitemap.xml` e `robots.txt` sono generate da
`strumenti/genera_sito.py` (Python 3). Si modificano i dati in cima al file e si rilancia:

    python3 strumenti/genera_sito.py .

- **Google Play**: quando l'app è pubblicata, impostare `PLAY_URL` e rilanciare: compaiono il pulsante e il QR (`img/qr-google-play.svg`, serve `pip install segno`).
- **Versione, data e numeri**: `VERSIONE`, `AGGIORNATO`, `NUMERI` (schede, pagine, esercizi).
- **Argomenti**: elenco `MATERIE` (titoli come in `backend/data/programma.json` dell'app; stati `app`, `app+`, `pronta`, `parte`, `prep`) e `PAGINE` (schede e pagine A3 per anno).

- **Video**: elenco `VIDEO` (l'ultima voce `True` lo rende visibile). I file si preparano con
  `python3 strumenti/prepara_video.py CARTELLA_MONTAGGI .` (serve ffmpeg). Il repository è pubblico: qui vanno **solo** i video
  da assaggio; gli altri stanno nell'archivio dell'app.

- **Manuale**: tutto il testo sta in `strumenti/manuale.py` (capitoli, problemi frequenti, tabella delle funzioni, `VERSIONE_APP`).
  `genera_sito.py` rifà insieme la pagina e il PDF: non si può pubblicare l'una senza l'altro. Serve
  `pip install playwright pypdf` con Chromium. Le schermate (`img/manuale`) si rifanno con `tools/e2e/cattura_manuale.py`
  del repository dell'app, sempre con nomi e dati inventati.

- **Inglese**: il testo si scrive solo in italiano; le traduzioni stanno in `strumenti/inglese.py` (dizionario `FRASI`).
  Se una frase è nuova o cambiata, `genera_sito.py` si ferma e stampa quelle da tradurre; date e numeri si aggiornano da soli.
  Le schermate del manuale inglese sono in `img/manual-en` (`LINGUA=en` davanti a `cattura_manuale.py`, più `cattura_accesso_pc.py`).

Il sito non usa cookie, servizi esterni né moduli: solo pagine statiche, nei limiti di GitHub Pages
(sito ≤ 1 GB, file ≤ 100 MB, niente dati riservati: il repository è pubblico).

Caratteri: Barlow Condensed (SIL Open Font License, vedi fonts/OFL.txt); nel PDF anche Open Sans (stessa licenza, vedi strumenti/fonts).
