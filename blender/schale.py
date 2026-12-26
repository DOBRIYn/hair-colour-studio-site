# Farbschale, Pinsel und Folie von schräg oben. Blender -b -P schale.py -- OUT W H SAMPLES
import bpy, math, sys, random
from mathutils import Vector, noise
OUT,W,H,S=sys.argv[sys.argv.index('--')+1:][:4]; W,H,S=int(W),int(H),int(S); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c,r=.5,m=0,coat=0,sss=0,bump=None):
    k=bpy.data.materials.new(n); k.use_nodes=True; t=k.node_tree; b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.4,.2,.1)
    if bump:
        no=t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=bump[0]; bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump[1]; bu.inputs['Distance'].default_value=.1; t.links.new(no.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
    return k
def mesh(n,v,f,m,sub=0,smooth=True):
    d=bpy.data.meshes.new(n); d.from_pydata(v,[],f); o=bpy.data.objects.new(n,d); sc.collection.objects.link(o); d.materials.append(m)
    if smooth: d.shade_smooth()
    if sub: q=o.modifiers.new('s','SUBSURF'); q.levels=sub; q.render_levels=sub
    return o
def dreh(n,prof,m,seg=128):
    v=[];f=[]
    for r,z in prof:
        for i in range(seg): a=2*math.pi*i/seg; v.append((r*math.cos(a),r*math.sin(a),z))
    for k in range(len(prof)-1):
        for i in range(seg): j=(i+1)%seg; f.append((k*seg+i,k*seg+j,(k+1)*seg+j,(k+1)*seg+i))
    return mesh(n,v,f,m)
tisch=mat('tisch',(.47,.60,.55),.34,bump=(3,.05)); gruen=mat('gruen',(.012,.045,.036),.32); creme=mat('farbe',(.62,.27,.13),.28,coat=.5,sss=.25); holz=mat('stiel',(.03,.012,.009),.3,coat=.4); borst=mat('borste',(.05,.03,.025),.6); folie=mat('folie',(.82,.85,.84),.23,1,bump=(5,.35)); weiss=mat('tuch',(.80,.86,.83),.95,bump=(26,.8))
bpy.ops.mesh.primitive_plane_add(size=200); bpy.context.object.data.materials.append(tisch)
# Schale
pr=[(0,.25),(3.4,.25),(4.4,.5),(5.6,1.9),(6.25,3.7),(6.4,4.15),(6.62,4.2),(6.7,4.05),(6.5,3.6),(5.85,1.75),(4.7,.2),(4.2,0),(0,0)]
def glatt(p,n=6):
    o=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
        for k in range(n):
            t=k/n; o.append(tuple(max(0,.5*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c[j]+d[j])*t**3)) for j in (0,1)))
    return o+[p[-1]]
dreh('schale',glatt(pr),gruen)
# Creme mit Pinselspuren
v=[];f=[];nr,na=70,180
for i in range(nr+1):
    r=5.75*i/nr
    for j in range(na):
        a=2*math.pi*j/na; x,y=r*math.cos(a),r*math.sin(a); sp=math.sin(r*3.1-a*2+1.4*noise.noise(Vector((x*.4,y*.4,0)))); z=2.02+.20*sp*math.exp(-((r-2.7)/2.4)**2)+.16*noise.noise(Vector((x*.8,y*.8,3)))+.10*max(0,r-4.9)**1.2
        v.append((x,y,z))
for i in range(nr):
    for j in range(na): k=(j+1)%na; f.append((i*na+j,i*na+k,(i+1)*na+k,(i+1)*na+j))
mesh('creme',v,f,creme)
# Pinsel: Stiel liegt über dem Rand
def rohr(n,pts,rad,m,flach=1,seg=20):
    v=[];f=[]
    for i,(p,r) in enumerate(zip(pts,rad)):
        d=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized(); s=d.cross(Vector((0,0,1))).normalized(); u=s.cross(d)
        for k in range(seg): a=2*math.pi*k/seg; q=Vector(p)+s*math.cos(a)*r+u*math.sin(a)*r*(flach[i] if isinstance(flach,list) else flach); v.append(tuple(q))
    for i in range(len(pts)-1):
        for k in range(seg): j=(k+1)%seg; f.append((i*seg+k,i*seg+j,(i+1)*seg+j,(i+1)*seg+k))
    f.append(tuple(range(seg))); f.append(tuple(range((len(pts)-1)*seg,len(pts)*seg))); return mesh(n,v,f,m,1)
