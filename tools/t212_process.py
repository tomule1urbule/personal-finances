import csv,glob,sys,collections,re,json
rows=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.csv')):
    rows+=list(csv.DictReader(open(f,encoding='utf-8-sig')))
rows.sort(key=lambda r:r['Time (UTC)'])
F=lambda x:float(x) if x not in(None,'') else 0.0
pos={}  # ticker -> dict
cash=collections.defaultdict(float)
flows=[]; divs=[]; ints=collections.defaultdict(float); trades=[]
costs=collections.defaultdict(lambda:collections.defaultdict(float))
for r in rows:
    for k,lab in (('Currency conversion fee','FX fees'),('Withholding tax','Dividend tax'),('Stamp duty reserve tax','Stamp duty'),('French transaction tax','French tax'),('Deposit fee','Deposit fees')):
        if r.get(k) not in (None,''):
            costs[lab][r.get('Currency ('+k+')') or 'EUR']+=abs(float(r[k]))
    a=r['Action']; t=r['Ticker']; c=r['Currency (Total)']; tot=F(r['Total']); d=r['Time (UTC)'][:10]
    if a=='Currency conversion':
        m=re.match(r'([\d.]+) (\w+) -> ([\d.]+) (\w+)',r['Notes'])
        cash[m[2]]-=float(m[1]); cash[m[4]]+=float(m[3]); continue
    if a in('Market buy','Market sell'):
        n=F(r['No. of shares']); p=pos.setdefault(t,dict(t=t,name=r['Name'],isin=r['ISIN'],sh=0.0,cost={} ,pc=r['Currency (Price / share)'],realized=collections.defaultdict(float),div=collections.defaultdict(float),last=None,lastd=None,buys=0,sells=0))
        p['last']=F(r['Price / share']); p['lastd']=d; p['pc']=r['Currency (Price / share)']
        if a=='Market buy':
            cash[c]-=tot; p['cost'][c]=p['cost'].get(c,0)+tot; p['buys']+=1
        else:
            cash[c]+=tot; p['sells']+=1
            # reduce cost proportionally
            frac=n/p['sh'] if p['sh'] else 1
            for k in p['cost']: p['cost'][k]*= (1-frac)
            p['realized'][r['Currency (Result)'] or c]+=F(r['Result'])
        p['sh']+= n if a=='Market buy' else -n
        if abs(p['sh'])<1e-7: p['sh']=0; p['cost']={}
        trades.append(dict(d=d,a='Buy' if a=='Market buy' else 'Sell',t=t,n=n,p=F(r['Price / share']),pc=r['Currency (Price / share)'],tot=tot,c=c,res=F(r['Result'])))
        continue
    cash[c]+=tot
    if a.startswith('Dividend'):
        if t in pos: pos[t]['div'][c]+=tot
        divs.append(dict(d=d,t=t,v=tot,c=c))
    elif a=='Interest on cash': ints[(d[:7],c)]+=tot
    elif a in('Deposit','Withdrawal'): flows.append(dict(d=d,v=tot,c=c,note='promo' if 'Promotion' in r['Notes'] else ''))
    else: divs.append(dict(d=d,t=t or '-',v=tot,c=c,adj=a))
out=dict(
 cash={k:round(v,2) for k,v in cash.items()},
 positions=[dict(t=p['t'],name=p['name'],isin=p['isin'],sh=round(p['sh'],7),cost={k:round(v,2) for k,v in p['cost'].items()},pc=p['pc'],last=p['last'],lastd=p['lastd'],realized={k:round(v,2) for k,v in p['realized'].items()},div={k:round(v,2) for k,v in p['div'].items()},buys=p['buys'],sells=p['sells']) for p in pos.values()],
 flows=flows, divs=divs, interest=[dict(m=k[0],c=k[1],v=round(v,2)) for k,v in sorted(ints.items())], trades=trades,
 costs={k:{c:round(v,2) for c,v in d.items()} for k,d in costs.items()},
 first=rows[0]['Time (UTC)'][:10], last=rows[-1]['Time (UTC)'][:10])
json.dump(out,open(__import__('os').environ.get('T212_JSON','/tmp/t212.json'),'w'))
op=[p for p in out['positions'] if p['sh']>0]
for p in op: print(p['t'],p['sh'],p['cost'],p['pc'],p['last'],p['lastd'])
print(out['cash'], len(out['positions']), 'closed', len(out['positions'])-len(op))
print('realized', {c:round(sum(p['realized'].get(c,0) for p in out['positions']),2) for c in ['USD','EUR','GBP']})
print('divs', collections.Counter(), {c:round(sum(x['v'] for x in divs if x['c']==c),2) for c in['USD','EUR']})
print('dep', {c:round(sum(x['v'] for x in flows if x['c']==c),2) for c in['USD','EUR']})
print(len(json.dumps(out)))
