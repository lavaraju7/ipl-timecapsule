#!/usr/bin/env python3
from __future__ import annotations
import csv,difflib,io,json,re,zipfile,urllib.parse
from collections import Counter,defaultdict
from dataclasses import dataclass
from datetime import datetime,timezone
from pathlib import Path
import os
import time
import requests
from bs4 import BeautifulSoup

BASE=Path(__file__).resolve().parents[1]
RAW=BASE/'data'/'raw'; GEN=BASE/'data'/'generated'; APP=BASE/'app'/'data'
ZIP_URL='https://cricsheet.org/downloads/ipl_json.zip'; PEOPLE_URL='https://cricsheet.org/register/people.csv'; ZIP=RAW/'ipl_json.zip'; CACHE=RAW/'wiki_media_cache.json'
START=2008; END=int(os.getenv('IPL_END_SEASON',datetime.now().year))
H={'User-Agent':'Mozilla/5.0 (IPL-Timecapsule/2.0)'}
TEAM_IDS={'Chennai Super Kings':'csk','Mumbai Indians':'mi','Kolkata Knight Riders':'kkr','Royal Challengers Bengaluru':'rcb','Delhi Capitals':'dc','Delhi Daredevils':'dd','Punjab Kings':'pbks','Kings XI Punjab':'kxip','Rajasthan Royals':'rr','Sunrisers Hyderabad':'srh','Deccan Chargers':'dcg','Kochi Tuskers Kerala':'ktk','Pune Warriors India':'pwi','Rising Pune Supergiant':'rps','Gujarat Lions':'gl','Lucknow Super Giants':'lsg','Gujarat Titans':'gt'}
ALIA={**{k:k for k in TEAM_IDS},'Royal Challengers Bangalore':'Royal Challengers Bengaluru','Rising Pune Supergiants':'Rising Pune Supergiant','Pune Warriors':'Pune Warriors India','Bengaluru':'Royal Challengers Bengaluru','Bangalore':'Royal Challengers Bengaluru','Delhi':'Delhi Capitals','Hyderabad':'Sunrisers Hyderabad','Ahmedabad':'Gujarat Titans','Punjab':'Punjab Kings'}
TEAM_WIKI={'Chennai Super Kings':'Chennai_Super_Kings','Mumbai Indians':'Mumbai_Indians','Kolkata Knight Riders':'Kolkata_Knight_Riders','Royal Challengers Bengaluru':'Royal_Challengers_Bengaluru','Delhi Capitals':'Delhi_Capitals','Delhi Daredevils':'Delhi_Capitals','Punjab Kings':'Punjab_Kings','Kings XI Punjab':'Punjab_Kings','Rajasthan Royals':'Rajasthan_Royals','Sunrisers Hyderabad':'Sunrisers_Hyderabad','Deccan Chargers':'Deccan_Chargers','Kochi Tuskers Kerala':'Kochi_Tuskers_Kerala','Pune Warriors India':'Pune_Warriors_India','Rising Pune Supergiant':'Rising_Pune_Supergiant','Gujarat Lions':'Gujarat_Lions','Lucknow Super Giants':'Lucknow_Super_Giants','Gujarat Titans':'Gujarat_Titans'}
KNOWN=set(TEAM_IDS)
# Wikipedia name -> Cricsheet name, where matching on names alone fails or picks someone else.
# A name mapped to itself is a different person from the similarly named Cricsheet player.
PLAYER_ALIASES={'Vaibhav Sooryavanshi':'V Suryavanshi','Varun Chakravarthy':'CV Varun','Varun Chakaravarthy':'CV Varun','Lasith Malinga':'SL Malinga','Smaran Ravichandran':'R Smaran','Prabhsimran Singh':'P Simran Singh','Dasun Shanaka':'MD Shanaka','Dushmantha Chameera':'PVD Chameera','Wanindu Hasaranga':'PWH de Silva','Kamindu Mendis':'PHKD Mendis','Dinesh Karthik':'KD Karthik','Rasikh Salam Dar':'Rasikh Salam','Digvesh Singh':'DS Rathi','Sai Sudarshan':'B Sai Sudharsan','Rinku Singh':'RK Singh','Darren Bravo':'DM Bravo','Manan Sharma':'Manan Sharma','Sonu Yadav':'Sonu Yadav','Upendra Yadav':'Upendra Yadav','Ajantha Mendis':'BAW Mendis','Jeevan Mendis':'BMAJ Mendis','Albie Morkel':'JA Morkel','Bhanuka Rajapaksa':'PBB Rajapaksa','Brad Hogg':'GB Hogg','Dilhara Fernando':'CRD Fernando','Dimitri Mascarenhas':'AD Mascarenhas','Finn Allen':'FH Allen','Hanuma Vihari':'GH Vihari','Harpreet Singh Bhatia':'Harpreet Singh','Junior Dala':'CJ Dala','Kumar Kartikeya Singh':'K Kartikeya','Kusal Perera':'MDKJ Perera','Lungi Ngidi':'L Ngidi','Mahela Jayawardene':'DPMD Jayawardene','Manav Suthar':'MJ Suthar','Nuwan Kulasekara':'KMDN Kulasekara','Rahul Sharma':'R Sharma','Ross Taylor':'LRPL Taylor','Rusty Theron':'J Theron','Sreesanth':'S Sreesanth','Tejasvi Singh':'T Dahiya','Thisara Perera':'NLTC Perera','Thissara Perera':'NLTC Perera','Veer Pratap Singh':'V Pratap Singh','Angelo Matthews':'AD Mathews','Iqbal Abdullah':'Iqbal Abdulla','Manoj Tiwari':'MK Tiwary','Prithvi Raj Yarra':'Y Prithvi Raj','Sahil Parekh':'SU Parakh','Harnoor Singh':'Harnoor Pannu','Aman Rao':'Aman Rao Perla','Manvanth Kumar L':'Manvanth Kumar','B. Sai Sudharshan':'B Sai Sudharsan','Abhinav Manohar Sadarangani':'A Manohar','Rassie van der Dussen':'HE van der Dussen','Mohammed Arshad Khan':'Arshad Khan','Rasikh Dar':'Rasikh Salam','Hardus Viljoen':'GC Viljoen','Lokesh Rahul':'KL Rahul','Mujeeb Zadran':'Mujeeb Ur Rahman','Wiaan Mulder':'PWA Mulder','Kusal Mendis':'BKG Mendis','Yudhvir Charak':'Yudhvir Singh','Yudhvir Singh Charak':'Yudhvir Singh','Fabian Allen':'FA Allen','Karn Sharma':'KV Sharma','Kshitiz Sharma':'Kshitiz Sharma','Ansh Patel':'Ansh Patel','Akash Vasisht':'Akash Vashist','K. Bhagath Varma':'Bhagath Varma','Emanjot Chahal':'Emanjot Singh Chahal','Swastik Chhikara':'Swastik Chikara','Tajinder Singh Dhillon':'Tajinder Singh','C. Hari Nishanth':'Chezhian Harinishanth','Monu Singh':'Monu Kumar','Javon Searles':'JPR Scantlebury-Searles','Jagadeesan Narayan':'N Jagadeesan','Sai Sudharshan':'B Sai Sudharsan','Mohd Arshad Khan':'Arshad Khan','Baltej Dhanda':'Baltej Singh','K.C.Cariappa':'KC Cariappa','James Pattinson':'JL Pattinson','Saurabh Dubey':'SR Dubey','Srikar Bharat':'KS Bharat','Sagar Trivedi':'Sagar Trivedi','Domnic Joseph':'DJ Muthuswami'}
MAX_GAP_YEARS=8
MP={'replacement':5,'right-to-match':4,'trade':3,'auction':2,'retained':1,'inferred':0}

