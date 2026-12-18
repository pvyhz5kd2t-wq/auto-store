"""Build static pages and an allowlisted release archive. Run from the repository root."""
import json
import os
import re
import zipfile
from html import escape
from pathlib import Path
from affiliate import validate

BASE = os.getenv('SITE_URL', 'https://pvyhz5kd2t-wq.github.io/auto-store/').rstrip('/') + '/'
if not re.fullmatch(r'https://(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[a-zA-Z0-9_-]+)*/', BASE):
    raise ValueError('SITE_URL non valido')
# Public contact confirmed by the administrator. No tax or legal status implied.
SITE_OWNER = 'Vezetiu Andrei'
CONTACT_EMAIL = 'vezetiuandrei@gmail.com'
EMAIL = os.getenv('CONTACT_EMAIL', CONTACT_EMAIL)
assert not EMAIL or re.fullmatch(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]+', EMAIL)
OWNER = escape(os.getenv('SITE_OWNER', SITE_OWNER).strip())
BUSINESS = escape(os.getenv('BUSINESS_DETAILS', '').strip())
PROVIDER = 'Cloudflare Pages' if os.getenv('PAGES_BUILD') == '1' else 'GitHub Pages'
HOST_INFO = escape(os.getenv('HOST_PRIVACY', 'GitHub Pages registra gli indirizzi IP dei visitatori per motivi di sicurezza. I tempi di conservazione dei log sono stabiliti da GitHub secondo la propria informativa sulla privacy. Il gestore del sito non stabilisce la durata di questi log.').strip())

items = json.loads(Path('source/catalog.json').read_text())
validate(items)
products = {p['id']: p for p in items if p['url']}
guides = {}
for block in Path('source/guides.txt').read_text().strip().split('\n\n'):
    head, *sections = block.splitlines()
    slug, title, ids = head.split('|')
    guides[slug] = (title, ids.split(), [s.split('|') for s in sections])

# General buying advice is independent of commercial listings.
for group, slug, title in [
    ('Comfort', 'comfort-abitacolo', 'Coprisedile e portabicchieri, come prendere le misure'),
    ('Sicurezza', 'dotazioni-emergenza', 'Dotazioni di emergenza in auto, cosa verificare'),
    ('Viaggio', 'accessori-da-viaggio', 'Organizzare una partenza con bagagli e tablet'),
]:
    topics = [(p['guide_topic'],p['description']) for p in items
              if p.get('guide_topic') and p['category']==group]
    if topics:
        guides[slug] = (title, [p['id'] for p in items if p.get('guide_topic') and p['category']==group], topics)

categories = {
    'Tecnologia': 'Supporti e alimentazione per lo smartphone in viaggio.',
    'Organizzazione': 'Soluzioni per tenere in ordine sedili, documenti e bagagliaio.',
    'Pulizia': 'Accessori per la cura degli interni, dei tappetini e dei cerchi.',
    'Comfort': 'Idee per la seduta, la protezione dal sole e la sosta invernale.',
    'Sicurezza': 'Visibilità, segnalazione e controlli da fare prima di mettersi in viaggio.',
    'Viaggio': 'Accessori per le soste, i passeggeri e i documenti da portare con te.'
}
icons = {
    'Tutti': 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
    'Tecnologia': 'M13 2 4 14h7l-1 8 10-13h-8z',
    'Organizzazione':'M3 7l9-4 9 4v10l-9 5-9-5zM3 7l9 5 9-5M12 12v10M8 5l9 5',
    'Pulizia':'M10 3Q10 12 2 13Q10 14 10 22Q11 14 19 13Q11 12 10 3ZM19 2v6M16 5h6',
    'Comfort':'M5 3h3l3 11h8q2 0 2 3v1H9Q7 18 6 14zM4 21h16',
    'Sicurezza':'M12 2 3 6v5q0 7 9 11 9-4 9-11V6zM8 12l3 3 5-6',
    'Viaggio':'M3 7h18v13H3zM8 7V4h8v3M7 7v13M17 7v13',
    'heart':'M12 21 3 12C-2 5 7 0 12 6 17 0 26 5 21 12Z',
    'book':'M12 6Q8 3 2 4v15q6-1 10 2 4-3 10-2V4q-6-1-10 2v15',
    'search':'M17 17l5 5M19 11a8 8 0 1 1-16 0 8 8 0 1 1 16 0',
    'out':'M6 18 18 6M6 6h12v12',
    'info':'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 11v6M12 7v.3',
}
def icon(name):
    return f'<svg width="18" height="18" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"><path d="{icons[name]}"/></svg>'

