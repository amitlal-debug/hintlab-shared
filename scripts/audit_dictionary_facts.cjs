/* Extra syntax for audit retrieval. Not type checking or an execution trace. */
const fs=require('fs'),path=require('path'),cp=require('child_process');
const parser=require(path.join(__dirname,'../tools/solidity-parser/node_modules/@solidity-parser/parser'));
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const results=JSON.parse(cp.execFileSync(process.execPath,[path.join(__dirname,'research_hint_facts.cjs')],{input:JSON.stringify(input),encoding:'utf8',maxBuffer:32*1024*1024}));
function walk(n,cb){if(!n||typeof n!=='object')return;if(Array.isArray(n)){n.forEach(x=>walk(x,cb));return;}cb(n);for(const[k,v]of Object.entries(n))if(!['range','loc','identifier'].includes(k))walk(v,cb);}
for(let i=0;i<input.length;i++){
 const r=results[i],source=input[i].source;r.audit_calls=[];
 if(r.parser_mode==='unparsed')continue;
 const prefix=r.parser_mode==='wrapped_ast'?'contract HintLabWrapper {\n':'';
 const ast=parser.parse(prefix+source+(prefix?'\n}':''),{range:true,loc:true,tolerant:false});
 walk(ast,n=>{
  if(n.type!=='FunctionCall'||n.expression?.type!=='MemberAccess')return;
  const member=n.expression.memberName;
  if(!['transfer','transferFrom','safeTransfer','safeTransferFrom','median','medianPrice'].includes(member))return;
  const lo=n.range[0]-prefix.length,hi=n.range[1]+1-prefix.length;
  const start=Buffer.byteLength(source.slice(0,lo)),end=Buffer.byteLength(source.slice(0,hi));
  const fn=r.functions.find(f=>f.source_range_utf8[0]<=start&&f.source_range_utf8[1]>=end);
  if(fn)r.audit_calls.push({kind:'member_call_arity',member,arity:n.arguments.length,source:source.slice(lo,hi),source_range_utf8:[start,end],lines:[source.slice(0,lo).split('\n').length,source.slice(0,hi).split('\n').length],function_index:r.functions.indexOf(fn)});
 });
}
process.stdout.write(JSON.stringify(results));
