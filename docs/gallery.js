import { loadModel, project, transform, smooth, mapPixel } from './geometry.js'

const one = selector => document.querySelector(selector)
const model = one('.model'), list = one('.list'), lines = one('.lines')
const gap = one('#spread'), yaw = one('#yaw'), combine = one('#combine')
const modal = one('dialog'), quality = one('#quality')
const names = ['鸳鸯与尾波','水面晨雾','左岸老树','桥头红枫','水榭与曲桥','对岸秋林','池水与倒影','山湖与远岚']
const notes = [
  '鸳鸯与身后的尾波画在一起，移到水面的任何一处都能保持对齐。',
  '薄雾盖住远岸的水线，近处的鸳鸯浮在雾前。',
  '树冠从画外探进来，枝叶遮住了水榭左侧的屋檐。',
  '红枫、湖石和桥头的草木组成右岸。',
  '水榭和曲桥在同一层，桥栏与廊柱的前后关系由这一层确定。',
  '对岸的秋林沿水线铺开，透过水榭和桥之间的空隙仍能看见。',
  '倒影要等岸上的景物画好才能生成。它在第六步绘制，合成时从下往上排第二。',
  '山湖是八层画面的底色，远山从树冠和屋顶之间露出来。'
]
const num = n => String(n).padStart(2,'0')
let current = 8, active = -1, frameId = 0, tween = 0
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
const plates = names.map((name,i) => {
  const rank = 8-i
  const row = document.createElement('button')
  row.type = 'button'
  row.className = 'row'
  row.setAttribute('aria-label','查看第'+rank+'层 '+name)
  row.innerHTML = '<b>'+num(rank)+'</b><span>'+name+'</span><img alt="" src="details/'+rank+'.webp">'
  row.addEventListener('click',()=>inspect(i))
  list.append(row)

  const div=document.createElement('div')
  div.className='plate'
  div.dataset.plate=String(i)
  div.style.pointerEvents='auto'
  div.innerHTML='<div class="glass"></div><img draggable="false" alt="" src="plates/'+rank+'.webp">'
  model.prepend(div)
  for (const el of [div,row]) {
    el.addEventListener('pointerenter',e=>{if (e.pointerType==='mouse' && !drag) highlight(i)})
    el.addEventListener('pointerleave',()=>highlight(-1))
  }
  row.addEventListener('focus',()=>highlight(i))
  row.addEventListener('blur',()=>highlight(-1))
  return {div,row,glass:div.firstElementChild,img:div.lastElementChild,aspect:.625,y:(rank-1)*1.93}
})

function highlight(i) {
  if (active===i) return
  active=i
  plates.forEach(({row},j)=>row.classList.toggle('over',i===j))
  queue()
}
const poly = (pts,ink,width,extra='') => '<polyline points="'+pts.join(' ')+'" stroke="'+ink+'" stroke-width="'+width+'" '+extra+'/>'
function render() {
  frameId=0
  const t = gap.valueAsNumber/100
  const width=model.clientWidth, height=model.clientHeight
  if (!width || !height) return
  const projected=project(width,height,t,yaw.valueAsNumber,plates)
  const opacity=smooth((t-.35)/.48), pathAlpha=smooth((t-.18)/.55)
  one('#percent').textContent=gap.value+'%'
  one('#degrees').textContent=yaw.value+'°'
  gap.style.setProperty('--pct',gap.value+'%')
  yaw.style.setProperty('--pct',((yaw.valueAsNumber+180)/3.6)+'%')
  combine.querySelector('span').textContent=t>0?'合为一幅':'展开八层'
  const guides=[], ends=[]
  const x=list.offsetLeft-8
  const locations=plates.map(({row})=>row.offsetTop+row.offsetHeight*.5)
  if (pathAlpha) {
    for (const side of [-1,1]) {
      const end = corners=>corners.reduce((a,b)=>side*a[0]>side*b[0]?a:b)
      guides.push(poly([end(projected[0]),end(projected[7])],'#b8d3b680',.9,'stroke-dasharray="2 5"'))
    }
  }
  for (let i=7;i>=0;i--) {
    const p=projected[i], plate=plates[i], mat=transform(p)
    plate.div.style.transform='matrix3d('+mat.join(',')+')'
    plate.glass.style.opacity=opacity
    if (pathAlpha===0) continue
    const best=p.reduce((a,b)=>a[0]>b[0]?a:b)
    const y=locations[i]
    const hot=active===i
    const gold=hot?'#ffda8a':'#daba85'
    const edge=hot?'#ffda8a':'#b2d0bc'
    const dy=hot?3:2.3
    const shadow=p.map(([x,y])=>[x,y+dy])
    guides.push(poly([...shadow,shadow[0]],hot?'#d19755':'#5b7a73',1.9))
    guides.push(poly([...p,p[0]],edge,hot?1.9:1))
    ends.push(poly([best,[best[0]+(x-best[0])*.42,best[1]],[x-7,y],[x,y]],hot?gold:'#97afa2b0',hot?1.45:.9))
    ends.push('<circle cx="'+best[0]+'" cy="'+best[1]+'" r="'+(hot?3:2)+'" fill="'+gold+'" stroke="none"/>')
    if (i===0) {
      const [cx,cy]=mapPixel(mat,705,562)
      const w=width*.06, h=Math.min(w*.48,15)
      ends.push('<ellipse cx="'+cx+'" cy="'+cy+'" rx="'+w+'" ry="'+h+'" stroke="'+gold+'" stroke-dasharray="2 3"/>')
    }
  }
  lines.style.opacity=pathAlpha
  lines.innerHTML=guides.join('')+ends.join('')
}
function queue(){ if (!frameId) frameId=requestAnimationFrame(render) }