@dataclass
class Tx: season:int; team:str; player:str; method:str; pl:float|None; label:str|None; src:str; debut:bool=False

def slug(s): return re.sub(r'(^-|-$)','',re.sub(r'[^a-z0-9]+','-',re.sub(r'\[[^\]]+\]','',s).strip().lower()))
def clean(s): return re.sub(r'\s+',' ',re.sub(r'\[[^\]]+\]','',(s or '').replace('\xa0',' ').replace('†','').replace('‡',''))).strip(' -*\n\t')
def pname(s): return re.sub(r'\s+',' ',re.sub(r'\(.*?\)|\s+REP$','',clean(s))).strip()  # REP: Wikipedia's replacement marker
def pkey(s): return re.sub(r'[^a-z0-9]','',pname(s).lower())
def ptok(s): return [t for t in re.split(r'\s+',pname(s).lower()) if t]

def norm_team(s):
    n=clean(s)
    if n in ALIA: return ALIA[n]
    l=n.lower()
    for a,c in ALIA.items():
        if a.lower()==l or a.lower() in l: return c
    return ''

# (old name, new name, first season under the new name)
RENAMED=[('Delhi Daredevils','Delhi Capitals',2019),('Kings XI Punjab','Punjab Kings',2021)]

def season_team(s,season):
    """Known team name as used in that season, since Wikipedia often applies today's name to old seasons."""
    n=norm_team(s)
    for old,new,since in RENAMED:
        if n in (old,new): return new if season>=since else old
    return n

def money(raw):
    t=clean(raw)
    if not t or t.lower() in {'na','n/a','-','unsold'}: return None,None
    m=re.search(r'(\d+(?:\.\d+)?)',t.lower().replace(',',''))
    if not m: return None,t
    a=float(m.group(1)); l=t.lower()
    if 'crore' in l or ' cr' in l: return a*100,t
    if 'lakh' in l or ' lakhs' in l: return a,t
    return (a,f'{a:g} lakh') if a<=5000 else (a/100000,t)

def get(url,params=None):
    r=requests.get(url,headers=H,params=params,timeout=45); r.raise_for_status(); return r

def ensure_zip():
    RAW.mkdir(parents=True,exist_ok=True)
    if ZIP.exists() and ZIP.stat().st_size>1024: return
    ZIP.write_bytes(get(ZIP_URL).content)

