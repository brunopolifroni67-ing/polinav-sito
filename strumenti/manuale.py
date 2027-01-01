# -*- coding: utf-8 -*-
"""Contenuto del manuale d'uso dell'app PoliNav e sua versione PDF.

Un solo testo per due uscite: la pagina /manuale (genera_sito.py) e /manuale-polinav.pdf (crea_pdf, qui sotto).
genera_sito.py le rifà sempre insieme: chi cambia il manuale cambia questo file e basta.

Quando l'app cambia:
1. rifare le schermate con tools/e2e/cattura_manuale.py (repository dell'app) e copiarle in img/manuale;
2. aggiornare qui testi, FUNZIONI e VERSIONE_APP;
3. rilanciare genera_sito.py.

Serve per il PDF:  pip install playwright pypdf  (con Chromium).
"""
import hashlib
import html
import os
import re
import tempfile

VERSIONE_APP = "0.4.23"          # ultima versione pubblicata
NOMI_PDF = {"it": "manuale-polinav.pdf", "en": "polinav-manual.pdf"}   # l'inglese nasce dallo stesso testo, tradotto da inglese.py


def larga(figura):
    """Le schermate del computer (4x-pc-…) sono orizzontali."""
    return "-pc-" in figura


def capitoli(email):
    """[(ancora, titolo, introduzione, [(ancora, titolo, [(figura, didascalia)], testo html)])]"""
    primi = [
        ("equipaggio", "Chi c'è a bordo", [], """<p>PoliNav usa le parole del volo. Ogni utente ha uno di questi ruoli:</p>
        <ul><li><b>Cadetto</b>: lo studente. Legge le schede, guarda i video, si allena con gli esercizi, usa i calcolatori;</li>
        <li><b>Comandante</b>: il docente. Fa tutto quello che fa il Cadetto e in più gestisce le sue classi;</li>
        <li><b>Torre</b>: l'amministrazione dell'app. Autorizza gli accessi, carica le schede e risponde alle segnalazioni.</li></ul>
        <p>In basso ci sono sempre le stesse cinque voci: <b>Home</b>, <b>Programma</b>, <b>Classi</b>, <b>Cassetta</b> e <b>Profilo</b>.</p>"""),
        ("piani", "I piani", [], """<ul>
        <li><b>Base</b>: gli argomenti liberi, gli strumenti della Cassetta e le funzioni dell'app;</li>
        <li><b>Scuola</b>: per i docenti e per gli studenti dell'istituto, gratuito, dopo l'approvazione della Torre; vale fino all'estate dell'anno del diploma;</li>
        <li><b>Completo</b>: tutti gli argomenti, quando la classe ha la licenza completa o la Torre l'ha assegnato alla persona.</li></ul>
        <p><b>Chi non è in una classe</b> vede tutto il Programma: con il piano Base si aprono gli argomenti liberi, con il Completo tutti. <b>Dentro una classe</b> si aprono gli argomenti che il docente ha pubblicato.</p>
        <p>Il piano in uso e la sua scadenza si leggono nel <b>Profilo</b>. Chi non ha il piano Completo vede gli argomenti riservati con il lucchetto.</p>"""),
        ("installare", "Installare l'app", [], f"""<p>Su <b>Android</b> PoliNav è in <b>test chiuso</b> su Google Play: per installarla bisogna essere nell'elenco dei tester. Su <b>iPhone e iPad</b> è in prova con TestFlight (iOS o iPadOS 16.4 o successivo): serve il link d'invito del docente.</p>
        <ol><li>Chiedi al tuo docente (o scrivi a <a href="mailto:{email}">{email}</a>) di essere aggiunto ai tester, indicando l'account Google del telefono.</li>
        <li>Apri dal telefono il link d'invito che ricevi e tocca <b>Diventa un tester</b>.</li>
        <li>Installa PoliNav dal Play Store, con lo stesso account Google.</li></ol>
        <p>Sul <b>computer</b> non c'è niente da scaricare: apri <b>polinav.it/pc</b> con Chrome o Edge. È spiegato in <a href="#apri-pc">Dal computer</a>.</p>
        <p class="piccolo">Se il Play Store dice «Elemento non trovato», di solito il telefono usa un account Google diverso da quello comunicato: controlla l'immagine del profilo in alto a destra nel Play Store.</p>"""),
        ("entrare", "Entrare", [("01-accesso", "La schermata di accesso"), ("01b-accesso-email", "Email e password")], """<ul>
        <li><b>Decolla con Google</b>: con l'account Google del telefono, anche quello d'istituto;</li>
        <li><b>Entra con email e password</b>: per chi non ha un account Google. Con <b>Nuovo account</b> scegli la password e ricevi un codice di conferma via email; con <b>Password dimenticata?</b> ne imposti una nuova, sempre con un codice;</li>
        <li><b>Accedi con Apple</b>: solo su iPhone e iPad.</li></ul>
        <p>Al primo accesso la richiesta arriva alla <b>Torre</b>. Appena ti autorizza ricevi una notifica.</p>
        <p><b>Studenti</b>: chi ha un account Google della scuola usi quello, anche su iPhone e iPad. Se entri con Apple e nascondi l'email, la Torre non può riconoscere l'istituto.</p>"""),
        ("imbarco", "Salire a bordo della classe", [("15-imbarco", "Imbarco con il codice della classe")], """<p>Il docente ti dà il <b>codice d'imbarco</b>, 6 fra lettere e numeri. Scrivilo e tocca <b>Chiedi l'imbarco</b>: la richiesta va al Comandante della classe e, se serve, alla Torre per la conferma finale.</p>
        <p>Nella stessa schermata leggi a che punto è la richiesta («In attesa del docente», «In attesa della Torre»). <b>Ricontrolla</b> aggiorna senza uscire.</p>
        <p>Per salire anche su un'altra classe, il campo del codice è in <b>Classi</b>.</p>
        <p>Il docente non usa il codice: entra come <b>Comandante</b>, abilitato dalla Torre con la sua email.</p>"""),
    ]
    cadetto = [
        ("home", "Home", [("02-home-cadetto", "La Home del Cadetto")], """<ul>
        <li><b>Cerca</b>: argomenti, schede, formulario, sigle e calcolatori;</li>
        <li><b>Riprendi da dove eri</b>: l'ultima scheda o l'ultimo esercizio aperto, con <b>Continua</b>;</li>
        <li><b>Schede salvate sul telefono</b>: quante sono; da qui si apre l'elenco;</li>
        <li>le scorciatoie verso Programma, Classi, Cassetta e Profilo;</li>
        <li>gli <b>avvisi</b>.</li></ul>
        <p>Dopo un aggiornamento compare una volta il foglio <b>Novità della versione</b>, con le cose cambiate.</p>"""),
        ("programma", "Il Programma", [("03-programma", "Gli argomenti per materia e anno")], """<p>Scegli la materia (Scienze della Navigazione, Logistica, Scienze e Tecnologie Applicate) e l'anno. In alto leggi quanti argomenti sono pronti. Su ogni argomento un'etichetta dice che cosa c'è:</p>
        <ul><li><b>1 scheda, 2 schede…</b>: l'argomento è aperto;</li>
        <li><b>video</b>: dentro ci sono anche dei video;</li>
        <li><b>In arrivo</b>: non è ancora pronto, oppure il docente non l'ha pubblicato per la tua classe;</li>
        <li><b>Versione completa</b>, con il lucchetto: serve il piano Completo;</li>
        <li><b>La tua classe</b>: lo vede chi ha il piano Completo ed è anche in una classe, sugli argomenti pubblicati dal suo docente.</li></ul>
        <p>In fondo all'anno si trovano i <b>Problemi completi e verifiche</b>, che uniscono più argomenti.</p>"""),
        ("cerca", "Cercare", [("13-cerca", "I risultati, divisi per tipo")], """<p>Scrivi una parola o una sigla: <b>Cerca</b> trova insieme sigle, sezioni del formulario, calcolatori, argomenti e schede.</p>
        <p>La ricerca guarda anche dentro il testo delle schede: accanto al risultato c'è il numero di pagina, e la scheda si apre proprio lì.</p>
        <p>Se compare <b>Aggiorna la ricerca</b> (solo per la Torre), qualche PDF è cambiato e il suo testo va riletto: basta un tocco.</p>"""),
        ("argomento", "Dentro un argomento", [("04-argomento", "Teoria, esercitazioni ed esercizi guidati")], """<ul>
        <li><b>Teoria</b>: le schede PoliNav;</li>
        <li><b>Esercitazioni scritte</b>: fogli con esercizi svolti e, sotto, gli <b>esercizi guidati con l'Autopilota</b>. In Logistica la sezione si chiama <b>Attività pratiche</b>;</li>
        <li><b>Esercitazioni pratiche</b>: simulazioni e fraseologia audio, in arrivo;</li>
        <li><b>Collegati</b>: schede di altri argomenti utili anche qui.</li></ul>
        <p><b>Scarica tutte</b> salva sul telefono tutte le schede dell'argomento in una volta. L'app dice quante sono già salvate; meglio farlo con il Wi-Fi.</p>
        <p>I docenti vedono anche i <b>Materiali docente</b>, che gli studenti non vedono.</p>"""),
        ("scheda", "Leggere una scheda", [("05-scheda-riquadri", "Riquadri da scorrere"), ("06-scheda-pagina", "Pagina intera"), ("07-scheda-zoom", "Pagina ingrandita")], """<ul>
        <li><b>Riquadri</b>: la scheda A3 divisa nei suoi pannelli, da scorrere uno dopo l'altro. È la lettura più comoda sul telefono;</li>
        <li><b>Pagina intera</b>: le pagine come sono stampate.</li></ul>
        <p>Tocca un riquadro o una pagina per ingrandirla. Con due dita fai lo zoom, con un doppio tocco ingrandisci o torni indietro, con le frecce in basso cambi pagina. Se giri il telefono lo schermo ruota da solo; il pulsante <b>Ruota</b>, in alto, lo tiene fermo in orizzontale o in verticale.</p>"""),
        ("video", "Guardare i video", [("19-video-pulsante", "Il video è alla sua pagina"), ("19b-video", "Il video, con i sottotitoli"), ("19c-video-fine", "Alla fine: «Ora tocca a te»")], """<p>I video durano circa due minuti e spiegano un'idea sola. Li trovi dentro la scheda, sotto la pagina di cui parlano: in cima leggi quanti sono e a quali pagine. Tocca <b>Guarda il video</b>.</p>
        <ul><li>il pulsante dei <b>sottotitoli</b> li accende e li spegne;</li>
        <li><b>Ruota</b> mostra il video in orizzontale; la <b>X</b> riporta alla scheda;</li>
        <li>alla fine scegli <b>Prova l'esercizio</b>, <b>Torna alla scheda</b> o <b>Rivedi il video</b>.</li></ul>
        <p>Serve la rete: i video non si salvano sul telefono. Per ora si vedono su Android e dal computer. Alcuni sono aperti a tutti, altri a chi ha il piano Scuola o Completo.</p>"""),
        ("salvate", "Leggere senza rete", [("18-salvate", "Le schede salvate")], """<p>Nella scheda tocca <b>Salva per leggerla senza rete</b>: resta sul telefono e si apre anche in volo o senza campo.</p>
        <p>Da <b>Home → Schede salvate</b> vedi l'elenco con lo spazio occupato, le apri e le togli una alla volta oppure tutte.</p>
        <ul><li>Se il docente cambia una scheda, la copia è segnata <b>Da aggiornare</b>;</li>
        <li>le copie si cancellano quando esci dall'account, quando la scheda non è più disponibile per te e se per 14 giorni l'app non si collega.</li></ul>"""),
        ("autopilota", "Esercizi guidati con l'Autopilota", [("08-esercizi-guidati", "Le serie di esercizi"), ("08b-esercizio", "Verifica e indizi")], """<ol><li>Leggi il testo e scrivi i risultati. Alcuni esercizi ne chiedono più di uno.</li>
        <li>Tocca <b>Verifica</b>: i campi giusti hanno la spunta verde, quelli sbagliati un consiglio.</li>
        <li>Se sei bloccato, <b>Chiedi un indizio</b>: fino a tre, uno alla volta.</li>
        <li>Dopo 3 tentativi, o dopo l'ultimo indizio, si apre la <b>soluzione passo passo</b>.</li></ol>
        <p>Come si scrivono i risultati: gli angoli in gradi, primi e secondi; i decimali con la virgola; gli orari come 14:33:18; le durate come 1h05m44s. Ogni risultato ha la sua tolleranza, quindi un piccolo arrotondamento non è un errore.</p>
        <p>Gli indizi sono scritti dal docente, senza intelligenza artificiale. Non ci sono voti: gli esercizi servono ad allenarsi.</p>"""),
        ("cassetta", "La Cassetta degli attrezzi", [("09-cassetta", "Gli strumenti sempre a portata di mano")], """<ul>
        <li><b>Alfabeto fonetico ICAO</b>: da Alfa a Zulu;</li>
        <li><b>Conversioni</b>: quelle che servono più spesso, a colpo d'occhio;</li>
        <li><b>Formulario di navigazione</b>;</li>
        <li><b>Glossario delle sigle</b>;</li>
        <li><b>Calcolatori</b>;</li>
        <li><b>Formulari</b>: i PDF di formule caricati dalla Torre.</li></ul>
        <p>La Cassetta è aperta a tutti, con qualsiasi piano. Solo i calcolatori possono essere spenti dal Comandante durante una verifica.</p>"""),
        ("formulario", "Formulario e glossario", [("09b-formulario", "Il formulario di navigazione"), ("10-glossario", "Il glossario delle sigle")], """<p>Il <b>formulario</b> raccoglie le formule del corso, una sezione per argomento, con la notazione usata in classe. Si cerca per parola, si filtra per anno e si ingrandisce con un tocco. Sotto ogni formula ci sono il calcolatore giusto e gli argomenti a cui serve. È in costruzione e si aggiorna da solo.</p>
        <p>Il <b>glossario</b> spiega le sigle (QNH, TAS, VOR, METAR…) con il nome inglese per esteso e il significato in italiano. Bastano le prime lettere.</p>"""),
        ("calcolatori", "I calcolatori", [("11-calcolatori", "L'elenco dei calcolatori")], """<table class="calc"><tbody>
        <tr><th>Differenza di coordinate</th><td>Δφ e Δλ fra due punti, oppure il punto B partendo da A</td></tr>
        <tr><th>Lossodromia</th><td>rotta e distanza, oppure punto di arrivo; piccole e lunghe distanze, con e senza vento</td></tr>
        <tr><th>Latitudini crescenti</th><td>da φ a φc sulla sfera e sull'ellissoide di Hayford (tavole XI e XII)</td></tr>
        <tr><th>Ortodromia</th><td>distanza, rotte iniziale e finale, vertice, waypoint, confronto con la lossodromia</td></tr>
        <tr><th>Vento</th><td>1° problema (WCA, TH, GS) e 2° problema (ricavare il vento)</td></tr>
        <tr><th>Salita e discesa</th><td>tempo, distanza di TOC e TOD, gradiente, profilo a 3°</td></tr>
        <tr><th>Velocità e atmosfera</th><td>da CAS a TAS e a Mach; atmosfera ISA a una quota</td></tr>
        <tr><th>Altimetria e livelli</th><td>QNH, QFE, quota vera; livelli di crociera semicircolari</td></tr>
        <tr><th>Orari</th><td>UTC, LMT e ZT; ETA con il cambio di data; da arco a tempo</td></tr>
        <tr><th>Carburante e PNR</th><td>tempo di volo, consumo, autonomia, punto di non ritorno e raggio d'azione</td></tr>
        <tr><th>Conversioni</th><td>distanza, quota, velocità, rateo, massa, carburante, pressione, temperatura</td></tr>
        <tr><th>Carico e centraggio</th><td>massa e baricentro del Cessna 172S, con l'inviluppo</td></tr></tbody></table>
        <p>Angoli in gradi, primi e secondi; distanze in NM, quote in ft.</p>"""),
        ("passaggi", "Usare un calcolatore", [("12-calcolatore-vento", "Il vento con i passaggi"), ("12b-centraggio", "Carico e centraggio")], """<p>I risultati compaiono mentre scrivi i dati. <b>Mostra i passaggi</b> riporta le formule con i numeri, nello stesso ordine degli esercizi: serve a controllare lo svolgimento, non solo il risultato. <b>Azzera i dati</b> ricomincia da capo.</p>
        <p><b>Carico e centraggio</b> usa il Cessna 172S della scheda III.05. Inserisci le masse sui sedili e nei bagagliai e i litri di carburante, imbarcato e consumato. Ottieni massa e baricentro al decollo e all'atterraggio, il foglio di carico con i momenti e il <b>diagramma dell'inviluppo</b> con i punti D e A. Se superi un limite (MTOM, baricentro, bagagliai, serbatoi) compare un avviso.</p>"""),
        ("segnala", "Segnalare un errore", [("17-segnala", "Una nuova segnalazione"), ("17b-mie-segnalazioni", "Le mie segnalazioni")], """<p>Su ogni scheda e su ogni esercizio c'è <b>Segnala</b>: scegli Errore, Suggerimento o Altro, scrivi poche parole e invia. La Torre riceve anche il riferimento preciso.</p>
        <p>Ti arriva una notifica quando la segnalazione è <b>presa in carico</b> e una quando è <b>risolta</b>. Le ritrovi in <b>Profilo → Le mie segnalazioni</b>.</p>
        <p>Per un'idea che riguarda tutta l'app usa <b>Profilo → Suggerimenti per l'app</b>.</p>"""),
        ("profilo", "Il Profilo", [("14-profilo", "Piano, lingua e notifiche")], """<ul>
        <li><b>Piano</b>: quale hai e fino a quando;</li>
        <li><b>Lingua</b>: quella del telefono, italiano o inglese. Schede ed esercizi restano in italiano;</li>
        <li><b>Notifiche</b>: attive o spente. Se le ha bloccate il telefono, un pulsante apre le sue impostazioni;</li>
        <li><b>PoliNav sul computer</b>: il link da aprire con Chrome o Edge, e <b>Invia il link</b> per mandartelo. Compare quando il tuo account può entrare dal computer;</li>
        <li><b>Segnalazioni</b>: suggerimenti per l'app e le mie segnalazioni;</li>
        <li><b>Informazioni</b>: versione, informativa privacy e condizioni d'uso;</li>
        <li><b>Atterra ed esci</b>: chiude la sessione e cancella le schede salvate sul telefono;</li>
        <li><b>Elimina account</b>: cancella account e dati, dopo una conferma.</li></ul>"""),
        ("aggiornamenti", "Notifiche e aggiornamenti", [], """<p>Le <b>notifiche</b> arrivano per: accesso autorizzato, inserimento in una classe da parte della Torre, segnalazione presa in carico o risolta; ai docenti anche per una classe condivisa e per l'esito di un passaggio d'anno.</p>
        <p>Schede, esercizi e formulario si aggiornano da soli. Anche molte novità dell'app arrivano da sole: si scaricano all'apertura e partono al riavvio successivo. Gli aggiornamenti più grandi passano dal Play Store o da TestFlight.</p>"""),
    ]
    comandante = [
        ("classi", "Le classi", [("20-classi", "Le classi del docente")], """<p>Con <b>Nuova</b> crei una classe: nome, anno e materie. Nell'elenco vedi quanti studenti sono a bordo e quanti aspettano l'autorizzazione.</p>
        <p><b>Anno in corso</b> mostra le classi di quest'anno, <b>Archivio</b> quelle passate. Le classi che un collega ha condiviso con te hanno l'etichetta «Condivisa con te».</p>"""),
        ("classe", "Imbarchi ed equipaggio", [("21-classe", "Codice, docenti, calcolatori, richieste")], """<ul>
        <li><b>Codice d'imbarco</b>: dallo agli studenti. <b>Nuovo codice</b> lo cambia, e quello vecchio smette di funzionare;</li>
        <li><b>Richieste d'imbarco</b>: per ogni studente scegli <b>Autorizza</b> o <b>Respingi</b>;</li>
        <li><b>Equipaggio</b>: gli studenti a bordo. L'icona accanto al nome toglie lo studente dalla classe.</li></ul>"""),
        ("condividere", "Condividere la classe con un collega", [("23b-classe-condivisa", "Cercare un collega")], """<p>In <b>Docenti della classe</b> scrivi almeno tre lettere del nome o dell'email e tocca il collega (ITP, sostegno…): riceve una notifica e trova la classe fra le sue.</p>
        <p>Il collega può autorizzare gli imbarchi, pubblicare gli argomenti e spegnere i calcolatori. Nome della classe, codice, archivio ed eliminazione restano a te.</p>"""),
        ("spegnere", "Spegnere i calcolatori per una verifica", [("22-classe-calcolatori", "Calcolatori spenti fino a un orario")], """<p>In <b>Calcolatori dei Cadetti</b> scegli <b>Spegni per 1 ora</b>, <b>Spegni per 2 ore</b> o <b>Spegni finché non li riaccendo</b>. Gli studenti di quella classe vedono un avviso, con l'orario in cui tornano se ne hai scelto uno.</p>
        <p><b>Riaccendi</b> li rimette subito in funzione. A te restano sempre accesi.</p>"""),
        ("pubblicare", "Pubblicare gli argomenti", [("23-classe-argomenti", "Gli interruttori degli argomenti")], """<p>Gli studenti aprono solo gli argomenti che attivi tu, al ritmo delle tue lezioni: gli altri restano «in arrivo». L'interruttore ha effetto subito.</p>
        <p><b>Attiva tutti</b> e <b>Disattiva tutti</b> agiscono su un'intera materia. Anche i <b>Problemi completi e verifiche</b> hanno il loro interruttore.</p>"""),
        ("approvare", "Esercizi da approvare", [], """<p>Quando la Torre prepara nuovi esercizi guidati, i docenti li vedono per primi con l'etichetta <b>Da approvare</b>. Puoi provarli come uno studente e segnalare gli errori: i Cadetti li vedono solo dopo l'approvazione.</p>"""),
        ("anno", "Passaggio d'anno e archivio", [("24-classe-gestione", "Gestione della classe"), ("25-passaggio", "La richiesta alla Torre")], """<p><b>Passaggio d'anno</b> crea la classe dell'anno dopo (per esempio da 3B a 4B) con i Cadetti che scegli, già a bordo. Tu invii la richiesta, la Torre la approva e ricevi una notifica.</p>
        <p>Passano solo le materie che continuano. <b>Logistica non c'è al V anno</b>, quindi i suoi argomenti non restano consultabili.</p>
        <ul><li><b>Modifica</b> cambia nome, anno e materie;</li>
        <li><b>Archivia</b> mette da parte la classe: si può ripristinare;</li>
        <li><b>Elimina</b> la cancella per sempre: gli studenti restano iscritti all'app.</li></ul>"""),
    ]
    torre = [
        ("home-torre", "Home e avvisi", [("30-home-torre", "La Home della Torre")], """<p>Gli <b>avvisi</b> portano direttamente a ciò che aspetta una decisione: richieste di accesso, imbarchi da confermare, passaggi d'anno, segnalazioni da leggere. Nuove richieste di accesso, passaggi d'anno e segnalazioni arrivano anche come notifica.</p>
        <p>Nel <b>Profilo</b> la Torre ha in più: Accessi, Video nelle schede, Piano base e prova, Fine della prova, chi può entrare dal computer e Segnalazioni ricevute.</p>"""),
        ("accessi", "Accessi", [("31-accessi", "Le richieste di accesso")], """<p>Per ogni richiesta: <b>Autorizza</b>, scegliendo il ruolo (Cadetto o Comandante) e la classe, oppure <b>Rifiuta</b>. <b>Autorizza tutti come Cadetti</b> chiude l'elenco in due tocchi. I filtri:</p>
        <ul><li><b>In attesa</b> e <b>Istituto</b>: chi è entrato con l'account della scuola e aspetta il piano Scuola;</li>
        <li><b>Autorizzati</b>: con <b>Assegna classe</b> o <b>Cambia classe</b> si inserisce o si sposta uno studente senza codice; chi non ne ha una è segnato «Senza classe»;</li>
        <li><b>Previsti</b>: email autorizzate in anticipo;</li>
        <li><b>Sospesi</b>: sospendendo un docente si sospendono anche i suoi studenti; <b>Riattiva</b> li riporta tutti;</li>
        <li><b>Rifiutati</b> e <b>Tutti</b>.</li></ul>
        <p>Con <b>Accesso libero</b> acceso, chi entra è subito Cadetto con il piano Base, senza aspettare.</p>
        <p>In <b>Classi → Docenti abilitati</b> si aggiungono o si tolgono i Comandanti con la loro email.</p>"""),
        ("caricare", "Caricare e sistemare le schede", [("37-argomento-torre", "L'argomento visto dalla Torre"), ("34-strumenti-torre", "Gli strumenti su una scheda")], """<p>In ogni argomento <b>Carica PDF</b> aggiunge una scheda alla sezione. L'interruttore <b>Versione completa</b> decide se l'argomento è libero o riservato al piano Completo.</p>
        <p>Dentro una scheda, l'icona in alto a destra apre gli <b>Strumenti Torre</b> (dal computer c'è il pulsante con la scritta):</p>
        <ul><li><b>Riquadri</b>: trovati da soli o a griglia;</li>
        <li><b>Titolo</b> e <b>Argomenti collegati</b>;</li>
        <li><b>Sostituisci PDF</b>: la scheda resta la stessa, con posizione e segnalazioni;</li>
        <li><b>Elimina scheda</b>.</li></ul>"""),
        ("licenza", "Licenza completa e video", [("35-licenza-classe", "La licenza di una classe"), ("36-video-schede", "Chi vede i video")], """<p><b>Licenza completa</b>, nella pagina della classe: tutti gli studenti hanno il piano Completo fino a fine anno, fino al diploma o senza scadenza. «Fino al diploma» segue la classe nel passaggio d'anno. Nella nota si scrivono istituto e fattura.</p>
        <p><b>Profilo → Video nelle schede</b>: per i video di assaggio e per quelli riservati si sceglie chi li vede (solo la Torre, anche i Comandanti, anche chi ha il piano Scuola o Completo, tutti) e si controlla quali sono caricati.</p>"""),
        ("piano-base", "Piano base e prova", [("38-piano-base", "Che cosa è compreso nel piano Base")], """<p><b>Profilo → Piano base e prova</b> raccoglie in una pagina che cosa vede chi ha il piano Base e non è in una classe. Un interruttore per ogni argomento e per ogni video: acceso, è nel piano Base; spento, serve il Completo. <b>Usa la proposta</b> applica in un colpo solo le voci con la stella.</p>
        <p><b>Tutto aperto</b> serve durante la prova: ogni utente autorizzato vede tutti gli argomenti e i video, anche dentro le classi. Finché è acceso, un avviso lo ricorda nella Home della Torre e l'Accesso libero non si può accendere. Si spegne qui oppure con <b>Fine della prova</b>.</p>"""),
        ("ricevute", "Segnalazioni e passaggi d'anno", [("32-segnalazioni", "Le segnalazioni ricevute"), ("33-passaggi", "Un passaggio da approvare")], """<p><b>Segnalazioni ricevute</b>: ognuna porta alla scheda o all'esercizio di cui parla. Si risponde due volte, con <b>Presa in carico</b> e con <b>Risolta</b>: chi ha segnalato riceve il messaggio come notifica, oppure via email se non ha le notifiche attive.</p>
        <p><b>Passaggi d'anno</b>: la Torre approva o no le richieste dei Comandanti, con una nota facoltativa. La Torre può anche fare un passaggio direttamente dalla pagina della classe.</p>"""),
        ("chi-pc", "Chi può entrare dal computer", [], """<p>In <b>Profilo → PoliNav sul computer</b> la Torre sceglie: <b>Solo la Torre</b>, <b>Anche i Comandanti</b> o <b>Tutti gli utenti</b>. La scelta vale subito, anche per chi è già entrato: alla riapertura chi non può più resta fuori. Sul telefono non cambia nulla.</p>
        <p>Chi può entrare trova il link nel suo Profilo sul telefono e nell'email di accesso autorizzato.</p>"""),
        ("fine-prova", "Fine della prova", [], """<p><b>Profilo → Fine della prova</b> chiude il periodo di test dell'app. La Torre sceglie quali docenti restano Comandanti e quali accessi concessi per la prova togliere. Classi, iscrizioni e segnalazioni restano. Per sicurezza bisogna scrivere la frase di conferma.</p>"""),
    ]
    computer = [
        ("apri-pc", "Aprire PoliNav dal browser", [("40-pc-accesso", "L'accesso dal computer")], """<ol><li>Con <b>Chrome</b> o <b>Edge</b> apri <a href="/pc">polinav.it/pc</a>. Non c'è niente da scaricare.</li>
        <li>Entra con lo <b>stesso account del telefono</b>: <b>Accedi con Google</b> oppure <b>Entra con email e password</b>.</li>
        <li>Se il computer è tuo, spunta <b>Resta collegato su questo computer</b>. Su un PC della scuola lasciala vuota: chiudendo il browser esci dall'account.</li></ol>
        <p>Chi sul telefono usa «Accedi con Apple» dal computer entra con email e password: con <b>Password dimenticata?</b> se ne sceglie una.</p>
        <p class="piccolo">L'accesso dal computer è in prova e si apre un po' alla volta, prima ai docenti. Se il tuo account non può ancora entrare, PoliNav te lo dice.</p>"""),
        ("installa-pc", "Installarla con la sua icona", [("43-pc-installa", "Il pulsante nel Profilo")], """<p>In <b>Profilo → PoliNav sul computer</b> tocca <b>Installa su questo computer</b> e conferma nel browser. PoliNav avrà la sua icona e la sua finestra, e si aggiornerà da sola.</p>
        <p>Se il pulsante non c'è, usa il menu del browser:</p>
        <ul><li><b>Chrome</b>: i tre puntini in alto a destra → <b>Trasmetti, salva e condividi</b> → <b>Installa questa pagina come app</b>;</li>
        <li><b>Edge</b>: i tre puntini in alto a destra → <b>App</b> → <b>Installa il sito come un'app</b>.</li></ul>
        <p>Per toglierla: apri PoliNav dalla sua icona, poi i tre puntini → <b>Disinstalla</b>.</p>"""),
        ("usare-pc", "Che cosa cambia rispetto al telefono", [("42-pc-scheda", "Una scheda sullo schermo grande"), ("44-pc-strumenti-torre", "Gli Strumenti Torre dal computer")], """<p>Le funzioni sono le stesse, anche per Comandanti e Torre. Con una pagina ingrandita:</p>
        <ul><li><b>frecce</b> della tastiera: pagina prima e dopo;</li>
        <li><b>rotella</b> del mouse, oppure <b>+</b> e <b>−</b>: zoom;</li>
        <li><b>0</b>: torna alla misura intera; <b>Esc</b>: chiude.</li></ul>
        <p>Tre cose restano sul telefono: salvare le schede per leggerle senza rete, ricevere le notifiche e girare lo schermo. Dal computer serve sempre la rete.</p>"""),
    ]
    return [
        ("primi-passi", "Primi passi", "Dall'installazione al primo imbarco.", primi),
        ("computer", "Dal computer", "La stessa app sullo schermo grande, con Chrome o Edge.", computer),
        ("cadetto", "Per i Cadetti (studenti)", "Studiare, guardare, allenarsi, calcolare. Vale anche per i docenti.", cadetto),
        ("comandante", "Per i Comandanti (docenti)", "Le funzioni in più per chi gestisce le classi.", comandante),
        ("torre", "Per la Torre (amministrazione)", "Accessi, contenuti e segnalazioni.", torre),
    ]