a0=Vector((-.6,-.5,2.25)); a1=Vector((13.6,6.4,6.6)); dr=(a1-a0); P=lambda t:tuple(a0+dr*t)
rohr('stiel',[P(t) for t in (.24,.28,.36,.5,.7,.9,.98,1)],[1.05,.95,.48,.40,.46,.40,.22,.1],holz,[.36,.4,.7,.8,.8,.8,.9,1])
for i in range(1500):
    if i==0: cu=bpy.data.curves.new('b','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.022; o=bpy.data.objects.new('b',cu); sc.collection.objects.link(o); cu.materials.append(borst); s_=dr.normalized().cross(Vector((0,0,1))).normalized(); u_=s_.cross(dr.normalized())
    q=random.uniform(-1,1); h=random.uniform(-.3,.3); A=a0+dr*.25+s_*q*.98+u_*h; B=a0+dr*random.uniform(.015,.05)+s_*q*1.12+u_*h*.6+Vector((0,0,-.12)); sp=cu.splines.new('POLY'); sp.points.add(2)
    for k,pt in enumerate((A,(A+B)/2+u_*.05,B)): sp.points[k].co=(*pt,1)
# Farbe am Pinsel
v=[];f=[]
for i in range(26):
    for j in range(30):
        t=.01+.115*i/25+.02*noise.noise(Vector((j*.3,0,1))); q=-1.12+2.24*j/29; p=a0+dr*t+s_*q+u_*(.36+.10*noise.noise(Vector((i*.25,j*.6,0)))-.25*(abs(q)/1.12)**6-.25*(i/25)**4); v.append(tuple(p))
for i in range(25):
    for j in range(29): f.append((i*30+j,i*30+j+1,(i+1)*30+j+1,(i+1)*30+j))
k=mesh('dran',v,f,creme); q=k.modifiers.new('d','SOLIDIFY'); q.thickness=.34
# Folienstreifen, unten rund
def fol(x,y,rot,l,wd,z0,ph):
    v=[];f=[];n,m=60,26
    for i in range(n+1):
        t=i/n; w=wd*(1 if t<.86 else math.sqrt(max(0,1-((t-.86)/.14)**2)*.98+.02))
        for j in range(m+1):
            s=(j/m*2-1)*w/2; z=z0+.10*math.sin(t*9+ph)*math.sin(s*1.4+ph)+.07*noise.noise(Vector((s*2,t*22,ph)))+.55*max(0,t-.78)**1.2*4*.5
            a=t*l-l/2; v.append((x+a*math.cos(rot)-s*math.sin(rot),y+a*math.sin(rot)+s*math.cos(rot),z+.12))
    for i in range(n):
        for j in range(m): f.append((i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j))
    mesh('folie',v,f,folie)
fol(-13.2,1.5,math.radians(-98),17,4.2,.05,.3); fol(-10.4,-2.4,math.radians(-84),16,4.2,.35,1.9)
# gefaltetes Handtuch
for i in range(3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(12.6+i*.12,-6.2,.55+i*.95)); o=bpy.context.object; o.scale=(11-i*.15,7.4-i*.1,.98); o.rotation_euler=(0,0,math.radians(-14+i)); q=o.modifiers.new('b','BEVEL'); q.width=.44; q.segments=6; o.data.materials.append(weiss); bpy.ops.object.shade_smooth()
def area(loc,size,e,col):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
area((-22,16,30),16,16000,(1,.975,.94)); area((26,-8,22),20,3600,(.9,.96,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.74,.84,.80,1); b.inputs[1].default_value=.42
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; o.location=(1,-25,31); o.rotation_euler=(Vector((.4,-.6,1))-o.location).to_track_quat('-Z','Y').to_euler(); c.lens=46; c.dof.use_dof=True; c.dof.focus_distance=(o.location-Vector((0,-1,2))).length; c.dof.aperture_fstop=.9
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
for d in pr.devices: d.use=True
sc.cycles.device='GPU'; sc.cycles.samples=S; sc.cycles.use_denoising=True; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except TypeError: pass
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True); print('done schale')