files = set()
gallery = json.loads(Path('source/gallery.json').read_text())
if set(gallery) != set(products) or any(len(v) != 3 for v in gallery.values()):
    raise ValueError('Expected three schematic views per product')
files.update(f'assets/{key}-view{i}.svg' for key in gallery for i in range(2, 5))
pages = []
def write(path, data):
    f = Path(path)
    f.parent.mkdir(exist_ok=True, parents=True)
    f.write_text(data.strip()+'\n')
    files.add(path)

links = {'chi-siamo':'Chi siamo', 'contatti':'Contatti', 'privacy':'Privacy e cookie','affiliazione':'Affiliazione','note-legali':'Note legali'}
notice = 'In qualità di Affiliato Amazon io ricevo un guadagno dagli acquisti idonei.'
def page(route, title, desc, body, kind='WebPage', listed=None):
    root = '../' * route.count('/') or './'
    canonical = BASE + route
    verification = '<meta name="google-site-verification" content="Mc6ZcGbwWieDj5E97bfYIT6g8jh5ASi6nLAADXX7QqI" />\n' if route == '' else ''
    pages.append(canonical)
    label = escape(title+' | AUTO STORE Italia')
    desc = escape(desc)
    schema = {'@context':'https://schema.org','@type':kind,'name':title,'url':canonical,'inLanguage':'it'}
    if listed:
        schema['mainEntity']={'@type':'ItemList','itemListElement':[
            {'@type':'ListItem','position':i,'url':BASE+'prodotti/'+k+'/','name':products[k]['title']}
            for i,k in enumerate(listed,1)]}
    if kind=='Article':
        schema.update(headline=title, author={'@type':'Organization','name':'AUTO STORE Italia'},image=BASE+'assets/social.jpg')
    logo='<a class="logo" href="@/"><img src="@/assets/mark.svg" alt="" width="38" height="36">AUTO STORE <span>Italia</span></a>'
    nav=''.join(f'<a href="@/{slug}/">{s}</a>' for slug,s in links.items())
    catnav = ''.join(f'<a href="@/categorie/{cat.lower()}/">{cat}</a>' for cat in categories)
    header = '' if not route else f'<nav class="crumb" aria-label="Percorso"><a href="@/">Home</a> / {escape(title)}</nav>'
    write(route+'index.html', f'''<!doctype html>
<html lang="it"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; base-uri 'none'; connect-src 'self'; form-action 'self'; script-src 'self'; style-src 'self'; img-src 'self'; object-src 'none'; frame-src 'none'">
{verification}<title>{label}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}"><link rel="icon" href="@/assets/mark.svg">
<meta property="og:title" content="{label}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{BASE}assets/social.jpg"><meta property="og:url" content="{canonical}">
<meta property="og:type" content="{'article' if kind=='Article' else 'website'}"><meta property="og:locale" content="it_IT">
{'<meta name="robots" content="noindex,follow">' if route=='preferiti/' else ''}
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#102343">
<link rel="stylesheet" href="@/assets/style.css?v=gallery3"><script defer src="@/assets/app.js?v=gallery3"></script>
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head>
<body id="top"><a class="skip" href="#main">Vai al contenuto</a>
<header><div class="wrap bar">{logo}
<form action="@/" role="search">{icon('search')}<input type="search" name="q" placeholder="Cerca un accessorio…" aria-label="Cerca un accessorio"></form>
<nav><a href="@/guide/">{icon('book')} Guide</a><a href="@/preferiti/" aria-label="Preferiti">{icon('heart')} <span>Preferiti</span><b id="total" hidden></b></a></nav></div></header>
<main class="wrap" id="main">{header}{body}</main>
<footer><div class="wrap"><a class="up" href="#top">Torna su ↑</a>{logo}
<p>{notice}</p><nav aria-label="Categorie del catalogo">{catnav}</nav><nav aria-label="Informazioni">{nav}</nav><small>© 2026 AUTO STORE Italia</small></div></footer>
<dialog aria-label="Galleria del prodotto">
<div class="gallery-top"><strong>Illustrazioni generate · indicative</strong><button class="close" aria-label="Chiudi" autofocus>×</button></div>
<img src="@/assets/mark.svg" alt="" width="400" height="320" draggable="false">
<div class="gallery-controls"><button class="prev" aria-label="Immagine precedente">←</button><output aria-live="polite"></output><button class="next" aria-label="Immagine successiva">→</button></div>
<p class="gallery-caption"></p>
</dialog>
<p id="status" role="status"></p>
</body></html>'''.replace('@/', root))

