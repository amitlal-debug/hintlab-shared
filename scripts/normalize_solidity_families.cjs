/* AST-shape grouping for audits, NOT proof of semantic equivalence. */
const fs=require('fs');
const parser=require(process.env.HINTLAB_SOLIDITY_PARSER || (process.env.HOME+'/.cache/solidity-learning/parser-0.20.2/node_modules/@solidity-parser/parser'));
const builtin=new Set(['block','msg','tx','abi','this','super','require','assert','revert','keccak256','sha256','selfdestruct']);
const sha=s=>require('crypto').createHash('sha256').update(s).digest('hex');
function children(n,fn){if(!n||typeof n!=='object')return;if(Array.isArray(n)){for(const v of n)children(v,fn);return;}fn(n);for(const [k,v]of Object.entries(n))if(!['range','loc','tokens','comments'].includes(k))children(v,fn);}
function normalize(source){
 let ast;try{ast=parser.parse(source,{range:true,loc:false,tolerant:false});}catch(e){
  // Exact token values preserve literals, operators and all names. No alpha fallback.
  try{const ts=parser.tokenize(source,{loc:false,range:false});return {mode:'token_identity_fallback',canonical:JSON.stringify(ts.map(t=>[t.type,t.value])),warning:'Parse failed; identifiers retained; no equivalence claim.'};}
  catch{ return {mode:'raw_identity_fallback',canonical:source,warning:'Parser and lexer failed; exact source only.'}; }
 }
 let unsafe=false;children(ast,n=>{if(n.type==='InlineAssemblyStatement'||n.type==='ImportDirective'||(n.type==='ContractDefinition'&&n.baseContracts.length))unsafe=true;if(n.type==='ContractDefinition'){let names=new Set();for(const x of n.subNodes){if(x.type==='FunctionDefinition'&&x.name){if(names.has(x.name))unsafe=true;names.add(x.name);}}}});
 const scopes=new WeakMap(), bindings=new WeakMap(), decls=new WeakMap();let counters={};
 const next=kind=>`__HINTLAB_${kind}_${counters[kind]=(counters[kind]||0)+1}`;
 function scope(parent){return {parent,names:new Map()};}
 const root=scope(null);
 function bind(s,name,node,kind){if(!name||builtin.has(name)||unsafe)return;const value=next(kind);s.names.set(name,value);decls.set(node,value);if(node.identifier)decls.set(node.identifier,value);}
 function build(n,s,parent,key){
  if(!n||typeof n!=='object')return;if(Array.isArray(n)){n.forEach(x=>build(x,s,parent,key));return;}
  if(n.type==='ContractDefinition'){
   s=scope(s);scopes.set(n,s);
   for(const x of n.subNodes){
    if(x.type==='StructDefinition')bind(s,x.name,x,'TYPE');
    if(x.type==='StateVariableDeclaration')for(const v of x.variables)if(v.visibility!=='public')bind(s,v.name,v,'STATE');
    if(x.type==='FunctionDefinition'&&['private','internal'].includes(x.visibility))bind(s,x.name,x,'FUNC');
   }
  }else if(['FunctionDefinition','ModifierDefinition','Block','ForStatement','CatchClause'].includes(n.type)){s=scope(s);scopes.set(n,s);}
  if(n.type==='VariableDeclaration'&&!n.isStateVar&&parent?.type!=='StructDefinition')bind(s,n.name,n,'VAR');
  for(const [k,v]of Object.entries(n))if(!['range','loc','identifier','tokens','comments'].includes(k))build(v,s,n,k);
 }
 build(ast,root,null,'');
 function resolve(s,name){for(;s;s=s.parent)if(s.names.has(name))return s.names.get(name);return name;}
 function canon(n,s,parent,key){
  if(Array.isArray(n))return n.map(x=>canon(x,s,parent,key));if(n===null||typeof n!=='object')return n;
  s=scopes.get(n)||s;const out={};
  for(const k of Object.keys(n).sort()){
   if(['range','loc','tokens','comments','identifier'].includes(k))continue;
   let v=n[k];
   if(k==='name'&&decls.has(n))v=decls.get(n);
   else if(n.type==='Identifier'&&k==='name')v=resolve(s,v);
   else if(n.type==='UserDefinedTypeName'&&k==='namePath'&&!v.includes('.'))v=resolve(s,v);
   out[k]=canon(v,s,n,k);
  }return out;
 }
 // Nested local shadowing/timing is not fully resolved by this small auditor.
 // Refuse alpha normalization when a name is redeclared anywhere in a function.
 let stateNames=new Set();children(ast,n=>{if(n.type==='VariableDeclaration'&&n.isStateVar&&n.name)stateNames.add(n.name);});
 let shadow=false;children(ast,n=>{if(n.type==='FunctionDefinition'){let seen=new Set();children(n,x=>{if(x.type==='VariableDeclaration'&&x.name){if(seen.has(x.name)||stateNames.has(x.name))shadow=true;seen.add(x.name);}});}});
 if(shadow&&!unsafe){unsafe=true;return normalizeIdentity(ast,'Repeated local names; keep names instead of unsafe scope inference.');}
 if(unsafe)return normalizeIdentity(ast,'Imports, inheritance or assembly require richer name resolution; identifiers retained.');
 return {mode:'ast_alpha_candidate',canonical:JSON.stringify(canon(ast,root)),warning:'Structural candidate family only; literals, operators, public names and member selectors retained. Review before merging labels.'};
}
function normalizeIdentity(ast,warning){function c(n){if(Array.isArray(n))return n.map(c);if(!n||typeof n!=='object')return n;return Object.fromEntries(Object.keys(n).filter(k=>!['range','loc','tokens','comments','identifier'].includes(k)).sort().map(k=>[k,c(n[k])]));}return {mode:'ast_identity',canonical:JSON.stringify(c(ast)),warning};}
const input=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(input.map(x=>{const n=normalize(x.source);return {id:x.id,normalized_sha256:sha(n.mode+'\n'+n.canonical),...n};})));
