import {example} from './toy.mjs';
const $=id=>document.getElementById(id);
const budgets=[0,1,2,5,10,20];
const labels={original:'No review',proposed:'Disagreement × exposure',disagreement:'Disagreement only',exposure:'Exposure only',random:'Random · stream 0'};
const points=v=>v===null?'Undefined':(v*100).toFixed(2);
const signed=v=>(v>=0?'+':'−')+Math.abs(v).toFixed(2);
const escape=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let data,caseData,activeTopic=13,toyRevealed=false,toyGeneration=0,previousRanks,keyboard=false,replayAnimation,replayTimer,replayRunning=false,observer;
function setting(){
 const method=document.querySelector('[name=policy]:checked').value,aux=$('auxiliary').value,percent=budgets[Number($('budget').value)];
 const row=data.summary.curves.find(c=>c.auxiliary===aux&&c.method===(['original','random'].includes(method)?'proposed':method)&&c.percent===percent);
 const value=method==='original'?data.summary.original:method==='random'?data.summary.random.find(c=>c.percent===percent).first_stream:row.cohorts.heldout;
 return {method,aux,percent,value,reviews:method==='original'?0:row.human_reviews,pairs:row.candidate_pairs};
}
const ranks=values=>values.map(v=>1+values.filter(other=>other>v).length);
function rankChart(current,animate){
 const value=current.value,names=data.summary.reference.system_names.slice(5),human=value.human_means,judge=value.judge_means;
 if(!human||!judge){$('rank-chart').innerHTML='<title>Undefined leaderboard</title><text x="25" y="80" class="plot-text">Required scores are undefined. No ranking is shown.</text>';return;}
 const left=ranks(human),right=ranks(judge),y=r=>66+(r-1)*58;
 let svg='<title>Human-reference and current-judge system ranks</title><desc>'+names.map((n,i)=>`${escape(n)}: human rank ${left[i]}, judge rank ${right[i]}`).join('; ')+'. Scores use the same thirty held-out topics.</desc><text x="12" y="25" class="axis">Human reference · rank 1 is best</text><text x="610" y="25" class="axis">Current judge</text>';
 names.forEach((name,i)=>{const changed=left[i]!==right[i],color=changed?'#9f3e23':'#626e65';svg+=`<path d="M270 ${y(left[i])}C390 ${y(left[i])} 480 ${y(right[i])} 600 ${y(right[i])}" fill="none" stroke="${color}" stroke-width="${changed?3:2}"/><circle cx="270" cy="${y(left[i])}" r="5" fill="#3c5d49"/><text x="12" y="${y(left[i])-2}" class="plot-text">${escape(name)}</text><text x="12" y="${y(left[i])+17}" class="axis">#${left[i]} · ${human[i].toFixed(4)}</text><g class="judge-end" data-model="${i}"><circle cx="600" cy="${y(right[i])}" r="5" fill="${color}"/><text x="616" y="${y(right[i])-2}" class="plot-text">${escape(name)}</text><text x="616" y="${y(right[i])+17}" class="axis">#${right[i]} · ${judge[i].toFixed(4)}</text></g>`;});
 $('rank-chart').innerHTML=svg;
 if(animate&&!keyboard&&!matchMedia('(prefers-reduced-motion:reduce)').matches&&previousRanks)document.querySelectorAll('.judge-end').forEach((el,i)=>{const delta=y(previousRanks[i])-y(right[i]);if(delta)el.animate([{transform:`translateY(${delta}px)`},{transform:'translateY(0)'}],{duration:380,easing:'cubic-bezier(.22,1,.36,1)'});});
 previousRanks=right;
 $('score-table').innerHTML=names.map((name,i)=>`<tr><th scope="row">${escape(name)}</th><td>${human[i].toFixed(4)}</td><td>${judge[i].toFixed(4)}</td><td>${left[i]}</td><td>${right[i]}</td></tr>`).join('');
}
function updateBench(animate=true){
 if(!data)return;
 const c=setting();$('policy-title').textContent=labels[c.method];$('budget-value').textContent=c.percent+'%';$('budget').setAttribute('aria-valuetext',`${c.percent} percent nominal; ${c.reviews} human pair reviews`);
 $('auxiliary-control').hidden=!['disagreement','proposed'].includes(c.method);
 $('setting-tag').textContent=c.method==='original'?'Baseline · no audit':c.aux==='mean'&&c.percent===5&&['proposed','disagreement'].includes(c.method)?'Frozen primary comparison':'Descriptive replay';
 $('error-value').textContent=points(c.value.system_score_mae);$('tau-value').textContent=c.value.tau_b===null?'Undefined':c.value.tau_b.toFixed(2);$('review-value').textContent=c.reviews.toLocaleString()+' / '+c.pairs.toLocaleString();
 rankChart(c,animate);if(caseData)renderTopics();
}
function charts(){
 const s=data.summary,rows=s.curves.filter(c=>c.auxiliary==='mean'),maximum=Math.max(...rows.map(c=>100*c.cohorts.heldout.system_score_mae),...s.random.map(c=>100*c.mae_90th))*1.15;
 const x=p=>58+p/20*535,y=v=>260-v/maximum*210;
 let svg='<title>All saved budget results</title><desc>Error is measured on five held-out systems and thirty topics. Exposure-only has lower observed error than the proposed primary rule. The random band describes fifty fixed audit streams.</desc>';
 for(let value=0;value<=maximum;value+=2)svg+=`<line x1="58" x2="593" y1="${y(value)}" y2="${y(value)}" class="grid"/><text x="45" y="${y(value)+5}" text-anchor="end" class="axis">${value.toFixed(0)}</text>`;
 budgets.forEach(p=>svg+=`<text x="${x(p)}" y="287" text-anchor="middle" class="axis">${p}%</text>`);
 const band=s.random.map(c=>`${x(c.percent)},${y(100*c.mae_10th)}`).concat([...s.random].reverse().map(c=>`${x(c.percent)},${y(100*c.mae_90th)}`)).join(' ');
 svg+=`<polygon points="${band}" fill="#bbc6b1" opacity=".45"/><line x1="${x(5)}" x2="${x(5)}" y1="36" y2="260" stroke="#536456" stroke-dasharray="3 5"/><text x="${x(5)+8}" y="28" class="axis">Primary 5%</text><text x="58" y="18" class="axis">MAE · nDCG points</text>`;
 [['disagreement','#626e65','5 5'],['exposure','#3c5d49','2 4'],['proposed','#9f3e23','']].forEach(([method,color,dash])=>{const values=rows.filter(r=>r.method===method);svg+=`<polyline points="${values.map(c=>`${x(c.percent)},${y(100*c.cohorts.heldout.system_score_mae)}`).join(' ')}" fill="none" stroke="${color}" stroke-width="3" stroke-dasharray="${dash}"/>`;values.forEach(c=>svg+=`<circle cx="${x(c.percent)}" cy="${y(100*c.cohorts.heldout.system_score_mae)}" r="3" fill="${color}"/>`);});$('budget-chart').innerHTML=svg;
 $('budget-table').innerHTML=budgets.map(p=>{const cells=['disagreement','exposure','proposed'].map(method=>rows.find(c=>c.method===method&&c.percent===p));const random=s.random.find(c=>c.percent===p);return `<tr><th scope="row">${p}%</th><td>${cells[0].human_reviews}</td>${cells.map(c=>`<td>${points(c.cohorts.heldout.system_score_mae)}</td>`).join('')}<td>${points(random.mae_mean)}</td><td>${points(random.mae_10th)}</td><td>${points(random.mae_90th)}</td></tr>`;}).join('');
 const primary=s.primary,low=100*primary.bootstrap_95.lower_95,high=100*primary.bootstrap_95.upper_95,point=100*primary.difference,ix=v=>55+(v+6.5)/8.5*530;
 $('interval-chart').innerHTML=`<title>Primary target missed</title><desc>Difference in system-score error minus 2.55 nDCG points, with paired 95% interval minus 5.74 to plus 1.08. Lower error is better. The interval includes zero.</desc><line x1="${ix(0)}" x2="${ix(0)}" y1="34" y2="150" stroke="#536456" stroke-dasharray="3 5"/><line x1="${ix(low)}" x2="${ix(high)}" y1="95" y2="95" stroke="#9f3e23" stroke-width="3"/><path d="M${ix(low)} 85V105M${ix(high)} 85V105" stroke="#9f3e23" stroke-width="2"/><circle cx="${ix(point)}" cy="95" r="6" fill="#9f3e23"/><text x="${ix(point)}" y="65" text-anchor="middle" class="plot-value">${signed(point)} points</text><text x="${ix(low)}" y="133" text-anchor="middle" class="axis">${signed(low)}</text><text x="${ix(high)}" y="133" text-anchor="middle" class="axis">${signed(high)}</text><text x="${ix(0)+9}" y="39" class="axis">Zero difference</text><text x="55" y="185" class="axis">← Lower error</text><text x="585" y="185" text-anchor="end" class="axis">Higher error →</text>`;
 const table=[['original','No review',s.original],...['disagreement','exposure','proposed'].map(method=>[method,labels[method],rows.find(c=>c.method===method&&c.percent===5).cohorts.heldout])];
 $('primary-table').innerHTML=table.map(([method,label,value])=>`<tr><th scope="row">${label}${method==='original'?' · 0 reviews':''}</th><td>${points(value.system_score_mae)}</td><td>${value.tau_b===null?'Undefined':value.tau_b.toFixed(2)}</td></tr>`).join('');
 $('repeat-table').innerHTML=Object.entries(data.profile.llama_observations.records_per_pair_histogram).sort((a,b)=>Number(a[0])-Number(b[0])).map(([n,count])=>`<tr><th scope="row">${n}</th><td>${count.toLocaleString()}</td></tr>`).join('');
 const methodNames={original:'Original human',binary:'Binary',umbrela_zeroshot:'Umbrela',exam_binary:'Exam · binary',exam_graded_max:'Exam · graded max',exam_graded_mean:'Exam · graded mean',preferences:'Preferences'};
 $('replay-table').innerHTML=data.paper_replay.rows.map(r=>`<tr><th scope="row">${methodNames[r.method]||r.method.replaceAll('_',' ')}</th><td>${r.paper_printed.toFixed(3)}</td><td>${r.published_average_tau_b.toFixed(3)}</td></tr>`).join('');
}
function topicScores(c){return c.method==='original'?caseData.reference.original:c.method==='random'?caseData.random0[String(c.percent)]:caseData.audited[c.aux][c.method][String(c.percent)];}
const topicError=(values,ref)=>values.slice(5).some(v=>v===null)?null:values.slice(5).reduce((sum,v,j)=>sum+Math.abs(v-ref[j+5]),0)/5;
function renderTopics(){
 if(!caseData||!data)return;
 const c=setting(),values=topicScores(c),r=caseData.reference,query=$('topic-search').value.trim().toUpperCase(),filter=$('topic-filter').value;
 const rows=r.primary_topic_indices.map(i=>({i,key:r.topic_keys[i],before:topicError(r.original[i],r.human[i]),after:topicError(values[i],r.human[i])})).map(row=>({...row,delta:row.after===null||row.before===null?null:row.after-row.before}));
 const filtered=rows.filter(row=>row.key.includes(query)&&(filter==='all'||row.delta!==null&&(filter==='better'?row.delta< -1e-12:filter==='worse'?row.delta>1e-12:Math.abs(row.delta)<=1e-12)));
 if(!filtered.some(row=>row.i===activeTopic))activeTopic=filtered[0]?.i;
 $('topic-empty').hidden=filtered.length>0;$('topic-detail').hidden=!filtered.length;
 $('topic-options').innerHTML=filtered.map(row=>`<button type="button" class="topic-option" aria-controls="topic-detail" data-topic="${row.i}" aria-pressed="${row.i===activeTopic}" aria-label="Topic ${row.key}, change in error ${row.delta===null?'undefined':signed(100*row.delta)+' points'}"><strong>${row.key}</strong><small>${row.delta===null?'Undefined':signed(100*row.delta)+' points'}</small></button>`).join('');
 document.querySelectorAll('[data-topic]').forEach(button=>button.onclick=()=>{activeTopic=Number(button.dataset.topic);renderTopics();document.querySelector(`[data-topic="${activeTopic}"]`)?.focus({preventScroll:true});});
 const row=filtered.find(v=>v.i===activeTopic);if(!row)return;
 const count=caseData.audits.mean.disagreement[String(c.percent)][row.i].requested;
 const reviews=c.method==='original'?0:count;
 const audit=['original','random'].includes(c.method)?null:caseData.audits[c.aux][c.method][String(c.percent)][row.i];
 $('topic-detail').innerHTML=`<h3>Topic ${row.key}</h3><div class="metrics"><div><strong>${points(row.after)}</strong><span>Topic score error · points</span></div><div><strong>${reviews}</strong><span>Pair reviews</span></div></div><p class="note">Original topic error: ${points(row.before)} points.${audit?' '+audit.changed_grades+' of '+reviews+' reviewed grades changed.':''}</p><div class="table-scroll" role="region" tabindex="0" aria-label="Topic ${row.key} scores"><table><caption>Five held-out systems · nDCG@10</caption><thead><tr><th>System</th><th>Human</th><th>Judge</th></tr></thead><tbody>${r.system_names.slice(5).map((name,j)=>`<tr><th scope="row">${escape(name)}</th><td>${r.human[row.i][j+5].toFixed(4)}</td><td>${values[row.i][j+5]===null?'Undefined':values[row.i][j+5].toFixed(4)}</td></tr>`).join('')}</tbody></table></div>`;
}
async function loadTopics(){
 $('topic-loading').hidden=false;$('topic-error').hidden=true;$('topic-content').setAttribute('aria-busy','true');
 try{const response=await fetch('cases.json');if(!response.ok)throw new Error(response.status);const value=await response.json();if(value.schema_version!==1||value.reference.topic_keys.length!==43)throw new Error('Unexpected topic evidence');caseData=value;$('topic-content').hidden=false;renderTopics();}
 catch(error){$('topic-error').hidden=false;console.error('Saved topic evidence unavailable',error);}
 finally{$('topic-loading').hidden=true;$('topic-content').setAttribute('aria-busy','false');}
}
async function updateToy(){
 const generation=++toyGeneration,preset=$('toy-preset').value,method=document.querySelector('[name=toy-policy]:checked').value,count=Number($('toy-count').value);
 const value=await example(preset,method,count);if(generation!==toyGeneration)return;
 let svg='<title>Four authored review candidates</title><desc>Selected candidates are marked in shaded rows. Model grades and exposure determine selection before example human grades are revealed.</desc><text x="12" y="34" class="axis">Pair</text><text x="92" y="34" class="axis">Rank</text><text x="175" y="34" class="axis">Judge A</text><text x="265" y="34" class="axis">Judge B</text><text x="359" y="34" class="axis">Exposure</text><text x="463" y="34" class="axis">Priority</text><text x="560" y="34" class="axis">Human</text>';
 value.docs.forEach((doc,i)=>{const y=78+i*62,selected=value.selected.includes(i);svg+=`<g class="toy-row" data-selected="${selected}">${selected?`<rect x="4" y="${y-27}" width="647" height="52" fill="#e7eadf" rx="2"/>`:''}<line x1="4" x2="651" y1="${y+30}" y2="${y+30}" stroke="#b7c1ae"/><text x="17" y="${y+5}" class="plot-text">${doc}${selected?' ✓':''}</text><text x="103" y="${y+5}" class="plot-text">${value.ranks[i]}</text><text x="194" y="${y+5}" class="plot-text">${value.a[i]}</text><text x="282" y="${y+5}" class="plot-text">${value.b[i]}</text><text x="376" y="${y+5}" class="plot-text">${value.exposure[i].toFixed(2)}</text><text x="476" y="${y+5}" class="plot-value">${value.priority[i].toFixed(2)}</text><text x="575" y="${y+5}" class="plot-text">${toyRevealed&&selected?value.human[i]:'—'}</text></g>`;});$('toy-chart').innerHTML=svg;
 $('toy-table').innerHTML=value.docs.map((doc,i)=>`<tr><th scope="row">${doc}${value.selected.includes(i)?' · selected':''}</th><td>${value.ranks[i]}</td><td>${value.a[i]}</td><td>${value.b[i]}</td><td>${value.exposure[i].toFixed(4)}</td><td>${value.priority[i].toFixed(4)}</td><td>${toyRevealed&&value.selected.includes(i)?value.human[i]:'Hidden'}</td></tr>`).join('');
 if(toyRevealed){const before=Math.abs(value.baseScore-value.humanScore),after=Math.abs(value.correctedScore-value.humanScore);$('toy-result').textContent=`Reviewed ${value.selected.map(i=>value.docs[i]).join(' and ')}. Example score error changed from ${points(before)} to ${points(after)} points. These are authored values.`;if(!keyboard&&!matchMedia('(prefers-reduced-motion:reduce)').matches)document.querySelectorAll('.toy-row[data-selected=true]').forEach(el=>el.animate([{opacity:.45},{opacity:1}],{duration:180,easing:'ease-out'}));}
 else $('toy-result').textContent=`Selected ${value.selected.map(i=>value.docs[i]).join(' and ')}. The example human grades stay hidden until you reveal them.`;
}
function stopReplay(){replayRunning=false;clearTimeout(replayTimer);replayAnimation?.cancel();if($('replay'))$('replay').textContent='Replay the steps';}
function replay(event){
 if(replayRunning){stopReplay();return;}replayRunning=true;$('replay').textContent='Pause replay';
 if(keyboard||event.detail===0||matchMedia('(prefers-reduced-motion:reduce)').matches){replayTimer=setTimeout(stopReplay,400);return;}
 replayAnimation=$('flow-dot').animate([{transform:'translate(0,0)',opacity:0},{transform:'translate(80px,0)',opacity:1,offset:.18},{transform:'translate(80px,58px)',opacity:1,offset:.4},{transform:'translate(165px,95px)',opacity:1,offset:.6},{transform:'translate(250px,95px)',opacity:1,offset:.8},{transform:'translate(250px,153px)',opacity:0}],{duration:3100,easing:'linear'});replayTimer=setTimeout(stopReplay,3150);
}
function largeType(){document.documentElement.classList.toggle('large-type',parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--font-scale'))>=1.5);}
function bind(){
 if(!$('toy-chart'))return;largeType();$('replay').disabled=false;$('replay').onclick=replay;
 observer?.disconnect();observer=new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stopReplay();});observer.observe(document.querySelector('.hero'));
 for(const id of ['toy-preset','toy-count'])$(id).onchange=()=>{toyRevealed=false;updateToy();};
 document.querySelectorAll('[name=toy-policy]').forEach(el=>el.onchange=()=>{toyRevealed=false;updateToy();});
 $('toy-reveal').onclick=()=>{toyRevealed=true;updateToy();};$('toy-reset').onclick=()=>{$('toy-preset').value='distant';$('toy-count').value='2';document.querySelector('[name=toy-policy][value=proposed]').checked=true;toyRevealed=false;updateToy();};updateToy();
 $('retry').onclick=load;$('topic-retry').onclick=loadTopics;$('topic-disclosure').ontoggle=()=>{if($('topic-disclosure').open&&!caseData)loadTopics();};
 $('topic-search').oninput=renderTopics;$('topic-filter').onchange=renderTopics;$('clear-topic').onclick=()=>{$('topic-search').value='';$('topic-filter').value='all';renderTopics();$('topic-search').focus();};
 document.querySelectorAll('[name=policy]').forEach(el=>el.onchange=()=>updateBench());$('budget').oninput=()=>updateBench();$('auxiliary').onchange=()=>updateBench();
 $('reset').onclick=()=>{document.querySelector('[name=policy][value=proposed]').checked=true;$('budget').value=3;$('auxiliary').value='mean';updateBench();};
 if(data){charts();updateBench(false);if(caseData){$('topic-content').hidden=false;renderTopics();}}
}
async function load(){try{const response=await fetch('data.json');if(!response.ok)throw new Error(response.status);const value=await response.json();if(value.schema_version!==1||value.summary.reference.system_names.length!==10)throw new Error('Unexpected evidence');data=value;$('load-error').hidden=true;$('bench').hidden=false;bind();}catch(error){$('load-error').hidden=false;$('bench').hidden=true;console.error('Saved evidence unavailable',error);}}
document.addEventListener('keydown',()=>{keyboard=true;});document.addEventListener('pointerdown',()=>{keyboard=false;});document.addEventListener('visibilitychange',()=>{if(document.hidden)stopReplay();});document.addEventListener('ui-font-scale',largeType);document.addEventListener('ui-content-restored',()=>{stopReplay();previousRanks=null;toyRevealed=false;bind();});bind();load();
