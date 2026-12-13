# Sito polinav.it

Sito statico pubblicato con GitHub Pages (ramo `main`, cartella principale, dominio `polinav.it`).
Il codice dell'app è in un repository separato e privato.

## Pagine
| Indirizzo | File | Contenuto |
|---|---|---|
| `/` | `index.html` | Home: presentazione, numeri, installazione (Google Play / iOS), materie, contatti |
| `/app` | `app.html` | Versione attuale, schema dei menu, ruoli, struttura degli argomenti, Autopilota |
| `/argomenti` | `argomenti.html` | I 73 argomenti STA/NAV/LOG con lo stato delle schede |
| `/rotta` | `rotta.html` | Versioni fatte, prossime tappe, diario di bordo |
| `/docenti` | `docenti.html` | Come funzionano classi e codice d'imbarco |
| `/domande` | `domande.html` | Domande frequenti |
| `/privacy`, `/termini`, `/elimina-account` | pagine di rimando | rimandano ai testi ufficiali sul server dell'app (non generate) |

## Come si aggiornano
Le sei pagine principali, `404.html`, `sitemap.xml` e `robots.txt` sono generate da
`strumenti/genera_sito.py` (Python 3). Si modificano i dati in cima al file e si rilancia:

    python3 strumenti/genera_sito.py .

- **Google Play**: quando l'app è pubblicata, impostare `PLAY_URL` e rilanciare: compaiono il pulsante e il QR (`img/qr-google-play.svg`, serve `pip install segno`).
- **Versione, data e numeri**: `VERSIONE`, `AGGIORNATO`, `NUMERI` (schede, pagine, esercizi).
- **Argomenti**: elenco `MATERIE` (titoli come in `backend/data/programma.json` dell'app; stati `app`, `app+`, `pronta`, `parte`, `prep`) e `PAGINE` (schede e pagine A3 per anno).

Il sito non usa cookie, servizi esterni né moduli: solo pagine statiche, nei limiti di GitHub Pages
(sito ≤ 1 GB, file ≤ 100 MB, niente dati riservati: il repository è pubblico).

Caratteri: Barlow Condensed (SIL Open Font License, vedi fonts/OFL.txt).
