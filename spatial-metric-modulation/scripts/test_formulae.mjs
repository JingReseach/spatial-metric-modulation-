/* Run the original HTML scripts in Node with a minimal DOM shim.
 * This verifies numerical equivalence, not visual rendering.
 */
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
const root=path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const rows=fs.readFileSync(path.join(root,'data/summary.csv'),'utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(','));
function close(a,b){assert.ok(Math.abs(a-b) <= Math.max(1e-10,1e-8*Math.abs(b)), `${a} vs ${b}`);}
for(const model of ['pure','scaled-earth-moon','full-scale-earth-moon']){
  const html=fs.readFileSync(path.join(root,'models',model+'.html'),'utf8');
  const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
  const elements=new Map();
  function element(){return {style:{}, dataset:{}, value:'', textContent:'', setAttribute(){}, appendChild(){}, replaceChildren(){}, getBoundingClientRect(){return {width:0,height:0}}}}
  const doc={getElementById(id){if(!elements.has(id))elements.set(id,element());return elements.get(id)},querySelectorAll(){return[]},createElement:element,documentElement:{},body:{appendChild(){}}};
  const context={document:doc,window:{addEventListener(){}},ResizeObserver:class{observe(){}},matchMedia:()=>({addEventListener(){}}),console, devicePixelRatio:1};
  vm.createContext(context);
  vm.runInContext(script,context,{filename:model+'.html'});
  const api=context.window.modelTest;
  if(model==='pure'){
    const row=rows.find(r=>r[0]===model);
    const v=api.compute(.999,.05);
    close(v.dx,+row[2]);close(v.L,+row[4]);close(v.reduction*100,+row[5]);
    assert.throws(()=>api.compute(1,.05));
  } else for(const mode of ['adaptive','fixed']){
    const row=rows.find(r=>r[0]===model&&r[1]===mode);
    close(api.constants.gap,+row[2]);close(api.base[mode],+row[3]);close(api.length(.05,mode),+row[4]);close(api.R(.05,mode),+row[5]);
  }
  console.log('PASS original HTML math: '+model);
}
