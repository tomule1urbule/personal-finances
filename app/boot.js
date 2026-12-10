{
const b=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const idb=(mode,fn)=>new Promise((ok,no)=>{const r=indexedDB.open('pf',1);r.onupgradeneeded=()=>r.result.createObjectStore('k');r.onerror=()=>no(r.error);r.onsuccess=()=>{const t=r.result.transaction('k',mode),q=fn(t.objectStore('k'));t.oncomplete=()=>ok(q&&q.result);t.onerror=()=>no(t.error)}});
const get=async u=>{const r=await fetch(u,{cache:'no-cache'});if(!r.ok)throw new Error('Could not load '+u);return r.json()};
async function privFromPass(pass){const K=await get('data/keys.json');const base=await crypto.subtle.importKey('raw',new TextEncoder().encode(pass),'PBKDF2',false,['deriveKey']);
 const kek=await crypto.subtle.deriveKey({name:'PBKDF2',salt:b(K.salt),iterations:K.iter,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['decrypt']);
 const pk8=await crypto.subtle.decrypt({name:'AES-GCM',iv:b(K.iv)},kek,b(K.priv));
 return crypto.subtle.importKey('pkcs8',pk8,{name:'RSA-OAEP',hash:'SHA-256'},false,['decrypt'])}
async function dec(priv,path){const E=await get(path);const raw=await crypto.subtle.decrypt({name:'RSA-OAEP'},priv,b(E.key));
 const k=await crypto.subtle.importKey('raw',raw,'AES-GCM',false,['decrypt']);const pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:b(E.iv)},k,b(E.ct));return JSON.parse(new TextDecoder().decode(pt))}
async function openData(priv){const D=await dec(priv,'data/data.enc.json');try{const X=await dec(priv,'data/hist.enc.json');if(Array.isArray(X)){if(!(D.hist&&D.hist.length))D.hist=X}else for(const k in X){if(D[k]==null||(Array.isArray(D[k])&&!D[k].length))D[k]=X[k]}}catch(_){}return D}
function start(D){window.D=D;const s=document.createElement('script');s.textContent='const D=window.D;'+document.getElementById('appjs').textContent;document.body.appendChild(s);document.getElementById('lock').remove();document.getElementById('lockBtn').hidden=false}
document.getElementById('lockBtn').onclick=async()=>{try{await idb('readwrite',s=>s.delete('priv'))}catch(e){}location.reload()};
const msg=t=>document.getElementById('lmsg').textContent=t;
document.getElementById('lf').onsubmit=async e=>{e.preventDefault();msg('Opening…');try{const p=await privFromPass(document.getElementById('pw').value);const D=await openData(p);if(document.getElementById('rem').checked){try{await idb('readwrite',s=>s.put(p,'priv'))}catch(_){}}start(D)}catch(err){msg(err.name==='OperationError'?'Wrong passphrase.':err.message)}};
(async()=>{try{const p=await idb('readonly',s=>s.get('priv'));if(p){msg('Opening…');start(await openData(p))}}catch(e){msg('')}})();
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
}
