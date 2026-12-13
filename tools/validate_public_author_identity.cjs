/* Check current tracked website text for the superseded public personal name. Run: node tools/validate_public_author_identity.cjs */
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process');
const root=path.resolve(__dirname,'..');
const previous=/\b\x48arm\b/;
const previousFull=/\b\x48arm(?:\s+|&nbsp;|&#160;|&#xA0;|\\u00a0)Booij\b/i;
const paths=cp.execFileSync('git',['ls-files','-z'],{cwd:root,encoding:'utf8'}).split('\0').filter(p=>/\.(html|md|json|js|css|xml|svg|txt|csv|py|cjs|mjs|yml)$/.test(p)||p==='LICENSE');
const failures=paths.filter(p=>{const s=fs.readFileSync(path.join(root,p),'utf8');return previous.test(s)||previousFull.test(s)});
if(failures.length){console.error('Superseded identity in: '+failures.join(', '));process.exitCode=1;}else{console.log('PASS: public identity; '+paths.length+' tracked text files');}
