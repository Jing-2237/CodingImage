// The GLB contains eight aligned XZ planes. Its node index records stacking
// order separately from the step at which the painting was made.
export async function loadModel(url) {
  const response = await fetch(url)
  if (!response.ok) throw new Error('Model request failed')
  const bytes = await response.arrayBuffer()
  const u32 = pos => new DataView(bytes).getUint32(pos, true)
  if (u32(0) !== 0x46546c67 || u32(4) !== 2 || u32(8) !== bytes.byteLength)
    throw new Error('Invalid GLB header')
  const length = u32(12), base = 28 + length
  const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 20, length)))
  const nodes = doc.scenes[doc.scene].nodes.map(n => doc.nodes[n])
    .filter(n => n.extras?.bottomToTopIndex)
    .sort((a,b) => b.extras.bottomToTopIndex - a.extras.bottomToTopIndex)
  if (nodes.length !== 8) throw new Error('Incompatible model')

  return Promise.all(nodes.map(async (node, i) => {
    const mesh = doc.meshes[node.mesh].primitives[0]
    const bounds = doc.accessors[mesh.attributes.POSITION]
    const material = doc.materials[mesh.material].pbrMetallicRoughness
    const texture = doc.textures[material.baseColorTexture.index]
    const src = doc.images[texture.source], view = doc.bufferViews[src.bufferView]
    const data = new Uint8Array(bytes, base + (view.byteOffset || 0), view.byteLength)
    const uri = URL.createObjectURL(new Blob([data], { type: src.mimeType }))
    const img = new Image()
    img.alt = ''
    try {
      img.src = uri
      await img.decode()
      if (node.extras.bottomToTopIndex !== 8 - i || img.naturalWidth !== 2048)
        throw new Error('Unexpected layer')
    } finally { URL.revokeObjectURL(uri) }
    return { img, y:node.translation[1], aspect:(bounds.max[2]-bounds.min[2])/(bounds.max[0]-bounds.min[0]) }
  }))
}

export const smooth = x => {
  const t = Math.min(1,Math.max(0,x))
  return t*t*(3-2*t)
}

// Perspective divide within the image plane, then fit the exploded stack
// to the viewer. At t=0 the camera faces the painting and every plane aligns.
export function project(w,h,t,yaw,planes) {
  const a = yaw*Math.PI/180*smooth(t/.45)
  const c = Math.cos(a), s = Math.sin(a), d = planes[0].aspect
  const tilt = smooth(t/.55)
  const dx = Math.abs(c) + d*Math.abs(s), dz = Math.abs(s) + d*Math.abs(c)
  const full = Math.min(w-10,(h-18)*.605)
  const faceHeight = (h-18)*(.103+.046*Math.pow(Math.abs(2*s*c),.84))
  const pitch = Math.min(.46,faceHeight*dx/(dz*full))
  const sin = 1 - (1-pitch)*tilt
  const width = Math.min(w-10,h/d-14)*(1-tilt) + full*tilt
  const corners = [[-.5,-d/2],[.5,-d/2],[.5,d/2],[-.5,d/2]].map(([x,z]) => {
    const depth = x*s + z*c, k = 1/(1-.15*depth*tilt)
    return [(x*c-z*s)*k,depth*sin*k]
  })
  const xs=corners.map(p=>p[0]), ys=corners.map(p=>p[1])
  const cx=(Math.min(...xs)+Math.max(...xs))/2, cy=(Math.min(...ys)+Math.max(...ys))/2
  const scale=width/(Math.max(...xs)-Math.min(...xs))
  const avail=h-18-(Math.max(...ys)-Math.min(...ys))*scale
  const low=planes.at(-1).y, high=planes[0].y
  return planes.map(({y})=>{
    const rank = (y-low)/(high-low)-.5
    const k = scale*(1 + .028*rank*t)
    return corners.map(([u,v])=>[w/2+(u-cx)*k,h/2-rank*avail*t+(v-cy)*k])
  })
}

// Direct homography for a 1024 x 640 image, without resampling into triangles.
export function transform([[x0,y0],[x1,y1],[x2,y2],[x3,y3]]) {
  const dx1=x1-x2, dx2=x3-x2, dy1=y1-y2, dy2=y3-y2
  const dx3=x0-x1+x2-x3, dy3=y0-y1+y2-y3
  const k=dx1*dy2-dx2*dy1, g=(dx3*dy2-dx2*dy3)/k, f=(dx1*dy3-dx3*dy1)/k
  return [(x1-x0+g*x1)/1024,(y1-y0+g*y1)/1024,0,g/1024,
          (x3-x0+f*x3)/640,(y3-y0+f*y3)/640,0,f/640,0,0,1,0,x0,y0,0,1]
}

export function mapPixel(m,x,y) {
  const w = m[3]*x + m[7]*y + 1
  return [(m[0]*x + m[4]*y + m[12])/w,(m[1]*x + m[5]*y + m[13])/w]
}