function inspect(i) {
  current=(i+9)%9
  const full=current===8, photo=one('#detail')
  one('#detailTitle').textContent=full?'秋水园 · 合成全景':num(8-current)+'　'+names[current]
  photo.alt=full?'秋水园全景':names[current]
  photo.classList.toggle('small',current===0)
  photo.src=full?'assets/garden.webp':'details/'+(8-current)+'.webp'
  one('#note').textContent=full?'八个图层合成一幅园景，原画尺寸 2048 × 1280。':notes[current]
  if (!modal.open) modal.showModal()
}
one('#cover').onclick=()=>inspect(8)
one('#nextItem').onclick=()=>inspect(current+1)
one('#prev').onclick=()=>inspect(current-1)
one('#dismiss').onclick=()=>modal.close()
modal.addEventListener('click',e=>{ if (e.target===modal) modal.close() })
modal.addEventListener('keydown',e=>{
  if(e.key==='ArrowRight') inspect(current+1)
  if(e.key==='ArrowLeft') inspect(current-1)
})
modal.addEventListener('close',()=>highlight(-1))

function stop(){ cancelAnimationFrame(tween); tween=0 }
function move(target,angle=yaw.valueAsNumber) {
  stop()
  const v=gap.valueAsNumber, a=yaw.valueAsNumber, start=performance.now()
  function step(now) {
    const u=reduced.matches?1:Math.min((now-start)/950,1)
    gap.value=Math.round(v+smooth(u)*(target-v))
    yaw.value=Math.round(a+smooth(u)*(angle-a))
    queue()
    tween=u<1?requestAnimationFrame(step):0
  }
  tween=requestAnimationFrame(step)
}
combine.onclick=()=>move(gap.valueAsNumber>0?0:100)
one('#reset').onclick=()=>move(100,22)
gap.oninput=()=>{stop(); queue()}
yaw.oninput=()=>{stop(); if (+gap.value===0) gap.value=100; queue()}
let drag=null
model.addEventListener('pointerdown',e=>{
  if (!e.isPrimary || e.button!==0) return
  stop()
  model.setPointerCapture(e.pointerId)
  drag={x:e.clientX, y:e.clientY, a:+yaw.value, moved:false, id:e.pointerId, plate:e.target.closest('.plate')}
})
model.addEventListener('pointermove',e=>{
  if (!drag || drag.id!==e.pointerId) return
  const d=e.clientX-drag.x
  if (Math.abs(d)<4 && !drag.moved) return
  model.classList.add('dragging')
  drag.moved=true
  if (+gap.value===0) gap.value=100
  yaw.value=((Math.round(drag.a+d*228/model.clientWidth)+180)%360+360)%360-180
  highlight(-1)
  queue()
})
function release(e) {
  if (!drag || drag.id!==e.pointerId) return
  const before=drag
  drag=null
  model.classList.remove('dragging')
  if(e.type==='pointerup' && !before.moved && before.plate && Math.abs(e.clientY-before.y)<6)
    inspect(+gap.value<25?8:Number(before.plate.dataset.plate))
}
for (let event of ['pointerup','pointercancel','lostpointercapture']) model.addEventListener(event,release)

quality.onclick=async()=>{
  quality.disabled=true
  quality.textContent='正在载入高清模型…'
  try {
    const original=await loadModel('assets/qiushui-exploded.glb')
    plates.forEach((plate,i)=>{
      plate.img.replaceWith(original[i].img)
      Object.assign(plate,original[i])
    })
    quality.textContent='高清模型已载入 · 2048 × 1280'
    queue()
  } catch {
    quality.disabled=false
    quality.textContent='高清模型载入失败，点击重试'
  }
}
new ResizeObserver(queue).observe(model)
window.addEventListener('resize',queue)
queue()
