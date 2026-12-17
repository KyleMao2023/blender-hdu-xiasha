// 下沙 · 起航 — an original 44-bar cue, 120 BPM
const fs = require('node:fs')
const sr=48000,N=sr*88,L=new Float32Array(N),R=new Float32Array(N)
const tau=Math.PI*2
const effectsOnly = process.argv.includes('--effects')
let seed=1956
function rnd(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function freq(note){return 440*2**((note-69)/12)}
function key(start,note,amp,len=1.7,pan=0){
  let hz=freq(note), attack=.006+(.002*rnd()),idx=Math.max(0,Math.round(start*sr)),dt=tau*hz/sr
  let l=amp*Math.sqrt(.5-pan*.44),r=amp*Math.sqrt(.5+pan*.44)
  let w=0,v=0,lc=Math.exp(-1/(len*sr)),hc=Math.exp(-1/(.38*sr)),ac=Math.exp(-1/(sr*attack)),env=1,treble=1,rise=1
  const count=Math.min(N-idx,Math.round(len*sr*5))
  for(let t=0;t<count;t++){
    w+=dt;v+=dt*(1+.00086)
    const p=(.58*Math.sin(w)+.42*Math.sin(v))+.285*Math.sin(2.0011*w)+.109*Math.sin(3.0034*w)
    const m=treble*(.22*Math.sin(2.002*v)+.133*Math.sin(4.007*w)+.08*Math.sin(5.018*v)+.039*Math.sin(7.053*w))
    const x=(p+m)*env*(1-rise)*Math.min(1,(count-t)*.001)
    L[idx+t]+=l*x;R[idx+t]+=r*x
    rise*=ac;env*=lc;treble*=hc
  }
}
function swell(start,dur,pitches,vol){
  for(const p of pitches){
    let idx=Math.floor(sr*start),hz=freq(p),a=rnd()*tau,b=rnd()*tau
    for(let t=0;t<sr*dur&&t+idx<N;t++){
      const u=t/sr,env=Math.sin(Math.PI*u/dur)**1.55*vol
      const wave=hz*tau*u+.13*Math.sin(2.3*u+a)
      L[idx+t]+=env*(Math.sin(wave+a)+.48*Math.sin(wave*1.002+b)+.24*Math.sin(wave*2.002+a))
      R[idx+t]+=env*(Math.sin(wave+b)+.48*Math.sin(wave*.998+a)+.24*Math.sin(wave*1.998+b))
    }
  }
}
const D=[38,45,54,61,64,69],A=[33,45,52,59,61,64],Bm=[35,42,50,57,62,66],G=[31,43,50,57,59,66],Fs=[30,42,49,57,62,66],Em=[40,47,55,59,62,66],As=[33,40,52,57,59,62]
const chords=[D,A,Bm,G,D,Fs,G,A,Bm,Fs,G,As,Em,Fs,G,A,Bm,G,As,D]
const melody=[
  [null,null,69,76,78,null,null,76],[73,null,null,null,71,null,null,null],
  [69,null,71,73,74,null,78,76],[74,null,null,null,null,null,69,71],
  [73,null,74,76,78,null,null,null],[81,null,null,78,76,null,74,null],
  [71,null,74,null,78,null,76,74],[73,null,null,null,null,null,69,73],
  [74,null,78,81,83,null,null,81],[78,null,null,null,76,null,73,null],
  [71,null,74,76,78,null,74,71],[69,null,null,null,null,null,64,69],
  [67,null,71,74,76,null,null,null],[73,null,74,null,69,null,null,null],
  [71,null,74,78,81,null,78,null],[76,null,73,null,71,null,69,73],
  [74,null,78,81,83,null,null,81],[78,null,76,74,71,null,74,78],
  [76,null,null,74,73,null,71,69],[74,null,null,null,null,null,null,null]]
// Lift above the avenue, then turn to the east teaching district
chords.splice(16,0,D,A,Bm,G,As)
melody.splice(16,0,
  [78,null,76,74,69,null,73,74],
  [76,null,null,null,73,null,69,73],
  [74,null,78,null,81,null,78,76],
  [74,null,71,null,69,null,71,74],
  [76,null,null,74,73,null,null,69])
// Northwest athletics area, gym, then turn back across campus
chords.splice(19,0,G,D,Em,Fs,G,A,Bm,Fs,Em,As)
melody.splice(19,0,
 [74,null,71,null,67,null,69,71],
 [69,null,null,66,64,null,66,69],
 [71,null,69,67,66,null,null,64],
 [66,null,null,69,73,null,74,76],
 [78,null,null,76,74,null,71,74],
 [76,null,73,null,69,null,null,73],
 [74,null,78,null,81,null,83,81],
 [78,null,76,null,73,null,69,null],
 [71,null,null,69,67,null,71,74],
 [76,null,74,73,71,null,69,null])
// 44 bars at 120 BPM. Construction pulses and clean two-note cues at the first sight of a landmark.
function accent(time,kind,level,pan=0,duration=.24,p=83){
  let i=Math.floor(sr*time), mem=0, ph=0, prev=0
  const q=duration*sr
  for(let n=0;n<q && i+n<N;n++){
    const f=n/q,u=n/sr,r=rnd()*2-1
    let x=0
    if(kind==='kick'){
      ph+=tau/sr*(51+109*Math.exp(-48*u)+18*Math.exp(-11*u))
      x=(Math.sin(ph)+.23*Math.sin(ph*2)+.08*r*Math.exp(-225*u))*Math.exp(-10*u)
    }else if(kind==='noise'){
      mem=.58*mem+.42*r
      x=(r-mem)*Math.exp(-8*f)
    }else if(kind==='snap'){
      mem=.25*r+.75*mem
      x=((r-mem)*.53+mem)*(.73*Math.exp(-6*f)+.25*Math.exp(-120*Math.abs(u-.029))+.23*Math.exp(-110*Math.abs(u-.014)))+.27*Math.sin(196*tau*u)*Math.exp(-34*u)
    }else if(kind==='air'){
      mem+= (.025+.13*f)*(r-mem)
      prev+=.026*(mem-prev)
      x=(mem-prev)*Math.sin(Math.PI*f)**2
    }else{
      ph+=tau*freq(p)/sr
      x=(Math.sin(ph)+.31*Math.sin(2.016*ph)+.057*Math.sin(ph*3.806))*Math.exp(-6*f)
    }
    x*=Math.min(1,u*620,(q-n)*.012)*level
    if(i+n>=0){L[i+n]+=x*(1-pan); R[i+n]+=x*(1+pan)}
  }
}
if (effectsOnly) seed=988571072 // RNG state after the original intro swell
else swell(.001,5.5,[38,45,57,61,66,69],.024)
for(let k=0;k<15;k++){
  const f=[62,69,73,78,81,85,90][k%7]
  accent(.14+k*.25,'bell',.033,(k%3-1)*.48,.56,f)
}
accent(.2,'air',.096,0,3.7)
accent(3.47,'air',.151,0,1.98)
accent(4.5,'kick',.20,0,.75)
for(let i=0;i<18;i++){
  accent(4.66+.101*i,'noise',.04+rnd()*.055,rnd()-.5,.12)
  accent(4.66+.101*i,'bell',.039,rnd()-.5,.1,51+(i%4)*7)
}
for(const a of [8.9,18.5,30.4,37.4,50,59.5,68.4,77,82])accent(a-.32,'air',.073,0,1.7)
// Retain the original V4 sound cue times independently of rail or overlay edits.
const loc=[5.82,11.56,12.12,16.06,19.12,23.09,27.05,27.58,31.07,35.06,38.06,38.56,42.05,42.86,47.06,50.57,51.11,55.05,55.91,60.06,60.57,64.07,64.87,69.05,69.61,73.56,74.09,77.56,78.19]
loc.forEach((line,i)=>{
  const at=parseFloat(line)
  const pos=(i%2?1:-1)*.22
  accent(at+.025,'bell',.015,pos,.14,86)
  accent(at+.203,'bell',.014,-pos,.23,93)
})
// Intro, two verses, bridge by the athletic fields and a high reprise as the camera climbs.
chords.unshift(D,Bm,G,As)
melody.unshift([],[],[null,null,74,null,69,null,71,null],[73,null,null,71,69,null,null,null])
chords.splice(32,0,D,A,Em,G,As)
melody.splice(32,0,[78,null,null,74,69,null,74,76],[81,null,76,null,73,null,null,69],
 [71,null,null,69,67,null,66,64],[62,null,66,69,71,null,74,78],[76,null,null,null,69,null,73,null])
if(chords.length!==44 || melody.length!==44 || loc.length!==29) throw Error('timing')
for(let b=0;!effectsOnly && b<44;b++){
  const t=b*2, ch=chords[b]
  let vol=(b<4?.65:b<8?.92:b<15?1:b<19?.86:b<25?.92:b<31?1:b<34?.85:1.04)
  if(b<2)continue
  if(b===43)continue
  if(b===42){
    key(t,38,.117,2.3)
    for(let [i,note] of [50,57,62,66,69,74,81,86].entries())key(t+.042*i,note,.049,2.1,(i-3)*.1)
    continue
  }
  key(t+.009,ch[0],vol*.098,1.42,-.1)
  swell(t-.88,3.92,[ch[0]+12,ch[2],ch[4]],.024*vol)
  if(b>=14&&b<42)swell(t-.79,4.08,[ch[3]+12,ch[5]+12],.014)
  const pat=b%2?[1,2,3,4,5,4,3,2]:[1,2,4,3,2,3,4,2]
  for(let k=0;k<8;k++){
    if((b<5||b===16||b===18||b===32)&&k%2)continue
    const p=pat[k],at=t+k*.25+.009+rnd()*.007
    key(at,ch[p],vol*(k===0?.064:.033+rnd()*.011),.56+rnd()*.19,-.48+.096*p)
    if(b>5&&b<41&&b!==16&&b!==17){
      if(k===0||k===4||(b%4===3 && k===7))accent(at-.01,'kick',.145*vol,.01,.44)
      if(k===2||k===6)accent(at+.004,'snap',.073*vol,-.075,.21)
      if(k%2===1)accent(at,'noise',.036*vol,(k%4-2)*.28,.135)
      if((b>=24&&b<=30||b>=34)&&k%4===3)accent(at+.123,'noise',.023*vol,.23,.086)
    }
    if(b>=6&&k%2===1)accent(at,'bell',.03*vol,.12,.41,ch[0]+12)
  }
  melody[b].forEach((p,k)=>{
    if(!p)return
    const ti=t+k*.25+.018+rnd()*.011
    key(ti,p,(.077+.015*rnd())*vol,.86,.17)
    key(ti+.022,p-12,.032*vol,.88,-.12)
    if(b>6&&k===0&&b%2===0)key(ti+.03,p+12,.012,1.18,.47)
    if(b>24)accent(ti+.37,'bell',.018,-.32,.64,p)
  })
}
// Damped stereo delay bank with early reflections
const wetL=new Float32Array(N),wetR=new Float32Array(N)
for(let k=0;k<12;k++){
  const len=[2146,2674,3085,3436,3802,4253,4604,5093,5470,5868,6524,6875][k]
  const q=new Float32Array(len),feedback=Math.pow(.001,len/(sr*2.76))
  let lp=0
  for(let i=0;i<N;i++){
    const j=i%len;let v=q[j];lp=.42*v+.58*lp
    q[j]=(k%2?L[i]:R[i])*.069+lp*feedback
    wetL[i]+=v*(k%3===2?-.45:1)
    wetR[i]+=v*(k%3===1?-.45:1)
  }
}
let out=Buffer.alloc(N*4),peak=0
for(let i=0;i<N;i++){
  let gain=Math.min(1,i/(sr*.12),Math.max(0,(N-i)/(sr*2.15)))**1.32
  let a=Math.tanh(2.2*gain*(L[i]+wetL[i])),b=Math.tanh(2.2*gain*(R[i]+wetR[i]))
  peak=Math.max(peak,Math.abs(a),Math.abs(b))
  out.writeInt16LE(Math.round(31000*a),i*4)
  out.writeInt16LE(Math.round(31000*b),i*4+2)
}
console.log('peak',peak)
fs.writeFileSync('work/sound.pcm',out)

