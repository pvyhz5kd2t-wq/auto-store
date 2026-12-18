# AUTO STORE Italia

Catalogo statico in italiano. Il sito non richiede servizi esterni per la navigazione. Le pagine HTML generate sono versionate. Modificare i dati in `source/catalog.json`, le guide in `source/guides.txt`, i modelli in `build.py` e l’interfaccia in `assets/`.

## Sviluppo

Dalla radice del repository, con Python 3.11 o successivo:

```sh
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Il generatore usa solo la libreria standard. Impostare SITE_URL con la radice HTTPS effettiva, SITE_OWNER e CONTACT_EMAIL con i dati pubblici autorizzati prima di generare una versione destinata alla pubblicazione. Il valore predefinito di SITE_URL è un'ipotesi basata sul percorso GitHub Pages. Il file robots.txt funziona solo alla radice dell'host. Per un sito in una sottocartella inviare direttamente sitemap.xml a Search Console.

## Verifica

```sh
node --check assets/app.js
python3 test_site.py
```

Il test usa Chromium nel PATH e Playwright Python (verificato con 1.62.0). Per i controlli WCAG automatici impostare AXE sul percorso di axe.min.js (verificato con axe-core 4.14.1). Il server di test usa la copia estratta da preview.zip. Lighthouse 13.9.0 può essere eseguito contro il server locale con il profilo mobile o desktop. Nessun test genera clic pubblicitari esterni.

## Catalogo e immagini

Gli ID sono stabili. Il catalogo contiene 28 schede, di cui 25 con collegamento commerciale attivo. Prima di aggiungere una voce, completare i campi editoriali, la categoria, almeno una guida collegata e i quattro WebP da 1080 px e la miniatura da 196 px. Verificare il tag e la destinazione con gli strumenti ufficiali. Sono ammessi solo link diretti Amazon.it con ASIN e tag corrispondenti.

Gli originali PNG e JPEG alla radice non hanno una licenza documentata. Non includerli nella distribuzione. Il campo photos conserva la corrispondenza storica senza il duplicato FURNITURE_5.PNG. Le illustrazioni generiche e la scena del lago sono state generate con IA per questo progetto. Per ogni prodotto la galleria usa quattro file WebP distinti. Ogni immagine è una singola illustrazione fotorealistica generata con IA. La seconda vista del martelletto di emergenza conserva il file precedente da 600 px, le altre 111 viste sono da 1080 px. I file assets/{id}.webp e assets/{id}-view2.webp fino a -view4.webp mostrano una panoramica, una seconda prospettiva, un dettaglio e un esempio d’uso. La miniatura assets/{id}-small.webp deriva dal primo fotogramma. Non sono fotografie dei modelli in vendita. Per aggiornare una galleria mantenere i nomi e le dimensioni, verificare le fonti e rivedere ogni fotogramma. Verificare con `python3 test_gallery.py` dopo la generazione di dist. Per eventuali foto autorizzate verificare anche i diritti di ridimensionamento, le regole di hosting e l’esatta variante. Non copiare materiali dalle pagine Amazon.

## Prima della pubblicazione

1. Verificare operatore, recapito, hosting, finalità, basi giuridiche, tempi di conservazione, destinatari, trasferimenti e obblighi fiscali. Aggiornare i testi legali per la gestione effettiva.
2. Confermare il sito nell’account Amazon Associates Italia, l’ID autostoreital-21 e la versione vigente delle condizioni. Verificare tutti i prodotti con gli strumenti ufficiali. Controllare le illustrazioni ed eventuali differenze rispetto alle varianti.
3. Rigenerare, ripetere i test e revisionare preview.zip. Solo dopo approvazione esplicita distribuire esclusivamente il contenuto di questo archivio, mai l’intero repository. Evitare di pubblicare la radice del branch con GitHub Pages. Nessuna automazione effettua il deploy.
4. Dopo la pubblicazione verificare HTTPS, canonical, immagini, sitemap e indicizzazione in Search Console. Configurare compressione e cache con rivalidazione se disponibili sull’hosting. Monitorare clic e ordini aggregati in Associates e query in Search Console. Rivedere ogni mese destinazioni, disponibilità, descrizioni e informative. Non effettuare acquisti di prova tramite i propri link.

## Origine degli ASIN e stato della verifica

Il Tracking ID confermato dal titolare è `autostoreital-21`. Il modulo `affiliate.py` genera il formato diretto da un ASIN e verifica URL, parametri, duplicati e corrispondenza con il catalogo. Eseguire `python3 -m unittest test_affiliate` prima della build. I quattordici ASIN iniziali sono estratti esclusivamente dalle URL storiche. I codici di link.amazon non sono ASIN. Il codice di esempio del proprietario serve esclusivamente per il test di formato.

Prima di associare un nuovo articolo, confermare su Amazon.it titolo, variante, ASIN e destinazione e registrare la fonte. Inserire l’ASIN confermato in asin e l’URL generata da affiliate_url(asin) in url. Conservare i parametri ufficiali di eventuali link esistenti. Il controllo locale non certifica disponibilità, diritti sulle foto o attribuzione delle commissioni. Non usare URL di ricerca come se fossero schede di prodotti.

Le dodici schede aggiuntive usano gli ultimi URL forniti dal titolare. Il campo guide_topic le collega a tre guide tematiche. Quando si attiva una voce, verificare che esistano la categoria, gli asset e almeno un collegamento da una guida. Aggiornare i test sui conteggi e generare da zero l’archivio per escludere eventuali pagine obsolete.

## Verifica manuale con Creators API

Per un account autorizzato con credenziali UE versione 3.2, configurare AMAZON_CREATORS_CLIENT_ID e AMAZON_CREATORS_CLIENT_SECRET tramite il gestore dei segreti per api.amazon.co.uk. Non inserire le credenziali nei file del progetto. L’integrazione è separata dal sito statico.

- `python3 creators.py aspirapolvere-severin` richiede il titolo relativo all’ASIN tramite GetItems.
- `python3 creators.py supporto-lisen` richiede il titolo per il codice B0CGHNQ53C.
- Confrontare manualmente modello e variante. Una ricerca per nome non dimostra la destinazione di un link breve. L’output è solo per la verifica, non viene scritto su disco né inserito nel sito.
- `python3 -m unittest test_affiliate test_creators` usa risposte simulate, senza accesso al marketplace.

Riferimenti: [autenticazione](https://affiliate-program.amazon.com/creatorsapi/docs/en-us/get-started/using-curl), [accordo](https://programma-affiliazione.amazon.it/help/operating/agreement) e [politiche](https://programma-affiliazione.amazon.it/help/operating/policies). Le condizioni di licenza vietano la memorizzazione locale delle immagini pubblicitarie dei prodotti. Anche la memorizzazione dei link alle immagini è limitata a 24 ore. Non copiare tali file nell’archivio statico.

## Anteprima privata senza server

Dopo `python3 build.py`, esegui `python3 preview_offline.py /tmp/Auto-Store.html`. Apri il file scaricato in un browser con JavaScript abilitato. CSS, illustrazioni e pagine sono inclusi nel file. Solo i collegamenti esterni richiedono Internet. La navigazione tramite hash e il noindex sono riservati all’anteprima. Non distribuire questo file come sito pubblico.


## Controlli prima del rilascio del catalogo a 28 articoli

- Le tre destinazioni sostituite (LISEN B0CGHNQ53C, Mohard B0GT8WXCWH e portabicchieri B0B77H2GFC) richiedono conferma di titolo, variante, tipo di fissaggio e uso automobilistico prima di riattivare la vendita. Le illustrazioni indicano cosa misurare. Non attribuire caratteristiche delle vecchie varianti a quelle nuove.
- Le schede di sicurezza non certificano conformità o idoneità. Confermare in particolare il giubbotto e il martelletto, i cui URL mobili non contengono il nome commerciale.
- Il pacchetto di revisione non contiene i materiali fotografici originali. Le immagini generiche in WebP sono illustrative, non fotografie dei modelli.
- Per le pagine legali completare i dati pubblici del gestore e le condizioni effettive del fornitore di hosting prima di pubblicare. La build di revisione mostra esplicitamente le informazioni non confermate.

## Revisione commerciale

Le schede con review_guide restano consultabili e aprono un approfondimento al posto di Amazon. I link originali sono conservati solo nel catalogo sorgente. Per riattivare una scheda, controllare modello, variante e uso previsto, registrare la URL SiteStripe verificata e l’ASIN, eliminare review_guide e rieseguire build e test. Il collegamento breve da solo non conferma il tag. Non automatizzare clic sui link commerciali.

Prima della pubblicazione definire SITE_URL, SITE_OWNER, CONTACT_EMAIL, BUSINESS_DETAILS (dati pubblici applicabili) e HOST_PRIVACY (fornitori, log, conservazione, destinatari e trasferimenti). Non inserire dati riservati. Rivedere le pagine legali generate e i testi sul trattamento dei dati. Distribuire soltanto i file di preview.zip dopo approvazione, mai la radice del repository o il documento offline.

La CSP nel documento protegge le pagine statiche. Se il provider permette di configurare intestazioni, impostare anche Content-Security-Policy: frame-ancestors 'none', X-Content-Type-Options: nosniff e Permissions-Policy: camera=(), microphone=(), geolocation=(). Verificare le intestazioni sull'host effettivo. Su GitHub Pages in sottocartella usare la sitemap assoluta in Search Console; robots.txt opera soltanto dalla radice del dominio.
