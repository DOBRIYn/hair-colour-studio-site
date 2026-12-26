# Проба волос: голова сзади-сверху, пробор, пряди. Запуск: Blender -b -P hair.py -- OUT N SAMPLES W H PASSES
import bpy, numpy as np, sys, math, time
a=sys.argv[sys.argv.index('--')+1:]
OUT,N,SAMP,W,H,PASSES=a[0],int(a[1]),int(a[2]),int(a[3]),int(a[4]),a[5].split(',')
t0=time.time(); rng=np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
# единица = 1 см. Череп: эллипсоид
R=np.array([7.6,9.4,9.0])
K=56            # точек на прядь
L=46.0          # длина, см
# корни: направление от центра, вся верхняя и задняя часть
def roots(n):
    out=[]
    while sum(len(o) for o in out)<n:
        v=rng.normal(size=(n*2,3)); v/=np.linalg.norm(v,axis=1)[:,None]
        ok=(v[:,2]>-0.50)&(v[:,1]<0.62+0.5*np.clip(-v[:,2],0,1))   # y+ = лицо
        ok&=~((v[:,2]<0.10)&(v[:,1]>0.42))
        out.append(v[ok])
    return np.concatenate(out)[:n]
def grow(v,seed,offs):
    n=len(v); P=np.zeros((n,K,3)); p=v*R; ds=L/(K-1)
    side=np.where(v[:,0]+0.016*np.sin(v[:,1]*7)+rng.normal(0,0.006,n)>=0,1.0,-1.0)
    # толщина слоя: корни выше лежат сверху
    top=np.clip((v[:,2]-0.30)/0.45,0,1)*np.clip((v[:,1]+0.75)/0.55,0,1); fan=v[:,0]*0.55
    lay=0.25+1.0*np.clip((v[:,2]+0.35)/1.35,0,1)**1.3*(1-0.55*top*np.exp(-(v[:,0]/0.30)**2))+0.55*np.exp(-np.abs(v[:,0])/0.22)*np.clip(v[:,2],0,1)+offs
    P[:,0]=p; d=v.copy()
    d=0.22*v+np.stack([side*0.9*top+fan*(1-top),-0.25-0.35*(1-top),0.05*top-0.45*(1-top)],1); d/=np.linalg.norm(d,axis=1)[:,None]
    for k in range(1,K):
        q=p/R; nr=np.linalg.norm(q,axis=1)[:,None]; nrm=q/R; nrm/=np.linalg.norm(nrm,axis=1)[:,None]
        g=np.tile(np.array([0,-0.10,-1.0]),(n,1)); g[:,0]+=(side*0.60*np.clip(q[:,2],0,1)*top)-0.05*p[:,0]/7.6*np.clip(-q[:,2]-0.2,0,1.2)*np.clip(2.2+q[:,2]*0.5,0,1)
        near=np.clip(1.6-nr,0,1)
        g=g-near*np.minimum(np.sum(g*nrm,1),0)[:,None]*nrm*0.96
        g/=np.linalg.norm(g,axis=1)[:,None]+1e-6
        d=d*0.70+g*0.30; d/=np.linalg.norm(d,axis=1)[:,None]
        p=p+d*ds
        # не проваливаться в голову, держать слой
        s=k*ds; want=1+(lay*np.clip(s/5.5,0,1))/8.5
        q=p/R; nr=np.linalg.norm(q,axis=1)
        push=(nr<want)
        f=np.where(push,want/np.maximum(nr,1e-6),1.0)
        sw=0.55*np.clip((p[:,2]-0.5)/5.5,0,1); f=np.where(~push,1+(want/np.maximum(nr,1e-6)-1)*sw,f); f=1+(f-1)*np.clip((p[:,2]+12)/9,0,1); p=p*f[:,None]
        ry=1.2-p[:,1]; back=(p[:,2]<-7)&(p[:,1]>-6.6-0.10*np.clip(-7-p[:,2],0,30)-lay*0.9)&(np.abs(p[:,0])<9.5)
        p[:,1]=np.where(back,p[:,1]*0.72+(-6.6-0.10*np.clip(-7-p[:,2],0,30)-lay*0.9)*0.28,p[:,1])
        P[:,k]=p
    return P
