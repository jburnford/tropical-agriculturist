(function(){
  const box=document.getElementById('filter'); if(!box) return;
  const items=[...document.querySelectorAll('ul.filtered li')];
  const fold=s=>s.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  const keys=items.map(li=>fold(li.textContent));       // the label and the forms it is printed in
  box.addEventListener('input',()=>{ const q=fold(box.value.trim());
    items.forEach((li,k)=>{ li.hidden=q!=='' && !keys[k].includes(q); }); });
})();
