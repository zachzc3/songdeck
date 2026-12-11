"""Build charts.json: each card's Billboard Hot 100 run, for Billboard mode.

Reads the chart data from a local checkout of zachzc3.github.io (the
music-through-the-decades folder, data/YYYY.json, Hot 100 from Aug 1958).
It never writes there.

  python3 build/build_charts.py /path/to/zachzc3.github.io/music-through-the-decades .

For each card: peak (best spot), weeks at that peak, weeks on the chart in that
run, and the first chart week. A card matches a chart entry with the same title
(ignoring case, punctuation and "(...)") and an overlapping artist. A double
A-side ("Come Together/Something") counts for both songs. Cards that never made
the Hot 100 (most songs before Aug 1958, album tracks, hits from other
countries) are left out, and Billboard mode skips them. So are songs released
before the Hot 100 began (4 Aug 1958): their chart run mostly came before it,
so a later re-entry (a Christmas classic, a 1974 reissue) would understate them.
"""
import json,glob,re,unicodedata,sys,difflib,collections
SRC=sys.argv[1]; SD=sys.argv[2]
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
songs={}
for f in sorted(glob.glob(SRC+'/data/[12][0-9][0-9][0-9].json')):
    d=json.load(open(f)); tr=d['tracks']
    for date,rows in d['weeks'].items():
        for rank,i in rows:
            k=tuple(tr[i]); s=songs.setdefault(k,{'ranks':[],'first':date,'last':date})
            s['ranks'].append(rank); s['first']=min(s['first'],date); s['last']=max(s['last'],date)
for k,s in songs.items():
    r=s['ranks']; s['peak']=min(r); s['atPeak']=r.count(s['peak']); s['weeks']=len(r); del s['ranks']
bytitle=collections.defaultdict(list); byart=collections.defaultdict(list)
for (t,a),s in songs.items():
    for k in {tnorm(t), tkeep(t)}: bytitle[k].append((t,a,s))
    for w in atoks(a): byart[w].append((t,a,s))
cards=json.load(open(SD+'/songs.json'))['songs']
DROP={'s029'}  # 1991 Hot 100 entry is Natalie Cole's duet, not this record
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
        if how=='close': fuzzy.append((cid,c['title'],c['artist'],'->',t,a))
    else: miss.append((cid,c['year'],c['title'],c['artist']))
print('matched',len(out),'missing',len(miss),'close-title',len(fuzzy))
last=max(s['last'] for s in songs.values())[:10]
HOT100_START='1958-08-04'
try: DATES=json.load(open(SD+'/dates.json'))['dates']
except Exception: DATES={}
pre=[cid for cid in out if (DATES.get(cid) or str(cards[cid]['year'])) < HOT100_START]
for cid in pre: del out[cid]
print('left out as released before the Hot 100:',len(pre),'-> in Billboard mode:',len(out))
charts={cid:[v['peak'],v['atPeak'],v['weeks'],v['first']] for cid,v in sorted(out.items())}
with open(SD+'/charts.json','w') as f:
    f.write('{"source":"Billboard Hot 100 via music-through-the-decades","through":"%s",\n"fields":["peak","weeksAtPeak","weeksOnChart","firstWeek"],\n"charts":{\n' % last)
    f.write(',\n'.join('"%s":%s' % (k, json.dumps(v)) for k,v in charts.items()))
    f.write('\n}}\n')
if len(sys.argv)>3: json.dump({'out':out,'miss':miss,'fuzzy':fuzzy},open(sys.argv[3],'w'))