FAQ = [
    ("Non ricevo le notifiche", "In Profilo → Notifiche deve essere scelto «Attive»; se le ha bloccate il telefono, il pulsante apre le sue impostazioni."),
    ("Non vedo un argomento", "Se sei in una classe, il docente non l'ha ancora pubblicato. Se ha il lucchetto, serve il piano Completo. Se aspetti di salire a bordo, controlla in Classi lo stato della richiesta d'imbarco."),
    ("Non vedo i video", "Per ora i video si vedono su Android, con l'app aggiornata, e dal computer. Serve la rete. Alcuni sono riservati a chi ha il piano Scuola o Completo."),
    ("Dal computer non riesco a entrare", "Se leggi che la versione per PC è in prova, il tuo account non è ancora abilitato: usa l'app sul telefono. Se non funziona l'accesso con Google, entra con email e password."),
    ("Uso un computer della scuola", "Lascia vuota la casella «Resta collegato su questo computer»: chiudendo il browser esci. Se l'avevi spuntata, usa Profilo → Atterra ed esci."),
    ("I calcolatori sono spenti", "Li ha spenti il Comandante per una verifica: si riaccendono all'ora indicata oppure quando li riaccende lui."),
    ("Una scheda salvata sul telefono è sparita", "Le copie si cancellano quando esci dall'account, quando la scheda non è più disponibile per te e se per 14 giorni l'app non riesce a collegarsi: basta riscaricarle con la rete."),
    ("Ho cambiato telefono", "Installa PoliNav e rientra con lo stesso account (Google, Apple o email e password): ritrovi classi e piano. Le schede salvate vanno riscaricate."),
    ("Non ho un account Google", "Usa «Entra con email e password» → Nuovo account: arriva un codice di conferma via email."),
    ("Ho dimenticato la password", "Nella schermata Email e password tocca «Password dimenticata?»: ricevi un codice e ne scegli una nuova. Se il codice non arriva, guarda nella posta indesiderata."),
    ("All'avvio non c'è rete", "L'app resta aperta con il tuo account e le schede salvate si leggono lo stesso. Il resto si aggiorna appena torna la rete."),
    ("L'app non si aggiorna", "Chiudi e riapri l'app un paio di volte: molti aggiornamenti arrivano così. Quelli più grandi passano dal Play Store (Gestisci app e dispositivo → Aggiornamenti disponibili)."),
]

