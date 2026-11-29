// O formulário de contacto só funciona quando o site está alojado no Netlify.
(function(){
  var f=document.querySelector('.contact-form'); if(!f) return;
  var h=location.hostname;
  if(!/netlify\.app$/.test(h) && h!=='localhost'){ f.hidden=true; f.style.display='none'; var a=document.querySelector('.contact-alt'); if(a) a.hidden=false; }
})();
