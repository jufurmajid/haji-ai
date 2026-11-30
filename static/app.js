const box=document.getElementById("messages"),input=document.getElementById("message"),send=document.getElementById("send"),mic=document.getElementById("mic"),statusText=document.getElementById("status"),intro=document.getElementById("intro"),history=[];
let voiceMode=false,isSpeaking=false,isRequesting=false;
const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
let rec=null;

function add(text,role,error=false){intro.hidden=true;const el=document.createElement("div");el.className="bubble "+role+(error?" error":"");el.textContent=text;box.appendChild(el);box.scrollTop=box.scrollHeight;return el}
function startListening(){
 if(!voiceMode||!rec||isSpeaking||isRequesting)return;
 try{rec.start()}catch(_){}
}
function stopVoice(){
 voiceMode=false;
 if(rec){try{rec.stop()}catch(_){}}
 window.speechSynthesis?.cancel();
 isSpeaking=false;
 mic.classList.remove("listening","active");
 mic.textContent="🎤";
 statusText.textContent="انتهت المحادثة الصوتية";
}
function speak(text){
 if(!("speechSynthesis"in window)){if(voiceMode)startListening();return}
 window.speechSynthesis.cancel();
 const u=new SpeechSynthesisUtterance(text);
 u.lang="ar-IQ";u.rate=.92;
 const v=speechSynthesis.getVoices().find(x=>x.lang.toLowerCase().startsWith("ar"));
 if(v)u.voice=v;
 u.onstart=()=>{isSpeaking=true;statusText.textContent="حجي.AI دا يحچي...";mic.classList.add("speaking")};
 u.onend=()=>{isSpeaking=false;mic.classList.remove("speaking");if(voiceMode){statusText.textContent="خلصت، هسه أسمعك...";setTimeout(startListening,400)}};
 u.onerror=()=>{isSpeaking=false;mic.classList.remove("speaking");if(voiceMode)setTimeout(startListening,400)};
 speechSynthesis.speak(u);
}
async function submit(text,fromVoice=false){
 const msg=(text||input.value).trim();if(!msg||isRequesting)return;
 input.value="";add(msg,"user");history.push({role:"user",text:msg});
 send.disabled=true;isRequesting=true;statusText.textContent="حجي.AI دا يفكر...";const pending=add("لحظة حبيبي...","assistant");
 try{
  const r=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:msg,history:history.slice(-10,-1)})});
  const d=await r.json();pending.remove();if(!r.ok)throw Error(d.error||"ما كدرت أجيب الرد.");
  add(d.reply,"assistant");history.push({role:"assistant",text:d.reply});
  isRequesting=false;speak(d.reply);
 }catch(e){
  pending.remove();add(e.message,"assistant",true);statusText.textContent="صار خلل بسيط";
  isRequesting=false;if(voiceMode)setTimeout(startListening,500);
 }finally{send.disabled=false;if(!voiceMode)input.focus()}
}
send.addEventListener("click",()=>submit());
input.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();submit()}});
if(SR){
 rec=new SR();rec.lang="ar-IQ";rec.interimResults=false;rec.maxAlternatives=1;rec.continuous=false;
 rec.onstart=()=>{mic.classList.add("listening","active");mic.textContent="⏹";statusText.textContent="دا أسمعك... احچي"};
 rec.onend=()=>{mic.classList.remove("listening");if(voiceMode&&!isSpeaking&&!isRequesting)setTimeout(startListening,350);else if(!voiceMode){mic.classList.remove("active");mic.textContent="🎤"}};
 rec.onerror=e=>{
  if(e.error==="not-allowed"||e.error==="service-not-allowed"){statusText.textContent="اسمح للمتصفح باستخدام المايك";stopVoice()}
  else if(e.error!=="no-speech"&&voiceMode)statusText.textContent="صار خلل بالمايك، أحاول مرة ثانية...";
 };
 rec.onresult=e=>{const said=e.results[e.results.length-1][0].transcript.trim();if(said){try{rec.stop()}catch(_){}submit(said,true)}};
 mic.addEventListener("click",()=>{
  if(voiceMode){stopVoice();return}
  voiceMode=true;mic.classList.add("active");statusText.textContent="جاري تشغيل المحادثة الصوتية...";
  startListening();
 });
}else{
 mic.disabled=true;mic.title="التعرف الصوتي غير مدعوم بهذا المتصفح";statusText.textContent="افتح الصفحة بمتصفح يدعم المايك مثل Chrome";
}
