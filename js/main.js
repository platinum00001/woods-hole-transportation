(function(){
"use strict";
var C=window.WHT_CONFIG||{};
// mobile nav
var b=document.querySelector(".burger"),n=document.getElementById("site-nav");
if(b&&n){b.addEventListener("click",function(){var o=n.classList.toggle("open");b.setAttribute("aria-expanded",o?"true":"false");});
n.addEventListener("click",function(e){if(e.target.tagName==="A"){n.classList.remove("open");b.setAttribute("aria-expanded","false");}});
document.addEventListener("keydown",function(e){if(e.key==="Escape"){n.classList.remove("open");b.setAttribute("aria-expanded","false");}});}
// forms
var forms=document.querySelectorAll("form.ride-form");
var labels={ferry:"Ferry sailing (optional)",airport:"Flight number (optional)",local:"Reference (optional)",courier:"Item / reference (optional)",other:"Reference (optional)"};
var ph={ferry:"e.g. 10:30 AM boat to Vineyard Haven",airport:"e.g. Delta 1234 or arrival time",local:"",courier:"e.g. 2 boxes, catering order",other:""};
var today=new Date();var iso=today.getFullYear()+"-"+String(today.getMonth()+1).padStart(2,"0")+"-"+String(today.getDate()).padStart(2,"0");
Array.prototype.forEach.call(forms,function(f){
  var svc=f.querySelector("[name=service_type]"),ref=f.querySelector("[name=ferry_or_flight]"),refl=f.querySelector("[data-ref-label]"),d=f.querySelector("[name=pickup_date]");
  if(d){d.min=iso;}
  var q=new URLSearchParams(location.search).get("service");
  if(q&&svc&&labels[q]){svc.value=q;}
  function sync(){var v=svc.value;if(refl)refl.firstChild.nodeValue=(labels[v]||labels.other).replace(" (optional)","")+" ";if(ref)ref.placeholder=ph[v]||"";}
  if(svc){svc.addEventListener("change",sync);sync();}
  f.addEventListener("submit",function(e){
    e.preventDefault();
    var st=f.querySelector(".status"),btn=f.querySelector("button[type=submit]");
    st.className="status";st.textContent="";
    if(!f.reportValidity())return;
    var data={};new FormData(f).forEach(function(v,k){data[k]=v;});
    data.source_page=location.pathname.slice(-190);
    btn.disabled=true;var old=btn.textContent;btn.textContent="Sending…";
    var ctl=("AbortController" in window)?new AbortController():null;var t=setTimeout(function(){ctl&&ctl.abort();},20000);
    fetch(C.API_URL,{method:"POST",headers:{"Content-Type":"application/json","apikey":C.SUPABASE_PUBLISHABLE_KEY||""},body:JSON.stringify(data),signal:ctl?ctl.signal:undefined})
    .then(function(r){return r.json().catch(function(){return {ok:false};}).then(function(j){return {r:r,j:j};});})
    .then(function(x){
      clearTimeout(t);
      if(x.r.ok&&x.j.ok){f.reset();if(svc)sync();st.className="status ok";st.textContent="Thanks! Your ride request was received. We will contact you at the phone number you gave to confirm availability and your fare. In a hurry? Call "+(C.PHONE_DISPLAY||"us")+".";st.focus&&st.setAttribute("tabindex","-1");st.focus();}
      else{st.className="status err";st.textContent=(x.j&&x.j.error)||"Sorry, that did not go through. Please call "+(C.PHONE_DISPLAY||"us")+" or try again.";}
    })
    .catch(function(){clearTimeout(t);st.className="status err";st.textContent="Sorry, we could not reach the booking system. Please call "+(C.PHONE_DISPLAY||"us")+(C.EMAIL?" or email "+C.EMAIL:"")+".";})
    .then(function(){btn.disabled=false;btn.textContent=old;});
  });
});
})();
