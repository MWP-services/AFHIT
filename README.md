# AFHIT · Arjan Honkoop

Volledige statische website, bijgewerkt op 8 december 2026. **De `dist/` in het downloadpakket is de publieke Azure-versie en kan direct worden gehost.** Er is geen build, pakketinstallatie, database of serverfunctie nodig.

## Pagina’s en functies

| Pagina | Bestand |
| --- | --- |
| Home | `dist/index.html` |
| Over mij / AFHIT | `dist/over-afhit.html` |
| Diensten en expertise | `dist/diensten.html` |
| Werkervaring en projecten | `dist/werkervaring.html` |
| Contact | `dist/contact.html` |
| Persoonlijke interesses en fotogalerij | `dist/persoonlijk.html` |
| Privacyverklaring | `dist/privacy.html` |
| Foutpagina | `dist/404.html` |

De gekozen functies zijn responsive opmaak, basis-SEO, subtiele animaties, een gewone LinkedIn-link, een lokale fotogalerij en privacy. Er zijn geen formulieren, analytics, tracking, cookies, browseropslag of externe embeds. Het menu en de galerij werken met het toetsenbord; minder bewegen wordt gerespecteerd.

## Lokaal bekijken

Open een terminal in de uitgepakte projectmap:

```bash
python3 -m http.server 8080 --directory dist
```

Open `http://localhost:8080`. Stop met Ctrl+C. Een eenvoudige lokale server past Azure-routing en beveiligingsheaders niet toe.

## Inhoud aanpassen

De HTML in `dist/` is zelfstandig. Voor consistente aanpassingen zijn ook de bronnen meegeleverd:

| Bron | Inhoud |
| --- | --- |
| `content/afhit-sitegegevens.json` | Bedrijfsgegevens, voorkeurdomein en vastgelegde privacykeuzes |
| `content/werkervaring-brongegevens.json` | De 19 aangeleverde functies en periodes |
| `content/vaardigheden-brongegevens.json` | 25 gegroepeerde vaardigheden |
| `content/fotogalerij.json` | Eigen foto’s met titel, onderschrift en alt-tekst |
| `content/privacytekst.html` | Privacytekst met gedeelde bedrijfsgegevens |
| `content/bedrijfsverificatie.json` | Vastgelegde controle van het volledige btw-id in VIES |
| `scripts/render-site.py` | Paginainhoud, navigatie, footer en SEO-generatie |
| `dist/assets/styles.css` | Kleuren, typografie, uitsnede en responsive opmaak |
| `dist/assets/main.js` | Mobiel menu, fotodialoog en subtiele animaties |

Na wijzigingen aan de bronnen maak je de publieke HTML opnieuw:

```bash
python3 scripts/render-site.py --public
python3 scripts/audit.py --mode public
```

Dit gebruikt alleen de Python-standaardbibliotheek. Deze stap is voor inhoudelijke wijzigingen; Azure voert geen Python uit. Wie de HTML rechtstreeks wijzigt, moet die wijzigingen ook in de generator verwerken voordat die opnieuw wordt gebruikt.

Het oorspronkelijke portret van 500 × 500 pixels is ongewijzigd opgenomen. CSS plaatst de witte bronrand buiten het beeld; er zijn geen gelaatsdetails bijgemaakt. Er is één echte foto beschikbaar. De huidige portretuitsnede is specifiek voor deze bronfoto; gebruik voor andere foto’s een passende eigen uitsnede. Instrument Sans en Inter zijn voorkeursfonts. Omdat lokale fontbestanden ontbreken, gebruikt de site systeemfonts en laadt hij geen fonts van een externe dienst.

## Domein en SEO

Het definitieve voorkeursdomein is **https://afhit.nl**, bevestigd op 8 december 2026. De Azure-export bevat de zeven canonical URL’s, absolute Open Graph-afbeeldingen, bevestigde organisatiegegevens als JSON-LD en een sitemap voor dit domein. De publieke robots.txt verwijst naar `https://afhit.nl/sitemap.xml`. De zeven inhoudspagina’s staan op `index, follow`; de foutpagina blijft `noindex`.

