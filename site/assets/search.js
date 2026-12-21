(function(){
  const el=document.getElementById('search'); if(!el || !window.PagefindUI) return;
  const ui=new PagefindUI({element:'#search', bundlePath:el.dataset.bundle, baseUrl:el.dataset.base,
    showImages:false, showSubResults:true, excerptLength:40, pageSize:10, resetStyles:false,
    translations:{placeholder:'Search the text of every article'}});
  const q=new URLSearchParams(location.search).get('q'); if(q) ui.triggerSearch(q);
})();
