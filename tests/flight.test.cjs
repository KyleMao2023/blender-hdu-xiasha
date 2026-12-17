// Run with node --test tests/flight.test.cjs from the project root.
const {readFileSync,existsSync}=require('node:fs')
const assert=require('node:assert/strict')
const test=require('node:test')
const read=p=>readFileSync(p,'utf8').trim().replace(/\r/g,'')
const rows=p=>read(p).split('\n').filter(s=>s.trim()&&!s.startsWith('#'))
const markers=rows('flight/landmarks.txt').map(line=>{
  const fields=line.trim().split(/\s+/)
  const [start,end,x,y,z,...screen]=fields.slice(0,9).map(Number)
  const [title,note,category]=fields.slice(9).join(' ').split('|')
  return {start,end,x,y,z,screen,title,note,category}
})
const chapters=read('flight/flight.ffmeta').split('[CHAPTER]').slice(1).map(part=>
  Object.fromEntries(part.trim().split('\n').map(s=>s.split('='))))
test('20 adjacent chapters cover 88 seconds',()=>{
  assert.equal(chapters.length,20)
  let t=0
  for(const ch of chapters){
    assert.equal(ch.TIMEBASE,'1/1000')
    assert.equal(+ch.START,t)
    assert.ok(+ch.END>t && ch.title)
    t=+ch.END
  }
  assert.equal(t,88000)
})
test('29 named locations fit the timeline and both screens',()=>{
  assert.equal(markers.length,29)
  assert.equal(new Set(markers.map(m=>m.title)).size,29)
  let prev=-1
  for(const m of markers){
    assert.ok(m.title && m.category && !m.title.includes('五教'))
    assert.ok(m.start>prev && m.start>=0 && m.start<m.end && m.end<=88,m.title)
    assert.ok([m.x,m.y,m.z].every(Number.isFinite))
    assert.ok(m.screen.length===4 && m.screen.every(n=>n>0 && n<1))
    prev=m.start
  }
  for(const ch of chapters.slice(1,-1)){
    const found=markers.filter(m=>1000*m.start>=+ch.START && 1000*m.start<+ch.END)
    assert.ok(found.length && found.every(m=>1000*m.end<=+ch.END),ch.title)
  }
})
test('two six-channel rails with just the blueprint cut',()=>{
  let prev=-1
  const cuts=[]
  for(const line of rows('flight/rail.txt')){
    const cols=line.trim().split(/\s+/).map(Number)
    assert.equal(cols.length,13)
    assert.ok(cols.every(Number.isFinite))
    const t=cols[0]
    if(t===prev)cuts.push(t)
    assert.ok(t>=prev && t<88)
    if(prev<0)assert.equal(t,0)
    for(const off of [0,6])assert.ok(cols[off+3]>0 && cols[off+6]>0)
    prev=t
  }
  assert.deepEqual(cuts,[4.5])
  assert.equal(Math.round(prev*60),5279)
})
test('public package has the model and documentation images',()=>{
  assert.ok(existsSync('model/HDU_Xiasha.blend'))
  const paths=[...read('README.md').matchAll(/\]\(([^)]+)\)/g)].map(m=>m[1])
  for(const p of paths.filter(p=>!p.includes('://')&&!p.startsWith('#'))){
    assert.ok(existsSync(p.split('#')[0]),p)
  }
})
