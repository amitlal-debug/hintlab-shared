// Source structure only; no vulnerability conclusions or model calls.
const fs=require('fs'),path=require('path');
const parser=require(path.join(__dirname,'../tools/solidity-parser/node_modules/@solidity-parser/parser'));
const input=JSON.parse(fs.readFileSync(0,'utf8'));
function walk(node,fn){if(!node||typeof node!=='object')return;if(Array.isArray(node)){node.forEach(n=>walk(n,fn));return;}fn(node);for(const [k,v] of Object.entries(node))if(!['loc','range','tokens','comments'].includes(k))walk(v,fn);}
const result=input.map(row=>{try{const ast=parser.parse(row.source,{tolerant:false});let funcs=0,pragma=false;walk(ast,n=>{if(n.type==='FunctionDefinition')funcs++;if(n.type==='PragmaDirective'&&n.name==='solidity')pragma=true;});return {contract_id:row.contract_id,parse_success:true,function_definitions:funcs,solidity_pragma:pragma};}catch(e){return {contract_id:row.contract_id,parse_success:false};}});
process.stdout.write(JSON.stringify(result));
