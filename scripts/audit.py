"""Controleer de statische oplevering, zonder extra Python-pakketten."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import argparse
import base64
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT/'dist'
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
EXPECTED = {'index.html','over-afhit.html','diensten.html','werkervaring.html','persoonlijk.html','contact.html','privacy.html','404.html'}
errors = []
def check(condition, message):
    if not condition: errors.append(message)

class Node:
    def __init__(self, tag, attrs):
        self.tag, self.attrs, self.children = tag, dict(attrs), []
    def text(self):
        return ''.join(x.text() if isinstance(x,Node) else x for x in self.children)
    def hasclass(self, name):
        return name in self.attrs.get('class','').split()

class Document(HTMLParser):
    def __init__(self, source, name):
        super().__init__(convert_charrefs=True)
        self.root=Node('root',[]); self.stack=[self.root]; self.nodes=[]; self.name=name
        self.feed(source)
        check(len(self.stack)==1, name+': niet-gesloten HTML-tags')
    def handle_starttag(self, tag, attrs):
        node=Node(tag,attrs);self.nodes.append(node);self.stack[-1].children.append(node)
        check(len(attrs)==len(dict(attrs)), self.name+': dubbel attribuut op '+tag)
        if tag not in VOID: self.stack.append(node)
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID: self.handle_endtag(tag)
    def handle_endtag(self, tag):
        if tag in VOID: return
        check(len(self.stack)>1 and self.stack[-1].tag==tag,self.name+': onjuiste sluit-tag '+tag)
        if len(self.stack)>1: self.stack.pop()
    def handle_data(self,data): self.stack[-1].children.append(data)
    def find(self,tag): return [n for n in self.nodes if n.tag==tag]

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--mode',choices=['preview','public'],default='public')
args=parser.parse_args()
files=sorted(DIST.glob('*.html'))
check({f.name for f in files}==EXPECTED,'Onverwachte of ontbrekende HTML-pagina’s; verwijder ook tijdelijke QA-pagina’s.')
docs={f.name:Document(f.read_text(),f.name) for f in files if f.name in EXPECTED}
info=json.loads((ROOT/'content/afhit-sitegegevens.json').read_text())
config=json.loads((DIST/'staticwebapp.config.json').read_text())
csp=config['globalHeaders']['Content-Security-Policy']
canonicals=[]
for name,d in docs.items():
    prefix=name+': '
    check(len(d.find('html'))==1 and d.find('html')[0].attrs.get('lang')=='nl',prefix+'taalinstelling')
    check(len(d.find('h1'))==1,prefix+'precies één H1')
    check(len(d.find('main'))==1,prefix+'precies één main')
    ids=[n.attrs['id'] for n in d.nodes if 'id' in n.attrs]
    check(len(ids)==len(set(ids)),prefix+'dubbele ID’s')
    check('inhoud' in ids,prefix+'skiplink-doel ontbreekt')
    title=d.find('title');check(len(title)==1 and 10<=len(title[0].text())<=80,prefix+'paginatitel')
    meta={n.attrs.get('name') or n.attrs.get('property'):n.attrs.get('content','') for n in d.find('meta')}
    check(35<=len(meta.get('description',''))<=190,prefix+'metabeschrijving')
    for key in ['viewport','og:type','og:locale','og:site_name','og:title','og:description']:
        check(bool(meta.get(key)),prefix+'metadata '+key)
    expected_robots='index, follow' if args.mode=='public' and name!='404.html' else 'noindex, nofollow'
    check(meta.get('robots')==expected_robots,prefix+'indexeringsinstelling')
    text=d.root.text()
    check(info['btw_id_publiceerbaar'] in text and info['juridische_naam'] in text,prefix+'volledige bedrijfsgegevens')
    check(not re.search(r'\b(Concept|Controlepunt|In te vullen)\b|\[(?:GEREGISTREERDE|KVK|ZAKELIJK|BTW)_',text),prefix+'onafgewerkte tekst')
    check(not d.find('form') and not d.find('iframe'),prefix+'onbedoeld formulier of embed')
    headings=[int(n.tag[1]) for n in d.nodes if re.fullmatch(r'h[1-6]',n.tag)]
    check(all(b<=a+1 for a,b in zip(headings,headings[1:])),prefix+'overgeslagen kopniveau')
    for n in d.nodes:
        for attr in ['href','src']:
            if attr not in n.attrs: continue
            value=n.attrs[attr];u=urlsplit(value)
            check(bool(value),prefix+'lege link of bron')
            if u.scheme in ['mailto','tel']:
                check(value in ['mailto:'+info['email'],'tel:+31642010942'],prefix+'onjuist contactadres')
                continue
            if u.scheme or u.netloc:
                check(u.scheme=='https',prefix+'externe link zonder HTTPS')
                check(n.tag in ['a','link','script'],prefix+'extern geladen asset')
                check(not (n.tag=='script' and n.attrs.get('src')),prefix+'extern script')
                check(not (n.tag=='link' and n.attrs.get('rel')=='stylesheet'),prefix+'extern stylesheet')
                continue
            target=(DIST/u.path.lstrip('/')) if u.path.startswith('/') else (DIST/name).parent/u.path
            if not u.path: target=DIST/name
            if target.is_dir(): target=target/'index.html'
            check(target.is_file(),prefix+'ontbrekende verwijzing '+value)
            if u.fragment and target.name in docs:
                check(unquote(u.fragment) in [x.attrs.get('id') for x in docs[target.name].nodes],prefix+'ontbrekend anker '+value)
        if n.tag=='a' and n.attrs.get('target')=='_blank':
            check({'noopener','noreferrer'}<=set(n.attrs.get('rel','').split()),prefix+'tabbladbeveiliging')
        if n.tag=='img' and 'src' in n.attrs:
            check(bool(n.attrs.get('alt')) and 'width' in n.attrs and 'height' in n.attrs,prefix+'afbeelding zonder alt of afmetingen')
        if n.tag=='script' and n.attrs.get('type')=='application/ld+json':
            json.loads(n.text())
            digest=base64.b64encode(hashlib.sha256(n.text().encode()).digest()).decode()
            check("'sha256-"+digest+"'" in csp,prefix+'JSON-LD past niet bij CSP-hash')
        if n.tag=='link' and n.attrs.get('rel')=='canonical': canonicals.append(n.attrs['href'])
    navs=[n for n in d.find('nav') if n.attrs.get('aria-label')=='Hoofdnavigatie']
    check(len(navs)==1,prefix+'hoofdmenu ontbreekt')
    current=[n for n in d.find('a') if n.attrs.get('aria-current')=='page']
    check(len(current)==(1 if name not in ['privacy.html','404.html'] else 0),prefix+'actieve navigatie')

check(len([n for n in docs['werkervaring.html'].nodes if n.hasclass('career-item')])==19,'Niet alle 19 functies aanwezig')
check(len([n for n in docs['diensten.html'].find('li')])==25,'Niet alle 25 vaardigheden aanwezig')
privacy=docs['privacy.html'].root.text()
for phrase in ['12 maanden','2 jaar','7 jaar','OneDrive','Microsoft','gerechtvaardigd belang']:
    check(phrase in privacy,'Privacy-inhoud ontbreekt: '+phrase)
if args.mode=='public': check('ChatGPT-preview' not in privacy,'Previewtekst staat in publieke privacyverklaring')
code=(DIST/'assets/main.js').read_text()
css=(DIST/'assets/styles.css').read_text()
check(not re.search(r'fetch\s*\(|XMLHttpRequest|sendBeacon|localStorage|sessionStorage|document\.cookie|WebSocket',code),'Onbedoelde netwerkverzoeken of browseropslag')
check('prefers-reduced-motion' in css and ':focus-visible' in css,'Toegankelijkheidsstijlen ontbreken')
check('opacity:0' not in css,'Tekst wordt door animaties verborgen')
check(not re.search(r'@import|https?://',css),'Extern geladen CSS of fonts')
check(not list(DIST.rglob('*.pdf')),'Onbedoelde openbare PDF')
robots=(DIST/'robots.txt').read_text()
check(('Disallow: /\n' not in robots) if args.mode=='public' else ('Disallow: /\n' in robots),'robots.txt past niet bij de versie')
if canonicals:
    check(len(canonicals)==7,'Aantal canonicals')
    if args.mode=='public':
        urls=[e.text for e in ET.parse(DIST/'sitemap.xml').iter() if e.tag.endswith('}loc')]
        check(set(urls)==set(canonicals),'Sitemap en canonicals verschillen')
else: check(not (DIST/'sitemap.xml').exists(),'Sitemap zonder bevestigd domein')
deployment_workflows=[p for p in (ROOT/'.github/workflows').glob('*.yml') if 'Azure/static-web-apps-deploy@v1' in p.read_text()]
check(len(deployment_workflows)==1,'Precies één Azure-deploymentworkflow verwacht')
workflow=deployment_workflows[0].read_text() if deployment_workflows else ''
for key,val in [('app_location','"dist"'),('api_location','""'),('output_location','""'),('skip_app_build','true')]:
    check(bool(re.search(r'^\s*'+key+r':\s*'+re.escape(val)+r'\s*(?:#.*)?$',workflow,re.M)),'Azure-instelling '+key)
check("'unsafe-inline'" not in csp and "connect-src 'none'" in csp,'Te ruime CSP')
check(config['responseOverrides']['404']['rewrite']=='/404.html','Azure-foutpagina')

def luminance(color):
    values=[int(color[i:i+2],16)/255 for i in (0,2,4)]
    values=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values]
    return sum(a*b for a,b in zip(values,[.2126,.7152,.0722]))
contrasts=[]
for fg,bg in [('10243a','f7f6f2'),('475569','f7f6f2'),('0b6b65','ffffff'),('0b6b65','edf1e8'),('365f4b','eff4eb'),('c0cfd8','10243a'),('4b6551','edf1e8')]:
    a,b=sorted([luminance(fg),luminance(bg)]);ratio=(b+.05)/(a+.05)
    check(ratio>=4.5,'Onvoldoende tekstcontrast #'+fg+' op #'+bg)
    contrasts.append(round(ratio,2))
if errors:
    print('\n'.join('FOUT: '+x for x in errors));sys.exit(1)
total=sum(p.stat().st_size for p in DIST.rglob('*') if p.is_file())
print(f'Geslaagd: {len(docs)} pagina’s, interne links/assets, kopstructuur, metadata, scope, privacy, Azure en CSP. Modus: {args.mode}.')
print(f'7 kleurcombinaties ≥ 4,5:1; laagste ratio {min(contrasts)}:1. Complete dist: {total:,} bytes.')