C, D, T = "Tutti", "Comandante", "Torre"
FUNZIONI = [   # (funzione, dove, chi, ancora)
    ("Accesso con Google, Apple, email", "Schermata iniziale", C, "entrare"),
    ("Accessi: autorizzare, rifiutare, sospendere", "Profilo → Accessi", T, "accessi"),
    ("Accesso libero", "Profilo → Accessi", T, "accessi"),
    ("Aggiorna la ricerca", "Cerca", T, "cerca"),
    ("Alfabeto fonetico ICAO", "Cassetta", C, "cassetta"),
    ("Archiviare o eliminare una classe", "Classi → classe", D, "anno"),
    ("Argomenti pubblicati", "Classi → classe", D, "pubblicare"),
    ("Assegnare o cambiare classe", "Accessi → Autorizzati", T, "accessi"),
    ("Calcolatori", "Cassetta → Calcolatori", C, "calcolatori"),
    ("Calcolatori spenti per verifica", "Classi → classe", D, "spegnere"),
    ("Caricare una scheda", "Programma → argomento", T, "caricare"),
    ("Carico e centraggio", "Cassetta → Calcolatori", C, "passaggi"),
    ("Cerca", "Home", C, "cerca"),
    ("Codice d'imbarco: usarlo", "Primo accesso o Classi", "Cadetto", "imbarco"),
    ("Codice d'imbarco: cambiarlo", "Classi → classe", D, "classe"),
    ("Computer: aprire PoliNav", "polinav.it/pc", C, "apri-pc"),
    ("Computer: chi può entrare", "Profilo → PoliNav sul computer", T, "chi-pc"),
    ("Computer: installare l'icona", "Profilo → PoliNav sul computer", C, "installa-pc"),
    ("Condividere una classe", "Classi → classe", D, "condividere"),
    ("Conversioni", "Cassetta", C, "cassetta"),
    ("Creare una classe", "Classi → Nuova", D, "classi"),
    ("Docenti abilitati", "Classi", T, "accessi"),
    ("Eliminare l'account", "Profilo", C, "profilo"),
    ("Esercizi guidati (Autopilota)", "Programma → argomento", C, "autopilota"),
    ("Fine della prova", "Profilo", T, "fine-prova"),
    ("Formulario di navigazione", "Cassetta", C, "formulario"),
    ("Glossario delle sigle", "Cassetta", C, "formulario"),
    ("Imbarchi: autorizzare o respingere", "Classi → classe", D, "classe"),
    ("Licenza completa di una classe", "Classi → classe", T, "licenza"),
    ("Lingua", "Profilo", C, "profilo"),
    ("Materiali docente", "Programma → argomento", D, "argomento"),
    ("Mostra i passaggi", "In ogni calcolatore", C, "passaggi"),
    ("Notifiche", "Profilo", C, "profilo"),
    ("Novità della versione", "Dopo un aggiornamento", C, "home"),
    ("Passaggio d'anno: chiederlo", "Classi → classe", D, "anno"),
    ("Passaggio d'anno: approvarlo", "Home → Avvisi", T, "ricevute"),
    ("Piano base: argomenti e video compresi", "Profilo → Piano base e prova", T, "piano-base"),
    ("Piano e scadenza", "Profilo", C, "piani"),
    ("Problemi completi e verifiche", "Programma", C, "programma"),
    ("Riprendi da dove eri", "Home", C, "home"),
    ("Riquadri, pagina intera, zoom", "Scheda", C, "scheda"),
    ("Salvare una scheda", "Scheda", C, "salvate"),
    ("Scarica tutte le schede", "Programma → argomento", C, "argomento"),
    ("Schede salvate", "Home", C, "salvate"),
    ("Segnalare un errore", "Scheda o esercizio", C, "segnala"),
    ("Segnalazioni: rispondere", "Profilo → Segnalazioni ricevute", T, "ricevute"),
    ("Sostituire un PDF", "Scheda → Strumenti Torre", T, "caricare"),
    ("Suggerimenti per l'app", "Profilo", C, "segnala"),
    ("Versione libera o completa di un argomento", "Programma → argomento", T, "caricare"),
    ("Video: guardarli", "Scheda", C, "video"),
    ("Video: chi li vede", "Profilo → Video nelle schede", T, "licenza"),
]