def disclosure():
    return f'<aside>{icon("info")}<span>{notice} <a href="@/affiliazione/">Scopri di più</a></span></aside>'

def amazon(p, detail=False):
    guide = p.get('review_guide')
    if guide:
        if guide not in guides:
            raise ValueError(guide)
        if detail:
            return f'<a class="cta editorial" href="@/guide/{guide}/">Leggi la guida →</a>'
        return f'<a class="cta editorial" href="@/prodotti/{p["id"]}/">Cosa verificare →</a>'
    return f'<span class="paid-notice">Pubblicità · Link affiliato</span><a class="cta" aria-label="Vedi su Amazon, {p["title"]} (pubblicità, link affiliato)" href="{escape(p["url"])}" target="_blank" rel="noopener sponsored" referrerpolicy="strict-origin">Vedi su Amazon {icon("out")}</a>'

def media(p, detail=False):
    alt = escape(p.get('alt',p['title']))
    views = ' '.join(f'@/assets/{p["id"]}-view{i}.svg' for i in range(2, 5))
    captions = escape(json.dumps(['Panoramica', *gallery[p['id']]], ensure_ascii=False))
    priority = 'loading="eager" fetchpriority="high"' if detail else 'loading="lazy"'
    variants = '' if detail else f"""srcset="@/assets/{p['id']}-small.webp 196w, @/assets/{p['id']}.webp 330w" sizes="(max-width:540px) 32vw, 205px" """
    return f'''<div class="media"><button class="zoom" data-views="{views}" data-captions="{captions}" data-title="{escape(p['title'])}" aria-haspopup="dialog" aria-label="Ingrandisci illustrazione di {p['title']}"><img {variants}{priority} src="@/assets/{p['id']}.webp" width="330" height="330" alt="Illustrazione indicativa, {alt}"></button>
<button class="save" aria-label="Salva {p['title']}" aria-pressed="false">{icon('heart')}</button></div>'''

def card(k):
    p=products[k]
    more = '' if p.get('review_guide') else f'<a class="more" href="@/prodotti/{k}/" aria-label="Scopri i dettagli → {p["title"]}">Scopri i dettagli →</a>'
    return f'''<article class="card" data-id="{k}" data-category="{p['category']}" data-search="{escape(p['name'])} {p['asin'] or ''}">{media(p)}
<div class="details"><small>{p['category']}</small><h3><a href="@/prodotti/{k}/">{p['title']}</a></h3>
<p>{p['summary']}</p>{amazon(p)}{more}</div></article>'''

def grid(ids):
    return '<div class="grid">'+''.join(map(card,ids))+'</div>'

def catalogue(ids, mode):
    return f'''<section data-mode="{mode}"><div class="heading"><h2 id="catalogo">Accessori { 'in evidenza' if mode=='home' else 'selezionati' }</h2>
<span id="count" aria-live="polite">{len(ids)} prodotti</span></div>
{filters if mode=="home" else ''}{disclosure()}
<p class="note">Illustrazioni indicative. Verifica foto, variante e disponibilità su Amazon.it.</p>
{grid(ids)}<div id="empty" hidden><h3>{'Nessun preferito salvato' if mode=='saved' else 'Nessun prodotto trovato'}</h3><a href="@/#catalogo">Mostra tutti i prodotti</a></div>
<button id="more" hidden>Mostra altri prodotti</button></section>'''

def reading(slugs):
    return '<div class="reading">'+''.join(f'<a href="@/guide/{s}/">{guides[s][0]} <span>→</span></a>' for s in slugs)+'</div>'

filters='<nav class="filters" aria-label="Categorie">'+''.join(
    f'<a data-filter="{c}" href="{("#catalogo" if c=="Tutti" else "@/categorie/"+c.lower()+"/")}">{icon(c)}{c}</a>'
    for c in ['Tutti',*categories])+'</nav>'
