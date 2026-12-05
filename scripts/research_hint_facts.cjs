/* Extends the existing source-only extractor; does not modify frozen EvidenceScout. */
const fs=require('fs'),path=require('path'),cp=require('child_process');
const candidates=[process.env.HINTLAB_SOLIDITY_PARSER,path.join(__dirname,'../tools/solidity-parser/node_modules/@solidity-parser/parser'),(process.env.HOME||process.env.USERPROFILE||'')+'/.cache/solidity-learning/parser-0.20.2/node_modules/@solidity-parser/parser'].filter(Boolean);
let parser;for(const p of candidates){try{parser=require(p);break;}catch(e){if(e.code!=='MODULE_NOT_FOUND')throw e;}}if(!parser)throw Error('npm ci --prefix tools/solidity-parser --ignore-scripts');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const base=JSON.parse(cp.execFileSync(process.execPath,[path.join(__dirname,'extract_evidence.cjs')],{input:JSON.stringify(input),encoding:'utf8',maxBuffer:32*1024*1024}));
function walk(n,cb){if(!n||typeof n!=='object')return;if(Array.isArray(n)){n.forEach(x=>walk(x,cb));return;}cb(n);for(const[k,v]of Object.entries(n))if(!['range','loc','identifier'].includes(k))walk(v,cb);}
for(let i=0;i<input.length;i++){
 const source=input[i].source,r=base[i];if(r.parser_mode==='unparsed'){r.state_declarations=[];continue;}
 const prefix=r.parser_mode==='wrapped_ast'?'contract HintLabWrapper {\n':'';
 const text=prefix+source+(prefix?'\n}':'');const ast=parser.parse(text,{range:true,loc:true,tolerant:false});
 const fact=(n,kind)=>{const lo=n.range[0]-prefix.length,hi=n.range[1]+1-prefix.length;return {kind,source:source.slice(lo,hi),source_range_utf8:[Buffer.byteLength(source.slice(0,lo)),Buffer.byteLength(source.slice(0,hi))],lines:[source.slice(0,lo).split('\n').length,source.slice(0,hi).split('\n').length]};};
 r.state_declarations=[];r.using_for_observed=[];
 for(const contract of ast.children.filter(n=>n.type==='ContractDefinition')){
  const decls=contract.subNodes.filter(n=>n.type==='StateVariableDeclaration');
  const stateNames=new Map();for(const decl of decls)for(const v of decl.variables||[]){stateNames.set(v.name,decl);r.state_declarations.push({...fact(decl,'state_declaration'),contract:contract.name,name:v.name});}
  for(const using of contract.subNodes.filter(n=>n.type==='UsingForDeclaration'))r.using_for_observed.push({...fact(using,'using_for'),contract:contract.name});
  for(const fn of contract.subNodes.filter(n=>n.type==='FunctionDefinition'&&n.body)){
   const record=r.functions.find(f=>f.contract===contract.name&&f.source_range_utf8[0]===fact(fn,'function').source_range_utf8[0]);if(!record)continue;
   const locals=new Set();walk(fn,n=>{if(n.type==='VariableDeclaration'&&!n.isStateVar&&n.name)locals.add(n.name);});
   const refs=[];const unchecked=[];
   walk(fn.body,n=>{if(n.type==='Identifier'&&stateNames.has(n.name))refs.push({...fact(n,'state_identifier_reference'),name:n.name,resolution:!locals.has(n.name)&&contract.baseContracts.length===0?'resolved_same_contract_syntax':'unresolved'});if(n.type==='UncheckedStatement')unchecked.push(fact(n,'unchecked_block'));});
   // Preserve enclosing expressions for focal syntax: an isolated timestamp or
   // member name must not replace the condition/operation in the auxiliary view.
   const contexts=[];
   walk(fn.body,n=>{
    if(n.range&&['ExpressionStatement','VariableDeclarationStatement','ReturnStatement'].includes(n.type))contexts.push(fact(n,'statement_context'));
    if(['IfStatement','WhileStatement','DoWhileStatement','ForStatement'].includes(n.type)&&n.condition?.range)contexts.push(fact(n.condition,'condition_context'));
   });
   record.fact_contexts=contexts;
   for(const [name,definition] of Object.entries(record.modifier_definitions)){
    const modifier=contract.subNodes.find(n=>n.type==='ModifierDefinition'&&n.name===name);
    if(!modifier?.body)continue;
    const modifierLocals=new Set(locals);walk(modifier,n=>{if(n.type==='VariableDeclaration'&&n.name)modifierLocals.add(n.name);});
    walk(modifier.body,n=>{if(n.type==='Identifier'&&stateNames.has(n.name))refs.push({...fact(n,'state_identifier_reference'),name:n.name,via_modifier:name,resolution:!modifierLocals.has(n.name)&&contract.baseContracts.length===0?'resolved_same_contract_syntax':'unresolved'});});
   }
   record.state_references=refs;record.unchecked_blocks=unchecked;
  }
 }
}
process.stdout.write(JSON.stringify(base));
