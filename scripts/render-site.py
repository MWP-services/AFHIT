"""Optioneel inhoud opnieuw renderen: python3 scripts/render-site.py.

De complete dist-map is al meegeleverd en heeft bij deployment geen buildstap nodig.
"""
from pathlib import Path
from html import escape as e
import json
import argparse
import hashlib
import base64
from urllib.parse import urlsplit
from string import Template

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT/'dist'
info = json.loads((ROOT/'content/afhit-sitegegevens.json').read_text())
roles = json.loads((ROOT/'content/werkervaring-brongegevens.json').read_text())
skills = json.loads((ROOT/'content/vaardigheden-brongegevens.json').read_text())
photos = json.loads((ROOT/'content/fotogalerij.json').read_text())
LINKEDIN = info['linkedin']
MAIL = 'mailto:'+info['email']
TEL = 'tel:'+''.join(c for c in info['telefoon'] if c.isdigit() or c=='+')
parser = argparse.ArgumentParser(description='Render de statische AFHIT-website.')
parser.add_argument('--public', action='store_true', help='Maak de versie voor publieke Azure-hosting.')
parser.add_argument('--origin', default=info.get('publieke_url',''), help='Bevestigd definitief HTTPS-domein, zonder pad.')
args = parser.parse_args()
ORIGIN = args.origin.rstrip('/')
if ORIGIN:
    u = urlsplit(ORIGIN)
    if u.scheme!='https' or not u.hostname or u.path or u.query or u.fragment or u.username or u.password:
        parser.error('Gebruik alleen het bevestigde HTTPS-domein, bijvoorbeeld https://afhit.nl.')
