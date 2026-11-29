#!/usr/bin/env python3
"""Client report v3 (page shell only; the data block is never touched). Idempotent.
usage: client_v3_patch.py <report.html> [<out.html>]
- periods: from campaign start, this month, last month, this week (Sat-Fri), last week, 3 / 6 / 12 months, custom
- clean campaign names (Copy / TEST / punctuation removed, duplicates merged); data.manual.names overrides a name
- automatic recommendations removed; "ما تم إنجازه" panel from data.manual.done [{w:"YYYY-MM-DD" (Saturday), items:[...]}]
- creatives: best performers only, no weak / fatigue labels, no per-card recommendations
- technical metrics (CTR, CPC, CPM, conversion rate) moved to a collapsed "تفاصيل إضافية" panel
- "this month vs last month" comparison panel"""
import sys, re
p = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else p
t = open(p, encoding="utf8").read()
if "client-v3" in t:
    print("already patched"); open(out, "w", encoding="utf8").write(t); sys.exit()

def rep(a, b, cnt=1):
    global t
    n = t.count(a)
    assert n == cnt, (a[:80], n)
    t = t.replace(a, b)

def rep_re(pat, b):
    global t
    t2, n = re.subn(pat, lambda m: b, t, count=1)
    assert n == 1, pat
    t = t2

# ---------- markup ----------
rep('''  <div class="grid2">
    <section class="panel"><div class="panel-h"><h2>الأداء اليومي · آخر 30 يومًا</h2><div class="legend" id="legend"></div></div><div id="trend" dir="ltr"></div></section>
    <section class="panel"><div class="panel-h"><h2>التوصيات</h2><span class="stamp">مقترحات فريق 101 Agency للفترة القادمة</span></div><ol class="recs" id="recs"></ol></section>
  </div>''',
'''  <section class="panel" id="xmom"><div class="panel-h"><h2>الشهر الحالي مقابل الشهر الماضي</h2><span class="stamp" id="xmomLbl"></span></div><div class="xmom" id="xmomB"></div><p class="note" id="xmomN" style="margin:10px 0 0"></p></section>
  <section class="panel" id="xdone" hidden><div class="panel-h"><h2>ما تم إنجازه</h2><span class="stamp">من فريق 101 Agency</span></div><div id="xdoneB"></div></section>
  <section class="panel"><div class="panel-h"><h2>الأداء اليومي · آخر 30 يومًا</h2><div class="legend" id="legend"></div></div><div id="trend" dir="ltr"></div></section>''')
rep('<th>الظهور</th><th>النقرات</th><th>تكلفة النقرة</th><th>نسبة النقر</th><th>نسبة التحويل</th></tr></thead><tbody id="rows">',
    '<th>الظهور</th><th>النقرات</th></tr></thead><tbody id="rows">')
rep('''  <section class="panel"><details id="dailyBox">''',
'''  <section class="panel"><details id="xtech"><summary><h2 style="display:inline">تفاصيل إضافية</h2> <span class="stamp">مؤشرات فنية للفترة المختارة · اضغط للعرض</span></summary>
    <div class="tbl-wrap" style="margin-top:10px"><table><thead><tr><th>المنصة</th><th>مرات الظهور</th><th>النقرات</th><th>نسبة النقر</th><th>تكلفة النقرة</th><th>تكلفة الألف ظهور</th><th>نسبة التحويل</th></tr></thead><tbody id="xtechB"></tbody></table></div>
    <p class="note" style="margin:10px 0 0">نسبة النقر = النقرات ÷ مرات الظهور. نسبة التحويل = العملاء المحتملون ÷ النقرات.</p></details>
  </section>
  <section class="panel"><details id="dailyBox">''')
rep_re(r'<p class="note" style="margin:0 0 10px">كل تصميم محسوب مرة واحدة[^<]*</p>',
       '<p class="note" style="margin:0 0 10px">التصاميم الأعلى أداءً في الفترة، مرتبة حسب عدد التسجيلات. كل تصميم محسوب مرة واحدة حتى لو استُخدم في أكثر من إعلان أو حملة.</p>')

