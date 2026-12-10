"""Assemble data.json for the app.
Inputs (kept OUT of the repo, e.g. in /tmp):
  --t212 DIR         Trading 212 CSV exports
  --sheets FILE      JSON with values read from the Google Sheets:
                     {"hl": [[...rows of Holdings & Liabilities Sheet1...]],
                      "tx": [[date,type,category,amount,description], ...]  (budget sheet, Transactions tab),
                      "prices": [[ticker,symbol,price,currency], ...]      (budget sheet, Prices tab),
                      "categories": [[category, group, monthly plan], ...]       (budget sheet, Categories!A5:C),
                      "hist": [[...History!A2:J rows...]], "facts": "<Facts!A2 JSON string>",
                      "hlId": "...", "budgetId": "..."  (optional, used by the Claude version)}
  --out FILE"""
import argparse,json,subprocess,sys,os,re,time
ap=argparse.ArgumentParser();ap.add_argument('--t212');ap.add_argument('--sheets');ap.add_argument('--out');a=ap.parse_args()
here=os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable,'-I',os.path.join(here,'t212_process.py'),a.t212],check=True,stdout=subprocess.DEVNULL)
t212=json.load(open(os.environ.get('T212_JSON','/tmp/t212.json')))
S=json.load(open(a.sheets))
def num(s):
    s=str(s).strip(); neg=s.startswith('(') or s.startswith('-') or '−' in s
    v=re.sub(r'[^\d.]','',s.replace(',','')); return 0.0 if not v else (-float(v) if neg else float(v))
tx=[dict(date=str(r[0])[:10],type=r[1] if len(r)>1 else '',cat=r[2],amt=num(r[3]),desc=r[4] if len(r)>4 else '',row=i+2) for i,r in enumerate(S['tx']) if len(r)>3 and r[0] and r[2]]
tx.sort(key=lambda t:t['date'])
if 'categories' in S:
    S['group']={r[0]:r[1] for r in S['categories'] if len(r)>1 and r[0]}
    S['plan']={r[0]:num(r[2]) if len(r)>2 else 0 for r in S['categories'] if len(r)>1 and r[0]}
    S['catRows']=[[r[0],i+5] for i,r in enumerate(S['categories']) if len(r)>1 and r[0]]
HLCOLS=[dict(k='td',l='Term deposit (Luminor)'),dict(k='sav',l='Revolut savings'),dict(k='crypto',l='Crypto',btc=True),dict(k='t212',l='Trading 212'),dict(k='house',l='House'),dict(k='other',l='Other assets'),dict(k='hloan',l='House loan'),dict(k='oliab',l='Other liabilities'),dict(k='cash',l='Cash available')]
D=dict(t212=t212,tx=tx,group=S['group'],plan=S['plan'],budgetCats=[c for c in S['group'] if S['group'][c]!='Not counted'],
 catRows=S.get('catRows',[]),hl=S['hl'],hist=S.get('hist',[]),facts=(json.loads(S['facts']) if isinstance(S.get('facts'),str) else S.get('facts')),prices=S['prices'],builtAt=int(time.time()*1000),hlCols=S.get('hlCols',HLCOLS),hlId=S.get('hlId',''),budgetId=S.get('budgetId',''),budgetUrl=S.get('budgetUrl',''),claudeUrl=S.get('claudeUrl',''))
json.dump(D,open(a.out,'w'),ensure_ascii=False,separators=(',',':'))
print('wrote',a.out,len(tx),'transactions')
