# AFHIT live zetten

De `dist/` in deze ZIP is klaar voor publieke hosting. De zeven inhoudspagina’s mogen worden geïndexeerd; de foutpagina niet. De code heeft geen installatie of build nodig.

1. Zet de inhoud van de uitgepakte projectmap in de root van een eigen GitHub-repository, op branch `main`. Neem `.github/` mee.
2. De bestaande Azure Static Web App is aan deze repository gekoppeld. De door Azure aangemaakte workflow gebruikt de bestaande GitHub Actions secret; behoud die verwijzing en houd één deploymentworkflow actief.
3. Controleer deze vier instellingen: `app_location: "dist"`, `api_location: ""`, `output_location: ""`, `skip_app_build: true`.
4. Push naar `main` en controleer de geslaagde GitHub Actions-upload. Open het Azure-HTTPS-adres en controleer de pagina’s, privacy, foto en contactlinks.
5. Voeg `afhit.nl` toe bij **Azure → Static Web App → Custom domains / Aangepaste domeinen**. Gebruik de DNS- en verificatiewaarden die Azure toont. Azure verzorgt na validatie het TLS-certificaat. Laat bestaande e-mailrecords intact.
6. Het voorkeursdomein `https://afhit.nl` staat al in de brongegevens en alle SEO-metadata van deze export. Canonicals, sitemap, absolute social-URL’s en de beveiligingshash zijn gereed. Bij latere inhoudelijke wijzigingen voer je `python3 scripts/render-site.py --public` en `python3 scripts/audit.py --mode public` uit en commit je de bijgewerkte `dist/`. Stel in Azure `afhit.nl` als voorkeursdomein in; `www.afhit.nl` kan aanvullend worden gekoppeld.
7. Controleer op het eigen domein een onbekend pad: het moet een 404-status met de verzorgde foutpagina geven. `/privacy` moet naar `/privacy.html` verwijzen. Controleer HTTPS, assets en contactlinks.

Er is geen toegang gebruikt tot Arjans Azure-account en er zijn geen DNS-records gewijzigd. Het voorkeursdomein is bevestigd en de domeinafhankelijke SEO-URL’s zijn ingevuld. Alleen de daadwerkelijke Azure- en DNS-koppeling moet nog worden uitgevoerd.

Voer het privacybeheer uit volgens `PRIVACY-BEHEER.md`. De bewaartermijnen in de verklaring zijn geen automatische verwijderinstelling in Microsoft.
