import test from "node:test";
import assert from "node:assert/strict";
import {initialOrder, transition as t, restoreOrder} from "../playground/order-state.mjs";
const submit=(state,key,item)=>t(state,{type:"submit",key,item});
const settle=(state,status,attempt=state.attempt,key=state.operation.key)=>t(state,{type:"settle",status,attempt,key});
test("confirmed operation is not resubmitted; changed payload gets a new key",()=>{
  const a=submit(initialOrder(),"a","old");
  assert.equal(submit(a,"b","new"),a);
  const confirmed=settle(a,"confirmed");
  assert.equal(submit(confirmed,"b","old"),confirmed);
  const next=submit(confirmed,"b","new");
  assert.deepEqual(next.operation,{key:"b",item:"new"});
  const explicit=t(confirmed,{type:"new"});
  assert.deepEqual(submit(explicit,"c","old").operation,{key:"c",item:"old"});
});
test("unknown blocks new and retry preserves original payload; stale responses ignored",()=>{
  const pending=submit(initialOrder(),"a","old");
  const unknown=t(pending,{type:"cancel"});
  assert.equal(unknown.status,"unknown");
  assert.equal(settle(unknown,"confirmed",pending.attempt,"a"),unknown);
  assert.equal(submit(unknown,"b","new"),unknown);
  assert.equal(t(unknown,{type:"new"}),unknown);
  const retry=t(unknown,{type:"retry"});
  assert.deepEqual(retry.operation,{key:"a",item:"old"});
  assert.equal(settle(retry,"confirmed",pending.attempt,"a"),retry);
  assert.equal(settle(retry,"confirmed",retry.attempt,"wrong"),retry);
  assert.equal(settle(retry,"confirmed").status,"confirmed");
});
test("pending persisted state restores as unknown; invalid record rejected",()=>{
  const pending=submit(initialOrder(),"a","old");
  const restored=restoreOrder(JSON.parse(JSON.stringify(pending)));
  assert.equal(restored.status,"unknown");
  assert.deepEqual(restored.operation,{key:"a",item:"old"});
  assert.equal(restoreOrder({status:"pending"}).status,"idle");
});
