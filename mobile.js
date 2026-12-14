(()=>{
  const mq=matchMedia('(max-width:720px)');
  const $=id=>document.getElementById(id);
  const panels=['head','legend','slots'].map($).filter(Boolean);
  panels.forEach(p=>{
    const b=document.createElement('button');
    b.className='pt';b.type='button';
    const sync=()=>{const m=p.classList.contains('min');b.textContent=m?'＋':'—';b.setAttribute('aria-label',m?'展開':'縮小');layout()};
    b.onclick=()=>{p.classList.toggle('min');sync()};
    p.insertBefore(b,p.firstChild);
    if(p.id==='head'&&mq.matches)p.classList.add('min');
    sync();
  });
  // 手機版：詳細面板疊在底部面板上方，避免互相遮蓋
  function layout(){
    const d=$('detail'),l=$('legend')||$('slots');
    if(!d||!l)return;
    d.style.bottom=mq.matches?(l.offsetHeight+24)+'px':'';
  }
  const ro=new ResizeObserver(layout);
  panels.forEach(p=>ro.observe(p));
  mq.addEventListener('change',layout);
  addEventListener('resize',layout);
  layout();
})();
