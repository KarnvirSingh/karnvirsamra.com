import fs from 'fs';
import {MeshoptSimplifier as S} from 'meshoptimizer';
await S.ready;
const man=JSON.parse(fs.readFileSync('work/parts.json'));
const blob=fs.readFileSync('work/parts.bin');
const out=[]; const chunks=[]; let off=0; let before=0, after=0;
for(const e of man){
  const P=new Float32Array(blob.buffer.slice(blob.byteOffset+e.off, blob.byteOffset+e.off+e.nv*12));
  const N=new Float32Array(blob.buffer.slice(blob.byteOffset+e.off+e.nv*12, blob.byteOffset+e.off+e.nv*24));
  let T=new Uint32Array(blob.buffer.slice(blob.byteOffset+e.off+e.nv*24, blob.byteOffset+e.off+e.nv*24+e.nt*12));
  before+=e.nt;
  if(e.mode!=='keep'&&e.nt>e.target*1.1){
    const ladder=e.mode==='lock'?[0.004,0.01,0.025]:e.mode==='fine'?[0.0003,0.0006,0.001].map(a=>Math.min(0.07,a/e.diag)):[0.0006,0.0012,0.0025].map(a=>Math.min(0.07,a/e.diag));
    for(const err of ladder){
      const [res]=S.simplify(T,P,3,Math.max(3,Math.floor(e.target)*3),err,e.mode==='lock'?['LockBorder']:[]);
      T=res; if(T.length/3<=e.target*1.3) break;
    }
  }
  // compact vertices
  const map=new Int32Array(e.nv).fill(-1); let nv=0;
  for(const i of T){ if(map[i]<0) map[i]=nv++; }
  const P2=new Float32Array(nv*3), N2=new Float32Array(nv*3), T2=new Uint32Array(T.length);
  for(let i=0;i<e.nv;i++){const k=map[i]; if(k>=0){P2.set(P.subarray(i*3,i*3+3),k*3);N2.set(N.subarray(i*3,i*3+3),k*3);}}
  for(let i=0;i<T.length;i++) T2[i]=map[T[i]];
  after+=T2.length/3;
  out.push({...e,nv,nt:T2.length/3,off});
  for(const a of [P2,N2,T2]){const b=Buffer.from(a.buffer); chunks.push(b); off+=b.length;}
}
fs.writeFileSync('work/parts_s.bin',Buffer.concat(chunks));
fs.writeFileSync('work/parts_s.json',JSON.stringify(out));
console.log('tris before',before,'after',after);
