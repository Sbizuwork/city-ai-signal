const $ = id => document.getElementById(id);
const el = (tag, text, cls) => {const x=document.createElement(tag); if(text!=null)x.textContent=text; if(cls)x.className=cls;return x;};
const tags = (items,k)=>[...new Set(items.flatMap(x=>x[k]))].sort();
// A posting can cover several skills or themes, but it only counts once for each label.
const counts = (items,k)=>{const m=new Map();for(const x of items)for(const t of new Set([x[k]].flat()))m.set(t,(m.get(t)||0)+1);return [...m].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0]));};
const meter=(n,max)=>{const m=el('meter');m.min=0;m.max=Math.max(max,1);m.value=n;m.setAttribute('aria-label',n+' observed postings');return m;};
const options=(id,values)=>{for(const v of values){const o=el('option',v);o.value=v;$(id).append(o);}};
const ranked=(id, pairs, max)=>{$(id).replaceChildren();if(!pairs.length)$(id).append(el('p','No matches.','muted'));for(const [k,n] of pairs.slice(0,8)){const d=el('div',null,'barrow');const label=el('div');label.append(el('span',k),el('strong',n));d.append(label,meter(n,max));$(id).append(d);}};
async function start(){
  const resp=await fetch('data.json?schema=2',{cache:'no-cache'});if(!resp.ok)throw Error('Could not load snapshots');
  const data=await resp.json();const history=data.snapshots;
  const combined=history.flatMap(s=>s.roles);
  $('market').textContent=data.market;
  options('week',history.map(s=>s.week).reverse()); options('family',tags(combined,'family'));options('theme',tags(combined,'themes'));
  // Location comes from the employer, not an inference about where someone will work.
  options('area', tags(combined.filter(r=>r.city!=='Minneapolis'),'city'));
  function inArea(r, area){
    if(!area) return true;
    if(area==='metro') return r.region==='Twin Cities';
    if(area==='outside') return r.region==='Greater Minnesota';
    if(area==='city') return r.city==='Minneapolis';
    return r.city===area;
  }
  function filter(s){return s.roles.filter(r=>inArea(r,$('area').value)&&(!$('family').value||r.family===$('family').value)&&(!$('theme').value||r.themes.includes($('theme').value)));}
  function render(){
    const s=history.find(x=>x.week===$('week').value), rows=filter(s);
    $('coverage').textContent='Observed '+s.observed_on+' · '+s.coverage;
    $('roles').textContent=rows.length;$('companies').textContent=tags(rows,'company').length;$('themes').textContent=tags(rows,'themes').length;
    ranked('themesList',counts(rows,'themes'),rows.length);ranked('skillsList',counts(rows,'skills'),rows.length);ranked('employersList',counts(rows,'company'),rows.length);
    // Show observed counts, not changes in vacancies. Bigger coverage can raise the count on its own.
    const series=history.map(x=>[x.week,filter(x).length]);$('history').replaceChildren();
    if(series.length<2)$('history').append(el('p','Baseline only. A comparison appears after the next recorded week.','muted'));
    for(const [w,n] of series){const line=el('div',null,'chartrow');line.append(el('span',w),meter(n,Math.max(...series.map(x=>x[1]))),el('strong',n));$('history').append(line);}
    $('jobs').replaceChildren(); if(!rows.length)$('jobs').append(el('p','No evidence matches these filters.','muted'));
    for(const r of rows){const item=el('article',null,'post'), h=el('h3'), a=el('a',r.title);const u=new URL(r.url);if(u.protocol==='https:'){a.href=u.href;a.target='_blank';a.rel='noopener noreferrer';}h.append(a);item.append(h,el('small',[r.company,r.city,r.family,r.work_mode,r.closes_on?'Posted deadline: '+r.closes_on:null].filter(Boolean).join(' · ')),el('p',r.evidence));for(const t of r.themes)item.append(el('span',t,'tag'));$('jobs').append(item);}
  }
  for(const id of ['week','area','family','theme'])$(id).addEventListener('change',render);render();
}
start().catch(()=>{$('coverage').textContent='Could not load the dated snapshot. Try reloading, or inspect the source dataset in the project repository.';});
