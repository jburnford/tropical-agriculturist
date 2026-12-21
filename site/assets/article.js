
(function(){
  const scan=document.querySelector('.scan'); if(!scan) return;
  const img=scan.querySelector('img'), label=scan.querySelector('.label'), ext=scan.querySelector('a.ia');
  const ia=scan.dataset.ia, first=+scan.dataset.first, last=+scan.dataset.last, max=+scan.dataset.max;
  const printed=JSON.parse(scan.dataset.printed||'{}');
  const zoomBtn=scan.querySelector('.zoom');
  let cur=first;
  const src=(n,w)=>'https://archive.org/download/'+ia+'/page/n'+n+'_w'+w+'.jpg';
  const width=()=>scan.classList.contains('zoom')?2400:1200;
  // the Internet Archive makes each page image on request, so the first load can take a few seconds:
  // say so, and fetch the next page while the reader reads this one
  img.addEventListener('load',()=>{ scan.classList.remove('loading');
    if(cur<max){ const pre=new Image(); pre.src=src(cur+1,1200); } });
  img.addEventListener('error',()=>scan.classList.remove('loading'));
  function show(n){ if(n<0||n>max) return;
    const s=src(n,width()); if(n===cur && img.getAttribute('src')===s) return; cur=n;
    scan.classList.add('loading'); img.src=s;
    img.alt='Scan page '+(n+1)+' of the volume';
    label.textContent='Scan '+(n+1)+(printed[n]?' · printed p. '+printed[n]:'')+(n<first||n>last?' (outside this article)':'');
    ext.href='https://archive.org/details/'+ia+'/page/n'+n+'/mode/1up';
    document.querySelectorAll('.pgmark').forEach(m=>m.classList.toggle('on',+m.dataset.page===n));
  }
  scan.querySelector('.prev').onclick=()=>show(cur-1);
  scan.querySelector('.next').onclick=()=>show(cur+1);
  zoomBtn.onclick=()=>{ const on=scan.classList.toggle('zoom'); zoomBtn.setAttribute('aria-pressed',on);
    img.src=src(cur,width()); if(on) scan.classList.add('loading'); };
  document.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
    if(e.key==='ArrowLeft'){ show(cur-1); e.preventDefault(); }
    else if(e.key==='ArrowRight'){ show(cur+1); e.preventDefault(); } });
  document.querySelectorAll('[data-page]').forEach(m=>{ if(m.closest('.scan')) return;
    m.addEventListener('click',()=>show(+m.dataset.page)); });
  // the scan follows the text: when a page marker passes the top third of the screen, turn the page
  const marks=[...document.querySelectorAll('.pgmark')];
  if(marks.length && 'IntersectionObserver' in window){
    const io=new IntersectionObserver(es=>{ es.forEach(e=>{
      if(e.boundingClientRect.top<window.innerHeight*0.35){
        const n=+e.target.dataset.page; show(e.isIntersecting||e.boundingClientRect.top<0?n:Math.max(first,n-1)); }
    }); },{rootMargin:'0px 0px -65% 0px'});
    marks.forEach(m=>io.observe(m));
  }
  cur=-1; show(first);
})();