def span(cell,attr):
    m=re.match(r'\d+',str(cell.get(attr) or ''))
    return max(1,int(m.group())) if m else 1

def table_rows(t):
    """Rows as {header: text}, repeating merged (rowspan/colspan) cells into every slot they cover."""
    rs=t.find_all('tr')
    if not rs: return []
    grid=[]; carry={}
    for r in rs:
        row=[]; cells=iter(r.find_all(['td','th'])); cell=next(cells,None)
        while cell is not None or len(row) in carry:
            i=len(row)
            if i in carry:
                text,left=carry.pop(i); row.append(text)
                if left>1: carry[i]=(text,left-1)
                continue
            text=clean(cell.get_text(' ',strip=True)); down=span(cell,'rowspan')
            for j in range(i,i+span(cell,'colspan')):
                row.append(text)
                if down>1: carry[j]=(text,down-1)
            cell=next(cells,None)
        grid.append(row)
    hs=[h.lower() for h in grid[0]]
    if not hs: return []
    return [dict(zip(hs,row+['']*(len(hs)-len(row)))) for row in grid[1:] if len(row)>=2]

def pick(d,*k):
    for kk,v in d.items():
        for x in k:
            if x in kk: return v
    return ''

def pick_price(d):
    """What the team paid, never the base or reserve price the bidding started from."""
    paid={k:v for k,v in d.items() if 'base' not in k and 'reserve' not in k}
    for target in ['auctioned price','winning bid','sold price','salary after','salary','price','amount']:
        for k,v in paid.items():
            # Some tables give the currency only in the column name.
            if target in k: return f'${v}' if 'usd' in k and v[:1].isdigit() else v
    return ''

def pick_team(d,season):
    """The team a player joined: skips columns about where they were before, including other years' teams."""
    joined={k:v for k,v in d.items() if not any(w in k for w in ['previous','former','old','from']) and all(int(y)==season for y in re.findall(r'20\d\d',k))}
    for target in [f'{season} ipl team',f'ipl {season} team',f'{season} team','new team','to team','to','ipl team','team','franchise']:
        for k,v in joined.items():
            if target in k: return v
    return ''

# First match wins. None means the table does not describe who joined or stayed in a squad.
TABLE_KINDS=[('support staff',None),('retire',None),('released',None),('summary',None),('purse',None),('withdraw','replacement'),('replacement','replacement'),('trade','trade'),('trading','trade'),('transfer','trade'),('retained','retained'),('retention','retained'),('re-signing','retained'),('resigning','retained'),('sold','auction'),('auction','auction'),('signing','auction'),('under-19','auction')]

def table_kind(heading,caption=''):
    """Movement type of a table, from its caption or else its own heading (never headings of earlier sections)."""
    for text in (caption.lower(),heading.lower()):
        for word,kind in TABLE_KINDS:
            if word in text: return kind
    return None

def tx_for_season(y):
    url=f'https://en.wikipedia.org/wiki/List_of_{y}_Indian_Premier_League_personnel_changes'
    html=get(url).text
    return [] if 'Wikipedia does not have an article' in html else tx_from_html(html,y,url)

def swap_cells(t,season):
    """(player, team) pairs from trade cells that read 'To <team>' followed by a list of players."""
    pairs=[]
    for cell in t.find_all('td'):
        head=re.match(r'To\s',clean(cell.get_text(' ',strip=True))) and cell.find('a')
        team=season_team(head.get_text(' ',strip=True),season) if head else ''
        if team in KNOWN: pairs+=[(pname(li.get_text(' ',strip=True)),team) for li in cell.find_all('li')]
    return pairs

def tx_from_html(html,y,url):
    s=BeautifulSoup(html,'html.parser'); out=[]; retired=set(); left=set()
    for t in s.find_all('table',class_='wikitable'):
        h=t.find_previous(['h2','h3','h4']); heading=clean(h.get_text(' ',strip=True)) if h else ''
        cap=clean(t.find('caption').get_text(' ',strip=True)) if t.find('caption') else ''
        if 'retired players' in cap.lower():
            # Retired before the season, so not in any squad even if already listed as retained.
            retired|={pkey(pick(r,'player','name')) for r in table_rows(t)}
            continue
        m=table_kind(heading,cap)
        if not m: continue
        rows=table_rows(t)
        if not rows: continue
        if m=='trade': out+=[Tx(y,team,p,'trade',None,None,url) for p,team in swap_cells(t,y)]
        withdrawals='withdraw' in (cap+heading).lower()
        group=''
        for r in rows:
            if len(r)>1 and len(set(r.values()))==1:
                # A full-width row names the team for the players listed below it.
                group=season_team(next(iter(r.values())),y)
                continue
            rp=pick(r,'replacement player') or r.get('replacement',''); rt=pick(r,'team')
            if rp and rt:
                p,tname=pname(rp),season_team(rt,y)
                if p and tname in KNOWN:
                    pl,lbl=money(pick(r,"replacement player's price",'replacement player price'))
                    out.append(Tx(y,tname,p,'replacement',pl,lbl,url))
                continue
            if withdrawals: continue  # nobody signed instead
            p=pname(pick(r,'player','name'))
            if not p or p.lower() in {'team','overall'}: continue
            tname=season_team(pick_team(r,y),y) or group or season_team(cap,y)
            if tname not in KNOWN: continue
            if m=='trade': left.add((pkey(p),season_team(pick(r,'from'),y)))
            rowtxt=' '.join(r.values()).lower(); mm=m
            if 'rtm' in rowtxt: mm='right-to-match'
            elif 'trade' in rowtxt and m!='replacement': mm='trade'
            pl,lbl=money(pick_price(r))
            out.append(Tx(y,tname,p,mm if mm in MP else 'inferred',pl,lbl,url,'n/a' in pick(r,'matches').lower()))
    d={}
    for t in out:
        if pkey(t.player) in retired or not re.search('[A-Za-z]',t.player) or re.search(r'\d|\bn/a\b',t.player,re.I): continue  # prices from shifted rows, blank cells
        if t.method in ('trade','retained') and (pkey(t.player),t.team) in left: continue  # traded away again
        k=(t.season,t.team,t.player); c=d.get(k)
        if (not c) or MP[t.method]>MP[c.method] or (c.pl is None and t.pl is not None): d[k]=t
    return list(d.values())