# направляющие локоны и обычные волосы вокруг них
NC=900
gv=roots(NC); gP=grow(gv,1,rng.uniform(0,0.35,NC))
s=np.linspace(0,1,K)
ph=np.stack([2.6*np.sin(gv[:,0]*3.1+gv[:,2]*1.7),2.2*np.cos(gv[:,0]*2.3),gv[:,0]],1)+rng.normal(0,0.55,(NC,3)); fr=1.55+0.35*np.sin(gv[:,:1]*2.1)+rng.uniform(-0.12,0.12,(NC,1))
amp=(np.clip(s*2.0-0.22,0,1)**1.3)[None,:]
wx=amp*2.1*np.sin(fr*6.28*s[None,:]+ph[:,:1]); wy=amp*1.7*np.sin(fr*6.28*s[None,:]+ph[:,1:2]+1.3)
gP[:,:,0]+=wx; gP[:,:,1]+=wy
v=roots(N); P=grow(v,2,rng.uniform(0,0.30,N))
# ближайший локон на той же стороне пробора
from mathutils import kdtree
kd=kdtree.KDTree(NC)
for i in range(NC): kd.insert((gv[i,0]+(0.6 if gv[i,0]>0 else -0.6),gv[i,1],gv[i,2]),i)
kd.balance()
idx=np.array([kd.find((x+(0.6 if x>0 else -0.6),y,z))[1] for x,y,z in v])
cl=(0.12+0.72*np.clip((s-0.10)/0.75,0,1)**1.1)[None,:,None]*rng.uniform(0.65,1.0,(N,1,1))
rad=rng.normal(size=(N,1,3))*np.array([0.62,0.5,0.0])*(1-0.45*s[None,:,None])
P=P*(1-cl)+(gP[idx]+rad)*cl
P[:,:,0]+=(np.clip(s-0.05,0,1)[None,:]*rng.normal(0,0.16,(N,1)))
# выбившиеся волоски
fly=rng.random(N)<0.020
P[fly]+=(s[None,:,None]**1.2)*rng.normal(size=(fly.sum(),1,3))*np.array([1.5,1.1,0.5])
# Silhouette: zum Nacken hin schmaler, auf dem Umhang wieder breiter
Zp=[-70,-34,-26,-19,-14,-8,-2,30]; _z=np.linspace(-90,-10,801); _g=np.exp(-np.linspace(-3,3,61)**2/2); _g/=_g.sum(); _sm=lambda v:np.convolve(np.pad(v,30,'edge'),_g,'valid')
_wx=_sm(np.interp(_z,[-90,-40,-27,-21.5,-18,-15,-12.5],[37,27,22.4,19.4,14.6,9.6,7.2])); _wy=_sm(np.interp(_z,[-90,-40,-26,-21,-18,-15,-12.5],[24,15,11.4,10,8.8,7.4,6.6])); WX=lambda z:np.interp(z,_z,_wx); WY=lambda z:np.interp(z,_z,_wy)
z=P[:,:,2]; P[:,:,0]*=np.interp(z,Zp,[1.06,1.02,.98,.90,.84,.89,1,1])
yc=1.5-WY(z)*np.sqrt(np.clip(1-(np.abs(P[:,:,0])/WX(z))**2.4,.02,1))-.5-rng.uniform(0,1.5,(N,1)); w_=np.clip((-z-12.5)/5,0,1); P[:,:,1]=P[:,:,1]*(1-w_)+np.minimum(P[:,:,1],yc)*w_
print('geom',time.time()-t0)
cu=bpy.data.hair_curves.new('Hair'); cu.add_curves([K]*N)
cu.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel())
ra=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT')
r=np.tile(0.0085*(1-0.55*s**3),(N,1))*rng.uniform(0.8,1.2,(N,1)); ra.data.foreach_set('value',r.astype(np.float32).ravel())
seg=np.linalg.norm(np.diff(P,axis=1),axis=2); dist=np.concatenate([np.zeros((N,1)),np.cumsum(seg,1)],1)
at=cu.attributes.new('dist','FLOAT','POINT'); at.data.foreach_set('value',dist.astype(np.float32).ravel())
rn=cu.attributes.new('rnd','FLOAT','CURVE'); rn.data.foreach_set('value',rng.random(N).astype(np.float32))
# случайность по локону: для балаяжа
lk=rng.random(NC); lo=cu.attributes.new('lock','FLOAT','CURVE'); lo.data.foreach_set('value',lk[idx].astype(np.float32))
ob=bpy.data.objects.new('Hair',cu); sc.collection.objects.link(ob)
# череп
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32); hd=bpy.context.object; hd.scale=R*0.995; bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=5.2,depth=16,location=(0,1.2,-13)); nk=bpy.context.object
def ring(name,zs,wx,wy,falt,col,rough,n=360):
    vs=[];fs=[]
    for z_ in zs:
        for i in range(n):
            t=2*math.pi*i/n; c_,s_=math.cos(t),math.sin(t); e=2/2.4; g_=max(0,min(1,(-z_-22)/26)); f_=1+falt*g_*g_*(3-2*g_)*(.7*math.sin(t*11+math.sin(t*3)*1.6)+.3*math.sin(t*19+1))
            vs.append((wx(z_)*math.copysign(abs(c_)**e,c_)*f_,1.5+wy(z_)*math.copysign(abs(s_)**e,s_)*f_,z_))
    for k_ in range(len(zs)-1):
        for i in range(n): j=(i+1)%n; fs.append((k_*n+i,k_*n+j,(k_+1)*n+j,(k_+1)*n+i))
    m=bpy.data.meshes.new(name); m.from_pydata(vs,[],fs); o=bpy.data.objects.new(name,m); sc.collection.objects.link(o); m.shade_smooth()
    k=bpy.data.materials.new(name); k.use_nodes=True; b=next(q for q in k.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value=.25
    no=k.node_tree.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.16; no.inputs['Detail'].default_value=3; bu=k.node_tree.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.30; bu.inputs['Distance'].default_value=1.4; mp=k.node_tree.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.22); tc=k.node_tree.nodes.new('ShaderNodeTexCoord'); k.node_tree.links.new(tc.outputs['Object'],mp.inputs['Vector']); k.node_tree.links.new(mp.outputs[0],no.inputs['Vector']); k.node_tree.links.new(no.outputs[0],bu.inputs['Height']); k.node_tree.links.new(bu.outputs[0],b.inputs['Normal']); m.materials.append(k); return o
