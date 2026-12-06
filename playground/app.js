import {initialOrder,transition,restoreOrder} from "./order-state.mjs";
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
let order=initialOrder(), controller=null;
const item=$("item"), storageKey="ux-demo-order-v1";
try{
  item.value=localStorage.getItem("ux-demo-draft")??item.value;
  order=restoreOrder(JSON.parse(localStorage.getItem(storageKey)));
}catch{}
function persist(){
  try{localStorage.setItem(storageKey,JSON.stringify(order));}catch{
    $("order-warning").textContent="无法保存操作，刷新后的恢复不受保证";
  }
}
function renderOrder(message){
  const blocked=["pending","unknown"].includes(order.status);
  item.disabled=blocked;
  $("order").disabled=blocked;
  $("fresh").disabled=blocked;
  $("retry").disabled=!order.operation||!["confirmed","failed","unknown"].includes(order.status);
  $("cancel-order").disabled=order.status!=="pending";
  $("order-state").textContent=message??({
    idle:"未提交",editing:"编辑中",pending:"等待服务端确认",confirmed:"已确认，可重放同一操作",
    failed:"请求被拒绝，可重试或新建",unknown:"结果未知，只能用原幂等键恢复"
  }[order.status]);
}
item.oninput=()=>{
  order=transition(order,{type:"edit"});
  try{localStorage.setItem("ux-demo-draft",item.value);}catch{}
  renderOrder();
};
async function submit(retry){
  const next=transition(order,retry?{type:"retry"}:{type:"submit",key:crypto.randomUUID(),item:item.value});
  if(next===order)return;
  order=next;persist();renderOrder();
  const {key,item:payload}=order.operation;
  const mine=order.attempt;
  // The unchecked teaching mode deliberately violates idempotency on retries only.
  const useKey=retry&&!$("idempotent").checked?crypto.randomUUID():key;
  const localController=new AbortController();controller=localController;
  function settle(status,message){
    const next=transition(order,{type:"settle",attempt:mine,key,status});
    if(next===order)return;
    order=next;persist();renderOrder(message);
  }
  try{
    const res=await fetch("/api/orders",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({key:useKey,item:payload}),signal:localController.signal});
    const data=await res.json();
    if(res.ok&&Number.isInteger(data.id))settle("confirmed","服务端确认订单 #"+data.id);
    else if(res.status>=400&&res.status<500)settle("failed","失败："+data.error);
    else settle("unknown","结果未知，只能用原幂等键恢复");
  }catch{settle("unknown","结果未知，只能用原幂等键恢复");}
  finally{if(controller===localController)controller=null;}
}
$("order").onclick=()=>submit(false);
$("retry").onclick=()=>submit(true);
$("fresh").onclick=()=>{order=transition(order,{type:"new"});persist();renderOrder();};
$("cancel-order").onclick=()=>{
  order=transition(order,{type:"cancel"});
  controller?.abort();persist();renderOrder();
};
renderOrder();
const handle=$("handle"), track=$("track");
let active=null, x=0, start=0, original=0, dragging=false;
const slop=6; // Local teaching threshold in CSS pixels; not a target-size guideline.
function move(value){x=Math.max(0,Math.min(track.clientWidth-handle.offsetWidth,value));handle.style.left=x+"px";$("drag-state").textContent="位置 "+Math.round(x);}
function finish(id,cancelled){
  if(active!==id)return;
  active=null;dragging=false;
  if(cancelled)move(original);
}
handle.onpointerdown=e=>{
  if(active!==null||e.button!==0)return;
  active=e.pointerId;start=e.clientX;original=x;dragging=false;
  if($("capture").checked)handle.setPointerCapture(e.pointerId);
};
handle.onpointermove=e=>{
  if(active!==e.pointerId)return;
  const delta=e.clientX-start;
  if(!dragging && Math.abs(delta)<slop)return;
  dragging=true;move(original+delta);
};
handle.onpointerup=e=>finish(e.pointerId,false);
handle.onpointercancel=e=>finish(e.pointerId,true);
handle.onlostpointercapture=e=>finish(e.pointerId,true);
window.addEventListener("pointerup",e=>finish(e.pointerId,false));
window.addEventListener("pointercancel",e=>finish(e.pointerId,true));
handle.onkeydown=e=>{
  if(active!==null)return;
  if(e.key==="ArrowLeft"||e.key==="ArrowRight"){e.preventDefault();move(x+(e.key==="ArrowRight"?10:-10));}
};