hero='''<section class="hero"><picture><source media="(max-width:650px)" srcset="assets/lago-small.webp"><img src="assets/lago.webp" width="1800" height="693" fetchpriority="high" alt=""></picture>
<div><small><i></i> AUTO STORE ITALIA</small><h1>Accessori auto per<br>ogni viaggio.</h1>
<p>Idee pratiche per la tua auto, dalla città alle lunghe distanze.</p></div></section>'''
order=list(dict.fromkeys(['organizer-athlon','aspirapolvere-severin','cuscino-fortem','caricatore-belkin',*products]))
order.sort(key=lambda k: bool(products[k].get('review_guide')))
page('', 'Accessori auto utili per ogni viaggio','Accessori per comfort, pulizia, organizzazione, tecnologia, sicurezza e viaggio. Confronta le soluzioni e verifica prezzi e disponibilità su Amazon.it.',
     hero+catalogue(order,'home')+'<div class="heading"><h2>Guide per la tua auto</h2><a href="guide/">Tutte le guide →</a></div>'+reading(list(guides)[:4]),'CollectionPage',order)
page('preferiti/', 'Preferiti','Ritrova gli accessori che hai salvato in questo browser.', '<h1>Preferiti</h1><p>Salvati solo in questo browser.</p><noscript>Attiva JavaScript per filtrare i preferiti.</noscript>'+catalogue(order,'saved'))
for cat, desc in categories.items():
    ids=[k for k in products if products[k]['category']==cat]
    page('categorie/'+cat.lower()+'/',cat+' per auto',desc, f'<h1>{cat} per auto</h1><p>{desc}</p>'+catalogue(ids,'category'),'CollectionPage',ids)

for k,p in products.items():
    cat=p['category']
    related=[s for s,g in guides.items() if k in g[1]]
    alternatives=[j for j in products if j!=k and products[j]['category']==cat][:3]
    note = ('ASIN {0}. Destinazione e compatibilità con l’auto in verifica.'.format(p['asin'])
            if p.get('review_guide') else 'Controlla foto, prezzo e disponibilità su Amazon.it. ASIN '+p['asin'])
    body=f'''<section class="product" data-id="{k}"><div>{media(p,True)}<p class="note">Illustrazione indicativa. La variante reale può differire.</p></div>
<div><a href="@/categorie/{cat.lower()}/">{cat}</a><h1>{p['title']}</h1><p>{p['summary']}</p>
<h2>Prima dell’acquisto</h2><p>{p['check']}</p>{disclosure()}{amazon(p,True)}
<p class="note">{note}</p></div></section>
<h2>Domande frequenti</h2><details><summary>{p['question']}</summary><p>{p['answer']}</p></details>
<details><summary>Dove trovo le condizioni di vendita?</summary><p>Consulta su Amazon.it la variante scelta, il venditore, la consegna e le condizioni di reso prima di ordinare.</p></details>
<h2>Guide correlate</h2>{reading(related)}<h2>Altre idee per la tua auto</h2>{grid(alternatives)}'''
    meta = p['summary'] + (' Compatibilità da verificare.' if p.get('review_guide') else ' Consulta i consigli per la scelta.')
    page('prodotti/'+k+'/',p.get('seo', p['title']),meta,body,'ItemPage')

page('guide/', 'Guide per la tua auto','Consigli per scegliere gli accessori, proteggere gli interni e organizzare i viaggi.', '<h1>Guide per la tua auto</h1>'+reading(guides),'CollectionPage')
for s,(title,ids,sections) in guides.items():
    article=''.join(f'<h2>{h}</h2><p>{t}</p>' for h,t in sections)
    if not ids:
        article += '<h2>Continua a leggere</h2>'+reading(['lungo-viaggio','bagagliaio'])
        page('guide/'+s+'/',title,sections[0][1].split('. ')[0]+'.',f'<article class="text"><a href="@/guide/">Tutte le guide</a><h1>{title}</h1>{article}</article>','Article')
        continue
    page('guide/'+s+'/',title,sections[0][1].split('. ')[0]+'.',f'<article class="text"><a href="@/guide/">Tutte le guide</a><h1>{title}</h1>{article}</article><h2>Accessori da valutare</h2>'+disclosure()+'<p class="note">Illustrazioni indicative.</p>'+grid(ids),'Article')

