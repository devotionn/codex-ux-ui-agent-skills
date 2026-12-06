const $ = id => document.getElementById(id);
const chat=$("chat");
let sequence=0, timer=null, generation=0;
function message(text){const n=document.createElement("div");n.className="msg";n.textContent=text;return n;}
for(let i=0;i<20;i++) chat.append(message("消息 "+i));
chat.scrollTop=250;
$("older").onclick=()=>{
  const top=chat.scrollTop, before=chat.scrollHeight;
  for(let i=0;i<4;i++) chat.prepend(message("历史 "+(++sequence)));
  if($("anchor").checked) chat.scrollTop=top+chat.scrollHeight-before;
  $("chat-state").textContent="历史消息已加载";
};
$("cancel").onclick=()=>{generation++;clearInterval(timer);timer=null;$("chat-state").textContent="已取消";};
$("stream").onclick=()=>{
  clearInterval(timer);const mine=++generation;let i=0;
  $("chat-state").textContent="生成中";
  timer=setInterval(()=>{
    if(mine!==generation)return;
    const bottom=chat.scrollHeight-chat.scrollTop-chat.clientHeight<12;
    chat.append(message("流式片段 "+(++i)));
    if(bottom)chat.scrollTop=chat.scrollHeight;
    if(i===5){clearInterval(timer);timer=null;$("chat-state").textContent="完成";}
  },120);
};
let key=null, payload=null, attempt=0;
const item=$("item");
try{item.value=localStorage.getItem("ux-demo-draft")??item.value;}catch{}
item.oninput=()=>{try{localStorage.setItem("ux-demo-draft",item.value);}catch{}};
async function submit(retry){
  if(!retry||!key){key=crypto.randomUUID();payload=item.value;}
  const useKey=retry&&!$("idempotent").checked?crypto.randomUUID():key;
  const mine=++attempt;
  $("order-state").textContent="等待服务端确认";
  try{
    const res=await fetch("/api/orders",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({key:useKey,item:payload})});
    const data=await res.json();
    if(mine!==attempt)return;
    $("order-state").textContent=res.ok?"服务端确认订单 #"+data.id:"失败："+data.error;
  }catch{if(mine===attempt)$("order-state").textContent="结果未知，可用相同幂等键重试";}
}
$("order").onclick=()=>submit(Boolean(key));
$("retry").onclick=()=>submit(true);
$("fresh").onclick=()=>{attempt++;key=null;payload=null;$("order-state").textContent="未提交";};
const handle=$("handle"), track=$("track");
let active=null, x=0, start=0, original=0;
function move(value){x=Math.max(0,Math.min(track.clientWidth-handle.offsetWidth,value));handle.style.left=x+"px";$("drag-state").textContent="位置 "+Math.round(x);}
handle.onpointerdown=e=>{if(active!==null||e.button!==0)return;active=e.pointerId;start=e.clientX;original=x;if($("capture").checked)handle.setPointerCapture(e.pointerId);};
handle.onpointermove=e=>{if(active===e.pointerId)move(original+e.clientX-start);};
handle.onpointerup=e=>{if(active===e.pointerId)active=null;};
handle.onpointercancel=e=>{if(active===e.pointerId){active=null;move(original);}};
handle.onlostpointercapture=()=>{active=null;};
window.addEventListener("pointerup",e=>{if(active===e.pointerId)active=null;});
window.addEventListener("pointercancel",e=>{if(active===e.pointerId){active=null;move(original);}});
handle.onkeydown=e=>{if(e.key==="ArrowLeft"||e.key==="ArrowRight"){e.preventDefault();move(x+(e.key==="ArrowRight"?10:-10));}};
