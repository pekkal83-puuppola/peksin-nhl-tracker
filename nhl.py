import datetime as dt
import json, urllib.request, urllib.parse, threading, base64
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor

BASE='https://api-web.nhle.com/v1/'
def request(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Peksin NHL Tracker/3.1'}),timeout=25) as r: return r.read()
def get(path): return json.loads(request(BASE+path))
@lru_cache(maxsize=4096)
def profile(pid): return get(f'player/{pid}/landing')
def local(t):
    x=dt.datetime.fromisoformat(t.replace('Z','+00:00')); y=x.year
    def last(m):
        d=dt.datetime(y,m,31,1,tzinfo=dt.timezone.utc); return d-dt.timedelta(days=(d.weekday()+1)%7)
    return x.astimezone(dt.timezone(dt.timedelta(hours=3 if last(3)<=x<last(10) else 2)))
def today(): return local(dt.datetime.now(dt.timezone.utc).isoformat()).date()
@lru_cache(maxsize=100)
def logo(team):
    try:
        from PIL import Image
        import io
        im=Image.open(io.BytesIO(request(f'https://a.espncdn.com/i/teamlogos/nhl/500/{team.lower()}.png'))).convert('RGBA'); im.thumbnail((34,34)); b=io.BytesIO(); im.save(b,format='PNG'); return b.getvalue()
    except Exception: return None

def games_for(day):
    games={g['id']:g for d in (day-dt.timedelta(days=1),day) for g in get('score/'+str(d)).get('games',[]) if local(g['startTimeUTC']).date()==day}
    return sorted(games.values(),key=lambda g:g['startTimeUTC'])

def fetch(day):
    games={g['id']:g for g in games_for(day)}
    active=[i for i,g in games.items() if g.get('gameState') in ('LIVE','CRIT','FINAL','OFF')]; rows=[]
    with ThreadPoolExecutor(max_workers=10) as pool:
        boxes=list(pool.map(lambda i:get(f'gamecenter/{i}/boxscore'),active)); candidates=[]
        for b in boxes:
            for side in ('awayTeam','homeTeam'):
                team=b[side]['abbrev']; other=b['homeTeam' if side=='awayTeam' else 'awayTeam']['abbrev']
                for kind,players in b.get('playerByGameStats',{}).get(side,{}).items():
                    for p in players:
                        if p.get('toi','00:00') in ('00:00','0:00'): continue
                        candidates.append((team,other,kind,p))
        for (team,other,kind,p),bio in zip(candidates,pool.map(lambda c:profile(c[3]['playerId']),candidates)):
            if (bio.get('nationality') or bio.get('birthCountry'))!='FIN': continue
            name=' '.join(bio.get(k,{}).get('default','') for k in ('firstName','lastName')); pct=p.get('savePctg'); pct=f'{pct*100:.1f}%' if isinstance(pct,(int,float)) else '-'
            rows.append((name,team,other,'MV' if kind=='goalies' else p.get('position','-'),p.get('goals','-'),p.get('assists','-'),p.get('points','-'),p.get('plusMinus','-'),p.get('sog','-'),p.get('pim','-'),p.get('toi','-'),p.get('saves','-'),pct))
    return sorted(rows,key=lambda r:r[6] if isinstance(r[6],int) else -1,reverse=True), sorted(games.values(),key=lambda g:g['startTimeUTC'])
def standings(day):
    y=day.year if day.month>=9 else day.year-1; season=f'{y}{y+1}'; rows=[]; start=0
    while True:
        params={'isAggregate':'false','isGame':'false','start':start,'limit':100,'sort':json.dumps([{'property':'points','direction':'DESC'}]),'cayenneExp':f'seasonId={season} and gameTypeId=2 and nationalityCode="FIN"'}
        data=json.loads(request('https://api.nhle.com/stats/rest/en/skater/summary?'+urllib.parse.urlencode(params))); batch=data.get('data',[])
        for p in batch:
            gp=p.get('gamesPlayed',0); pts=p.get('points',0); team=p.get('teamAbbrevs',''); rows.append((p.get('skaterFullName',''),team,gp,p.get('goals',0),p.get('assists',0),pts,p.get('plusMinus',0),round(pts/gp,2) if gp else 0))
        start+=len(batch)
        if not batch or start>=data.get('total',start): break
    return sorted(rows,key=lambda r:(-r[5],-r[3],r[0])),season

def league():
    data=get('standings/now')['standings']
    rows=[]
    for conf in ('Eastern','Western'):
        group=sorted((p for p in data if p.get('conferenceName','').startswith(conf)),key=lambda p:p['conferenceSequence'])
        direct={p['teamAbbrev']['default'] for p in group if 1<=p['divisionSequence']<=3}
        wild={p['teamAbbrev']['default'] for p in [q for q in group if q['teamAbbrev']['default'] not in direct][:2]}
        for p in group:
            team=p['teamAbbrev']['default']; mark='DIV' if team in direct else 'WC' if team in wild else 'OUT'
            rows.append((team,conf,p.get('divisionName',''),p.get('gamesPlayed',0),p.get('wins',0),p.get('losses',0),p.get('otLosses',0),p.get('points',0),p.get('goalDifferential',0),f"{p.get('l10Wins',0)}-{p.get('l10Losses',0)}-{p.get('l10OtLosses',0)}",mark,p['conferenceSequence']))
    if len(rows)!=32 or any(sum(r[1]==c for r in rows)!=16 for c in ('Eastern','Western')):
        raise ValueError('NHL ei palauttanut kaikkia 32 joukkuetta')
    return rows