contact = f'<a href="mailto:{EMAIL}">{EMAIL}</a>' if EMAIL else 'Recapito in attesa di conferma.'
owner = OWNER or 'Identità del gestore in attesa di conferma.'
identity = f'<p>Amministratore del sito: {owner}</p><p>Contatto pubblico e privacy (GDPR) — {contact}</p>'
controller = escape(os.getenv('PRIVACY_CONTROLLER', '').strip())
controller_info = f'<h2>Titolare del trattamento</h2><p>{controller}</p>' if controller else ''
legal = {
    'chi-siamo': f'''{identity}<p>AUTO STORE Italia raccoglie idee per la cura dell’auto e per gli spostamenti quotidiani. Organizziamo la selezione per uso, spazio disponibile e compatibilità.</p><h2>Come lavoriamo</h2><p>Le schede riassumono le informazioni disponibili nel catalogo e propongono controlli pratici prima dell’acquisto. Non sono prove su strada o recensioni di acquirenti. Le illustrazioni generate con IA rappresentano il tipo di accessorio. Per riconoscere il modello esatto consulta la scheda del venditore.</p>''',
    'affiliazione': f'''<p>{notice}</p><p>Il sito gestito da {owner} contiene link di affiliazione ad Amazon.it. AUTO STORE Italia non è un negozio Amazon.</p><p>I pulsanti “Vedi su Amazon” sono link di affiliazione e aprono Amazon in una nuova scheda. Se segui un link e fai un acquisto idoneo, Amazon può riconoscerci una commissione. Il codice affiliato è autostoreital-21. La commissione non comporta un costo aggiuntivo per te. Verifica sempre variante, venditore e condizioni nella pagina di destinazione.</p><h2>Prezzi e ordini</h2><p>La vendita avviene su Amazon.it. I prezzi e le disponibilità possono cambiare. Le immagini sono illustrazioni indicative generate con IA. Controlla le fotografie del modello sulla pagina Amazon prima di acquistare. Per conoscere le condizioni applicabili consulta la pagina dell’offerta al momento dell’acquisto.</p>''',
    'contatti': f'{identity}<p>Scrivi per chiedere una correzione, segnalare un problema o esercitare i tuoi diritti sui dati personali.</p><p>Per una segnalazione indica il titolo della pagina e, se presente, l’ASIN. Per gli ordini rivolgiti al venditore tramite il tuo account Amazon. Non inviare dati di pagamento.</p>',
    'privacy': f'''{controller_info}<h2>Amministrazione e contatti privacy</h2>{identity}
<h2>Navigazione e ricerca</h2><p>Per mostrare le pagine, {PROVIDER} riceve l’indirizzo IP, la risorsa richiesta e informazioni tecniche del browser. Senza questi dati la pagina non può essere consegnata. La finalità è rendere disponibile il catalogo e proteggerlo da abusi, sulla base del legittimo interesse alla continuità e alla sicurezza del servizio.</p>
<p>La ricerca nella pagina iniziale avviene nel browser. Dalle altre pagine il testo cercato può apparire nell’URL, nella cronologia e nei log tecnici. Non inserire dati personali nella ricerca.</p>
<h2>Richieste via email</h2><p>Scrivere è facoltativo. Il titolare usa il tuo indirizzo, il messaggio e gli eventuali allegati per risponderti, sulla base del legittimo interesse a gestire le segnalazioni. Senza un recapito non può risponderti. Per le richieste di esercizio dei diritti la base è l’adempimento degli obblighi di legge applicabili. Evita dati di pagamento e documenti non richiesti.</p>
<p>La corrispondenza viene conservata fino alla chiusura della richiesta e, se necessario, per il periodo imposto dalla legge o indispensabile per la tutela di diritti in caso di controversia.</p>
<h2>Cookie e preferiti</h2><p>Il codice del sito non imposta cookie pubblicitari o di analisi e non usa Google Analytics o Meta Pixel. Non ci sono newsletter, profilazione o decisioni automatizzate del gestore.</p>
<p>Quando premi il cuore, il sito salva nel tuo browser gli identificativi degli accessori nella voce auto-store:preferiti di localStorage. Il salvataggio tecnico serve solo a mantenere la lista che hai richiesto, nel legittimo interesse a fornire questa funzione. È facoltativo e non ha scadenza automatica. Puoi togliere un articolo con il cuore o cancellare i dati del sito dal browser per eliminare anche la voce vuota. Se blocchi la memoria locale puoi consultare il catalogo, ma la lista potrebbe non essere conservata.</p>
<h2>Link di affiliazione Amazon</h2><p>Il catalogo non incorpora script o immagini di Amazon. Quando apri un link affiliato, il browser comunica ad Amazon.it dati tecnici come l’indirizzo IP e l’URL con il codice affiliato del sito. Il browser può anche indicare ad Amazon il dominio di provenienza, senza il percorso della pagina né i termini di ricerca. La lista dei preferiti non viene trasmessa. Amazon può usare cookie e altre tecnologie per attribuire gli acquisti idonei e gestire il proprio servizio. Consulta le informative sulla privacy e sui cookie di Amazon.it e gestisci le preferenze su Amazon. Il gestore può consultare i report di affiliazione per verificare le commissioni. Non gestisce ordini né pagamenti dei clienti.</p>
<h2>Destinatari e trattamento internazionale</h2><p>{'GitHub' if PROVIDER == 'GitHub Pages' else PROVIDER} fornisce l’hosting e Google (Gmail) gestisce la posta elettronica. I fornitori possono trattare dati anche negli Stati Uniti. Per informazioni sulle garanzie applicabili e per richiederne copia puoi scrivere al titolare.</p>
<h2>I tuoi diritti</h2><p>Puoi chiedere accesso, rettifica, cancellazione, limitazione e, quando prevista, portabilità. Puoi opporti per motivi legati alla tua situazione particolare ai trattamenti basati sul legittimo interesse. Scrivi a {contact}.</p><p>Puoi presentare reclamo all’autorità competente per la protezione dei dati, anche nel luogo di residenza abituale, di lavoro o della presunta violazione, ove previsto dal GDPR. In Italia puoi rivolgerti al Garante per la protezione dei dati personali e in Moldova al Centrul Național pentru Protecția Datelor cu Caracter Personal.</p>''',
    'note-legali':f'<h2>Gestore del sito</h2>{identity}<h2>Contenuti e responsabilità</h2><p>AUTO STORE Italia è un sito editoriale indipendente finanziato tramite link di affiliazione. Non vende direttamente prodotti. I marchi citati appartengono ai rispettivi titolari. Questo sito non gestisce pagamenti, spedizioni o resi. Per accessori di sicurezza, la presenza nel catalogo non attesta omologazione, conformità o idoneità per una specifica vettura. Le indicazioni generali non sostituiscono il manuale del veicolo o le istruzioni del produttore. Per installazione, uso e sicurezza verifica la documentazione della variante acquistata.</p>'
}
if BUSINESS:
    legal['note-legali'] += f'<h2>Dati del gestore</h2><p>{BUSINESS}</p>'
