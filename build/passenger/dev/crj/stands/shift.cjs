// The nose wheels of a CRJ are 2.1 m behind its nose, not 3.0: every stop moves so that the wheels stay on their bar.
const fs=require('fs');const f=process.argv[2];let t=fs.readFileSync(f,'utf8'),n=0;
t=t.replace(/"(CRJ9|CRJX)":\s?([\d.]+)/g,(m,k,v)=>{n++;return m.replace(v,String(Math.round((+v+0.9)*100)/100));});
fs.writeFileSync(f,t);console.log(n);