Het domein staat al opgeslagen als `publieke_url` in `content/afhit-sitegegevens.json`. Na inhoudelijke wijzigingen blijven de twee commando’s hierboven voldoende: de generator houdt de SEO-URL’s, sitemap en passende CSP-hash voor JSON-LD consistent. Het invoeren van deze URL koppelt nog geen DNS of Azure-resource; die koppeling gebeurt in Azure. Gebruik daar `afhit.nl` als voorkeursdomein. Koppel `www.afhit.nl` eventueel aanvullend en stel het voorkeursdomein in.

De afgeschermde ChatGPT Sites-versie heeft dezelfde vormgeving en inhoud, met `noindex`, een geblokkeerde robots.txt en uitleg over de preview op de privacypagina. Zonder `--public` maakt de generator die previewvariant. De daadwerkelijke toegang tot de Sites-preview blijft door Sites afgeschermd.

## Deployen met GitHub en Azure Static Web Apps

1. Maak een eigen GitHub-repository met branch `main`. Zet de inhoud van de uitgepakte projectmap in de root, inclusief `dist/` en `.github/`.
2. Maak in de Azure Portal een Static Web App. Koppel de juiste repository en branch en kies een aangepaste statische configuratie.
3. Gebruik één deploymentworkflow: de meegeleverde `.github/workflows/azure-static-web-apps-ashy-field-0bbf50203.yml` of de door Azure gegenereerde workflow met dezelfde instellingen. Voorkom twee workflows die dezelfde app tegelijk publiceren.
4. De door Azure aangemaakte workflow verwijst naar de bestaande GitHub Actions secret voor AFHIT. Behoud die verwijzing. Tokens blijven buiten de broncode.
5. Push naar `main` of start de workflow handmatig. Controleer in GitHub Actions of de upload slaagt.

De buildloze deployment gebruikt exact:

```yaml
app_location: "dist"
api_location: ""
output_location: ""
skip_app_build: true
```

`dist/staticwebapp.config.json` bevat headers, de `/privacy`-redirect en een echte 404-rewrite. Er is geen SPA-fallback. HTML wordt opnieuw gevalideerd door de browser; gewijzigde CSS en JavaScript krijgen automatisch een nieuwe versie in de URL.

Koppel het eigen domein onder **Azure Static Web App → Custom domains / Aangepaste domeinen → Add / Toevoegen**. Azure toont de DNS- en verificatie-instructies en levert na validatie het TLS-certificaat. Volg de exacte waarden uit de eigen Azure-app. Kies het voorkeursdomein wanneer zowel `www` als het hoofddomein wordt gekoppeld. Publiceer alleen de bestanden uit `dist/`.

## Overdracht en controles

- `LIVE-ZETTEN.md`: de korte publicatieroute.
- `PRIVACY-BEHEER.md`: de bewaartermijnen en uitvoering door Arjan.
- `OPLEVERNOTITIES.md`: bevestigde feiten en resterende keuzes.
- `CONTROLE.md`: daadwerkelijk uitgevoerde controles en hun grenzen.

Een nieuw volledig downloadpakket maken:

```bash
python3 scripts/release.py --output /absoluut/pad/Arjan-Honkoop-Website-Azure.zip
```

De export rendert automatisch de publieke versie, voert de audit uit en neemt alleen overdrachtsbestanden mee. Git-historie, Sites-identiteit, credentials, tijdelijke controles en caches zijn uitgesloten.

Officiële documentatie: [buildconfiguratie](https://learn.microsoft.com/en-us/azure/static-web-apps/build-configuration), [eigen domein en TLS](https://learn.microsoft.com/en-us/azure/static-web-apps/custom-domain), [routing en headers](https://learn.microsoft.com/en-us/azure/static-web-apps/configuration).

## Deploymentherstel · 1 januari 2027

De ontbrekende websitebestanden zijn uit de gecontroleerde Azure-export toegevoegd. De bestaande Azure-workflow publiceert nu `dist/` met `skip_app_build: true`, zonder dubbele workflow. De bestaande verwijzing naar het Azure-deploymenttoken is behouden.
