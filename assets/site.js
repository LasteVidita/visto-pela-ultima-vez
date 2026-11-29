// O site oficial está no Netlify: quem chegar pela cópia antiga no GitHub Pages é reencaminhado.
(function(){
  var h=location.hostname;
  if(/github\.io$/.test(h)){
    var p=location.pathname.replace(/^\/visto-pela-ultima-vez/,'');
    location.replace('https://visto-pela-ultima-vez.netlify.app'+p+location.hash);
    return;
  }
  // O formulário de contacto só funciona no Netlify.
  var f=document.querySelector('.contact-form'); if(!f) return;
  if(!/netlify\.app$/.test(h) && h!=='localhost'){ f.hidden=true; f.style.display='none'; var a=document.querySelector('.contact-alt'); if(a) a.hidden=false; }
})();