CSS = '''<style>
/* client-v3 */
#creFilter{display:none!important}
.xmom{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
@media (max-width:700px){.xmom{grid-template-columns:minmax(0,1fr)}}
.xmom .xtile .val{margin-bottom:4px}
.xmom .vs{font-size:12.5px;color:var(--muted);line-height:1.7}
.xweek{border:1px solid var(--line);border-radius:10px;padding:12px 14px;background:rgba(44,194,187,.05)}
.xweek+.xweek{margin-top:10px}
.xweek h3{margin:0 0 6px;font-size:13.5px;color:var(--gold-hi);font-weight:600}
.xweek ul{margin:0;padding-inline-start:18px;font-size:13.5px;line-height:1.9}
</style>
'''
rep('<!--DATA-START-->', CSS + '<!--DATA-START-->')

# ---------- main script ----------
rep_re(r'const P0?=\[\["today".*?\n(?:const P=.*?\n)?let period=(?:D\.start\?"all":)?"7d",plat="all";',
'''const START=D.start||D.campaigns.reduce((m,c)=>Object.keys(c.days).reduce((x,d)=>d<x?d:x,m),END);
const mback=(d,n)=>{const y=+d.slice(0,4),m=+d.slice(5,7)-1-n,yy=y+Math.floor(m/12),mm=((m%12)+12)%12,dim=new Date(Date.UTC(yy,mm+1,0)).getUTCDate();return shift(yy+"-"+String(mm+1).padStart(2,"0")+"-"+String(Math.min(+d.slice(8),dim)).padStart(2,"0"),1)};
const WS=shift(END,-((new Date(END+"T12:00:00Z").getUTCDay()+1)%7)),M1=END.slice(0,8)+"01",LM2=shift(M1,-1),LM1=LM2.slice(0,8)+"01";
const P=[["start","من بداية الحملة",START,END],["month","الشهر الحالي",M1,END],["lastm","الشهر الماضي",LM1,LM2],["week","هذا الأسبوع",WS,END],["lastw","الأسبوع الماضي",shift(WS,-7),shift(WS,-1)],["3m","آخر 3 شهور",mback(END,3),END],["6m","آخر 6 شهور",mback(END,6),END],["12m","آخر سنة",mback(END,12),END]];
let period="start",plat="all";''')
rep('try{const s=localStorage.getItem(', 'try{const s=localStorage.getItem(', 1)
rep_re(r'const cmpTxt=(?:p\[0\]==="all"\?"منذ انطلاق الحملة":)?len===1', '''const cmpTxt=p[0]==="start"?"منذ انطلاق الحملة":len===1''')
# clean names + merge duplicates
rep(''' const camps=cs.map(c=>Object.assign({name:c.name,status:c.status,p:c.p},sum(within(c,a,b)))).filter(c=>c.s>0).sort((x,y)=>y.s-x.s);''',
''' const G={};for(const c of cs){const n=cname(c.name),k=c.p+"|"+n,L=within(c,a,b);if(!L.length)continue;const g=G[k]=G[k]||{name:n,p:c.p,status:"",L:[]};g.L=g.L.concat(L);if(isActive(c.status)||!g.status)g.status=c.status}
 const camps=Object.values(G).map(g=>Object.assign({name:g.name,status:g.status,p:g.p},sum(g.L))).filter(c=>c.s>0).sort((x,y)=>y.s-x.s);''')
rep('''function render(anim){''', '''function cname(n){const raw=String(n).trim(),o=(D.manual&&D.manual.names)||{};if(o[raw])return o[raw];
 const s=clean(raw).replace(/[-–—]?\\s*\\bcopy\\b(\\s*\\d+)?/ig," ").replace(/\\btest\\b/ig," ").replace(/[,،_|]+/g," ").replace(/\\s+[-–—](?=\\s*[-–—]|\\s*$)/g," ").replace(/^\\s*[-–—]\\s*/,"").replace(/\\s{2,}/g," ").trim();return s||raw}
function render(anim){''')
rep('''function cname(n){''', '''function clean(raw){return raw.replace(/\\bcopy\\s*\\d*\\s+of\\b/ig," ").replace(/[-–—]?\\s*\\bcopy\\b(\\s*\\d+)?/ig," ").replace(/\\btest\\b/ig," ").replace(/[,،_|]+/g," ").replace(/\\s+[-–—.](?=\\s*[-–—.]|\\s*$)/g," ").replace(/^\\s*[-–—.]\\s*/,"").replace(/\\s{2,}/g," ").trim()}
window.__clean=clean;
function cname(n){''')
# KPIs: client-friendly second row
rep('''  k("","مرات الظهور",cnt(all.i),delta(all.i,prev.i,false),"")+k("","النقرات",cnt(all.c),delta(all.c,prev.c,false),"")+k("","نسبة النقر",pct(all.ctr),delta(all.ctr,prev.ctr,false),"")+k("","تكلفة الألف ظهور",money(all.cpm),delta(all.cpm,prev.cpm,true),"CPM");''',
'''  k("","مرات الظهور",cnt(all.i),delta(all.i,prev.i,false),"")+k("","النقرات",cnt(all.c),delta(all.c,prev.c,false),"")+k("","متوسط العملاء يوميًا",'<span class="num">'+nf1.format(all.res/len)+"</span>",delta(all.res/len,prev.res/len,false),"عميل محتمل في اليوم")+k("","متوسط الصرف اليومي",money(all.s/len),"","");''')
rep(''' renderExtras(a,b,len,all,prev,by,tot,camps,cs);''', ''' xtech(by,all);xmom();xdone(a,b);
 renderExtras(a,b,len,all,prev,by,tot,camps,cs);''')
