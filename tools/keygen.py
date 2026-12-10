"""Create data/keys.json: an RSA key pair whose private half is encrypted with a passphrase.
Usage: PF_PASSPHRASE=... python3 tools/keygen.py   (run once; the passphrase is never stored)"""
import os,json,base64
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
b=lambda x:base64.b64encode(x).decode()
pw=os.environ['PF_PASSPHRASE'].encode()
key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
pk8=key.private_bytes(serialization.Encoding.DER,serialization.PrivateFormat.PKCS8,serialization.NoEncryption())
pub=key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
salt,iv,it=os.urandom(16),os.urandom(12),600000
kek=PBKDF2HMAC(hashes.SHA256(),32,salt,it).derive(pw)
json.dump(dict(v=1,iter=it,salt=b(salt),iv=b(iv),priv=b(AESGCM(kek).encrypt(iv,pk8,None)),pub=b(pub)),open('data/keys.json','w'),indent=1)
print('data/keys.json written')