umh=ring('umhang',[-12.5-i*.8 for i in range(78)],lambda q:float(WX(q)),lambda q:float(WY(q)),.055,(.030,.075,.062),.7)
tuch=ring('tuch',[-10.2,-10.6,-11.4,-12.4,-13.4,-14.4,-15],lambda q:float(np.interp(q,[-15,-13.4,-11.4,-10.2],[9.6,8.9,7.7,6.6])),lambda q:float(np.interp(q,[-15,-13.4,-11.4,-10.2],[7.9,7.4,6.9,6.1])),0,(.80,.85,.82),.9)
def mat_skin():
    m=bpy.data.materials.new('skin'); m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(0.42,0.24,0.17,1); b.inputs['Roughness'].default_value=0.6; return m
sk=mat_skin(); hd.data.materials.append(sk); nk.data.materials.append(sk)
def hairmat(kind):
    m=bpy.data.materials.new(kind); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial')
    def attr(n):
        x=nt.nodes.new('ShaderNodeAttribute'); x.attribute_name=n; return x.outputs['Fac']
    if kind=='map':
        e=nt.nodes.new('ShaderNodeEmission'); c=nt.nodes.new('ShaderNodeCombineColor'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='DIVIDE'; mu.inputs[1].default_value=L
        nt.links.new(attr('dist'),mu.inputs[0]); nt.links.new(mu.outputs[0],c.inputs[0]); nt.links.new(attr('rnd'),c.inputs[1]); nt.links.new(attr('lock'),c.inputs[2])
        nt.links.new(c.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0]); return m
    h=nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    par=[p.identifier for p in h.bl_rna.properties['parametrization'].enum_items]; h.parametrization='COLOR' if 'COLOR' in par else par[0]
    col={'k3':(.026,.015,.011),'k5':(.100,.050,.029),'k7':(.365,.185,.075),'k10':(.74,.52,.27)}[kind]
    hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=(*col,1)
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=0.72; mr.inputs['To Max'].default_value=1.30
    nt.links.new(attr('rnd'),mr.inputs['Value']); nt.links.new(mr.outputs[0],hs.inputs['Value'])
    nt.links.new(hs.outputs[0],h.inputs['Color'])
    h.inputs['Roughness'].default_value=0.32
    h.inputs['Radial Roughness'].default_value=0.42
    for n in ('Coat','Coat Weight'):
        if n in h.inputs and kind!='k3': h.inputs[n].default_value=0.12
    if 'Random Roughness' in h.inputs: h.inputs['Random Roughness'].default_value=0.2
    nt.links.new(h.outputs[0],o.inputs[0]); return m