rep('''t+=". وصلت الإعلانات إلى <b>"+nf0.format(all.i)+"</b> ظهور بنسبة نقر "+(isFinite(all.ctr)?nf2.format(all.ctr)+"%":"—")+".";''',
    '''t+=". وصلت الإعلانات إلى <b>"+nf0.format(all.i)+"</b> ظهور.";''')
# campaign table without technical columns
rep('''<td>"+cnt(c.i)+"</td><td>"+cnt(c.c)+"</td><td>"+money(c.c?c.s/c.c:NaN)+"</td><td>"+pct(c.ctr)+"</td><td>"+pct(c.c?c.res/c.c*100:NaN)+"</td>";''',
    '''<td>"+cnt(c.i)+"</td><td>"+cnt(c.c)+"</td>";''')
rep('''<tr><td colspan="13" class="note">لا يوجد صرف في هذه الفترة.</td></tr>''', '''<tr><td colspan="10" class="note">لا يوجد صرف في هذه الفترة.</td></tr>''')
# platform cards without technical metrics
rep(''',["نسبة النقر",pct(x.ctr)],["تكلفة النقرة",money(x.c?x.s/x.c:NaN)],["تكلفة الألف ظهور",money(x.cpm)],["نسبة التحويل",pct(x.c?x.res/x.c*100:NaN)]];''',
    ''',["متوسط العملاء يوميًا",'<span class="num">'+nf1.format(x.res/len)+"</span>"],["نماذج / محادثات",cnt(x.f)+" / "+cnt(x.m)]];''')