# ---------------------------------------------------------------- PDF
CSS = """
@font-face{font-family:"Open Sans";font-weight:400;src:url(FONT/strumenti/fonts/OpenSans-Regular.ttf)}
@font-face{font-family:"Open Sans";font-weight:700;src:url(FONT/strumenti/fonts/OpenSans-Bold.ttf)}
@font-face{font-family:"Barlow Condensed";font-weight:600;src:url(FONT/fonts/barlow-condensed-latin-600-normal.woff2)}
@font-face{font-family:"Barlow Condensed";font-weight:700;src:url(FONT/fonts/barlow-condensed-latin-700-normal.woff2)}
:root{--navy:#0b2350;--navy2:#13336f;--arancio:#f08a24;--bordo:#c9d3e6;--grigio:#5a6477;--testo:#1c2433}
@page{size:A4;margin:20mm 16mm 18mm;
  @top-left{content:"PoliNav · Manuale d’uso dell’app";font:600 9pt "Barlow Condensed";letter-spacing:.4px;color:#5a6477}
  @top-right{content:"versione VERSIONE · DATA";font:600 9pt "Barlow Condensed";letter-spacing:.4px;color:#5a6477}
  @bottom-left{content:"polinav.it";font:600 9pt "Barlow Condensed";color:#5a6477}
  @bottom-right{content:counter(page);font:700 12pt "Barlow Condensed";color:#0b2350}}
@page copertina{margin:0;@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-right{content:none}}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:10.8pt/1.5 "Open Sans",sans-serif;color:var(--testo)}
a{color:#1f4fae;text-decoration:none}
.copertina{page:copertina;position:relative;width:210mm;height:296.8mm;overflow:hidden;color:#fff;background:linear-gradient(155deg,#0b2350 0%,#13336f 62%,#1a3f86 100%);break-after:page}
.copertina .marchio{position:absolute;left:18mm;top:20mm;display:flex;align-items:center;gap:7mm}
.copertina .marchio img{width:34mm;height:34mm;border-radius:50%;border:1.1mm solid #fff;box-shadow:0 0 0 1mm var(--arancio);object-fit:cover;background:#fff}
.copertina .marchio b{display:block;font:700 46pt/1 "Barlow Condensed"}
.copertina .marchio b span,.copertina .titolo span{color:var(--arancio)}
.copertina .marchio small{font:600 12pt "Barlow Condensed";letter-spacing:2px;opacity:.85}
.copertina .titolo{position:absolute;left:18mm;top:76mm;margin:0;font:700 60pt/.98 "Barlow Condensed";text-transform:uppercase}
.copertina .sotto{position:absolute;left:18mm;top:128mm;width:150mm;margin:0;font-size:14.5pt;line-height:1.45}
.copertina .telefoni{position:absolute;left:18mm;right:18mm;top:160mm;display:flex;justify-content:space-between}
.copertina .telefoni img{width:52mm;border:1.4mm solid #05122c;border-radius:6mm;box-shadow:0 3mm 8mm rgba(0,0,0,.35)}
.copertina .telefoni img:nth-child(2){margin-top:-9mm}
.copertina .piede{position:absolute;left:0;right:0;bottom:0;padding:6mm 18mm;background:var(--arancio);color:#0b2350;font:700 15pt "Barlow Condensed";display:flex;justify-content:space-between}
h2{margin:0 0 1.5mm;font:700 27pt/1.05 "Barlow Condensed";color:var(--navy);break-after:avoid}
.capitolo{break-before:page}
.fascia{margin:0 0 3mm;padding:4mm 7mm 4.5mm;border-radius:3mm;border-bottom:1.4mm solid var(--arancio);background:linear-gradient(120deg,var(--navy),var(--navy2));color:#fff;break-after:avoid}
.fascia h2{color:#fff;margin:0}
.fascia p{margin:.5mm 0 0;opacity:.92}
h3{margin:0 0 1.5mm;font:700 17pt/1.15 "Barlow Condensed";color:var(--navy);break-after:avoid}
.passo{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:7mm;padding:4.2mm 0;border-bottom:.3mm solid var(--bordo);break-inside:avoid}
.passo:last-child{border-bottom:0}
.passo.solo,.passo.tre{display:block}
.passo p,.passo ul,.passo ol{margin:0 0 2mm}
.passo ul,.passo ol{padding-left:5.5mm}
.passo li{margin:0 0 .9mm}
.passo .figure{display:flex;gap:4mm}
.passo.tre .figure{justify-content:space-between;margin-top:4mm}
figure{margin:0;width:41mm}
.tre figure{width:50mm}
figure.larga{width:76mm}
.tre figure.larga{width:86mm}
figure.larga img{border-radius:2.4mm}
figure img{display:block;width:100%;border:1.1mm solid #141a26;border-radius:4.4mm}
figcaption{margin-top:1.2mm;font-size:8.6pt;line-height:1.3;text-align:center;color:var(--grigio)}
.piccolo{font-size:9.6pt;color:var(--grigio)}
table{width:100%;border-collapse:collapse}
.calc{margin-bottom:2mm}
.calc th,.calc td{padding:1.05mm 0;border-bottom:.2mm solid var(--bordo);text-align:left;vertical-align:top;font-size:9.8pt;line-height:1.32}
.calc th{width:35mm;padding-right:3mm;color:var(--navy);font-weight:700}
.indice{list-style:none;margin:0;padding:0;columns:2;column-gap:10mm}
.indice>li{break-inside:avoid;margin:0 0 5mm}
.indice .c{display:flex;font:700 15pt "Barlow Condensed";color:var(--navy);border-bottom:.6mm solid var(--arancio);padding-bottom:.6mm;margin-bottom:1mm}
.indice .v{display:flex;color:var(--testo);line-height:1.62}
.indice .n{margin-left:auto;padding-left:3mm;color:var(--navy);font-weight:700}
.funzioni th{padding:1.4mm 2mm;background:var(--navy);color:#fff;font:600 12pt "Barlow Condensed";text-align:left}
.funzioni td{padding:1.02mm 2mm;border-bottom:.2mm solid var(--bordo);font-size:9.8pt;line-height:1.32}
.funzioni tr{break-inside:avoid}
.funzioni tr:nth-child(even) td{background:#f3f6fb}
.funzioni td:last-child,.funzioni th:last-child{text-align:right;font-weight:700;color:var(--navy)}
.funzioni th:last-child{color:#fff}
.faq{break-inside:avoid;font-size:10.4pt;line-height:1.42;padding:1.5mm 0;border-bottom:.3mm solid var(--bordo)}
.faq b{display:block;color:var(--navy)}
.nota{margin-top:6mm;padding:4mm 5mm;border:.3mm solid var(--bordo);border-left:1.6mm solid var(--arancio);border-radius:2mm;font-size:9.8pt;break-inside:avoid}
"""