def player_names(infos):
    """Cricsheet player ID -> one unique display name.

    A player spelled several ways gets their most used name. When people share a name, the one with
    most matches keeps it and the others have their first team added.
    """
    used=defaultdict(Counter); first={}
    for info in sorted(infos,key=lambda i:i['dates'][0]):
        people=info['registry']['people']
        for team,players in info['players'].items():
            for raw in players:
                used[people[raw]][pname(raw)]+=1; first.setdefault(people[raw],norm_team(team))
    names={}; taken=set()
    for pid,spellings in sorted(used.items(),key=lambda x:(-sum(x[1].values()),x[0])):
        name=max(spellings,key=lambda n:(spellings[n],len(n)))
        if name in taken: name=f'{name} ({first[pid]})'
        if name in taken: raise ValueError(f'Cannot tell apart players named {name}')
        taken.add(name); names[pid]=name
    return names

def final_result(info):
    """(champion, runner-up) if this match is a decided final, else None."""
    if str((info.get('event') or {}).get('stage') or '').lower()!='final': return None
    outcome=info.get('outcome') or {}; winner=norm_team(outcome.get('winner') or outcome.get('eliminator') or '')
    if not winner: return None
    return winner,next(t for t in map(norm_team,info['teams']) if t!=winner)

def full_name(name,spellings,page_title=None):
    """Name to show people: their Wikipedia page's, else their most used squad-list one, else Cricsheet's."""
    if '(' in name: return name
    if page_title: return page_title.split(' (')[0]
    if not spellings: return name
    return max(spellings,key=lambda n:(spellings[n],len(n)))

def match_data():
    finals={}; stats={}; tsp=defaultdict(lambda:defaultdict(set)); seasons=defaultdict(lambda:defaultdict(set))
    with zipfile.ZipFile(ZIP,'r') as z:
        files=[m for m in z.namelist() if m.endswith('.json')]
        names=player_names(json.loads(z.read(m))['info'] for m in files)
        for m in files:
            p=json.loads(z.read(m)); info=p.get('info',{})
            if 'indian premier league' not in str((info.get('event') or {}).get('name') or '').lower(): continue
            # Use the match date: Cricsheet labels span years ('2009/10' is IPL 2010, '2020/21' is IPL 2020).
            y=int(str((info.get('dates') or ['0'])[0])[:4])
            if y<START or y>END: continue
            result=final_result(info)
            if result: finals[y]=result
            people=info['registry']['people']; who=lambda raw: names.get(people.get(raw),'')
            seen=set()
            for rt,players in (info.get('players') or {}).items():
                t=norm_team(rt)
                if t not in KNOWN: continue
                seasons[y][t]
                for rp in players:
                    pl=who(rp)
                    if not pl: continue
                    seen.add(pl); seasons[y][t].add(pl); tsp[t][y].add(pl)
                    st=stats.setdefault(pl,{'name':pl,'matches':0,'runs':0,'balls':0,'fours':0,'sixes':0,'innings':0,'outs':0,'bowlingBalls':0,'bowlingRuns':0,'wickets':0,'catches':0,'stumpings':0,'runOuts':0,'teamsBySeason':defaultdict(set)})
                    st['teamsBySeason'][y].add(t)
            for pl in seen: stats[pl]['matches']+=1
            bseen=set()
            for inn in p.get('innings',[]):
                for ov in inn.get('overs') or []:
                    for d in ov.get('deliveries') or []:
                        b=who(d.get('batter')); bw=who(d.get('bowler')); runs=d.get('runs') or {}; ex=d.get('extras') or {}
                        br=int(runs.get('batter') or 0); tr=int(runs.get('total') or 0)
                        if b in stats:
                            s=stats[b]; s['runs']+=br; s['fours']+=1 if br==4 else 0; s['sixes']+=1 if br==6 else 0
                            if 'wides' not in ex: s['balls']+=1
                            kk=(b,y)
                            if kk not in bseen: bseen.add(kk); s['innings']+=1
                        if bw in stats:
                            s=stats[bw]
                            if 'wides' not in ex and 'noballs' not in ex: s['bowlingBalls']+=1
                            s['bowlingRuns']+=tr
                        for w in d.get('wickets') or []:
                            outp=who(w.get('player_out')); kind=clean(str(w.get('kind') or '')).lower()
                            if outp in stats and kind not in {'retired hurt','retired out'}: stats[outp]['outs']+=1
                            if bw in stats and kind not in {'run out','retired hurt','obstructing the field','retired out'}: stats[bw]['wickets']+=1
                            for f in w.get('fielders') or []:
                                fn=who(f.get('name'))
                                if fn not in stats: continue
                                if kind=='caught': stats[fn]['catches']+=1
                                elif kind=='stumped': stats[fn]['stumpings']+=1
                                elif kind=='run out': stats[fn]['runOuts']+=1
    return stats,tsp,seasons,finals,{n:i for i,n in names.items()}

