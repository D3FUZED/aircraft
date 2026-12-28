const fs=require('fs');const [f,stand,types,v]=process.argv.slice(2);let t=fs.readFileSync(f,'utf8');
const i=t.indexOf(`"id":"${stand}",`);if(i<0||t.indexOf(`"id":"${stand}",`,i+5)>0)throw 'stand';let a=t.slice(0,i),b=t.slice(i);
for(const k of types.split(',')){const r=new RegExp(`"${k}":[\\d.]+`);const m=r.exec(b);if(!m||m.index>2500)throw k;b=b.replace(r,`"${k}":${v}`);}fs.writeFileSync(f,a+b);
