export const presets={
 distant:{title:'Disagreement away from the top',a:[3,1,0,2],b:[2,1,3,2],human:[0,1,0,3],ranks:[1,5,12,2]},
 shared:{title:'Both judges miss a top error',a:[3,2,0,1],b:[3,0,3,1],human:[0,2,0,3],ranks:[1,2,12,5]}
};
async function hash(text){const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text));return [...new Uint8Array(bytes)].map(v=>v.toString(16).padStart(2,'0')).join('');}
export function score(grades,ranks){const ideal=[...grades].sort((a,b)=>b-a).reduce((sum,g,i)=>sum+g/Math.log2(i+2),0);if(ideal===0)return null;return grades.reduce((sum,g,i)=>sum+(ranks[i]<=10?g/Math.log2(ranks[i]+1):0),0)/ideal;}
export async function example(preset,method,count){
 const p=presets[preset];if(!p||!['disagreement','exposure','proposed'].includes(method)||![1,2].includes(count))throw new Error('Unknown authored example setting');
 const docs=['A','B','C','D'];const disagreement=p.a.map((g,i)=>Math.abs(g-p.b[i]));const exposure=p.ranks.map(r=>r<=10?1/Math.log2(r+1):0);
 const priority=docs.map((_,i)=>method==='disagreement'?disagreement[i]:method==='exposure'?exposure[i]:disagreement[i]*exposure[i]);
 const hashes=await Promise.all(docs.map(d=>hash(`clarke-audit-v1:authored-${preset}:${d}`)));
 const selected=docs.map((_,i)=>i).sort((i,j)=>priority[j]-priority[i]||hashes[i].localeCompare(hashes[j])).slice(0,count);
 const corrected=p.a.map((g,i)=>selected.includes(i)?p.human[i]:g);
 return {...p,docs,disagreement,exposure,priority,selected,corrected,baseScore:score(p.a,p.ranks),correctedScore:score(corrected,p.ranks),humanScore:score(p.human,p.ranks)};
}
