# Builds the Midweek Meeting Prep home-screen version (pwa/) from the Claude version (index.html) and weeks/*.json
import os,re,json,shutil,hashlib,glob
src=open('index.html',encoding='utf-8').read()
a=src.find('<!DOCTYPE html>');a=a if a>=0 else src.lower().find('<!doctype html>',1)
b=src.rindex('</html>')+7
h=src[a:b] if a>0 else src
# every prepared week, newest first, built into the page so nothing depends on a download
ids=[w['id'] for w in json.load(open('weeks/index.json'))]
for f in glob.glob('weeks/*.json'):
    i=os.path.basename(f)[:-5]
    if i!='index' and i not in ids: ids.append(i)
wk=[json.load(open(f'weeks/{i}.json')) for i in sorted(set(ids),reverse=True) if os.path.exists(f'weeks/{i}.json')]
idx=[{'id':w['id'],'dates':w.get('dates'),'reading':w.get('reading')} for w in wk]
HEAD='''<link rel="manifest" href="manifest.webmanifest">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Midweek Prep">
<meta name="theme-color" content="#2b3a42">
<link rel="apple-touch-icon" href="icon-180.png">
<style>
#netpill{position:fixed;right:10px;bottom:10px;z-index:99;font:600 13px/1 system-ui,sans-serif;padding:8px 12px;border-radius:20px;background:#fff;border:1px solid #ddd;color:#555;box-shadow:0 2px 8px rgba(0,0,0,.12);pointer-events:none;transition:opacity .4s}
#netpill i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:7px;background:#3a9a5b}
#netpill.off i{background:#c8862a}#netpill.fade{opacity:0}
</style>
<script type="application/json" id="embeddedWeeks">'''+json.dumps(wk,ensure_ascii=False).replace('</','<\\/')+'''</script>
'''
t='<title>Midweek Meeting Prep</title>'
assert t in h; h=h.replace(t,t+'\n'+HEAD,1)
old='const dbWeeks={};'
assert old in h
h=h.replace(old,old+"try{for(const w of JSON.parse(document.getElementById('embeddedWeeks').textContent))dbWeeks[w.id]=w}catch(e){}",1)
old2="try{const r=await fetch('weeks/index.json');if(r.ok)addWeeks(await r.json())}catch(e){}"
assert old2 in h
h=h.replace(old2,"addWeeks(Object.values(dbWeeks));"+old2,1)
h=h.replace("status('Edits save on this device')","status('Edits save on this iPad')",1)
TAIL='''<div id="netpill" aria-live="polite"><i></i><span></span></div>
<script>
(function(){var p=document.getElementById('netpill'),s=p.querySelector('span'),t=null;
function show(){var on=navigator.onLine;p.classList.toggle('off',!on);s.textContent=on?'Online \\u00b7 up to date':'Offline mode \\u00b7 everything is saved on this iPad';p.classList.remove('fade');clearTimeout(t);if(on)t=setTimeout(function(){p.classList.add('fade')},4000);}
addEventListener('online',show);addEventListener('offline',show);show();
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});
/* newer weeks link to their workbook pictures on wol.jw.org: fetch them while online so the offline helper saves them on this iPad */
try{if(navigator.onLine&&'serviceWorker' in navigator){var urls=[];JSON.parse(document.getElementById('embeddedWeeks').textContent).forEach(function(w){(w.pics||[]).forEach(function(p){if(p.url)urls.push(p.url)})});navigator.serviceWorker.ready.then(function(){urls.forEach(function(u){fetch(u,{mode:'no-cors'}).catch(function(){})})})}}catch(e){}
})();
</script>
'''
i=h.rindex('</body>');h=h[:i]+TAIL+h[i:]
os.makedirs('pwa/weeks',exist_ok=True)
# Safety check: home-screen settings must sit inside <head>, or Safari makes a plain bookmark instead of an app.
_e=re.search(r'</head\s*>',h,re.I)
for _k in ('apple-mobile-web-app-capable','rel="manifest"','apple-touch-icon'):
    assert _e and 0<=h.find(_k)<_e.start(), 'STOP: '+_k+' is missing or outside <head>; Safari will not install this as an app'
open('pwa/index.html','w',encoding='utf-8').write(h)
json.dump(idx,open('pwa/weeks/index.json','w'),ensure_ascii=False)
for w in wk: json.dump(w,open(f"pwa/weeks/{w['id']}.json",'w'),ensure_ascii=False)
ver=hashlib.sha1(h.encode()).hexdigest()[:10]
# workbook pictures are separate files next to the page (pics/), saved on the iPad by the offline helper
pics=sorted(f for f in os.listdir('pics') if f.lower().endswith(('.jpg','.jpeg','.png','.webp'))) if os.path.isdir('pics') else []
os.makedirs('pwa/pics',exist_ok=True)
for f in pics: shutil.copy('pics/'+f,'pwa/pics/'+f)
ver=hashlib.sha1((h+'|'.join(pics)).encode()).hexdigest()[:10]
open('pwa/sw.js','w').write(open('tools/sw.template.js').read().replace('__VER__',ver).replace('__PICS__',json.dumps(['./pics/'+f for f in pics])))
for f in ('manifest.webmanifest','icon-180.png','icon-512.png','.nojekyll'):shutil.copy('tools/'+f,'pwa/'+f)
print('built',len(h)//1024,'KB | weeks:',[w['id'] for w in wk],'| pictures:',len(pics),'| cache',ver)
