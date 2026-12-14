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
// fare estimate (dollar result only; the rate is applied internally and never shown)
var eg=document.getElementById("est-go");
if(eg){var eo=document.getElementById("est-out"),emi=document.getElementById("est-mi"),eti=document.getElementById("est-ti");
function geo(q){return fetch("https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=us&viewbox=-71.2,42.0,-69.9,41.4&q="+encodeURIComponent(q)).then(function(r){return r.json();}).then(function(j){if(!j[0])throw new Error("nf");return [+j[0].lon,+j[0].lat];});}
function route(a,b){return fetch("https://router.project-osrm.org/route/v1/driving/"+a.join(",")+";"+b.join(",")+"?overview=false").then(function(r){return r.json();}).then(function(j){if(!j.routes||!j.routes[0])throw new Error("nr");return j.routes[0].distance/1609.344;});}
function show(mi){var c=Math.round((3+3.75*mi)*100),off=eti.checked;if(off)c=Math.round(c*0.75);eo.textContent="$"+(c/100).toFixed(2)+" est. "+(off?"with 25% community discount":"· final fare by meter");}
eti.addEventListener("change",function(){eo.textContent="";});
eg.addEventListener("click",function(){
  var mi=parseFloat(emi.value);
  if(mi>0){show(mi);return;}
  var f=document.getElementById("req-from").value.trim(),t=document.getElementById("req-to").value.trim();
  if(!f||!t){eo.textContent="Enter the trip miles, or fill in pickup and drop-off in the form.";return;}
  eo.textContent="Working it out…";eg.disabled=true;
  Promise.all([geo(f),geo(t)]).then(function(p){return route(p[0],p[1]);}).then(function(m){emi.value=(Math.round(m*10)/10).toFixed(1);show(parseFloat(emi.value));})
  .catch(function(){eo.textContent="We could not find those places. Please type the trip miles.";}).then(function(){eg.disabled=false;});
});}
})();
