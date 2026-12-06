// Pure order state transitions. Operation ID and idempotency key are identical in this demo.
export const initialOrder = () => ({status:"idle", operation:null, attempt:0});
export function transition(state,event){
  const s=state, e=event;
  switch(e.type){
    case "edit":
      return ["idle","editing"].includes(s.status) ? {...s,status:"editing"} : s;
    case "new":
      return ["pending","unknown"].includes(s.status) ? s : {...s,status:"editing",operation:null};
    case "submit": {
      if(["pending","unknown"].includes(s.status))return s;
      if(s.operation && s.operation.item===e.item)return s;
      if(typeof e.item!=="string" || !e.item.trim() || !e.key)return s;
      return {...s,status:"pending",attempt:s.attempt+1,operation:{key:e.key,item:e.item}};
    }
    case "retry":
      if(!s.operation || !["unknown","failed","confirmed"].includes(s.status))return s;
      return {...s,status:"pending",attempt:s.attempt+1};
    case "settle":
      if(s.status!=="pending" || e.attempt!==s.attempt || e.key!==s.operation?.key)return s;
      if(!["confirmed","failed","unknown"].includes(e.status))return s;
      return {...s,status:e.status};
    case "cancel":
      return s.status==="pending" ? {...s,status:"unknown",attempt:s.attempt+1} : s;
    default:
      return s;
  }
}
export function restoreOrder(value){
  if(!value || !["pending","unknown","confirmed","failed"].includes(value.status) ||
     typeof value.operation?.key!=="string" || !value.operation.key ||
     typeof value.operation.item!=="string" || !value.operation.item.trim())return initialOrder();
  return {status:value.status==="pending"?"unknown":value.status,operation:{...value.operation},attempt:0};
}
