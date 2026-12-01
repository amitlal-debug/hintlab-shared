/* Source-only syntax facts, not an exploit detector or compiler. */
const fs=require('fs');
const path=require('path');
let parser;const candidates=[process.env.HINTLAB_SOLIDITY_PARSER,path.join(__dirname,'../tools/solidity-parser/node_modules/@solidity-parser/parser'),(process.env.HOME||process.env.USERPROFILE||'')+'/.cache/solidity-learning/parser-0.20.2/node_modules/@solidity-parser/parser'].filter(Boolean);
for(const candidate of candidates){try{parser=require(candidate);break;}catch(e){if(e.code!=='MODULE_NOT_FOUND')throw e;}}
if(!parser)throw Error('Install the pinned parser: npm ci --prefix tools/solidity-parser');
function walk(n,f){if(!n||typeof n!=='object')return;if(Array.isArray(n)){n.forEach(x=>walk(x,f));return;}f(n);for(const[k,v]of Object.entries(n))if(!['range','loc','tokens','comments','identifier'].includes(k))walk(v,f);}
function extract(source){
 let ast,text=source,mode='ast',prefix='',errors=[];
 try{ast=parser.parse(text,{range:true,loc:true,tolerant:false});}catch(e){
  errors.push('original_parse_failed');prefix='contract HintLabWrapper {\n';text=prefix+source+'\n}';mode='wrapped_ast';
  try{ast=parser.parse(text,{range:true,loc:true,tolerant:false});}catch(e){return {parser_mode:'unparsed',parse_warnings:[...errors,'wrapper_parse_failed'],functions:[],limitations:['No facts extracted; parse failure is not evidence of safety.']};}
 }
 const originalOffset=n=>n.range[0]-prefix.length;
 const lineAt=offset=>source.slice(0,offset).split('\n').length;
 const fact=(n,kind)=>({kind,source:text.slice(n.range[0],n.range[1]+1),source_range_utf8:[Buffer.byteLength(source.slice(0,originalOffset(n)),'utf8'),Buffer.byteLength(source.slice(0,n.range[1]+1-prefix.length),'utf8')],lines:[lineAt(originalOffset(n)),lineAt(n.range[1]+1-prefix.length)]});
 const functions=[],contexts=[];
 function facts(n){const out=[];walk(n,x=>{
  if(x.type==='MemberAccess'&&x.expression?.type==='Identifier'){
   const k=x.expression.name+'.'+x.memberName;
   if(['block.timestamp','block.number','block.prevrandao','block.difficulty','tx.origin','msg.sender'].includes(k))out.push(fact(x,k));
  }
  if(x.type==='MemberAccess'&&['call','delegatecall','send','transfer','callcode'].includes(x.memberName))out.push(fact(x,'member_'+x.memberName));
  if(x.type==='BinaryOperation'&&['/','+','-','*','%'].includes(x.operator))out.push(fact(x,'arithmetic_'+x.operator));
  if(x.type==='BinaryOperation'&&['=','+=','-=','*=','/=','%='].includes(x.operator))out.push(fact(x,'assignment_expression'));
  if(x.type==='UnaryOperation'&&['++','--','delete'].includes(x.operator))out.push(fact(x,'mutation_expression'));
  if(x.type==='FunctionCall'&&x.expression?.type==='Identifier'&&['require','assert','revert','selfdestruct','suicide'].includes(x.expression.name))out.push(fact(x,x.expression.name));
  if(x.type==='InlineAssemblyStatement')out.push(fact(x,'inline_assembly'));
 });return out.sort((a,b)=>a.source_range_utf8[0]-b.source_range_utf8[0]||a.source_range_utf8[1]-b.source_range_utf8[1]);}
 const containers=ast.children.filter(x=>x.type==='ContractDefinition');
 const freeFunctions=ast.children.filter(x=>x.type==='FunctionDefinition');
 if(freeFunctions.length)containers.push({name:'<source_unit>',baseContracts:[],subNodes:freeFunctions});
 for(const contract of containers){
  const defs=contract.subNodes.filter(x=>x.type==='ModifierDefinition');const counts={};for(const d of defs)counts[d.name]=(counts[d.name]||0)+1;
  contexts.push({name:contract.name,inherits:contract.baseContracts.map(x=>text.slice(x.range[0],x.range[1]+1)),modifier_resolution:'same_contract_only; inherited/imported or duplicate definitions unresolved'});
  for(const fn of contract.subNodes.filter(x=>x.type==='FunctionDefinition'&&x.body)){
   const applied=fn.modifiers.map(x=>x.name),resolved={},unresolved=[];
   for(const name of applied){const d=defs.find(x=>x.name===name);if(d&&counts[name]===1)resolved[name]={...fact(d,'modifier_definition'),facts:facts(d.body)};else unresolved.push(name);}
   const ff=facts(fn.body),guards=ff.filter(x=>['require','assert','revert'].includes(x.kind));
   // Conservative one-hop name resolution, not compilation or a proved call graph.
   const locals=new Set();walk(fn,n=>{if(n.type==='VariableDeclaration'&&!n.isStateVar&&n.name)locals.add(n.name);});
   const stateDecls=contract.subNodes.filter(n=>n.type==='StateVariableDeclaration');
   const stateNames=new Map();for(const decl of stateDecls)for(const v of decl.variables||[])stateNames.set(v.name,decl);
   const allFns=contract.subNodes.filter(n=>n.type==='FunctionDefinition');
   const rootName=n=>!n?null:n.type==='Identifier'?n.name:n.type==='IndexAccess'?rootName(n.base):n.type==='MemberAccess'?rootName(n.expression):null;
   const calls=[],writes=[];const builtins=new Set(['require','assert','revert','selfdestruct','suicide','keccak256','sha256','ripemd160','ecrecover','addmod','mulmod','blockhash','gasleft','abi','type']);
   walk(fn.body,n=>{
    if(n.type==='FunctionCall'){
     const target=n.expression;
     if(target?.type==='Identifier'&&!builtins.has(target.name)){
      const calleeDefs=allFns.filter(f=>f.name===target.name);
      const eligible=calleeDefs.length===1&&['internal','private'].includes(calleeDefs[0].visibility)&&calleeDefs[0].body&&!locals.has(target.name)&&!stateNames.has(target.name)&&contract.baseContracts.length===0;
      calls.push({...fact(n,'call_site'),target:target.name,resolution:eligible?'resolved_same_contract_syntax':'unresolved',reason:eligible?'unique nonshadowed internal/private definition; no inheritance':'missing, overloaded, shadowed, inherited, or non-internal definition',...(eligible?{definition:fact(calleeDefs[0],'internal_callee_definition'),guard_statements_observed:facts(calleeDefs[0].body).filter(x=>['require','assert','revert'].includes(x.kind)),modifier_definitions:Object.fromEntries((calleeDefs[0].modifiers||[]).filter(m=>counts[m.name]===1).map(m=>[m.name,fact(defs.find(d=>d.name===m.name),'modifier_definition')])),unresolved_modifiers:(calleeDefs[0].modifiers||[]).filter(m=>counts[m.name]!==1).map(m=>m.name)}:{})});
     }else if(target?.type!=='ElementaryTypeNameExpression'&&target?.type!=='Identifier')calls.push({...fact(n,'call_site'),target:'member_or_dynamic_call',resolution:'unresolved',reason:'external/member/dynamic call not resolved'});
    }
    const assigned=n.type==='BinaryOperation'&&['=','+=','-=','*=','/=','%='].includes(n.operator)?n.left:n.type==='UnaryOperation'&&['++','--','delete'].includes(n.operator)?n.subExpression:null;
    if(assigned){const name=rootName(assigned);const decl=stateNames.get(name);writes.push({...fact(n,'write_expression'),root_identifier:name,resolution:decl&&!locals.has(name)&&contract.baseContracts.length===0?'resolved_same_contract_syntax':'unresolved',...(decl&&!locals.has(name)&&contract.baseContracts.length===0?{declaration:fact(decl,'state_declaration')}:{reason:'local/shadowed, inherited, complex lvalue, or declaration unavailable'}),storage_effect_proven:false});}
   });

   functions.push({...fact(fn,'function_definition'),internal_calls:calls,state_write_candidates:writes,contract:contract.name,name:fn.name||(fn.isConstructor?'constructor':fn.isReceiveEther?'receive':'fallback'),signature:text.slice(fn.range[0],fn.body.range[0]).trim(),lines:[lineAt(originalOffset(fn)),lineAt(fn.range[1]+1-prefix.length)],source:text.slice(fn.range[0],fn.range[1]+1),visibility:fn.visibility,mutability:fn.stateMutability||'nonpayable_or_unspecified',modifiers_applied:applied,modifier_definitions:resolved,unresolved_modifiers:unresolved,syntactic_facts:ff,guard_statements_observed:guards,guard_scope:'function body and attached same-contract modifier definitions only; presence does not prove effectiveness',guard_statement_not_observed_in_function_body:guards.length===0});
  }
 }
 return {parser_mode:mode,parser_version:'@solidity-parser/parser@0.20.2',parse_warnings:errors,pragma:ast.children.filter(x=>x.type==='PragmaDirective').map(x=>text.slice(x.range[0],x.range[1]+1)),contracts:contexts,functions,limitations:['Syntax only; no type-checking, call graph, path feasibility or exploit proof.','A named modifier or observed require is not verified protection.','No constructor/caller omission or keyword absence is interpreted as a vulnerability verdict.']};
}
const input=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(input.map(x=>({id:x.id,...extract(x.source)}))));