def _pagina_pdf(radice, aggiornato, email, pagine, lingua="it"):
    t = _pagina_pdf_it(radice, aggiornato, email, pagine)
    if lingua == "it":
        return t
    import inglese
    en = inglese.traduci(t, "manuale in PDF").replace("https://polinav.it/pc", "https://polinav.it/en/pc")
    for a, b in (("PoliNav · Manuale d’uso dell’app", "PoliNav · App user manual"), (f'"versione {VERSIONE_APP} · ', f'"version {VERSIONE_APP} · '),
                 (aggiornato, inglese.data(aggiornato)), ("/img/manuale/", "/img/manual-en/")):
        assert a in en, a
        en = en.replace(a, b)
    return en


def _pagina_pdf_it(radice, aggiornato, email, pagine):
    """L'HTML del PDF. `pagine`: ancora -> numero di pagina (vuoto al primo giro)."""
    base = "file://" + os.path.abspath(radice)
    n = lambda a: pagine.get(a, "00")
    caps = capitoli(email)
    img = lambda f: f'{base}/img/manuale/{f}.jpg'
    indice = "".join(
        f'<li><a class="c" href="#{a}">{html.escape(t)}<span class="n">{n(a)}</span></a>'
        + "".join(f'<a class="v" href="#{b}">{html.escape(s)}<span class="n">{n(b)}</span></a>' for b, s, _, _ in passi) + "</li>"
        for a, t, _, passi in caps)
    for a, t in (("consigli", "Problemi frequenti"), ("funzioni", "Tutte le funzioni, dalla A alla Z")):
        indice += f'<li><a class="c" href="#{a}">{t}<span class="n">{n(a)}</span></a></li>'
    corpo = ""
    for a, t, intro, passi in caps:
        corpo += f'<section class="capitolo"><div class="fascia" id="{a}"><h2>{html.escape(t)}</h2><p>{html.escape(intro)}</p></div>'
        for b, s, figure, testo in passi:
            cls = "tre" if len(figure) > 1 and larga(figure[0][0]) else {0: "solo", 1: "una", 2: "due", 3: "tre"}[len(figure)]
            figs = "".join(f'<figure{" class=larga" if larga(f) else ""}><img src="{img(f)}" alt="{html.escape(d)}"><figcaption>{html.escape(d)}</figcaption></figure>' for f, d in figure)
            corpo += f'<section class="passo {cls}" id="{b}"><div><h3>{html.escape(s)}</h3>{testo.replace(chr(34) + "/pc", chr(34) + "https://polinav.it/pc")}</div>' + (f'<div class="figure">{figs}</div>' if figs else "") + "</section>"
        corpo += "</section>"
    faq = "".join(f'<div class="faq"><b>{html.escape(q)}</b><span>{html.escape(r)}</span></div>' for q, r in FAQ)
    righe = "".join(f'<tr><td>{html.escape(f)}</td><td>{html.escape(d)}</td><td>{c}</td><td><a href="#{a}">{n(a)}</a></td></tr>' for f, d, c, a in FUNZIONI)
    css = CSS.replace("FONT", base).replace("VERSIONE", VERSIONE_APP).replace("DATA", aggiornato)
    return f"""<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><title>PoliNav – Manuale d'uso dell'app</title><style>{css}</style></head><body>
<section class="copertina">
  <div class="marchio"><img src="{base}/img/bruno-polinav.jpg" alt=""><div><b>Poli<span>Nav</span></b><small>FLIGHT TRAINING NOTES</small></div></div>
  <div class="titolo">Manuale d'uso<br><span>dell'app</span></div>
  <p class="sotto">Tutte le funzioni, spiegate con le schermate: per studenti, docenti e amministrazione.</p>
  <div class="telefoni"><img src="{img('02-home-cadetto')}" alt=""><img src="{img('05-scheda-riquadri')}" alt=""><img src="{img('12-calcolatore-vento')}" alt=""></div>
  <div class="piede"><span>Versione {VERSIONE_APP} · {aggiornato}</span><span>polinav.it</span></div>
</section>
<section><h2>Indice</h2><p class="piccolo" style="margin:0 0 5mm">Le voci si possono toccare. Le schermate usano nomi e dati inventati.</p><ul class="indice">{indice}</ul>
<div class="nota">Questo manuale si aggiorna insieme al sito: l'ultima versione è sempre su <a href="https://polinav.it/manuale">polinav.it/manuale</a>. Su iPhone e iPad l'aspetto può cambiare un po'.<br><b>PoliNav è uno strumento didattico</b>: non usarlo per pianificare o condurre voli reali. Fanno fede AIP, manuali di volo e strumenti approvati.</div></section>
{corpo}
<section class="capitolo"><div class="fascia" id="consigli"><h2>Problemi frequenti</h2><p>Non trovi una risposta? Scrivi a {email} oppure usa Profilo → Suggerimenti per l'app.</p></div>{faq}</section>
<section class="capitolo"><div class="fascia" id="funzioni"><h2>Tutte le funzioni, dalla A alla Z</h2><p>Dove si trovano, chi le può usare e a che pagina sono spiegate.</p></div>
<table class="funzioni"><thead><tr><th>Funzione</th><th>Dove</th><th>Chi</th><th>Pag.</th></tr></thead><tbody>{righe}</tbody></table>
<p class="piccolo" style="margin-top:3mm">Il Comandante può fare anche tutto ciò che è segnato «Tutti»; la Torre può fare anche ciò che è segnato «Comandante».</p>
<p class="piccolo">© 2026 PoliNav · Bruno Polifroni. Vietata la riproduzione, anche parziale, senza autorizzazione scritta.</p></section>
</body></html>"""