def build_lookup(stats):
    """Snapshot of Cricsheet players: name -> {season: teams}. Take it before adding Wikipedia-only names."""
    return {n:{y:set(ts) for y,ts in st['teamsBySeason'].items()} for n,st in stats.items()}

def name_match(full,cs):
    """2 = every word of the full name is in the Cricsheet name, 1 = initial and surname agree, 0 = different."""
    f,c=ptok(full),ptok(cs)
    if len(f)<2 or len(c)<2: return 0
    if set(f)<=set(c): return 2
    if f[0][0]!=c[0][0] or f[-1]!=c[-1]: return 0
    words=pname(cs).split()
    # A spelled-out middle word the full name lacks means someone else (Rajan Kumar is not R Vinay Kumar).
    if any(len(w)>1 and not w.isupper() and w.lower() not in f for w in words[1:-1]): return 0
    first=words[0]
    spelled_out=len(first)>2 and not first.isupper()
    return 0 if spelled_out and difflib.SequenceMatcher(None,f[0],c[0]).ratio()<0.8 else 1

def resolve(n,lookup,season,team=None,debut=False):
    """Cricsheet name for a Wikipedia name, or the name unchanged when no single player fits best.

    debut: had never played in the IPL before this season, so anyone with earlier matches is ruled out.
    """
    c=pname(n)
    if c in PLAYER_ALIASES: return PLAYER_ALIASES[c]
    namesakes=sum(pname(cs)==c for cs in lookup)
    if c in lookup and namesakes==1 and not (debut and min(lookup[c])<season): return c
    scored=[]
    for cs,years in lookup.items():
        quality=name_match(c,cs)
        if debut and min(years)<season: continue
        if not quality or min(abs(season-y) for y in years)>MAX_GAP_YEARS: continue
        now,before=years.get(season,set()),years.get(season-1,set())
        scored.append((16*(quality==2)+8*(team in now)+4*(team in before)+2*bool(now)+bool(before),cs))
    if not scored: return c
    best=max(scored)[0]; top=[cs for sc,cs in scored if sc==best]
    return top[0] if len(top)==1 else c

def wiki_summary(title):
    u=f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title.replace(' ','_'),safe='_()')}"
    r=requests.get(u,headers=H,timeout=25)
    return r.json() if r.status_code==200 else None

def extract_media(sumj):
    return {'imageUrl':((sumj.get('thumbnail') or {}).get('source')),'wikiUrl':(((sumj.get('content_urls') or {}).get('desktop') or {}).get('page')),'wikiTitle':sumj.get('title')}

def load_cache():
    if CACHE.exists():
        try: return json.loads(CACHE.read_text(encoding='utf-8'))
        except: pass
    return {'teams':{},'playerPages':{},'updatedAt':None}

def save_cache(c): c['updatedAt']=datetime.now(timezone.utc).isoformat(); CACHE.write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8')

def team_media(team,cache):
    if team in cache['teams']: return cache['teams'][team]
    s=wiki_summary(TEAM_WIKI.get(team,team)); m=extract_media(s) if s else {'imageUrl':None,'wikiUrl':None,'wikiTitle':None}
    cache['teams'][team]=m; return m

def is_ipl_era_cricketer(page):
    """Whether a Wikipedia page is about a cricketer young enough to have played in the IPL."""
    about=page.get('description') or ''; born=re.search(r'born (\d{4})',about)
    return 'cricket' in about.lower() and not (born and int(born.group(1))<1965)

def wiki_pages(titles):
    """title -> Wikipedia page for up to 50 titles, waiting when Wikipedia asks us to slow down."""
    q=fetch('https://en.wikipedia.org/w/api.php',params={'action':'query','format':'json','formatversion':2,'redirects':1,'prop':'pageimages|description','piprop':'thumbnail','pithumbsize':330,'pilimit':50,'titles':'|'.join(titles)}).json()['query']; time.sleep(1)
    moved={x['from']:x['to'] for k in ('normalized','redirects') for x in q.get(k,[])}
    found={x['title']:x for x in q['pages']}
    return {t:found.get(moved.get(moved.get(t,t),moved.get(t,t)),{}) for t in titles}

