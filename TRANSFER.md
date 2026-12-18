# AUTO STORE Italia — verificare locală din 18 decembrie 2026

Bază fix/amazon-origin-privacy la 760384532e1ece05b689752cd176bd43d6e7bfec. Reconstrucție din cod, README.md, PAGES.md și sursele de mai jos. Publicarea rămâne oprită. Nu seta APPROVED_COMMIT. Nicio confirmare de cont sau avizare juridică.

## Reproducere fără publicare

Cu Python 3.11+, Playwright și Chromium în /usr/bin, din rădăcină, în afara CI, cu dist rezervat generatorului, rulează

```sh
node --check assets/app.js
python3 -m unittest test_affiliate test_creators
SITE_URL=https://auto-store-ex0.pages.dev python3 pages_build.py
python3 -c 'import pathlib,test_site; test_site.check_site(pathlib.Path("dist").resolve())'
python3 verify_pages.py
```

10 teste unitare, 55 pagini, 330 configurații, 25 URL-uri distincte. Testul suplimentar citește numai dist și catalogul, cu rețeaua browserului blocată. HTML-ul versionat pentru GitHub Pages este separat. Nu încărca rădăcina proiectului.

## Republica Moldova

[Legea 228/2025](https://www.legis.md/cautare/getResults?doc_id=150415&lang=ro), art. I, cap. 10⁴ și anexa, și [explicația MDED](https://mded.gov.md/legea-freelancerilor-a-intrat-in-vigoare-inregistrare-online-taxe-simple-si-protectie-sociala/) descriu regimul din 2026. Pentru un antreprenor independent înregistrat și eligibil, impozitul unic este 15% până la 1.200.000 MDL anual și 35% pe excedent. Plata lunară se face până pe 25 luna următoare. Verifică și eventuala diferență anuală pentru asigurarea medicală.

Anexa consultată include 63.1 (portaluri web) și 73.20 (studii de piață), fără 73.1 (publicitate). Plata pentru cumpărături atribuite poate remunera promovarea. Simplul fapt că există un portal nu stabilește natura prestației. Nu aplica automat cotele. Trebuie verificată forma consolidată în vigoare la data veniturilor și situația reală a titularului. Păstrează contractul cu entitatea plătitoare, rapoartele, extrasele și justificările conversiei valutare.

Întrebare pregătită pentru SFS, netrimisă

> Un rezident al Republicii Moldova administrează regulat un catalog editorial propriu în italiană. Nu vinde bunuri și primește comisioane de la entitatea Amazon din contract pentru cumpărări atribuite linkurilor. Ce cod CAEM și formă de înregistrare se aplică? Este admis capitolul 10⁴? Cum se tratează TVA și locul prestării, documentarea încasărilor în EUR, cursul de schimb, eventualele rețineri externe și obligațiile sociale și medicale dacă regimul nu se aplică?

## Date personale

Aplicabilitatea art. 3 alin. (2) GDPR este probabilă pentru oferta orientată spre Italia, inclusiv gratuită. Documentează evaluarea conform [EDPB 3/2018](https://www.edpb.europa.eu/our-work-tools/our-documents/guidelines/guidelines-32018-territorial-scope-gdpr-article-3-version_en). Dacă se aplică, analizează art. 27 înainte de lansare. Prelucrarea regulată a cererilor web face greu de justificat excepția ocazională. Dacă este obligatoriu, desemnează în scris reprezentantul UE și include contactul în informare.

Codul păstrează local favoritele solicitate, fără expirare automată. Căutarea între pagini poate expune q în loguri. Documentează minimizarea și interesul legitim. Conform [Garante](https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/9677876), stocarea strict necesară funcției cerute poate fi exceptată de la consimțământ. Recontrolează cookie-urile și scripturile introduse de hosting înainte de a decide asupra bannerului.

Confirmă datele publice ale operatorului, temeiurile, retenția efectivă, procedura pentru drepturi, rolurile Cloudflare și Gmail și garanțiile aplicabile transferurilor. Distinge accesul direct al titularului din Moldova de transmiterea către furnizori separați. Verifică aplicarea legii moldovenești 195/2024 cu [CNPDCP](https://datepersonale.md/). Textul implicit CF_HOST_PRIVACY nu dovedește termene sau garanții contractuale.

## Cloudflare Pages

121 fișiere inclusiv 404 și _headers, maximum 167.664 octeți, sub [limitele Free](https://developers.cloudflare.com/pages/platform/limits/) de 20.000 fișiere și 25 MiB per fișier. [Acordul](https://www.cloudflare.com/terms/) consultat nu indică o interdicție generală a afilierii. Nu colecta date de card pe Free. Verifică [DPA](https://www.cloudflare.com/cloudflare-customer-dpa/) și [retenția](https://www.cloudflare.com/privacypolicy/) pentru serviciile efective. Planul, facturarea, setările și răspunsurile hostului rămân neconfirmate. Urmează PAGES.md numai cu aprobare separată.

## Amazon Italia

[Acord](https://programma-affiliazione.amazon.it/help/operating/agreement) și [politici](https://programma-affiliazione.amazon.it/help/operating/policies). Declarația italiană apare pe toate paginile de catalog și informare. Linkurile active au etichetă publicitară, sponsored, noopener, strict-origin și tag autostoreital-21. Originea poate fi transmisă fără cale sau căutare. Verifică recunoașterea sursei de către Amazon. Nu automatiza clicuri. Confirmă în Associates domeniul exact, participarea, tagul, datele fiscale și de plată, precum și fiecare ASIN și variantă. Păstrează suspendate supporto-lisen, supporto-mohard și portabicchieri-aggiuntivo.

## Acces Cloud

Nu există lista nominală a celor 14 domenii în materialele recuperate. Testele vizează surse identificate separat. Au răspuns Legis, MDED, ASP, CNAS, CNAM, MF, CNPDCP, EDPB, Garante, Cloudflare și Amazon Associates. SFS a returnat 403, EUR-Lex 202 fără text utilizabil, iar proxy-ul a refuzat conexiunea către auto-store-ex0.pages.dev și freelancing.gov.md. Aceste rezultate nu confirmă starea publicării.