def crea_pdf(radice, aggiornato, email, lingua="it"):
    """Rifà il PDF del manuale nella lingua chiesta se testo, figure o data sono cambiati. Restituisce (pagine, peso in byte)."""
    from pypdf import PdfReader, PdfWriter

    dest = os.path.join(radice, NOMI_PDF[lingua])
    immagini = os.path.join(radice, "img", "manuale" if lingua == "it" else "manual-en")
    figure = sorted({f for *_, passi in capitoli(email) for _, _, figs, _ in passi for f, _ in figs})
    ancore = [b for a, _, _, passi in capitoli(email) for b in [a] + [p[0] for p in passi]] + ["consigli", "funzioni"]
    assert len(ancore) == len(set(ancore)), "ancore doppie nel manuale"
    assert all(a in ancore for *_, a in FUNZIONI), [a for *_, a in FUNZIONI if a not in ancore]
    h = hashlib.sha256(_pagina_pdf(".", aggiornato, email, {}, lingua).replace(os.path.abspath("."), "").encode())
    for f in figure:
        h.update(open(os.path.join(immagini, f + ".jpg"), "rb").read())
    firma = "manuale-" + h.hexdigest()[:20]
    if os.path.exists(dest):
        r = PdfReader(dest)
        if (r.metadata or {}).get("/Keywords") == firma:
            return len(r.pages), os.path.getsize(dest)

    import inglese
    data = aggiornato if lingua == "it" else inglese.data(aggiornato)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        br = p.chromium.launch()
        pg = br.new_page()
        pagine, f_html, f_pdf = {}, os.path.join(tmp, "m.html"), os.path.join(tmp, "m.pdf")
        for _ in range(3):   # il primo giro scopre i numeri di pagina, il secondo li scrive nell'indice
            with open(f_html, "w", encoding="utf-8") as f:
                f.write(_pagina_pdf(radice, aggiornato, email, pagine, lingua))
            pg.goto("file://" + f_html)
            pg.evaluate("document.fonts.ready")
            rotte = pg.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.src)")
            assert not rotte, rotte
            pg.pdf(path=f_pdf, prefer_css_page_size=True, print_background=True, outline=True, tagged=True)
            r = PdfReader(f_pdf)
            nuove = {k.lstrip("/"): r.get_destination_page_number(d) + 1 for k, d in r.named_destinations.items()}
            if nuove == pagine:
                break
            pagine = nuove
        br.close()
        mancano = [a for a in ancore if a not in pagine]
        assert not mancano, f"ancore senza pagina: {mancano}"
        w = PdfWriter(clone_from=f_pdf)
        w.add_metadata({"/Title": "PoliNav – Manuale d'uso dell'app" if lingua == "it" else "PoliNav – App user manual", "/Author": "Bruno Polifroni", "/Subject": f"{'Versione' if lingua == 'it' else 'Version'} {VERSIONE_APP}, {data}", "/Keywords": firma})
        w.compress_identical_objects()
        w.write(dest)
    return len(PdfReader(dest).pages), os.path.getsize(dest)
