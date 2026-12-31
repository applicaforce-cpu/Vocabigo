/* Mobil paket için yalnızca gerekli dosyaları www/ içine kopyalar. */
const fs=require('fs'),path=require('path'); const root=path.resolve(__dirname,'..'), out=path.join(root,'www');
fs.rmSync(out,{recursive:true,force:true}); fs.mkdirSync(path.join(out,'icons'),{recursive:true});
for(const f of ['index.html','manifest.webmanifest','sw.js']) fs.copyFileSync(path.join(root,f),path.join(out,f));
for(const f of fs.readdirSync(path.join(root,'icons'))) fs.copyFileSync(path.join(root,'icons',f),path.join(out,'icons',f));
console.log('www/ hazır');
