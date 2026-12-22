"""Build charts.json: each card's and Buckhouse song's Billboard Hot 100 run, for Billboard mode.

Reads every weekly Hot 100 since Aug 1958 from UT Data's public file
(https://github.com/utdata/rwd-billboard-data, MIT License). The Monday job in
.github/workflows/refresh-streams.yml runs this. By hand:

  python build/build_charts.py               download the chart file and rebuild
  python build/build_charts.py hot100.csv    use a copy you already have

It leaves charts.json alone and fails if the download looks incomplete, the
newest chart is over four weeks old, or a card's chart history shrank.

For each card: peak (best spot), weeks at that peak, weeks on the chart in that
run, and the first chart week. A card matches a chart entry with the same title
(ignoring case, punctuation and "(...)") and an overlapping artist. A double
A-side ("Come Together/Something") counts for both songs. Cards that never made
the Hot 100 (most songs before Aug 1958, album tracks, hits from other
countries) are left out, and Billboard mode skips them. So are songs released
before the Hot 100 began (4 Aug 1958): their chart run mostly came before it,
so a later re-entry (a Christmas classic, a 1974 reissue) would understate them.
"""
import csv,datetime,io,json,os,re,unicodedata,sys,difflib,collections,urllib.request
URL='https://raw.githubusercontent.com/utdata/rwd-billboard-data/main/data-out/hot-100-current.csv'
SD=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUM={'one':'1','two':'2','three':'3','four':'4','five':'5'}
STOP={'the','and','with','featuring','feat','band','orchestra','orch','his','her','their','from','sisters','brothers','group','trio','quartet'}
def norm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=s.replace('&',' and ').replace("'","").replace(".","")
    s=re.sub(r"\(.*?\)|\[.*?\]","",s)
    s=re.sub(r"[^a-z0-9 ]"," ",s)
    return " ".join(NUM.get(w,w) for w in s.split())
def tkeep(s):
    return tnorm(re.sub(r"[()\[\]]"," ",s))
def tnorm(s):
    s=norm(s); s=re.sub(r"\b(the|a|an)\b"," ",s); s=s.replace("in ","ing ").replace("g ","g ")
    return " ".join(s.split())
def atoks(a):
    a=re.sub(r"/[A-Z][a-z].*$","",a)  # "Judy Garland/Wizard of Oz" -> artist only
    ws=[w for w in norm(a).split() if w not in STOP]
    big={w for w in ws if len(w)>=4 or w.isdigit()}
    comp=re.sub(r"[^a-z0-9]","",unicodedata.normalize('NFKD',a.split(',')[0]).encode('ascii','ignore').decode().lower())
    return (big or set(ws)) | {"#"+comp}
def amatch(ca, cb):
    if ca & cb: return True
    a=[x for x in ca if x.startswith('#')][0]; b=[x for x in cb if x.startswith('#')][0]
    return len(a)>3 and (b.startswith(a) or difflib.SequenceMatcher(None,a,b[:len(a)+2]).ratio()>=0.8)
files=[a for a in sys.argv[1:] if not a.startswith('--')]
if files: raw=open(files[0],'rb').read()
else: raw=urllib.request.urlopen(URL,timeout=120).read()
songs={}; perweek=collections.Counter()
for row in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
    date,rank=row['chart_week'],int(row['current_week']); perweek[date]+=1
    k=(row['title'],row['performer']); s=songs.setdefault(k,{'ranks':[],'first':date,'last':date})
    s['ranks'].append(rank); s['first']=min(s['first'],date); s['last']=max(s['last'],date)
short=[d for d,n in perweek.items() if n!=100]
if len(perweek)<3500 or short: sys.exit('chart file looks incomplete (%d weeks, short: %s); charts.json left as it was' % (len(perweek),short[:5]))
newest=max(perweek)
if (datetime.date.today()-datetime.date.fromisoformat(newest)).days>28: sys.exit('newest chart is %s; the source may have stopped updating. charts.json left as it was' % newest)
for k,s in songs.items():
    r=s['ranks']; s['peak']=min(r); s['atPeak']=r.count(s['peak']); s['weeks']=len(r); del s['ranks']
bytitle=collections.defaultdict(list); byart=collections.defaultdict(list)
for (t,a),s in songs.items():
    for k in {tnorm(t), tkeep(t)}: bytitle[k].append((t,a,s))
    for w in atoks(a): byart[w].append((t,a,s))