STYLE_VERSION = hashlib.sha256((DIST/'assets/styles.css').read_bytes()).hexdigest()[:10]
SCRIPT_VERSION = hashlib.sha256((DIST/'assets/main.js').read_bytes()).hexdigest()[:10]
ADDRESS = e(info['adres'])
CITY = e(info['postcode']+' '+info['plaats'])
LEGAL = e(info['juridische_naam'])
VAT = e(info['btw_id_publiceerbaar'])
CONTACT = e(info['contactpersoon'])
LD_TEXT = ''
if ORIGIN:
    LD_TEXT = json.dumps({'@context':'https://schema.org','@graph':[
        {'@type':'Organization','@id':ORIGIN+'/#afhit','name':info['bedrijf'],'legalName':info['juridische_naam'],'url':ORIGIN+'/',
         'email':info['email'],'telephone':info['telefoon'],'vatID':info['btw_id_publiceerbaar'],
         'address':{'@type':'PostalAddress','streetAddress':info['adres'],'postalCode':info['postcode'],'addressLocality':info['plaats'],'addressCountry':'NL'}},
        {'@type':'Person','@id':ORIGIN+'/#arjan','name':info['contactpersoon'],'jobTitle':'Technisch consultant','url':ORIGIN+'/over-afhit.html','sameAs':[LINKEDIN]}]},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')

PAGES = [
 ('index.html','Home'),('over-afhit.html','Over AFHIT'),('diensten.html','Expertise'),
 ('werkervaring.html','Ervaring'),('persoonlijk.html','Persoonlijk'),('contact.html','Contact')
]

def header(current):
    links=''.join(f'<a href="./{path}"'+(' aria-current="page"' if current==path else '')+(' class="nav-contact"' if path=='contact.html' else '')+f'>{label}</a>' for path,label in PAGES)
    return f'''<a class="skip-link" href="#inhoud">Direct naar inhoud</a>
<header class="site-header"><div class="container header-inner"><a class="brand" href="./index.html" aria-label="AFHIT, Arjan Honkoop, home"><span class="brand-mark">AFHIT<span aria-hidden="true">.</span></span><span class="brand-caption">Arjan Honkoop</span></a><button type="button" class="menu-toggle" aria-expanded="false" aria-controls="hoofdnavigatie" hidden>Menu <span class="menu-lines" aria-hidden="true"></span></button><nav id="hoofdnavigatie" class="main-nav" aria-label="Hoofdnavigatie">{links}</nav></div></header>'''

def footer(current=None):
    vat = f'<span>Btw-id {e(info["btw_id_publiceerbaar"])}</span>' if info['btw_id_publiceerbaar'] else ''
    address_line = '' if current=='privacy.html' else f'<span>{ADDRESS} · {CITY}</span>'
    return f'''<footer class="site-footer"><div class="container"><div class="footer-top"><a class="brand footer-brand" href="./index.html"><span class="brand-mark">AFHIT<span aria-hidden="true">.</span></span><span class="brand-caption">{CONTACT}</span></a><p>Cloudplatformen &amp; IT-infrastructuur</p><div class="footer-links"><a href="./privacy.html">Privacyverklaring</a><a href="{LINKEDIN}" target="_blank" rel="noopener noreferrer">LinkedIn<span class="sr-only">, opent in een nieuw tabblad</span></a></div></div><div class="footer-business"><span>{LEGAL}</span>{address_line}<span>KvK {e(info['kvk'])}</span>{vat}<a href="{MAIL}">{e(info['email'])}</a><a href="{TEL}">{e(info['telefoon'])}</a></div><p class="footer-bottom">© 2026 AFHIT · Arjan Honkoop</p></div></footer>'''

def page(path,title,description,body,kind=''):
    robots = 'index, follow' if args.public and path!='404.html' else 'noindex, nofollow'
    seo = ''
    if ORIGIN and path!='404.html':
        url = ORIGIN+('/' if path=='index.html' else '/'+path)
        seo = f'<link rel="canonical" href="{e(url,quote=True)}"><meta property="og:url" content="{e(url,quote=True)}"><meta property="og:image" content="{e(ORIGIN,quote=True)}/assets/social-preview.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Arjan Honkoop, Azure Cloud Consultant bij AFHIT"><meta name="twitter:card" content="summary_large_image">'
        if LD_TEXT and path!='privacy.html': seo += '<script type="application/ld+json">'+LD_TEXT+'</script>'
    html=f'''<!doctype html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#F7F6F2"><title>{e(title)}</title><meta name="description" content="{e(description,quote=True)}"><meta name="robots" content="{robots}"><meta property="og:type" content="website"><meta property="og:locale" content="nl_NL"><meta property="og:site_name" content="AFHIT · Arjan Honkoop"><meta property="og:title" content="{e(title,quote=True)}"><meta property="og:description" content="{e(description,quote=True)}">{seo}<link rel="icon" href="./assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="./assets/styles.css?v={STYLE_VERSION}"><script src="./assets/main.js?v={SCRIPT_VERSION}" defer></script></head><body class="{kind}">{header(path)}<main id="inhoud" tabindex="-1">{body}</main>{footer(path)}</body></html>'''
    (DIST/path).write_text(html)

def button(label,href,primary=True):
    return f'<a class="button {"button-primary" if primary else "button-secondary"}" href="{href}">{label}</a>'

def portrait():
    return '<div class="portrait-composition"><div class="portrait-backdrop" aria-hidden="true"></div><figure class="portrait-frame"><div class="portrait-window"><img src="./assets/arjan-honkoop.jpg" alt="Portret van Arjan Honkoop" width="500" height="500" fetchpriority="high" decoding="async"></div></figure></div>'

def page_intro(kicker,title,lead):
    return f'<section class="container page-intro"><p class="eyebrow">{kicker}</p><h1>{title}</h1><p class="page-lead">{lead}</p></section>'

def contact_cta():
    return f'<section class="contact-cta"><div class="container cta-inner"><div><p class="eyebrow">Een technische vraag?</p><h2>Een opdracht bespreken?</h2></div>{button("Neem contact op","./contact.html")}</div></section>'

def recent_cards():
    cards=[]
    for i,role in enumerate(roles[1:4]):
        meta=' · '.join(filter(None,[role['vorm'],role['plaats']]))
        cards.append(f'<article class="recent-card {"featured" if i==0 else ""}" data-reveal><p class="card-date">{e(role["periode"])}</p><h3>{e(role["organisatie"])}</h3><p class="recent-role">{e(role["functie"])}</p><p class="recent-meta">{e(meta)}</p></article>')
    return '<div class="recent-grid">'+''.join(cards)+'</div>'

expertise=[
 ('Microsoft Azure &amp; cloudplatformen','Ervaring met Azure-cloudservices, Infrastructure as code en DevOps. Met kennis van PaaS, IaaS, Azure DevOps, PowerShell en Kubernetes.','Azure · IaC · DevOps'),
 ('IT-infrastructuur','Een achtergrond in beheer en engineering van Windows-serverinfrastructuur, met beschikbaarheid en beveiliging als aandachtspunten.','Windows Server · Active Directory'),
 ('Werkplek &amp; configuratiebeheer','Ervaring met werkplekomgevingen en configuratiebeheer, waaronder SCCM en HP OpenView Configuration Management.','SCCM · Configuration Management')
]

def expertise_cards():
    return '<div class="expertise-grid">'+''.join(f'<article class="expertise-card" data-reveal><span class="card-line" aria-hidden="true"></span><h3>{title}</h3><p>{copy}</p><p class="card-meta">{meta}</p></article>' for title,copy,meta in expertise)+'</div>'

page('index.html','AFHIT | Arjan Honkoop · Azure Cloud Consultant','AFHIT is de zakelijke website van Arjan Honkoop. Technische expertise voor Microsoft Azure, cloudplatformen en IT-infrastructuur.',f'''
<section class="hero container"><div class="hero-copy"><p class="eyebrow">AFHIT · Zelfstandig technisch consultant</p><h1>Arjan<br><span>Honkoop.</span></h1><p class="hero-position">Azure Cloud Consultant</p><p class="hero-intro">Technische expertise voor Microsoft Azure en IT-infrastructuur. Mijn ervaring omvat Infrastructure as code, DevOps en het bouwen van veilige PaaS- en IaaS-services met Azure en PowerShell.</p><div class="button-group">{button('Bespreek een opdracht','./contact.html')}{button('Bekijk mijn ervaring','./werkervaring.html',False)}</div><p class="hero-tenure">Azure-ervaring sinds 2016</p><div class="current-role"><span>Huidige functie</span><p>Cloud Consultant bij KB nationale bibliotheek</p><small>Freelance · sinds april 2026 · Den Haag</small></div></div>{portrait()}</section>
<div class="focus-band"><div class="container"><span>Microsoft Azure</span><span>Infrastructure as code</span><span>DevOps</span><span>PowerShell</span></div></div>
<section class="section"><div class="container"><div class="section-heading"><div><p class="eyebrow">Diensten en expertise</p><h2>Cloud als focus.<br><span>Infrastructuur als basis.</span></h2></div><a class="text-link" href="./diensten.html">Meer over mijn expertise</a></div>{expertise_cards()}</div></section>
<section class="section section-tint"><div class="container"><div class="section-heading"><div><p class="eyebrow">Recente ervaring</p><h2>Techniek in<br><span>verschillende organisaties.</span></h2></div><a class="text-link" href="./werkervaring.html">Bekijk mijn werkervaring</a></div>{recent_cards()}</div></section>{contact_cta()}''','home-page')

page('over-afhit.html','Over Arjan Honkoop en AFHIT','Maak kennis met Arjan Honkoop, zelfstandig technisch consultant uit Gouda, en de technische achtergrond achter AFHIT.',f'''
<section class="container about-hero"><div><p class="eyebrow">Over mij / AFHIT</p><h1>Een brede basis.<br><span>Een technische blik.</span></h1><p class="page-lead">Ik ben Arjan Honkoop, technisch consultant uit Gouda. AFHIT is de naam achter mijn zelfstandige werkzaamheden.</p><p>Mijn loopbaan begon in 1999. Vanuit werkplek- en Windows-omgevingen ontwikkelde mijn werk zich naar Azure-cloudplatformen en DevOps. Ik deed ervaring op binnen onder meer de overheid en de financiële dienstverlening.</p><p>Sinds april 2026 werk ik op freelancebasis als Cloud Consultant bij de KB nationale bibliotheek.</p><a class="text-link" href="./werkervaring.html">De ervaring achter mijn expertise</a></div>{portrait()}</section>
<section class="section section-tint"><div class="container two-column"><div><p class="eyebrow">Technische achtergrond</p><h2>Van elektrotechniek<br><span>naar cloudplatformen.</span></h2></div><div class="education-card" data-reveal><p class="eyebrow">Opleiding</p><h3>HTS Elektrotechniek</h3><p>HZ University of Applied Sciences</p><p class="card-meta">1990–1995 · ing., BSc</p></div></div></section>
<section class="section"><div class="container personal-teaser"><div><p class="eyebrow">Ook buiten mijn werk</p><h2>De mens<br><span>achter de techniek.</span></h2></div><div><p>Thuis ben ik graag bezig met vernieuwen en innoveren. Maar ik geniet net zo goed van tijd met mijn familie en een ontspannen avond op de bank.</p><a class="text-link" href="./persoonlijk.html">Meer over mijn persoonlijke interesses</a></div></div></section>{contact_cta()}''')

skill_blocks=''.join(f'<div class="skill-group"><h3>{e(group)}</h3><ul class="skill-tags">'+''.join(f'<li>{e(skill)}</li>' for skill in values)+'</ul></div>' for group,values in skills.items())
page('diensten.html','Diensten en expertise | AFHIT · Arjan Honkoop','Ontdek Arjans ervaring met Microsoft Azure, Infrastructure as code, DevOps, IT-infrastructuur en configuratiebeheer.',page_intro('Diensten en expertise','Technische diepgang.<br><span>Een brede basis.</span>','Microsoft Azure, infrastructuur en configuratiebeheer vormen de kern van mijn technische ervaring. Voor een concrete opdracht bespreken we de vraag en de benodigde inzet.')+f'''
<section class="section section-after-intro"><div class="container"><h2 class="sr-only">Mijn ervaringsgebieden</h2>{expertise_cards()}</div></section>
<section class="section section-tint"><div class="container two-column"><div><p class="eyebrow">In de praktijk</p><h2>Cloudservices<br><span>binnen een DevOps-team.</span></h2><p class="section-copy">NN · juni 2016 – februari 2019</p></div><div><p class="body-lead">Als Technical Consultant Cloud Services werkte ik binnen een DevOps-team aan veilige en compliant PaaS- en IaaS-services met Azure en PowerShell.</p><p>Die cloudervaring sluit aan op eerdere werkzaamheden in Windows-serverinfrastructuur, met aandacht voor beschikbaarheid en beveiliging.</p><a class="text-link" href="./werkervaring.html">Bekijk de bijbehorende functies</a></div></div></section>
<section class="section"><div class="container"><div class="section-heading"><div><p class="eyebrow">Vaardigheden</p><h2>Technologie en<br><span>samenwerking.</span></h2></div></div><div class="skill-groups">{skill_blocks}</div></div></section>{contact_cta()}''')

history=[]
for i,role in enumerate(roles):
    meta=' · '.join(filter(None,[role['vorm'],role['plaats']]))
    current='<span class="current-label">Huidige functie</span>' if i==0 else ''
    copy=f'<p class="role-description">{e(role["omschrijving"])}</p>' if role['omschrijving'] else ''
    history.append(f'<article class="career-item"><div class="career-date">{e(role["periode"])}{current}</div><div><p class="career-company">{e(role["organisatie"])}</p><h3>{e(role["functie"])}</h3>'+ (f'<p class="career-meta">{e(meta)}</p>' if meta else '')+copy+'</div></article>')
page('werkervaring.html','Werkervaring en projecten | AFHIT · Arjan Honkoop','De werkervaring van Arjan Honkoop: cloudconsultancy, infrastructuur en werkplekomgevingen. Bekijk functies, periodes en praktijkvoorbeelden.',page_intro('Werkervaring en projecten','Ervaring die<br><span>verder teruggaat.</span>','Van werkplekomgevingen naar cloudplatformen. Een overzicht van mijn functies en een aantal concrete bijdragen uit de praktijk.')+f'''
<section class="section section-after-intro"><div class="container"><div class="practice-grid"><article class="practice-card" data-reveal><p class="eyebrow">NN · 2016–2019</p><h2>Cloudservices met<br>Azure en PowerShell.</h2><p>Binnen een DevOps-team veilige en compliant PaaS- en IaaS-services creëren met Azure en PowerShell.</p></article><article class="practice-card" data-reveal><p class="eyebrow">NN · 2015–2016</p><h2>Een beschikbare en<br>veilige infrastructuur.</h2><p>Operationele werkzaamheden en engineering om de beschikbaarheid en beveiliging van de Windows-serverinfrastructuur te behouden en verbeteren.</p></article></div></div></section>
<section class="section section-tint"><div class="container"><div class="section-heading"><div><p class="eyebrow">Mijn loopbaan</p><h2>De volledige<br><span>werkervaring.</span></h2></div><p>Periodes kunnen overlappen. Organisaties worden hier genoemd als onderdeel van mijn loopbaan.</p></div><div class="career-list">{''.join(history)}</div></div></section>
<section class="section"><div class="container reference-grid"><div><p class="eyebrow">Een collega over mijn werk</p><h2>Vakkennis<br><span>en samenwerking.</span></h2><p class="section-copy">HP OpenView Configuration Management</p></div><figure class="reference"><blockquote lang="en">“Arjan demonstrated clear leadership and knowledge for his domain which was the implementation of the HP OpenView Configuration Management infrastructure.”</blockquote><figcaption><strong>Alex Verboon</strong><span>LinkedIn-aanbeveling · 8 april 2008</span></figcaption><a class="text-link" href="{LINKEDIN}" target="_blank" rel="noopener noreferrer">Bekijk het LinkedIn-profiel<span class="sr-only">, opent in een nieuw tabblad</span></a></figure></div></section>{contact_cta()}''')

gallery=''.join(f'<figure class="gallery-item" data-reveal><a class="gallery-link" href="{e(photo["src"],quote=True)}" data-gallery-open data-gallery-title="{e(photo["titel"],quote=True)}" aria-label="Bekijk {e(photo["alt"],quote=True)} op groot formaat"><span class="gallery-image portrait-window"><img src="{e(photo["src"],quote=True)}" width="500" height="500" alt="{e(photo["alt"],quote=True)}" loading="lazy" decoding="async"></span><span class="gallery-view">Bekijk foto</span></a><figcaption><strong>{e(photo["titel"])}</strong><span>{e(photo["onderschrift"])}</span></figcaption></figure>' for photo in photos)
dialog='''<dialog class="gallery-dialog" aria-labelledby="gallery-title"><div class="dialog-toolbar"><h2 id="gallery-title">Foto</h2><button class="dialog-close" type="button" aria-label="Sluit foto">Sluiten <span aria-hidden="true">×</span></button></div><div class="gallery-full-window portrait-window"><img class="gallery-full-image" alt=""></div><p class="gallery-dialog-caption"></p></dialog>'''
page('persoonlijk.html','Persoonlijke interesses | Arjan Honkoop · AFHIT','Ook buiten zijn werk is Arjan graag bezig met vernieuwing in huis. Maak kennis met zijn persoonlijke interesses en bekijk zijn portret.',page_intro('Persoonlijke interesses','Nieuwsgierig naar techniek.<br><span>Ook gewoon thuis.</span>','Buiten mijn werk ben ik graag bezig met het vernieuwen en innoveren van mijn huis. En er is net zo goed ruimte voor familie en ontspanning.')+f'''
<section class="section section-after-intro"><div class="container personal-grid"><article class="personal-card" data-reveal><span class="card-line" aria-hidden="true"></span><h2>Zelf aan de slag.</h2><p>Techniek houdt voor mij niet op na het werk. Ik zoek graag uit hoe ik mijn huis kan vernieuwen en heb mijn thuisbatterij zelf geïnstalleerd.</p></article><article class="personal-card" data-reveal><span class="card-line" aria-hidden="true"></span><h2>Tijd voor thuis.</h2><p>Ik ben een familieman. Tijd met mijn familie en lekker ontspannen op de bank horen er voor mij net zo goed bij.</p></article></div></section>
<section class="section section-tint"><div class="container gallery-section"><div><p class="eyebrow">Fotogalerij</p><h2>Het gezicht<br><span>achter AFHIT.</span></h2><p class="section-copy">Een persoonlijke kennismaking met Arjan.</p></div><div class="gallery-grid">{gallery}</div></div></section>{dialog}{contact_cta()}''')

vat_row=f'<div><dt>Btw-id</dt><dd>{e(info["btw_id_publiceerbaar"])}</dd></div>' if info['btw_id_publiceerbaar'] else ''
page('contact.html','Contact | AFHIT · Arjan Honkoop','Neem contact op met Arjan Honkoop van AFHIT over Microsoft Azure of IT-infrastructuur. E-mail, telefoon en bedrijfsgegevens.',page_intro('Contact','Een opdracht<br><span>bespreken?</span>','Vertel kort over de technische vraag, de gewenste startdatum en de verwachte inzet. Dan kunnen we bespreken of er een passende samenwerking mogelijk is.')+f'''
<section class="section section-after-intro"><div class="container contact-grid"><div class="contact-options"><a class="contact-option" href="{MAIL}"><span class="eyebrow">E-mail</span><strong>{e(info['email'])}</strong><span>Schrijf een bericht</span></a><a class="contact-option" href="{TEL}"><span class="eyebrow">Telefoon</span><strong>{e(info['telefoon'])}</strong><span>Bel Arjan</span></a><a class="contact-option" href="{LINKEDIN}" target="_blank" rel="noopener noreferrer"><span class="eyebrow">LinkedIn</span><strong>{CONTACT}</strong><span>Bekijk mijn profiel<span class="sr-only">, opent in een nieuw tabblad</span></span></a></div><div class="business-card"><p class="eyebrow">Bedrijfsgegevens</p><h2>AFHIT<span>.</span></h2><p class="business-legal">{LEGAL}</p><dl><div><dt>Contactpersoon</dt><dd>{CONTACT}</dd></div><div><dt>Adres</dt><dd>{ADDRESS}<br>{CITY}</dd></div><div><dt>KvK</dt><dd>{e(info['kvk'])}</dd></div>{vat_row}</dl><a class="text-link" href="./privacy.html">Privacyverklaring</a></div></div></section>''')

preview_note = '' if args.public else '<aside class="preview-note"><p>Je bekijkt de afgeschermde ChatGPT-preview. Voor toegang tot deze preview verwerkt ook OpenAI gegevens volgens zijn eigen privacyvoorwaarden. De publieke versie is voorbereid voor Microsoft Azure.</p></aside>'
privacy = Template((ROOT/'content/privacytekst.html').read_text()).substitute(
    legal=LEGAL, contact=CONTACT, address=ADDRESS, city=CITY, kvk=e(info['kvk']), vat=VAT,
    mail=e(MAIL,quote=True), email=e(info['email']), tel=e(TEL,quote=True), phone=e(info['telefoon']), preview_note=preview_note)
page('privacy.html','Privacyverklaring | AFHIT','Hoe AFHIT omgaat met contactgegevens, e-mail, OneDrive en websitebezoek. Lees de bewaartermijnen en je privacyrechten.','<section class="section document-main">'+privacy+'</section>')
page('404.html','Pagina niet gevonden | AFHIT','Deze pagina bestaat niet. Ga terug naar de homepage van AFHIT.',page_intro('Pagina niet gevonden','Even opnieuw<br><span>beginnen.</span>','Deze pagina bestaat niet of is verplaatst.')+'<div class="container error-actions">'+button('Naar de homepage','./index.html')+'</div>')
# Root-relatieve links houden de foutpagina bruikbaar op onbekende diepe paden; de skiplink blijft lokaal.
p=DIST/'404.html';p.write_text(p.read_text().replace('href="./','href="/').replace('src="./','src="/'))
# De privacyvriendelijke preview en de publieke export delen dezelfde inhoud.
robots = 'User-agent: *\nAllow: /\nDisallow: /404.html\n' if args.public else 'User-agent: *\nDisallow: /\n'
sitemap = DIST/'sitemap.xml'
if args.public and ORIGIN:
    urls = [ORIGIN+('/' if name=='index.html' else '/'+name) for name,_ in PAGES]+[ORIGIN+'/privacy.html']
    sitemap.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+e(url)+'</loc></url>\n' for url in urls)+'</urlset>\n')
    robots += 'Sitemap: '+ORIGIN+'/sitemap.xml\n'
elif sitemap.exists():
    sitemap.unlink()
(DIST/'robots.txt').write_text(robots)
config_path = DIST/'staticwebapp.config.json'
config = json.loads(config_path.read_text())
ld_hash = " 'sha256-"+base64.b64encode(hashlib.sha256(LD_TEXT.encode()).digest()).decode()+"'" if LD_TEXT else ''
config['globalHeaders']['Content-Security-Policy'] = "default-src 'self'; script-src 'self'"+ld_hash+"; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'none'"
config['globalHeaders']['Cache-Control'] = 'public, max-age=0, must-revalidate'
config_path.write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
print('8 statische HTML-pagina’s gerenderd ('+('publieke Azure-versie' if args.public else 'afgeschermde preview')+').')
