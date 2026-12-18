// Offline filesystem and TS/TSX syntax integrity gate; NOT a replacement for `npm run build`.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const cp=require('node:child_process');
const root=path.resolve(__dirname,'..');
let ts;
try {ts=require('typescript');} catch {
  const globalRoot=cp.execFileSync('npm',['root','-g'],{encoding:'utf8'}).trim();
  ts=require(path.join(globalRoot,'typescript'));
}
const folders=['src/extension','webview/src'];
const files=[];
for(const dir of folders){
  function walk(p){for(const e of fs.readdirSync(p,{withFileTypes:true})){
    const full=path.join(p,e.name);
    if(e.isDirectory()) walk(full); else if(/\.(ts|tsx)$/.test(e.name))files.push(full);
  }}walk(path.join(root,dir));
}
const seen=new Map();
let count=0;
for(const file of files){
 const relative=path.relative(root,file).replaceAll('\\','/');
 const key=relative.toLowerCase();
 if(seen.has(key))throw new Error(`Case-only filename collision: ${relative} versus ${seen.get(key)}`);
 seen.set(key,relative);
 const content=fs.readFileSync(file,'utf8');
 const transpiled=ts.transpileModule(content,{fileName:file,reportDiagnostics:true,compilerOptions:{jsx:ts.JsxEmit.ReactJSX,target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext}});
 const diagnostics=(transpiled.diagnostics||[]).filter(d=>d.category===ts.DiagnosticCategory.Error);
 if(diagnostics.length)throw new Error(`TS syntax parse error in ${relative}: ${diagnostics.map(d=>ts.flattenDiagnosticMessageText(d.messageText,' ')).join('; ')}`);
 const re=/(?:\bfrom\s*|\bimport\s*\(?\s*)['"](\.\.?\/[^'"\n]+)['"]/g;
 for(const m of content.matchAll(re)){
    const actual=path.resolve(path.dirname(file),m[1]);
    const attempts=[actual,actual+'.ts',actual+'.tsx',actual+'.js',actual+'.jsx',actual+'.css',path.join(actual,'index.ts'),path.join(actual,'index.tsx')];
    if(!attempts.some(c=>fs.existsSync(c)&&fs.statSync(c).isFile()&&path.basename(c)===fs.readdirSync(path.dirname(c)).find(n=>n===path.basename(c)))) {
      throw new Error(`Unresolved relative module or filename case: ${relative}: ${m[1]}`);
    }
    count++;
 }
}
console.log(`PASS: ${files.length} TS/TSX files syntax-parsed; ${count} relative import paths resolved exactly (case-aware).`);
console.log('NOT VERIFIED by this script: full TypeScript types, React runtime, Vite and VSCE. Run Windows preflight.');
