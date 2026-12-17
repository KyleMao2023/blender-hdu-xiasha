// Read the actual baked tracks so the preview remains aligned with the two films.
const fs=require('node:fs')
const read=f=>fs.readFileSync(f,'utf8').replace(/\r/g,'')
function track(name){
  const raw=fs.readFileSync('work/'+name+'.bin')
  const out=[]
  if(raw.length!==5280*24)throw new Error(name+' missing camera frames')
  for(let f=0;f<5280;f+=6){
    const [x,y,z,a,d,mm]=Array.from({length:6},(_,i)=>raw.readFloatLE(f*24+i*4))
    out.push([x,y,z,a*180/Math.PI,d*180/Math.PI,mm].map(n=>Math.round(n*10)/10))
  }
  return out
}
const controls=read('flight/landmarks.txt').trim().split('\n').filter(s=>s && !s.startsWith('#')).map(s=>{
  let [a,b,x,y,z,...rest]=s.trim().split(/\s+/)
  return [+a,+b,+x,+y,rest.join(' ').split('|')[0]]
})
const times=read('flight/flight.ffmeta').trim().split('[CHAPTER]').slice(1).map(s=>[+s.match(/START=(\d+)/)[1]/1000,s.match(/title=(.+)/)[1]])
if(controls.length!==29||times.length!==20)throw new Error('Missing marker or chapter')
const data={times,controls,wide:track('flight'),phone:track('portrait')}
fs.writeFileSync('output/guide.js','const flightGuide='+JSON.stringify(data)+';\n')
function clock(t){
  return new Date(Math.round(t*1000)).toISOString().slice(11,23).replace('.',',')
}
const cues=read('flight/landmarks.txt').trim().split('\n').filter(s=>s && !s.startsWith('#')).map(s=>{
  let [a,b,x,y,z,A,B,C,D,...rest]=s.trim().split(/\s+/)
  return [+a,+b,rest.join(' ').split('|').slice(0,2).filter(Boolean).join(' · ')]
})
const lines=times.map(([start,name],i)=>{
  let end=times[i+1]?.[0]??88
  let here=cues.filter(([a])=>a>=start && a<end)
  let content=i===0?'飞越杭电 · 下沙校区':'杭州电子科技大学'
  if(here.length){
    start=here[0][0];end=here[here.length-1][1]
    content=here.map(x=>x[2]).join('\n')
  }
  return [i+1,clock(start)+' --> '+clock(end),content].join('\n')
})
fs.writeFileSync('output/locations.srt',lines.join('\n\n')+'\n')


