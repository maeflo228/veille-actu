"""Ajoute une edition et regenere feed.xml et index.html.
Usage : python3 publier.py [AAAA-MM-JJ "Titre" fragment.html] [--interdits fichier.txt]
Sans edition : regenere seulement. --interdits : un motif par ligne, blocage si l'un d'eux apparait."""
import json,re,sys,os
from datetime import datetime
from zoneinfo import ZoneInfo
from email.utils import format_datetime
from xml.sax.saxutils import escape
import xml.dom.minidom as md
D=os.path.dirname(os.path.abspath(__file__)); BASE='https://maeflo228.github.io/veille-actu'
a=sys.argv[1:]; motifs=[]
if '--interdits' in a:
    k=a.index('--interdits'); motifs=[l.strip() for l in open(a[k+1],encoding='utf-8') if l.strip()]; del a[k:k+2]
L=json.load(open(f'{D}/editions.json',encoding='utf-8'))
if a:
    date,titre,frag=a; datetime.fromisoformat(date)
    h=open(frag,encoding='utf-8').read().strip()
    m=re.search(r'<main[^>]*>(.*)</main>',h,re.S); h=(m[1] if m else h).strip()
    if len(h)<1500: sys.exit('BLOQUE : contenu trop court')
    if re.search(r'<(script|style|iframe|html|body)\b',h,re.I): sys.exit('BLOQUE : balise non autorisee')
    for p in motifs:
        x=re.search(p,titre+'\n'+h,re.I)
        if x: sys.exit(f'BLOQUE : motif interdit « {p} » pres de : …{h[max(0,x.start()-80):x.end()+60]}…')
    L=[e for e in L if e['id']!=date]+[dict(id=date,type='fond',date=date,titre='Veille de fond · '+titre,html=h)]
L.sort(key=lambda e:e['date'],reverse=True)
d=lambda x:format_datetime(datetime.fromisoformat(x+'T05:00:00').replace(tzinfo=ZoneInfo('Europe/Paris')))
X=f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>Veille QSR France</title>
<link>{BASE}/</link>
<atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>
<description>Veille de la restauration rapide en France : enseignes, franchise, marché, réglementation.</description>
<language>fr-FR</language>
<lastBuildDate>{d(L[0]['date'])}</lastBuildDate>
'''+''.join(f'''<item>
<title>{escape(e['titre'])}</title>
<link>{BASE}/#{e['id']}</link>
<guid isPermaLink="false">veille-qsr-{e['id']}</guid>
<pubDate>{d(e['date'])}</pubDate>
<description><![CDATA[{e['html'].replace(']]>',']]]]><![CDATA[>')}]]></description>
</item>
''' for e in L[:30])+'</channel>\n</rss>\n'
md.parseString(X.encode())
T=open(f'{D}/modele.html',encoding='utf-8').read().replace('/*EDITIONS*/',json.dumps(L,ensure_ascii=False).replace('</','<\\/'))
json.dump(L,open(f'{D}/editions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
open(f'{D}/feed.xml','w',encoding='utf-8').write(X); open(f'{D}/index.html','w',encoding='utf-8').write(T)
print('OK',len(L),'editions, derniere :',L[0]['titre'])