# свет: большой софтбокс сверху-слева, контровой, заполнение
def area(loc,size,e,col,tgt=(0,0,-4)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; l.color=col; ob=bpy.data.objects.new('a',l); ob.location=loc
    from mathutils import Vector
    ob.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(ob)
area((-34,-46,46),26,62000,(1,0.965,0.92)); area((44,-22,30),22,26000,(0.90,0.96,1)); area((8,40,56),24,9000,(1,1,1)); area((0,-80,-6),60,16000,(0.95,1,0.98))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(0.72,0.80,0.77,1); bg.inputs[1].default_value=0.35
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
from mathutils import Vector
co.location=(0,-60,44); co.rotation_euler=(Vector((0,-3.5,-14))-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=54; cam.sensor_width=36; cam.sensor_fit='HORIZONTAL'
sc.render.engine='CYCLES'
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
for d in pr.devices: d.use=True
sc.cycles.device='GPU'; sc.cycles.samples=SAMP; sc.cycles.use_denoising=True; sc.cycles.denoising_prefilter='ACCURATE'
sc.cycles.max_bounces=10; sc.cycles.transparent_max_bounces=12
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
# k3 k5 k7 k10: nur Haar in vier echten Tönen, Figur ist ausgestanzt. karte: Abstand, Zufall, Locke. schatten: Figur mit Haarschatten. leer: Figur allein
for k in PASSES:
    nur=k not in('leer','schatten'); ob.hide_render=k=='leer'; ob.visible_camera=k!='schatten'
    for o_ in (hd,nk,umh,tuch): o_.is_holdout=nur
    if nur: cu.materials.clear(); cu.materials.append(hairmat('map' if k=='karte' else k))
    elif not cu.materials: cu.materials.append(hairmat('k5'))
    if k=='karte': sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.cycles.use_denoising=False; sc.cycles.samples=64; sc.render.image_settings.color_depth='16'
    else:
        sc.view_settings.view_transform='AgX'; sc.cycles.use_denoising=True; sc.cycles.samples=SAMP; sc.render.image_settings.color_depth='8'
        try: sc.view_settings.look='AgX - Medium High Contrast'
        except TypeError: pass
    sc.render.filepath=f'{OUT}/{k}.png'; bpy.ops.render.render(write_still=True); print('done',k,round(time.time()-t0,1))
