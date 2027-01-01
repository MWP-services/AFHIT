# Controle AFHIT · 6 december 2026, aangevuld op 8 december 2026

De controles hieronder zijn uitgevoerd op de afgeronde website. Het downloadpakket wordt uit dezelfde bronnen als de afgeschermde preview opgebouwd, met publieke indexering voor Azure.

| Onderdeel | Uitgevoerd en resultaat |
| --- | --- |
| Offertescope | Zes gekozen hoofdpagina’s, privacy en 404. Alleen responsive opmaak, basis-SEO, subtiele animaties, LinkedIn-link, fotogalerij en privacy als functies. Geen extra widgets of downloads. |
| Desktopopmaak | Homepage, Over AFHIT, Expertise en Contact visueel in de browser gecontroleerd bij 1363 CSS-pixels. Typografie, witruimte, kaartuitlijning, foto en contactdetails afgewerkt. |
| Responsive | Alle acht pagina’s in browserframes van 320, 375, 768 en 1024 pixels gecontroleerd: 32 combinaties, geen horizontale overloop. De frames hebben browser-scrollbalken; dit is geen fysieke mobiele apparaatstest. |
| Mobiel visueel | Homepage op 375 pixels en Contact op 320 pixels bekeken. Menu, knoppen, tekstomloop en iconen vallen binnen de breedte. Een ontbrekend pijlglyph is vervangen door een CSS-vorm. |
| Portret | Originele JPEG behouden. Witte bronrand uitsluitend in CSS bijgesneden; geen nieuwe gelaatsdetails. Foto in desktopcompositie en mobiele galerij bekeken. De vergrote foto wordt begrensd tot de bruikbare bronbreedte. |
| Mobiel menu | Enter opent het menu; Escape sluit en herstelt focus op Menu. Links blijven reguliere HTML-links. |
| Fotogalerij | Enter opent de native dialoog. Focus staat op Sluiten, de echte foto laadt, de dialoog past op 375 pixels. Escape sluit en herstelt focus op de thumbnail. Gewijzigde klikken met Ctrl/Cmd worden niet onderschept. |
| Zonder JavaScript | Homepage in een browserframe zonder scripttoestemming geopend. De zes navigatielinks en gewone inhoud blijven zichtbaar. De galerij heeft een gewone JPEG-link als fallback. |
| Focus en koppen | Focusstijlen, skiplinks, één H1 per pagina, unieke ID’s en kopvolgorde gecontroleerd. De skiplink op de foutpagina met Enter getest: focus komt op de inhoud. |
| Animaties | Tekst blijft altijd zichtbaar, ook vóór de verschijnanimatie. Reduced motion is in CSS/JS opgenomen; er is geen afzonderlijke OS-voorkeurtest uitgevoerd. |
| Contrast | Zeven gebruikte tekstkleurcombinaties berekend volgens relatieve sRGB-luminantie. Laagste ratio 5,55:1, boven 4,5:1 voor gewone tekst. Dit is geen volledige WCAG-certificering. |
| Contact | Mailto met aangeleverde schrijfwijze, tel-link en exacte LinkedIn-URL in DOM en statische audit gecontroleerd. Er is niet gemaild of gebeld. |
| Bedrijfsgegevens | AFHIT / V.O.F. AFHIT, Arjan als contactpersoon, adres, KvK, e-mail, telefoon en het volledige btw-id consequent opgenomen. Officiële VIES-controle gaf een geldig nummer met overeenkomstige naam en adres. |
| Inhoud | 19 functies en 25 unieke vaardigheden behouden. Persoonlijke interesses volgens aangeleverde tekst. Geen onbevestigde projectresultaten, culturele verhalen of AFHIT-klantenclaims. |
| Privacy | Microsoft, OneDrive, beoogde Azure-hosting, geen voicemail/opnames, passende grondslagen en gekozen termijnen verwerkt. Geen open invulvelden. Uitvoering en accountcontroles in PRIVACY-BEHEER.md. |
| HTML en bestanden | Audit controleert expliciete sluit-tags, dubbele attributen, lokale assets, interne links/ankers, alt-teksten, titels, beschrijvingen en Open Graph. Alle acht pagina’s slagen. |
| Syntax | Node-syntaxcontrole voor JavaScript, Python AST-parse, JSON-parse, YAML-parse en git diff --check geslaagd. |
| Privacy van de code | Geen formulieren, externe geladen assets, analytics, tracking, cookies, browseropslag of netwerk-API’s in de sitecode. Geen eigen logging of telemetry. |
| Browsermeldingen | Geen sitefouten gezien in de gecontroleerde browsermeldingen; wel meldingen van de browserextensie, buiten de websitecode. |
| Azure-configuratie | Buildloze workflow met dist, lege API/output en skip_app_build true gecontroleerd. Checkout gebruikt de officieel gedocumenteerde v7 en bewaart geen Git-credentials. Config heeft beveiligingsheaders, privacyredirect en 404-rewrite. |
| Preview/export | Preview blijft noindex en afgeschermd. Productie-export krijgt indexering, publieke robots en geen preview-uitleg in de privacytekst. 404 blijft noindex. |
| Definitief domein · 8 december | https://afhit.nl bevestigd en in de bronnen verwerkt. De publieke export met zeven canonicals, sitemap, absolute social-URL’s, JSON-LD en passende CSP-hash opnieuw gecontroleerd. De preview houdt noindex en een geblokkeerde robots.txt. |
| Overdracht | ZIP neemt complete bronnen, assets, dist, workflow en documentatie mee. Git-historie, Sites-identiteit, tijdelijke QA-bestanden, caches en tokens zijn uitgesloten. ZIP-integriteit wordt na aanmaak gecontroleerd. |

Reproduceer de statische controle met `python3 scripts/audit.py --mode public` in de uitgepakte Azure-export. Gebruik `--mode preview` voor de interne previewbron.

Er is geen Lighthouse-score, fysieke apparaatstest, formele toegankelijkheidsaudit of daadwerkelijke Azure-deployment uitgevoerd. DNS, TLS, redirects en headers moeten na de upload nog op het eigen Azure-adres worden bevestigd. Het definitieve domein https://afhit.nl is bevestigd; de bijbehorende SEO-URL’s zijn opgenomen. De daadwerkelijke DNS- en Azure-koppeling is niet uitgevoerd. Automatische verwijdering in e-mail of OneDrive is niet ingesteld.

De aanvulling van 8 december betreft domeinconfiguratie en metadata. De eerder vastgelegde visuele browsercontroles zijn van 6 december; vormgeving, zichtbare inhoud en interacties zijn bij deze aanvulling niet gewijzigd.
