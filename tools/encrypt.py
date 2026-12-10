"""Encrypt data.json for the app using only the PUBLIC key in data/keys.json (no passphrase needed).
Usage: python3 tools/encrypt.py path/to/data.json [out]  -> data/data.enc.json (default)
History: python3 tools/encrypt.py hist_rows.json data/hist.enc.json (static, kept when refresh has no 'hist')"""
import os,sys,json,base64
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
b=lambda x:base64.b64encode(x).decode()
K=json.load(open('data/keys.json'))
pub=serialization.load_der_public_key(base64.b64decode(K['pub']))
OUT=sys.argv[2] if len(sys.argv)>2 else 'data/data.enc.json'
pt=open(sys.argv[1],'rb').read(); json.loads(pt)
k,iv=AESGCM.generate_key(256),os.urandom(12)
wk=pub.encrypt(k,padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=None))
json.dump(dict(v=1,key=b(wk),iv=b(iv),ct=b(AESGCM(k).encrypt(iv,pt,None))),open(OUT,'w'))
print(OUT,'written',len(pt),'bytes plaintext')