# automatic recommendations: element removed, keep the code harmless
rep('''$("#recs").innerHTML=(recs.length''', '''if($("#recs"))$("#recs").innerHTML=(recs.length''')
# new helpers, placed before drawTrend
rep('''function drawTrend(a,b){''', '''function xtech(by,all){const el=$("#xtechB");if(!el)return;const r=(l,x)=>"<tr><td>"+l+"</td><td>"+cnt(x.i)+"</td><td>"+cnt(x.c)+"</td><td>"+pct(x.ctr)+"</td><td>"+money(x.c?x.s/x.c:NaN)+"</td><td>"+money(x.cpm)+"</td><td>"+pct(x.c?x.res/x.c*100:NaN)+"</td></tr>";
 el.innerHTML=PK.filter(q=>(plat==="all"||plat===q)&&by[q].s>0).map(q=>r(ptag(q),by[q])).join("")+r("<b>الإجمالي</b>",all)}
function xmom(){const el=$("#xmomB");if(!el)return;const cs=campsIn(),day=+END.slice(8),y=+LM1.slice(0,4),m=+LM1.slice(5,7),dim=new Date(Date.UTC(y,m,0)).getUTCDate(),same=LM1.slice(0,8)+String(Math.min(day,dim)).padStart(2,"0");
 const T=sum(cs.flatMap(c=>within(c,M1,END))),S=sum(cs.flatMap(c=>within(c,LM1,same))),F=sum(cs.flatMap(c=>within(c,LM1,LM2)));
 const mn=d=>new Date(d+"T12:00:00Z").toLocaleDateString("ar-SA-u-nu-latn",{month:"long",timeZone:"UTC"});
 $("#xmomLbl").textContent=mn(M1)+" حتى يوم "+day+" مقابل نفس الأيام من "+mn(LM1)+(plat==="all"?"":" · "+PL[plat].l);
 const tile=(l,v,pv,d)=>'<div class="xtile"><div class="lbl">'+l+'</div><div class="val">'+v+" "+d+'</div><div class="vs">'+mn(LM1)+" (نفس الأيام): "+pv+"</div></div>";
 el.innerHTML=tile("الصرف",money(T.s),money(S.s),delta(T.s,S.s,false).replace(/delta (up|down)/,"delta flat"))+tile("العملاء المحتملون",cnt(T.res),cnt(S.res),delta(T.res,S.res,false))+tile("تكلفة العميل المحتمل",money(T.cpl),money(S.cpl),delta(T.cpl,S.cpl,true));
 $("#xmomN").innerHTML=F.s>0?"إجمالي "+mn(LM1)+" كاملًا: صرف "+money(F.s)+" · "+cnt(F.res)+" عميلًا محتملًا · تكلفة العميل "+money(F.cpl)+".":"لا يوجد صرف في "+mn(LM1)+"."}
function xdone(a,b){const sec=$("#xdone");if(!sec)return;const W=((D.manual&&D.manual.done)||[]).filter(x=>x&&x.w&&x.items&&x.items.length&&x.w<=b&&shift(x.w,6)>=shift(a,-6)).sort((x,y)=>x.w<y.w?1:-1).slice(0,4);
 if(!W.length){sec.hidden=true;return}const ds=d=>new Date(d+"T12:00:00Z").toLocaleDateString("ar-SA-u-nu-latn",{day:"numeric",month:"long",timeZone:"UTC"});
 $("#xdoneB").innerHTML=W.map(x=>'<div class="xweek"><h3>أسبوع '+ds(x.w)+" – "+ds(shift(x.w,6))+"</h3><ul>"+x.items.map(i=>"<li>"+esc(i)+"</li>").join("")+"</ul></div>").join("");sec.hidden=false}
function drawTrend(a,b){''')

# ---------- extras script: last month already in P ----------
rep(''' if(MIN<=pf)rep.P.push(["lastm","الشهر الماضي",pf,pl]);''', ''' if(MIN<=pf&&!rep.P.some(function(x){return x[0]==="lastm"}))rep.P.push(["lastm","الشهر الماضي",pf,pl]);''')

# ---------- creatives: best performers only ----------
rep('''const D=JSON.parse(document.getElementById("data").textContent),C=D.creatives||[];if(!C.length)return;''', '''const D=JSON.parse(document.getElementById("data").textContent),C=D.creatives||[];if(!C.length)return;if(window.__clean)C.forEach(g=>{g.name=window.__clean(String(g.name||""))||g.name});''')
rep('''const ST={win:"فعّال",prom:"واعد",test:"قيد الاختبار",weak:"أداء أضعف"};''', '''const ST={win:"الأفضل أداءً",prom:"أداء جيد",test:"",weak:""};''')
rep('''document.getElementById("creSum").innerHTML=sum.map(''', '''sum.length=Math.min(sum.length,1);document.getElementById("creSum").innerHTML=sum.map(''')
rep('''const list=byL.filter(g=>flt==="all"||g.st===flt).slice(0,24)''', '''const good=byL.filter(g=>g.st==="win"||g.st==="prom"),list=(good.length?good:byL.filter(g=>g.l>0)).slice(0,12)''')
rep('''<span class="st '+g.st+'">'+ST[g.st]+'</span>''', ''''+(ST[g.st]?'<span class="st '+g.st+'">'+ST[g.st]+'</span>':"")+\'''')
rep('''+'</dl><div class="rec'+(g.fat?" fat":"")+'">'+g.rec+"</div></div></article>"''', '''+"</dl></div></article>"''')
rep('''||'<p class="note">لا توجد تصاميم في هذا التصنيف.</p>\'''', '''||'<p class="note">لا توجد تصاميم حققت نتائج في هذه الفترة بعد.</p>\'''')

rep('cnt(cs.filter(c=>isActive(c.status)).length)+" نشطة الآن"', 'cnt(camps.filter(c=>isActive(c.status)).length)+" نشطة الآن"')
t = t.replace("</body></html>", "<!-- client-v3 --></body></html>") if "</body></html>" in t else t + "\n<!-- client-v3 -->"
open(out, "w", encoding="utf8").write(t)
print("patched")
