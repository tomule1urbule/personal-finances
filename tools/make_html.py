"""Build index.html from app/tpl.html: the app code stays readable, the data is loaded and decrypted in the browser."""
import re
s=open('app/tpl.html').read()
s=s.replace('<script>const D=__DATA__;</script>','')
head_add='''<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0b1f4b"><link rel="apple-touch-icon" href="icon-192.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="robots" content="noindex">
<style>#lock{position:fixed;inset:0;z-index:20;background:#0b1f4b;color:#fff;display:grid;place-items:center;padding:24px}#lock form{display:grid;gap:12px;width:min(360px,100%)}#lock h1{font-size:32px}#lock input{background:#fff;color:#0b1f4b}#lock .mut{color:#c9d2ea}</style>'''
s=s.replace('</head>',head_add+'</head>',1)
lock='''<div id="lock"><form id="lf" hidden><h1>Personal finances</h1><p class="mut">Encrypted. Enter your passphrase once and this device remembers it.</p><input id="pw" type="password" autocomplete="current-password" placeholder="Passphrase" required><button class="btn pri">Open</button><p class="mut" id="lmsg"></p></form></div>'''
s=s.replace('<header class="band">',lock+'<header class="band">',1)
# app script -> inert until unlocked
i=s.rfind('<script>\n{')
s=s[:i]+'<script type="text/plain" id="appjs">'+s[i+len('<script>'):]
boot=open('app/boot.js').read()
s=s.replace('</body>','<script>'+boot+'</script></body>')
open('index.html','w').write(s);print('index.html',len(s))