if HOST_INFO:
    legal['privacy'] += f'<h2>Hosting, destinatari e conservazione</h2><p>{HOST_INFO}</p>'
for slug,label in links.items():
    page(slug+'/', label, label+' di AUTO STORE Italia. Informazioni sul sito e sulla selezione degli accessori.',f'<article class="text"><h1>{label}</h1>{legal[slug]}</article>')
write('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml')
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
      ''.join(f'<url><loc>{escape(url)}</loc></url>\n' for url in pages if url!=BASE+'preferiti/')+'</urlset>')
files.update('assets/'+name for name in ['app.js','style.css','mark.svg','lago.webp','lago-small.webp','social.jpg']+[k+'.webp' for k in products]+[k+'-small.webp' for k in products])
with zipfile.ZipFile('preview.zip','w',zipfile.ZIP_DEFLATED) as z:
    for filename in sorted(files):
        z.write(filename)
print('Verificare prima del lancio: regime fiscale e forma giuridica, indirizzo, hosting commerciale, trasferimenti e rappresentante UE.')
print(len(pages),'pages, preview.zip for review only.', BASE)
if not HOST_INFO:
    print("Missing HOST_PRIVACY. Complete hosting information before publication.")
if not OWNER or not EMAIL:
    print('Missing SITE_OWNER or CONTACT_EMAIL. Do not publish.')