cards=json.load(open(SD+'/songs.json',encoding='utf-8'))['songs']
try: cards.update(json.load(open(SD+'/extras.json',encoding='utf-8'))['songs'])  # Buckhouse songs
except FileNotFoundError: pass
DROP={'s029',   # 1991 Hot 100 entry is Natalie Cole's duet, not this record
      'x0583'}  # 1966 entry is the original, not the 2006 version with The Black Eyed Peas
ALIAS={'s050':('Shout - Part 1','The Isley Brothers'),'s455':('Mickey','Toni Basil')}
out={}; miss=[]; fuzzy=[]
for cid,c in cards.items():
    ca=atoks(c['artist']); nt=tnorm(c['title'])
    good=[x for k in {nt, tkeep(c['title'])} for x in bytitle.get(k,[]) if amatch(ca, atoks(x[1]))]
    how='exact'
    if cid in ALIAS: good=[(*ALIAS[cid],songs[ALIAS[cid]])]
    if cid in DROP: good=[]
    elif True:
        # same artist, close title (e.g. punctuation, subtitle)
        pool={(t,a):(t,a,s) for w in ca for (t,a,s) in byart.get(w,[])}.values()
        best=[(difflib.SequenceMatcher(None,nt,tnorm(t)).ratio(),(t,a,s)) for t,a,s in pool]
        best=[b for b in best if b[0]>=0.85 or nt in [tnorm(p) for p in b[1][0].split('/')]]
        if best and not good: good=[max(best,key=lambda b:b[0])[1]]; how='close'
        elif best: good=good+[b[1] for b in best if '/' in b[1][0]]
    if good:
        t,a,s=min(good,key=lambda x:(x[2]['peak'],-x[2]['atPeak'],-x[2]['weeks']))
        out[cid]={'peak':s['peak'],'atPeak':s['atPeak'],'weeks':s['weeks'],'first':s['first'][:10]}
        if '--audit' in sys.argv and cid[0]=='x' and (how=='close' or norm(a)!=norm(c['artist'])): print('audit',cid,c['year'],c['title'],'|',c['artist'],'->',t,'|',a,out[cid]['first'][:4],out[cid]['peak'])
        if how=='close': fuzzy.append((cid,c['title'],c['artist'],'->',t,a))
    else: miss.append((cid,c['year'],c['title'],c['artist']))
print('matched',len(out),'missing',len(miss),'close-title',len(fuzzy))
HOT100_START='1958-08-04'
try: DATES=json.load(open(SD+'/dates.json',encoding='utf-8'))['dates']
except Exception: DATES={}
def before_hot100(cid):
    d=DATES.get(cid) or str(cards[cid]['year'])
    if len(d)<10 and d==HOT100_START[:len(d)]: return out[cid]['first']<=HOT100_START  # only "1958" is known: go by its first chart week
    return d<HOT100_START
pre=[cid for cid in out if before_hot100(cid)]
for cid in pre: del out[cid]
print('left out as released before the Hot 100:',len(pre),'-> in Billboard mode:',len(out))
charts={cid:[v['peak'],v['atPeak'],v['weeks'],v['first']] for cid,v in sorted(out.items())}
try: old=json.load(open(SD+'/charts.json',encoding='utf-8'))['charts']
except FileNotFoundError: old={}
# chart history only grows: a peak can improve and weeks can be added, never the reverse
bad=[(cid,v,charts.get(cid)) for cid,v in old.items() if cid in cards and (cid not in charts or charts[cid][0]>v[0] or charts[cid][2]<v[2])]
if bad and '--force' not in sys.argv: sys.exit('chart history shrank for %d cards, so charts.json was left as it was: %s' % (len(bad),bad[:10]))
for cid,v in charts.items():
    if old.get(cid)!=v: print('changed',cid,cards[cid]['title'],old.get(cid),'->',v)
with open(SD+'/charts.json','w',encoding='utf-8',newline='\n') as f:
    f.write('{"source":"Billboard Hot 100 via UT Data (github.com/utdata/rwd-billboard-data)","through":"%s",\n"fields":["peak","weeksAtPeak","weeksOnChart","firstWeek"],\n"charts":{\n' % newest)
    f.write(',\n'.join('"%s":%s' % (k, json.dumps(v)) for k,v in charts.items()))
    f.write('\n}}\n')
print('charts.json is current through',newest)
