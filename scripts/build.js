// Build site/data.js from data/*. Computes lane layout. Run: node scripts/build.js [--check]
const fs=require('fs'),path=require('path');const R=path.join(__dirname,'..');
const rd=d=>fs.readdirSync(path.join(R,d)).filter(f=>f.endsWith('.json')).map(f=>JSON.parse(fs.readFileSync(path.join(R,d,f),'utf8')));
const TH=['BUR','MAL','DEI','IDC','SCH','CCH','NCH','MAN','KOR','JPN','NOR','FOR','PHI','CPA','NGS'];
const day=s=>{const[y,m,d]=s.split('-').map(Number);return Math.round((Date.UTC(y,m-1,d||(1))-Date.UTC(1937,0,1))/864e5)};
const dayEnd=s=>s.length>7?day(s):day(s)+27;
const END=day('1945-08-31');
const units=rd('data/units'),armies=rd('data/armies'),events=require('../data/events.js'),bundles=require('../data/bundles.js');
const{route}=require('../data/gazetteer.js'),evloc=require('../data/evloc.js'),terr=require('../data/territory.js'),hist=require('../data/history.js');
const U=Object.fromEntries(units.map(u=>[u.id,u])),warn=[];
const more=require('../data/events-more.js');for(const e of events){const m=more[e.id];e.src=[].concat(e.src);if(m){e.text=m.text||e.text;e.more=m.more;e.src=m.src||e.src}}
for(const u of units){
  u.stays=u.stays.filter(s=>day(s.from)<=END);
  u.t1=Math.min(END,dayEnd(u.ended));
  u.stays.forEach((s,i)=>{s.t0=Math.max(0,day(s.from));});
  u.stays.forEach((s,i)=>{if(s.dep&&day(s.dep)<s.t0){if(i)u.stays[i-1].dep2=s.dep;delete s.dep}});
  u.stays.forEach(s=>{if(s.dep2){s.dep=s.dep2;delete s.dep2}});
  u.stays.forEach((s,i)=>{const n=u.stays[i+1];s.t1=s.dep?Math.min(day(s.dep)+(s.dep.length>7?0:14),n?n.t0:u.t1):n?n.t0:u.t1;if(s.t1<s.t0)s.t1=s.t0});
  u.runs=[];
  for(const s of u.stays){const r=u.runs[u.runs.length-1];if(r&&r.th===s.th){r.t1=s.t1}else u.runs.push({th:s.th,t0:s.t0,t1:s.t1})}
  const at=t=>[...u.stays].reverse().find(s=>s.t0<=t);
  const D41=day('1941-12-08'),s41=at(D41);
  const SOUTH=/^(southern|a14|a15|a16|a25|aa14)$/;
  u.g41=u.t1<D41?'gone':(!s41)?(u.splitFrom||/^x-|^imb|^ib/.test(u.id)?null:'later'):
    (SOUTH.test(s41.army)||['d38','d4','d18','d33','d21','gd2','x-southseas','ib65','x-kawaguchi','x-miura','x-sakaguchi'].includes(u.id))?'south':
    ['MAN','KOR','NOR'].includes(s41.th)?'man':s41.th==='NCH'?'nch':['CCH','SCH'].includes(s41.th)?'cch':'jpn';
}
for(const u of units)if(u.g41==null||(u.splitFrom&&U[u.splitFrom.unit]))u.g41=(U[u.splitFrom&&u.splitFrom.unit]||{}).g41||'later';
// assigned to the southern offensive though still at sea, at home or in China on the day
for(const i of['d16','imb21'])U[i].g41='south';
for(const u of units)if(u.splitFrom&&U[u.splitFrom.unit]&&u.splitFrom.date<'1944')u.g41=U[u.splitFrom.unit].g41;
// predecessors share the colour of the division they became
for(const[a,b]of[['x-formosa','d48'],['x-cgb','d27'],['imb11','d26']])U[a].g41=U[b].g41;
// additions and disputes from the books
const bp=require('../data/books-patch.js');for(const[k,L]of[['units',units],['armies',armies]])for(const id in bp[k]){const o=L.find(x=>x.id===id),q=bp[k][id];if(!o){warn.push('books-patch: no '+id);continue}if(q.strength)o.strengthNote=(o.strengthNote?o.strengthNote+' ':'')+q.strength;if(q.differ)o.uncertain=(o.uncertain||[]).concat(q.differ);o.sources=(o.sources||[]).concat(q.src||[])}
// map positions
for(const u of units)for(const s of u.stays){s.pts=route(s.place);if(!s.pts.length)warn.push('no map point: '+u.id+' '+s.place)}
/* army headquarters stations (hqs): a null place is a period no source places, and draws nothing */
/* regiment rosters: every entry cited; detachment places must be map points */
for(const u of units)for(const r of u.roster||[]){if(!/\[\[/.test(r.note||''))warn.push('roster entry without cite: '+u.id+' '+r.name);for(const x of r.detached||[])if(x.place){x.pts=route(x.place);if(x.pts.length!==1)warn.push('roster detachment place: '+u.id+' '+r.name+' '+x.place)}}
for(const a of armies){let last='';for(const h of a.hqs||[]){if(/^~/.test(h.from||'')){h.from=h.from.slice(1);h.approx=true}if(!/^1[89]\d\d(-\d\d(-\d\d)?)?$/.test(h.from||'')||h.from<last)warn.push('bad hq date: '+a.id+' '+h.from);last=h.from||last;if(h.place&&!/\[\[/.test(h.note||''))warn.push('hq without cite: '+a.id+' '+h.from);if(h.place){h.pts=route(h.place);if(h.pts.length!==1)warn.push('hq place must be one map point: '+a.id+' '+h.place)}}}
for(const e of events){e.at=evloc[e.id];if(!e.at)warn.push('no map point for event '+e.id)}
const locAt=(u,t)=>{const r=u.runs.find(r=>t>=r.t0&&t<=r.t1);return r||null};
// cross-checks
for(const e of events){e.t0=day(e.from);e.t1=dayEnd(e.to);e.parts=[];
  for(const id of e.units){if(id.startsWith('b-'))continue;const u=U[id];if(!u){warn.push(`event ${e.id}: no unit ${id}`);continue}
    const ok=u.runs.some(r=>r.th===e.th&&r.t0<=e.t1&&r.t1>=e.t0);
    if(!ok)warn.push(`event ${e.id} (${e.th} ${e.from}..${e.to}): ${id} is in ${u.runs.filter(r=>r.t0<=e.t1&&r.t1>=e.t0).map(r=>r.th)} [${u.stays.filter(s=>s.t0<=e.t1+60&&s.t1>=e.t0-60).map(s=>s.from+' '+s.th+' '+s.army+' '+s.place).join(' | ')}]`);
    e.parts.push(id)}}
for(const u of units){for(const k of['splitFrom','mergeTo'])if(u[k]&&!U[u[k].unit])warn.push(`${u.id} ${k} unknown ${u[k].unit}`);
  if(u.mergeTo&&U[u.mergeTo.unit]){const m=U[u.mergeTo.unit],r=locAt(m,day(u.mergeTo.date)),l=u.runs[u.runs.length-1];if(!r||r.th!==l.th)warn.push(`merge ${u.id}(${l.th}) → ${m.id} at ${u.mergeTo.date} which is in ${r&&r.th}`)}}
const AR=new Set(armies.map(a=>a.id));const miss={};for(const u of units)for(const s of u.stays)if(!AR.has(s.army))(miss[s.army]=miss[s.army]||[]).push(u.id);
for(const k in miss)warn.push(`no army page ${k}: ${miss[k].join(' ')}`);
fs.writeFileSync(path.join(R,'research/build-warnings.txt'),warn.join('\n'));
// lane assignment: anneal each column so event participants sit together
let seed=7;const rnd=()=>{seed=(seed*1103515245+12345)&0x7fffffff;return seed/0x7fffffff};
const K={};const PAD=24;
for(const th of TH){
  const runs=[];units.forEach(u=>u.runs.forEach((r,i)=>{if(r.th===th){r.u=u;r.i=i;runs.push(r)}}));
  runs.sort((a,b)=>a.t0-b.t0);let max=0;const last=[];
  for(const r of runs){let s=last.findIndex(e=>e+PAD<r.t0);if(s<0)s=last.length;last[s]=r.t1;r.slot=s}
  max=Math.max(1,last.length);const lanes=Array.from({length:max},()=>[]);runs.forEach(r=>lanes[r.slot].push(r));
  const evs=events.filter(e=>e.th===th).map(e=>({w:(e.tier===1?1.5:1),m:e.parts.map(id=>U[id].runs.find(r=>r.th===th&&r.t0<=e.t1&&r.t1>=e.t0)).filter(Boolean)})).filter(e=>e.m.length);
  runs.forEach(r=>r.ev=evs.filter(e=>e.m.includes(r)));
  const dir=r=>{const c=TH.indexOf(th),n=r.u.runs[r.i+1],p=r.u.runs[r.i-1];let d=0;if(n)d+=Math.sign(TH.indexOf(n.th)-c);if(p)d+=Math.sign(TH.indexOf(p.th)-c);return d};
  runs.forEach(r=>r.dir=dir(r));
  const ec=e=>{const s=e.m.map(r=>r.slot);return (Math.max(...s)-Math.min(...s)+1-s.length)*e.w*4+ (s.length>1?0:0)};
  const rc=r=>-r.dir*r.slot*0.35;
  const cost=(rs)=>{const es=new Set(rs.flatMap(r=>r.ev));let c=0;es.forEach(e=>c+=ec(e));rs.forEach(r=>c+=rc(r));return c};
  const free=(s,r,ex)=>lanes[s].every(q=>q===r||ex.includes(q)||q.t1+PAD<r.t0||q.t0>r.t1+PAD);
  let T=12;const N=runs.length>1?160000:0;
  for(let k=0;k<N;k++){T=12*Math.pow(.004,k/N);const r=runs[rnd()*runs.length|0],s=rnd()*max|0;if(s===r.slot)continue;
    const conf=lanes[s].filter(q=>!(q.t1+PAD<r.t0||q.t0>r.t1+PAD));const o=r.slot;
    if(conf.some(q=>!free(o,q,[r])))continue;
    const g=[r,...conf],b=cost(g);const mv=(q,to)=>{lanes[q.slot].splice(lanes[q.slot].indexOf(q),1);q.slot=to;lanes[to].push(q)};
    mv(r,s);conf.forEach(q=>mv(q,o));const d=cost(g)-b;if(d>0&&rnd()>Math.exp(-d/T)){conf.forEach(q=>mv(q,s));mv(r,o)}}
  K[th]=max;runs.forEach(r=>{delete r.u;delete r.i;delete r.ev;delete r.dir});
}
// 1871-1936 itineraries for the map
const ey=require('../data/early.js'),HI=new Set(hist.map(h=>h.id)),ebad=[];
const early=[...ey.divs,...ey.parts].map(s=>{let p=-1e9;const u=U[s.of||s.id];if(!u)ebad.push('no unit '+(s.of||s.id));
  const rows=s.rows.map(([d,pl,what,ev,src])=>{const est=d[0]==='~',t=day(d.replace('~','')),at=pl==='@'?u.stays[0].pts[0]:ey.HOME[pl];
    if(!at)ebad.push(`${s.id}: place ${pl}`);if(t<=p)ebad.push(`${s.id}: order ${d}`);p=t;if(ev&&!HI.has(ev))ebad.push(`${s.id}: event ${ev}`);
    for(const x of src){const m=/^(ja|en):(.*)$/.exec(x);if(m?!fs.existsSync(path.join(R,'research/cache',m[1],m[2]+'.txt')):!/^bk:/.test(x))ebad.push(`${s.id}: source ${x}`)}
    return{t,est,at,place:pl==='@'?u.stays[0].place:pl,what,ev,src}});
  if(!s.end&&!s.of){const a=rows[rows.length-1].at,b=u.stays[0].pts[0];if(Math.hypot(a[0]-b[0],a[1]-b[1])>.3)ebad.push(`${s.id}: ends at ${a}, 1937 begins at ${b}`)}
  return{id:s.id,of:s.of,sh:s.sh,name:s.name,end:s.end?day(s.end):0,rows}});
console.log(`${early.length} early itineraries, ${early.reduce((n,s)=>n+s.rows.length,0)} stops`+(ebad.length?'\n'+ebad.join('\n'):', no problems'));
bundles.forEach(b=>b.counts=b.counts.map(([d,n,t])=>({date:d,t:day(d),n,text:t})));
/* the late-division counts are recomputed from data/forces below, once those are read */
const order=id=>{const m=id.match(/^(d|gd|t|ib|imb|x-)(\d+)?/);return({gd:0,d:1,t:2,ib:3,imb:3,'x-':4})[m?m[1]:'x-']*1000+(+((m||[])[2]||0))};
units.sort((a,b)=>order(a.id)-order(b.id)||a.name.localeCompare(b.name));
/* every other force, for the map only: data/forces/*.json */
const forces=[],fbad=[],FID=new Set(units.map(u=>u.id));
/* data/navy/*.json uses the same format, with kind 'navy' and page fields (summary, strength, commanders, with, events) */
const FDIRS=['data/forces','data/navy','data/allied'].filter(d=>fs.existsSync(path.join(R,d)));
for(const[dir,f]of FDIRS.flatMap(d=>fs.readdirSync(path.join(R,d)).filter(f=>f.endsWith('.json')).sort().map(f=>[d,f]))){let g;try{g=JSON.parse(fs.readFileSync(path.join(R,dir,f),'utf8'))}catch(e){fbad.push(f+': '+e.message);continue}
  for(const x of g.forces||[]){if(FID.has(x.id)){fbad.push(f+': duplicate id '+x.id);continue}FID.add(x.id);
    const rows=(x.rows||[]).filter(r=>r&&r[0]&&typeof r[2]==='number'&&typeof r[3]==='number').map(r=>({t:day(String(r[0]).replace('~','')),est:String(r[0])[0]==='~',d:String(r[0]).replace('~',''),pl:r[1],at:[r[2],r[3]],n:r[4]||'',ap:!!r[5],...(r[6]?{e:day(String(r[6]))}:{})}));
    if(!rows.length){fbad.push(f+': no usable row for '+x.id);continue}if(rows.some((r,i)=>i&&r.t<rows[i-1].t))fbad.push(f+': rows out of order in '+x.id);
    forces.push({id:x.id,name:x.name,ja:x.ja||'',sh:x.sh||null,kind:x.kind||'imb',army:x.army||null,rows,end:x.end||'1945-08',fate:x.fate||'surrendered',into:x.into||null,weak:x.weak||[],note:x.note||'',src:x.src||[],uncertain:x.uncertain||[],group:g.group||f,...(x.kind==='ally'?{nation:x.nation,natl:x.natl,level:x.level,...(x.under?{under:x.under}:{})}:{}),
      ...(x.kind==='navy'?{nk:x.nk||'base',summary:x.summary||'',strength:x.strength||'',commanders:x.commanders||[],with:x.with||[],events:x.events||[]}:{}),
      /* stations a builder had to guess (no headquarters town in the sources) are drawn hollow */
      approx:x.approx!=null?!!x.approx:/(town|station|location|sector|headquarters|HQ)[^.;|]{0,40}(not (given|named|known|in the cached)|is a guess|are guesses|estimated|is an estimate|inferred)|placeholder|region (marker|estimate)|is a guess|are guesses|only (says|gives) ['"‘]/i.test((x.uncertain||[]).join(' | '))})}}
for(const x of forces)if(x.into&&!FID.has(x.into))fbad.push('forces: '+x.id+' goes into unknown '+x.into);
const EVID=new Set([...events.map(e=>e.id),...require('../data/history.js').map(h=>h.id)]);for(const x of forces)if(x.kind==='navy'){for(const e of x.events)if(!EVID.has(e))fbad.push('navy: '+x.id+' names unknown event '+e);for(const w of x.with)if(!FID.has(w))fbad.push('navy: '+x.id+' served with unknown '+w)}
/* Theatre of a point, following data/SCHEMA.md (rough boxes; good enough for whole-division stations). */
function thAt(lo,la){if(lo<0)lo+=360;
 if(lo>172||(la>43.3&&lo>145.3)||(la>46&&lo>141&&lo<145.5))return'NOR';
 if((la>30.9&&la<41.6&&lo>=129.4&&lo<146&&!(lo<130.9&&la>34.75))||(lo>=139.3&&lo<146&&la>=41.3&&la<45.6))return'JPN';
 if(lo>=124.2&&lo<130.95&&la>33&&la<43&&!(la>40.6&&lo<126.2)&&!(la>42.3))return'KOR';
 if(lo>=119.2&&lo<=122.3&&la>21.8&&la<25.5)return'FOR';if(lo>=122.5&&lo<131.5&&la>24&&la<29)return'FOR';
 if(lo>=116.8&&lo<127&&la>4.4&&la<21.2)return'PHI';if(lo>=131&&lo<163&&la<0.6&&la>-12)return'NGS';if(lo>=130&&la>=0.6&&la<28)return'CPA';
 if(la>40.5&&lo>118.4||la>42.3&&lo>115.5)return'MAN';if(lo<98.7&&la>9.8||(la>19.5&&lo<99.3&&lo>92&&la<28.5))return'BUR';
 if(la>=8.5&&la<23.6&&lo>=97.4&&lo<109.6&&!(la>21.8&&lo>106.8))return'IDC';if(la<=6.9&&lo<106.3&&lo>91)return'MAL';if(la>0.8&&la<7.5&&lo>=109&&lo<119.5)return'MAL';
 if(la<5&&lo>=105&&lo<141)return'DEI';if(lo>=104&&lo<121&&(la<25.4||(lo>116&&la<28.4)))return'SCH';if(la>=34||(la>=32&&lo<116.7&&lo>110.3))return'NCH';return'CCH'}
for(const f of forces)f.rows.forEach(r=>r.th=thAt(...r.at));
/* Late-division counts for the flow chart and overview, from the individually sourced divisions in data/forces, so chart, table and map agree.
   Changes within two weeks are merged into one step; the hand-written note of the nearest old step is kept when there is one. */
{const ord=n=>{const m=/(\d+)/.exec(n);if(!m)return n;const k=+m[1],s=['th','st','nd','rd'][k%100>10&&k%100<14?0:Math.min(k%10,4)%4]||'th';return k+(k%10>3||k%10===0||(k%100>10&&k%100<14)?'th':s)};
 const LD=forces.filter(f=>f.kind==='latediv'),endT=f=>day(f.end.length>7?f.end:f.end+'-28');
 const where=(f,t)=>{if(t<f.rows[0].t||t>endT(f))return null;let r=null;for(const x of f.rows)if(x.t<=t)r=x;return r&&r.th};
 const ts=[...new Set(LD.flatMap(f=>[...f.rows.map(r=>r.t),endT(f)+1]))].sort((a,b)=>a-b);
 const ths=[...new Set(LD.flatMap(f=>f.rows.map(r=>r.th)))],NAMES={NOR:'Kuril garrison',MAN:'Kwantung Army replacements',KOR:'Korea and Jeju garrison',JPN:'Homeland coastal and mobile divisions',NCH:'North China garrison',CCH:'Yangtze garrison',SCH:'Canton garrison'};
 const old=Object.fromEntries(bundles.map(b=>[b.th,b])),out=[];
 for(const th of ths){const steps=[];let prev=new Set();
   for(const t of ts){const now=new Set(LD.filter(f=>where(f,t)===th).map(f=>f.id));const add=[...now].filter(i=>!prev.has(i)),gone=[...prev].filter(i=>!now.has(i));if(add.length||gone.length)steps.push({t,n:now.size,add,gone});prev=now}
   const merged=[];for(const s of steps){const z=merged[merged.length-1];if(z&&s.t-z.t0<=(s.t>=day('1945-08-01')?0:14)){ /* the last weeks of the war change by the day: no merging there */z.t=s.t;z.n=s.n;z.add.push(...s.add);z.gone.push(...s.gone)}else merged.push({...s,t0:s.t,add:[...s.add],gone:[...s.gone]})}
   const nm=i=>ord(LD.find(f=>f.id===i).name.split(' ')[0].replace(/\D/g,''))+(/\(second\)/.test(LD.find(f=>f.id===i).name)?' (second)':''),b=old[th];
   const counts=merged.map(m=>{const near=b&&b.counts.find(c=>Math.abs(c.t-m.t)<=21),list=[m.add.length?'+ '+m.add.map(nm).join(', '):'',m.gone.length?'− '+m.gone.map(nm).join(', '):''].filter(Boolean).join('; ');
     return{date:new Date(Date.UTC(1937,0,1)+m.t*864e5).toISOString().slice(0,10),t:m.t,n:m.n,text:near?near.text+' ('+list+')':list}});
   if(b&&b.counts.length&&counts.length){const was=b.counts[b.counts.length-1].n,now=counts[counts.length-1].n;if(was!==now)warn.push(`bundle ${b.id}: hand count ${was}, sourced divisions ${now}`)}
   out.push({id:b?b.id:'b-'+th.toLowerCase(),th,name:b?b.name:NAMES[th]||th,counts})}
 bundles.length=0;bundles.push(...out)}
console.log(`${forces.length} other forces on the map`+(fbad.length?'\n'+fbad.join('\n'):', no problems'));
// the Chinese side (optional map layer): data/china/*.json
const china={units:[],bases:[],open:[]},cbad=[],IDX0=require('../research/index.json'),IDX=new Set(Object.keys(IDX0).concat(Object.entries(IDX0).filter(([k,v])=>v).map(([k,v])=>k.slice(0,3)+v))),known=new Set([...units.map(u=>u.id),...armies.map(a=>a.id),...forces.map(f=>f.id)]),evIds=new Set(events.map(e=>e.id));
const iso=d=>d.length===7?d+'-01':d;
for(const f of fs.readdirSync(path.join(R,'data/china')).filter(f=>f.endsWith('.json')).sort()){
  const g=JSON.parse(fs.readFileSync(path.join(R,'data/china',f),'utf8'));
  for(const b of g.bases||[])china.bases.push(b);
  for(const o of g.open||[])china.open.push(`${g.group}: ${o}`);
  for(const u of g.units||[]){
    const dup=china.units.find(x=>x.id===u.id);if(dup){china.units.splice(china.units.indexOf(dup),1);u.rows=[...dup.rows,...(u.rows||[])];u.src=[...new Set([...(dup.src||[]),...(u.src||[])])];u.note=[...new Set([dup.note,u.note].filter(Boolean))].join(' ');if(!u.parents&&dup.parents)u.parents=dup.parents;if(!u.parent&&dup.parent)u.parent=dup.parent;cbad.push(`${u.id}: in two files, rows merged`)}
    const rows=(u.rows||[]).filter(r=>{if(!r.from||!Array.isArray(r.ll)||r.ll.length!==2){cbad.push(`${u.id}: row without date or place`);return false}return true}).sort((a,b)=>iso(a.from)<iso(b.from)?-1:1);
    for(let i=0;i<rows.length;i++){const r=rows[i];r.to=r.to||r.from;if(iso(r.to)<iso(r.from))cbad.push(`${u.id} ${r.from}: ends before it starts`);if(i&&iso(r.from)<iso(rows[i-1].to)){const P=rows[i-1];if(iso(r.to||r.from)<iso(P.to)){const d=new Date(iso(r.to||r.from));d.setUTCDate(d.getUTCDate()+1);rows.splice(i+1,0,{...P,from:d.toISOString().slice(0,10)})}cbad.push(`${u.id} ${r.from}: overlaps the row before; trimmed`);P.to=r.from}
      r.vs=(r.vs||[]).filter(v=>known.has(v)||void cbad.push(`${u.id} ${r.from}: unknown Japanese unit ${v}`));if(r.ev&&!evIds.has(r.ev)){cbad.push(`${u.id} ${r.from}: unknown event ${r.ev}`);delete r.ev}
      if(!['sure','approx','disputed'].includes(r.q))r.q='approx';
      for(const s of r.src||[]){const k=s.split('#')[0];if(/^(en|ja|zh):/.test(k)&&!IDX.has(k))cbad.push(`${u.id} ${r.from}: source not cached ${k}`)}}
    china.units.push({...u,group:g.group,rows})}}
// dated parents: parents:[{id,from,to,src,note}] (from/to optional); a bare parent becomes one undated entry
{const CID=new Set(china.units.map(u=>u.id));
 for(const u of china.units){let P=Array.isArray(u.parents)?u.parents:[];if(!P.length&&u.parent)P=[{id:u.parent}];
  P=P.filter(p=>{if(!CID.has(p.id)){cbad.push(`${u.id}: unknown parent ${p.id}`);return false}if(p.id===u.id){cbad.push(`${u.id}: is its own parent`);return false}if(p.from&&p.to&&iso(p.to)<iso(p.from)){cbad.push(`${u.id}: parent ${p.id} ends before it starts`);return false}
   for(const s of p.src||[]){const k=s.split('#')[0];if(/^(en|ja|zh):/.test(k)&&!IDX.has(k))cbad.push(`${u.id}: parent ${p.id}: source not cached ${k}`)}return true});
  P.sort((a,b)=>(a.from?iso(a.from):'')<(b.from?iso(b.from):'')?-1:1);
  u.parents=P;if(!u.parent&&P.length)u.parent=P[P.length-1].id}}
console.log(`${china.units.length} Chinese formations, ${china.units.reduce((n,u)=>n+u.rows.length,0)} rows, ${china.bases.length} base areas`+(cbad.length?` (${cbad.length} notes)`+(cbad.some(x=>!/rows merged/.test(x))?'\n  '+cbad.filter(x=>!/rows merged/.test(x)).join('\n  '):''):', no problems'));
/* the 1944-45 Ichi-go corridor is too short-lived to draw as held land: kept apart, for routing moves along the railways only */
terr.routes=terr.land.filter(T=>/^ig_/.test(T.id));terr.land=terr.land.filter(T=>!/^ig_/.test(T.id));
fs.writeFileSync(path.join(R,'site/data.js'),'window.IJA='+JSON.stringify({units,armies,events,bundles,lanes:K,end:END,terr,hist,early,forces,china,settle:require('../data/settlements.js')})+';\n');
console.log(`${units.length} units, ${armies.length} armies, ${events.length} events, ${warn.length} warnings; lanes`,JSON.stringify(K),Object.values(K).reduce((a,b)=>a+b));

// battle and list pages go in their own file
const battles=rd('data/battles'),lists=rd('data/lists'),EV=new Set([...events,...hist].map(e=>e.id));const ORD=['guadalcanal','tarawa','philippines','iwojima','okinawa'];battles.sort((a,b)=>ORD.indexOf(a.id)-ORD.indexOf(b.id));
const bad=[],okSrc=s=>/^(ja|en):.|^bk:[a-z0-9-]+(:|$)|^map:/.test(s);const walk=(o,w)=>{if(Array.isArray(o))o.forEach((x,i)=>walk(x,w+'.'+i));else if(o&&typeof o==='object')for(const k in o){if(k==='src'||k==='sources'||k==='introSrc')(o[k]||[]).forEach(s=>okSrc(s)||bad.push(`${w}.${k}: ${s}`));else walk(o[k],w+'.'+k)}};
for(const b of battles){walk(b,b.id);for(const e of b.events)if(!EV.has(e))bad.push(`${b.id}: no event ${e}`);for(const r of [...b.forces.map(f=>f.unit),...b.phases.flatMap(p=>p.units||[])])if(r&&!U[r])bad.push(`${b.id}: no unit ${r}`);
  for(const m of b.maps)for(const v of m.moves)for(const p of v.p)if(!b.phases[p])bad.push(`${b.id}: move phase ${p}`)}
for(const l of lists)walk(l,l.id);
fs.writeFileSync(path.join(R,'site/more.js'),'window.IJAX='+JSON.stringify({battles,lists})+';\n');
console.log(`${battles.length} battles, ${lists.length} lists`+(bad.length?'\n'+bad.join('\n'):', no problems'));

// reading notes: [book, page, category, from, to, text, unit ids, army ids, battle, low?, conflict text]
const AID=new Set(armies.map(a=>a.id)),NB=[],seen=new Set();let drop=0;
for(const f of fs.readdirSync(path.join(R,'research/notes')).filter(f=>f.endsWith('.jsonl')).sort())for(const l of fs.readFileSync(path.join(R,'research/notes',f),'utf8').split('\n').filter(Boolean)){const n=JSON.parse(l);
  if(n.category==='conflict'||/\b(the|this) site\b|\bsite[ :']|\bSite\b|\breader\b|\.json|\bOCR|project brief|garbled|edition read|\bI read\b/.test(n.note)||seen.has(n.note)||/^-/.test(n.page)){drop++;continue}seen.add(n.note);
  NB.push([n.book,String(/^(ness|guo-|he-8)/.test(n.book)?n.pdf_page:n.page||''),n.category,n.from||'',n.to||'',n.note,n.units.filter(x=>U[x]),n.armies.filter(x=>AID.has(x)),n.battle||'',n.confidence==='low'?1:0,n.site==='conflicts'&&n.conflict?n.conflict:''])}
fs.writeFileSync(path.join(R,'site/notes.js'),'window.IJAN='+JSON.stringify(NB)+';\n');console.log(`${NB.length} book notes, ${drop} left out`);
