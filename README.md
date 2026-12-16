# Personal finances

A small installable web app (PWA). All personal data lives in `data/data.enc.json`, encrypted:

- The data is encrypted with a fresh AES-256-GCM key each time it is rebuilt.
- That key is wrapped with an RSA-3072 public key (`data/keys.json`, field `pub`).
- The matching private key is stored only in encrypted form (AES-256-GCM, key derived from a passphrase with PBKDF2-SHA256, 600,000 rounds).
- The passphrase is not stored anywhere in this repository. Without it the data cannot be read.

Decryption happens in the browser with WebCrypto. You enter the passphrase once per device: the app then keeps a non-extractable key in that browser's IndexedDB and opens straight away. Clearing the site data in the browser removes it.

## Install on a phone
Open the GitHub Pages URL, unlock, then use "Add to Home Screen" (Safari) or "Install app" (Chrome).

## Rebuild the data
```
python3 tools/build_data.py --t212 <csv folder> --sheets <sheets.json> --out /tmp/data.json
python3 tools/encrypt.py /tmp/data.json      # needs only the public key
python3 tools/make_html.py                   # after changing app/tpl.html or app/boot.js
```
Never commit plaintext data files.