def fetch(url,**kw):
    """GET (or POST when `data` is given), waiting when the site asks us to slow down."""
    for _ in range(4):
        r=requests.request('POST' if 'data' in kw else 'GET',url,headers=H,timeout=60,**kw)
        if r.status_code!=429: break
        time.sleep(min(60,int(r.headers.get('Retry-After') or 10)))
    r.raise_for_status(); return r

def identify_players(person_ids):
    """name -> {'title','photo'} from Wikidata, matched on ESPNcricinfo ID so never on a shared name."""
    register=csv.DictReader(io.StringIO(fetch(PEOPLE_URL).content.decode('utf-8')))
    cricinfo={r['identifier']:r['key_cricinfo'] for r in register if r['key_cricinfo']}
    names={cricinfo[i]:n for n,i in person_ids.items() if i in cricinfo}
    query='SELECT ?id ?photo ?title WHERE { VALUES ?id { '+' '.join(f'"{i}"' for i in sorted(names) if i.isdigit())+' } ?item wdt:P2697 ?id. OPTIONAL { ?item wdt:P18 ?photo } OPTIONAL { ?page schema:about ?item; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?title } } ORDER BY ?id ?photo'
    people={}
    for row in fetch('https://query.wikidata.org/sparql',data={'query':query,'format':'json'}).json()['results']['bindings']:
        people.setdefault(names[row['id']['value']],{'title':row.get('title',{}).get('value'),'photo':row.get('photo',{}).get('value')})
    return people

# Photos no ID leads to, each confirmed from its Commons description. Matching names alone finds namesakes.
CONFIRMED_PHOTOS={'Aryaman Birla':'Aryaman Birla.jpg'}

def photo_thumbnail(photo):
    """330px version of a Wikimedia Commons file address."""
    return photo.replace('http://','https://')+'?width=330' if photo else None

def is_free_photo(url):
    """Commons holds only free files; anything else may not be reusable. Drawings are flags and logos."""
    return '/wikipedia/commons/' in url and '.svg' not in url.lower()

def media_from(page):
    image=(page.get('thumbnail') or {}).get('source') or ''
    return {'imageUrl':image if is_free_photo(image) else None,'wikiUrl':'https://en.wikipedia.org/wiki/'+urllib.parse.quote(page['title'].replace(' ','_'),safe='_()'),'wikiTitle':page['title']}

def drop_borrowed_pages(full_names,known,people):
    """When two players lead to one page, only the one it is certainly about, or is named after, keeps it."""
    owners=Counter(p['wikiUrl'] for p in known.values() if p.get('wikiUrl'))
    for n,p in known.items():
        if p.get('wikiUrl') and owners[p['wikiUrl']]>1 and not people.get(n,{}).get('title') and full_names.get(n)!=p['wikiTitle']: known[n]={}

def look_up_players(full_names,known,people):
    """Add name -> photo and Wikipedia page to `known`.

    Identified players get their own page. The rest are looked up by name, accepting only pages
    certainly about a cricketer. Misses are stored empty, so later builds only ask about new players.
    """
    exact={n:people[n]['title'] for n in full_names if people.get(n,{}).get('title')}
    todo=[n for n,title in exact.items() if n not in known or known[n].get('identifiedAs')!=title]
    for i in range(0,len(todo),50):
        batch=todo[i:i+50]; pages=wiki_pages([exact[n] for n in batch])
        for n in batch: known[n]={**media_from(pages[exact[n]] or {'title':exact[n]}),'identifiedAs':exact[n]}
    namesakes={n.split(' (')[0] for n in full_names if '(' in n}  # a page title can't say which one it means
    todo=[n for n in full_names if n not in known and '(' not in n and n not in namesakes]
    for suffix in ('',' (cricketer)',' (Indian cricketer)'):
        for i in range(0,len(todo),50):
            batch=todo[i:i+50]; pages=wiki_pages([full_names[n]+suffix for n in batch])
            for n in batch:
                page=pages[full_names[n]+suffix]
                if is_ipl_era_cricketer(page): known[n]=media_from(page)
        todo=[n for n in todo if n not in known]
    known.update({n:{} for n in todo}); drop_borrowed_pages(full_names,known,people)
    for n,person in people.items():
        if n in full_names and person.get('photo') and not known.get(n,{}).get('imageUrl'): known.setdefault(n,{})['imageUrl']=photo_thumbnail(person['photo'])
    for n,file in CONFIRMED_PHOTOS.items():
        if n in full_names: known.setdefault(n,{})['imageUrl']=photo_thumbnail('https://commons.wikimedia.org/wiki/Special:FilePath/'+urllib.parse.quote(file))

