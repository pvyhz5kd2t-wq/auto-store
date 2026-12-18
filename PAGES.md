# AUTO STORE Italia — migrare propusă, fără publicare

Pentru test local folosește Python 3.11+ și comanda `SITE_URL=https://auto-store.invalid python3 pages_build.py`. Domeniul .invalid este rezervat testelor. Rezultatul dist/ este temporar. Verifică prin `python3 -c 'import pathlib,test_site; test_site.check_site(pathlib.Path("dist").resolve())'` cu Chromium și Playwright instalate. Generatorul obișnuit și preview.zip rămân pentru GitHub Pages.

## Numai după aprobare explicită

1. Verifică limitele și termenii curenți Pages Free, eligibilitatea comercială, protecția datelor, logurile și transferurile. Confirmă informațiile din privacy. Poți preciza detaliile furnizorului în CF_HOST_PRIVACY. Nu activa analytics, Zaraz, Rocket Loader, modificarea adreselor mail sau inserări de scripturi. Lasă dezactivate serviciile plătite.
2. GitHub rămâne sursa. Folosește o ramură protejată release-pages din versiunea aprobată. Acordă integrarea GitHub doar acestui depozit. Crearea unui proiect conectat poate declanșa imediat o publicare. Dezactivează deployment-urile de preview pentru celelalte ramuri. Nu încărca secrete în mediul de build.
3. Pages Git integration, Production branch release-pages, preset None, root rădăcina repo, build command `python3 pages_build.py`, output `dist`. Variabile production SITE_URL = originea HTTPS reală confirmată, fără cale, APPROVED_COMMIT = SHA complet al versiunii aprobate. Build-ul Cloudflare respinge alte commituri. Protecția ramurii și controlul accesului sunt esențiale deoarece scriptul poate fi editat. Nu folosi Direct Upload pentru acest flux.
4. Confirmă noul URL în contul Amazon Associates înainte de promovare. Verifică HTTPS, /404.html și o cale inexistentă, antetele, robots.txt, sitemap.xml, canonicele, cele 25 de destinații, stocarea și e-mailul. Inspectează codul efectiv servit. Nu încărca întregul depozit.
5. După verificare, validează proprietatea în Google Search Console și trimite /sitemap.xml. Păstrează URL-urile vechi funcționale până la tranziție. GitHub Pages nu oferă configurarea obișnuită de 301 pe server. Pregătește separat redirecționări pagină cu pagină pentru rutele vechi cu echivalent, cu canonical și link vizibil. Nu modifica main fără aprobare. Favoritele stocate în browser nu se transferă automat între domenii.
6. La probleme revino la versiunea verificată din istoricul Pages sau păstrează vechiul site până la rezolvare. Nu activa două copii indexabile permanent.

Datele publice confirmate sunt implicite în build.py. SITE_OWNER și CONTACT_EMAIL le pot suprascrie. PRIVACY_CONTROLLER acceptă identitatea publică și contactul operatorului de date, numai după confirmare. BUSINESS_DETAILS și CF_HOST_PRIVACY se completează separat. Variabilele sunt text public, fără secrete.
