"""秋水园透明图层的静态 OpenGL / glTF 展开模型。"""
import io
import math
import json
import hashlib
import struct
from PIL import Image

from build import SCENE, file


def model_bytes():
    order = SCENE['bottom_to_top']
    assert order == [1, 6, 2, 3, 4, 5, 7, 8]
    items = {layer['number']: layer for layer in SCENE['layers']}
    w, h = SCENE['size']
    W, D, GAP = 8.0, 8.0*h/w, 1.93
    N = len(order)
    scene = {'name':SCENE['title']+' · 八层分解', 'nodes':[]}
    doc = dict(asset=dict(version='2.0', generator='Qiu Shui Yuan · eight image planes'),
        scene=0, scenes=[scene], extensionsUsed=['KHR_materials_unlit'],
        nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], images=[],
        textures=[], samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)])
    binary = bytearray()

    def put(array, value):
        array.append(value)
        return len(array)-1

    def aligned(b, fill=b'\x00'):
        return bytes(b)+fill*((-len(b))%4)

    def view(data, target=None):
        info = dict(buffer=0, byteOffset=len(binary), byteLength=len(data))
        if target is not None:
            info.update(target=target)
        binary.extend(aligned(data))
        return put(doc['bufferViews'], info)

    def acc(seq, kind):
        is_idx = kind=='SCALAR'
        count = len(seq)
        values = [x for p in seq for x in p]
        data = struct.pack('<'+str(len(values))+('H' if is_idx else 'f'), *values)
        ref = view(data,34963 if is_idx else 34962)
        f = dict(bufferView=ref, componentType=5123 if is_idx else 5126,
                 type=kind, count=count)
        if kind=='VEC3':
            f['min'] = [min(t) for t in zip(*seq)]
            f['max'] = [max(t) for t in zip(*seq)]
        return put(doc['accessors'],f)

    def linear(t):
        t /= 255
        return t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4

    def material(label, rgb=(255,255,255), opacity=1.0, texture=None, blend=False):
        p = dict(baseColorFactor=[linear(a) for a in rgb]+[opacity],
                 metallicFactor=0., roughnessFactor=1.)
        if texture is not None:
            p['baseColorTexture'] = {'index':texture}
        m = dict(name=label,pbrMetallicRoughness=p, doubleSided=True,
                 alphaMode='BLEND' if blend or opacity<1 else 'OPAQUE',
                 extensions={'KHR_materials_unlit':{}})
        return put(doc['materials'],m)

    def quads(rectangles, uv=False):
        xyz, idx, coords = [], [], []
        for x0,z0,x1,z1,y in rectangles:
            n=len(xyz)
            # PNG 第一行置于远端。自 +Y 看向原点时，画面上方为 -Z。
            xyz.extend([(x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0)])
            coords.extend([(0,0),(0,1),(1,1),(1,0)])
            idx.extend([(n+i,) for i in [0,1,2,0,2,3]])
        attr={'POSITION':acc(xyz,'VEC3'), 'NORMAL':acc([(0.,1.,0.)]*len(xyz),'VEC3')}
        if uv:attr['TEXCOORD_0']=acc(coords,'VEC2')
        return dict(attributes=attr, indices=acc(idx,'SCALAR'), mode=4)

    def frame(inner,outer,y):
        x0,z0=W/2+inner,D/2+inner
        x1,z1=W/2+outer,D/2+outer
        return quads([(-x1,-z1,x1,-z0,y),(-x1,z0,x1,z1,y),
                      (-x1,-z0,-x0,z0,y),(x0,-z0,x1,z0,y)])

    photo = quads([(-W/2,-D/2,W/2,D/2,0)],True)
    slate = material('黛青细框',(46,70,72))
    gilt = material('浅金嵌线',(214,186,132))
    mount = [
        dict(frame(0,.053,0),material=slate),
        dict(frame(.012,.029,.002),material=gilt),
    ]
    edge_mesh = put(doc['meshes'], dict(name='黛青镶金边',primitives=mount))
    # 只给低对比度的晨雾和鸳鸯配置独立可隐藏的衬层。原图始终保留原始透明度。
    substrate = quads([(-W/2,-D/2,W/2,D/2,0)])
    for rank,num in enumerate(order):
        item=items[num]
        label=f"{num:02d} · {item['name']}"
        data=file(num).read_bytes()
        digest=hashlib.sha256(data).hexdigest()
        if digest != file(num).with_suffix('.sha256').read_text().strip():
            raise ValueError(f'Layer changed: {num}')
        with Image.open(io.BytesIO(data)) as im:
            assert im.mode=='RGBA' and im.size==(w,h) and im.format=='PNG'
            im.verify()
        ref=put(doc['images'],dict(name=label,mimeType='image/png',bufferView=view(data)))
        tex=put(doc['textures'],dict(name=label,source=ref,sampler=0))
        mat=material(label,texture=tex,blend=num!=1)
        mesh=put(doc['meshes'],dict(name=label,primitives=[dict(photo,material=mat)]))
        guides=[put(doc['nodes'],dict(name=label+' · 细边',mesh=edge_mesh))]
        if num in (7,8):
            glass=material('可隐藏的青灰衬板',(45,73,76),.42 if num==7 else .18)
            back=put(doc['meshes'],dict(name=label+' · 衬板',primitives=[dict(substrate,material=glass)]))
            guides.append(put(doc['nodes'],dict(name=label+' · 展示衬板（可隐藏）',mesh=back,translation=[0,-.026,0])))
        idx=put(doc['nodes'],dict(name=label,translation=[0,rank*GAP,0],mesh=mesh,children=guides,
                extras={'bottomToTopIndex':rank+1,'layerNumber':num,'sha256':digest}))
        scene['nodes'].append(idx)

    # 正交镜头；四周保留余量，板间留缝以便比较轮廓。
    az,el=math.radians(11.5),math.radians(18)
    si,co=math.sin,math.cos
    qx,qy=-el/2,az/2
    q=[co(qy)*si(qx),si(qy)*co(qx),-si(qy)*si(qx),co(qy)*co(qx)]
    eyedir=[si(az)*co(el),si(el),co(az)*co(el)]
    center=[0,(N-1)*GAP/2,0]
    eye=[x+22*t for x,t in zip(center,eyedir)]
    frustum=dict(xmag=5.10,ymag=7.98,znear=.1,zfar=52.)
    doc['cameras']=[dict(name='秋水园 · 分层正交视图',type='orthographic',orthographic=frustum)]
    scene['nodes'].append(put(doc['nodes'],dict(name='正面俯视',camera=0,rotation=q,translation=eye)))
    doc['buffers']=[dict(byteLength=len(binary))]
    meta=aligned(json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode('utf-8'),b' ')
    glb=struct.pack('<4sII',b'glTF',2,len(meta)+len(binary)+28)
    glb+=struct.pack('<I4s',len(meta),b'JSON')+meta
    glb+=struct.pack('<I4s',len(binary),b'BIN\x00')+binary
    return glb