def season_caps(y):
    s=BeautifulSoup(get(f'https://en.wikipedia.org/wiki/{y}_Indian_Premier_League').text,'html.parser')
    ib=s.find('table',class_='infobox')
    if not ib: return None
    out={'year':y,'orangeCap':None,'purpleCap':None,'source':f'https://en.wikipedia.org/wiki/{y}_Indian_Premier_League'}
    for tr in ib.find_all('tr'):
        th,td=tr.find('th'),tr.find('td')
        if not th or not td: continue
        lab=clean(th.get_text(' ',strip=True)).lower()
        if 'most runs' not in lab and 'most wickets' not in lab: continue
        a=td.find('a'); pn=pname(a.get_text(' ',strip=True)) if a else pname(td.get_text(' ',strip=True)); mv=re.search(r'\((\d+)\)',clean(td.get_text(' ',strip=True)))
        cap={'playerName':pn,'value':int(mv.group(1)) if mv else None,'label':'runs' if 'most runs' in lab else 'wickets'}
        if 'most runs' in lab: out['orangeCap']=cap
        else: out['purpleCap']=cap
    return out if out['orangeCap'] or out['purpleCap'] else None

def statline(r):
    outs,runs,balls=r['outs'],r['runs'],r['balls']; bb,br=r['bowlingBalls'],r['bowlingRuns']; overs=bb/6
    return {'matches':r['matches'],'innings':r['innings'],'runs':runs,'balls':balls,'fours':r['fours'],'sixes':r['sixes'],'outs':outs,'battingAverage':round(runs/outs,2) if outs else None,'strikeRate':round(runs*100/balls,2) if balls else None,'wickets':r['wickets'],'bowlingBalls':bb,'bowlingRuns':br,'economy':round(br/overs,2) if overs else None,'bowlingStrikeRate':round(bb/r['wickets'],2) if r['wickets'] else None,'catches':r['catches'],'stumpings':r['stumpings'],'runOuts':r['runOuts']}

def pstr(v,raw):
    if raw: return raw
    if v is None: return None
    return f'{v/100:.2f} crore' if v>=100 else f'{v:.0f} lakh'

