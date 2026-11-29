#!/usr/bin/env python3
"""Project switch for a client report (page shell only). Idempotent; needs client_v3_patch first.
usage: client_proj_patch.py <report.html> [<out.html>]
Data: each campaign may carry "proj" (key) and data.projects = {key: "Arabic name"}; creatives may carry "proj".
With 2+ projects the page shows chips (all / each project) and every section follows the chosen project."""
import sys
p = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else p
t = open(p, encoding="utf8").read()
if "client-proj" in t:
    print("already patched"); open(out, "w", encoding="utf8").write(t); sys.exit()
assert "client-v3" in t, "run client_v3_patch first"
def rep(a, b):
    global t
    assert t.count(a) == 1, (a[:80], t.count(a)); t = t.replace(a, b)

rep('<div class="toolbar"><div class="chips" role="group" aria-label="الفترة" id="periods"></div>',
    '<div class="chips" role="group" aria-label="المشروع" id="projs" hidden style="margin-bottom:10px;width:fit-content"></div><div class="toolbar"><div class="chips" role="group" aria-label="الفترة" id="periods"></div>')
rep('''let period="start",plat="all";''', '''let period="start",plat="all",proj="all";
const ALLC=D.campaigns.slice(),PJ=D.projects||{},PJK=Object.keys(PJ).filter(k=>ALLC.some(c=>c.proj===k)),CLIENT0=D.client;
const firstDay=L=>L.reduce((m,c)=>Object.keys(c.days).reduce((x,d)=>d<x?d:x,m),END);
function applyProj(){D.campaigns=proj==="all"?ALLC:ALLC.filter(c=>c.proj===proj);P[0][2]=proj==="all"?START:firstDay(D.campaigns);
 const h=document.getElementById("client");if(h)h.textContent=CLIENT0+(proj==="all"?"":" · "+PJ[proj]);window.__proj=proj;
 const el=document.getElementById("projs");if(el){el.hidden=PJK.length<2;el.innerHTML='<button type="button" data-pj="all" aria-pressed="'+(proj==="all")+'">كل المشاريع</button>'+PJK.map(k=>'<button type="button" data-pj="'+k+'" aria-pressed="'+(proj===k)+'">'+esc(PJ[k])+"</button>").join("")}
 try{document.dispatchEvent(new CustomEvent("projchange",{detail:proj}))}catch(e){}}''')
rep('''render(true);
})();''', '''try{const s=localStorage.getItem("proj."+CLIENT0);if(s&&PJK.indexOf(s)>=0)proj=s}catch(e){}
document.addEventListener("click",e=>{const b=e.target.closest("[data-pj]");if(!b)return;proj=b.dataset.pj;try{localStorage.setItem("proj."+CLIENT0,proj)}catch(x){}applyProj();render(true)});
applyProj();
render(true);
})();''')
# creatives follow the project
rep('''const D=JSON.parse(document.getElementById("data").textContent),C=D.creatives||[];if(!C.length)return;''',
    '''const D=JSON.parse(document.getElementById("data").textContent),C0=D.creatives||[];if(!C0.length)return;let C=C0;''')
rep('''document.addEventListener("click",e=>{const w=e.target.closest("[data-cw]");''',
    '''document.addEventListener("projchange",e=>{const k=e.detail;C=k&&k!=="all"?C0.filter(g=>g.proj===k):C0;sec.hidden=!C.length;flt="all";if(C.length)draw()});
if(window.__proj&&window.__proj!=="all"){C=C0.filter(g=>g.proj===window.__proj);sec.hidden=!C.length}
document.addEventListener("click",e=>{const w=e.target.closest("[data-cw]");''')
rep('<!-- client-v3 -->', '<!-- client-v3 --><!-- client-proj -->')
open(out, "w", encoding="utf8").write(t); print("patched")
