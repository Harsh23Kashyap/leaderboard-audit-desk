import fs from 'node:fs';import assert from 'node:assert/strict';import {review} from './review.mjs';
const s=JSON.parse(fs.readFileSync(new URL('../website/data.json',import.meta.url))).summary;
let count=0;
for(const budget of [0,1,2,5,10,20])for(const aux of ['mean','first','last','binary'])for(const error of [0,1.3,3,100])for(const tau of [-1,.8,1]){
 const rows=review(s,{budget,aux,error,tau});assert.equal(rows.length,5);for(const r of rows){assert.equal(r.meets,r.error!==null&&r.error<=error&&r.tau!==null&&r.tau+1e-12>=tau);assert.equal(r.reviews, r.method==='original'?0:s.curves.find(x=>x.percent===budget&&x.auxiliary===aux).human_reviews);count++;}
}
const primary=review(s,{budget:5,aux:'mean',error:3,tau:1});assert.deepEqual(primary.filter(r=>r.meets).map(r=>r.method),['exposure']);assert.equal(primary.find(r=>r.method==='proposed').checks.rank,false);
for(const c of [{budget:3},{aux:'unknown'},{error:NaN},{error:-1},{tau:2}])assert.throws(()=>review(s,{budget:5,aux:'mean',error:3,tau:1,...c}));
console.log(count,'policy/criteria checks and five invalid settings passed.');