def build():
    ensure_zip(); cache=load_cache(); stats,tsp,seasons,finals,person_ids=match_data(); lookup=build_lookup(stats)
    tx=[]; spellings=defaultdict(Counter)
    for y in range(START,END+1):
        try:
            for t in tx_for_season(y):
                written=pname(t.player); t.player=resolve(written,lookup,t.season,t.team,t.debut); tx.append(t)
                spellings[t.player][written]+=1
        except: pass
    idx={}
    for t in tx:
        k=(t.season,t.team,t.player); c=idx.get(k)
        if (not c) or MP[t.method]>MP[c.method] or (c.pl is None and t.pl is not None): idx[k]=t
    for (y,t,p),v in idx.items():
        seasons[y][t].add(p); tsp[t][y].add(p)
        if p not in stats:
            stats[p]={'name':p,'matches':0,'runs':0,'balls':0,'fours':0,'sixes':0,'innings':0,'outs':0,'bowlingBalls':0,'bowlingRuns':0,'wickets':0,'catches':0,'stumpings':0,'runOuts':0,'teamsBySeason':defaultdict(set)}
        stats[p]['teamsBySeason'][y].add(t)
    players=sorted(stats); ids={p:slug(p) for p in players}
    caps=[]; capcnt=defaultdict(lambda:{'orange':0,'purple':0})
    for y in range(START,END+1):
        try:
            c=season_caps(y)
            if c: caps.append(c)
        except: pass
    for c in caps:
        if c.get('orangeCap',{}).get('playerName'):
            p=resolve(c['orangeCap']['playerName'],lookup,c['year']); c['orangeCap']['playerName']=p; c['orangeCap']['playerId']=ids.get(p,slug(p)); capcnt[p]['orange']+=1
        if c.get('purpleCap',{}).get('playerName'):
            p=resolve(c['purpleCap']['playerName'],lookup,c['year']); c['purpleCap']['playerName']=p; c['purpleCap']['playerId']=ids.get(p,slug(p)); capcnt[p]['purple']+=1
    tmedia={t:team_media(t,cache) for t in KNOWN}
    try: cache['people']=identify_players(person_ids)
    except requests.RequestException as e: print('Player identities not refreshed:',e)
    people=cache.get('people',{}); full_names={p:full_name(p,spellings[p],people.get(p,{}).get('title')) for p in players}
    cache.pop('players',None); photos=cache.setdefault('playerPages',{})
    try: look_up_players(full_names,photos,people)
    except requests.RequestException as e: print('Player photos not refreshed:',e)
    save_cache(cache)
    seasons_out=[]
    for y in sorted(seasons):
        teams=[]
        for t in sorted(seasons[y]):
            roster=[]
            for p in sorted(seasons[y][t]):
                x=idx.get((y,t,p))
                if x: acq,pl,lbl,src=x.method,x.pl,pstr(x.pl,x.label),x.src
                else: acq='retained' if p in tsp.get(t,{}).get(y-1,set()) else 'auction'; pl,lbl,src=None,None,'inferred-from-rosters'
                roster.append({'playerId':ids[p],'playerName':p,'acquisition':acq,'priceInLakh':pl,'priceLabel':lbl,'source':src,'playerImage':photos.get(p,{}).get('imageUrl')})
            teams.append({'teamId':TEAM_IDS.get(t,slug(t)),'teamName':t,'logoUrl':tmedia.get(t,{}).get('imageUrl'),'wikiUrl':tmedia.get(t,{}).get('wikiUrl'),'players':roster})
        cap=next((c for c in caps if c['year']==y),None)
        seasons_out.append({'year':y,'edition':f'IPL {y-2007}','teams':teams,'champion':TEAM_IDS[finals[y][0]] if y in finals else None,'runnerUp':TEAM_IDS[finals[y][1]] if y in finals else None,'awards':{'orangeCap':cap.get('orangeCap') if cap else None,'purpleCap':cap.get('purpleCap') if cap else None}})
    players_out=[]
    for p in players:
        raw=stats[p]; tl=[]; prev=None
        for y,ts in sorted(raw['teamsBySeason'].items(),key=lambda x:x[0]):
            for t in sorted(ts):
                x=idx.get((y,t,p))
                if x: mv,pl,lbl,src=x.method,x.pl,pstr(x.pl,x.label),x.src
                else: mv,pl,lbl,src=('retained' if t==prev else 'auction'),None,None,'inferred-from-rosters'
                tl.append({'year':y,'teamId':TEAM_IDS.get(t,slug(t)),'teamName':t,'movement':mv,'priceInLakh':pl,'priceLabel':lbl,'source':src}); prev=t
        ach=[]
        if raw['runs']>=5000: ach.append({'title':'5,000+ IPL runs','value':raw['runs']})
        if raw['wickets']>=150: ach.append({'title':'150+ IPL wickets','value':raw['wickets']})
        if raw['matches']>=150: ach.append({'title':'150+ IPL matches','value':raw['matches']})
        if capcnt[p]['orange']: ach.append({'title':'Orange Cap winner','value':capcnt[p]['orange']})
        if capcnt[p]['purple']: ach.append({'title':'Purple Cap winner','value':capcnt[p]['purple']})
        md=photos.get(p,{})
        players_out.append({'id':ids[p],'name':p,'fullName':full_names[p],'imageUrl':md.get('imageUrl'),'wikiUrl':md.get('wikiUrl'),'stats':statline(raw),'timeline':tl,'achievements':ach,'caps':{'orange':capcnt[p]['orange'],'purple':capcnt[p]['purple']}})
    teams_out=[]
    for t,sm in sorted(tsp.items()):
        if t not in KNOWN: continue
        tl=[]
        for y in sorted(sm):
            ps=[]
            for p in sorted(sm[y]):
                x=idx.get((y,t,p))
                ps.append({'playerId':ids.get(p,slug(p)),'playerName':p,'playerImage':photos.get(p,{}).get('imageUrl'),'acquisition':x.method if x else 'inferred','priceLabel':pstr(x.pl,x.label) if x else None,'source':x.src if x else 'cricsheet-match-roster'})
            tl.append({'year':y,'players':ps})
        teams_out.append({'id':TEAM_IDS.get(t,slug(t)),'name':t,'logoUrl':tmedia.get(t,{}).get('imageUrl'),'wikiUrl':tmedia.get(t,{}).get('wikiUrl'),'timeline':tl})
    lr=sorted([{'playerId':p['id'],'name':p['name'],'value':p['stats']['runs']} for p in players_out],key=lambda x:x['value'],reverse=True)[:30]
    lw=sorted([{'playerId':p['id'],'name':p['name'],'value':p['stats']['wickets']} for p in players_out],key=lambda x:x['value'],reverse=True)[:30]
    return {'meta':{'title':'IPL Timecapsule','generatedAt':datetime.now(timezone.utc).isoformat(),'seasonRange':{'start':START,'end':END},'sources':[ZIP_URL,'https://en.wikipedia.org/wiki/List_of_*_Indian_Premier_League_personnel_changes','https://en.wikipedia.org/wiki/*_Indian_Premier_League','https://en.wikipedia.org/api/rest_v1/page/summary/*'],'notes':['Match stats are computed from Cricsheet.','Player movement is sourced from personnel pages where available, otherwise inferred.','Logos/images/cap holders are sourced from Wikipedia where available.']},'seasons':seasons_out,'teams':teams_out,'players':players_out,'seasonCaps':caps,'leaderboards':{'mostRuns':lr,'mostWickets':lw}}

def main():
    GEN.mkdir(parents=True,exist_ok=True); APP.mkdir(parents=True,exist_ok=True); RAW.mkdir(parents=True,exist_ok=True)
    data=build(); out=json.dumps(data,ensure_ascii=False,indent=2)
    (GEN/'ipl-data.json').write_text(out,encoding='utf-8'); (APP/'ipl-data.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')  # compact: this one is downloaded by visitors
    print(f"Wrote dataset: {GEN/'ipl-data.json'}")
    print(f"Copied dataset to app: {APP/'ipl-data.json'}")
    print(f"Seasons: {len(data['seasons'])} | Teams: {len(data['teams'])} | Players: {len(data['players'])}")

if __name__=='__main__': main()
