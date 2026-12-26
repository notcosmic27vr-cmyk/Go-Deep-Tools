import pickle,json,os,math,numpy as np,cv2,shutil
R=pickle.load(open('/home/claude/w/blocks.pkl','rb'))
OUT='/home/claude/b/res'; shutil.rmtree(OUT,ignore_errors=True)
A=OUT+'/assets/yeepmod/'
for d in ['textures/block','models/block','blockstates','items']: os.makedirs(A+d)
os.makedirs(OUT+'/data/yeepmod/loot_table/blocks')
def arr(f): 
    im=cv2.imread('/home/claude/w/'+f,cv2.IMREAD_UNCHANGED); 
    if im.shape[2]==3: im=np.dstack([im,np.full(im.shape[:2],255,'u1')])
    im=im[...,[2,1,0,3]]; return im.reshape(-1,256,256,4).astype('f4')
OP,TR=arr('Atlas_Opaque.png'),arr('Atlas_TransparentClip.png')
srgb=lambda c: np.where(c<=.0031308,c*12.92,1.055*np.power(np.maximum(c,1e-9),1/2.4)-.055)
# name: (prefab, title, sound, strength, light)
B={
'lantern':('lightEmitting/lantern_1x1','Lantern','metal',1,15),
'torch':('lightEmitting/torch_1x1','Go Deep Torch','wood',.2,14),
'wall_torch':('lightEmitting/torch_wall_1x1','Go Deep Wall Torch','wood',.2,14),
'campfire':('campfire/campfirePit_2x2x2','Campfire Pit','stone',1.5,15),
'marshmallow_basket':('campfire/marshmallowBasket','Marshmallow Basket','wood',.6,0),
'skewer_basket':('campfire/skewerStickBasket','Skewer Basket','wood',.6,0),
'primitive_crafting_table':('craftingTable/craftingTable_tier0','Tier 0 Crafting Table','wood',1.5,0),
'crafting_table_tier2':('craftingTable/craftingTable_tier2','Tier 2 Crafting Table','metal',2.5,0),
'crafting_table_tier3':('craftingTable/craftingTable_tier3','Tier 3 Crafting Table','metal',3,0),
'crafting_table_tier4':('craftingTable/craftingTable_tier4','Tier 4 Crafting Table','metal',3.5,0),
'block_cutter_tier1':('blockCutters/blockCutter_tier1','Tier 1 Block Cutter','wood',2,0),
'block_cutter_tier2':('blockCutters/blockCutter_tier2','Tier 2 Block Cutter','metal',2.5,0),
'block_cutter_tier3':('blockCutters/blockCutter_tier3','Tier 3 Block Cutter','metal',3,0),
'furnace_tier3':('furnaces/furnace_tier3','Tier 3 Furnace','stone',3,13),
'mixing_table':('mixingTables/mixingTable_tier1','Mixing Table','wood',2,0),
'brain_infuser':('brainInfuser/brainInfuser','Brain Infuser','metal',3,7),
'atm':('ATM/ATM','ATM','metal',3,7),
'megashop':('megashop/megashop','Megashop','metal',3,10),
'clay_pot':('pots/pot_tier0_1x1_1','Tall Pot','pot',.3,0),
'clay_pot_slim':('pots/pot_tier0_1x1_2','Slim Pot','pot',.3,0),
'clay_pot_round':('pots/pot_tier0_1x1_3','Round Pot','pot',.3,0),
'red_pot':('pots/pot_tier0_1x1_red','Red Pot','pot',.3,0),
'supply_crate':('lootCrates/lootCrate_supply_tier0','Supply Crate','wood',1.5,0),
'large_supply_crate':('lootCrates/lootCrate_supply_tier1','Large Supply Crate','wood',2,0),
'weapon_crate':('lootCrates/lootCrate_weapon_tier0','Weapon Crate','metal',1.5,0),
'large_weapon_crate':('lootCrates/lootCrate_weapon_tier1','Large Weapon Crate','metal',2,0),
'tool_crate':('lootCrates/lootCrate_tool_tier0','Tool Crate','metal',1.5,0),
'large_tool_crate':('lootCrates/lootCrate_tool_tier1','Large Tool Crate','metal',2,0),
'colony_crate':('colony/wood_crate_closed','Colony Crate','wood',2,0),
'cardboard_box':('colony/cardboardBox_1x1x0.5_0','Small Cardboard Box','wood',.4,0),
'large_cardboard_box':('colony/cardboardBox_2x2x1_0','Large Cardboard Box','wood',.6,0),
'wheelbarrow':('colony/iron_wheelbarrow_1x2x1_0','Wheelbarrow','metal',1.5,0),
'wire_spool':('colony/iron_wireSpool_1x1_0','Wire Spool','metal',1,0),
'large_wire_spool':('colony/iron_wireSpool_2x2x2_0','Large Wire Spool','metal',2,0),
'sturdy_table':('colony/iron_sturdyTable_4x2x1','Sturdy Table','metal',2.5,0),
'zipline_anchor':('ziplineAnchors/ziplineAnchor_bronze','Zipline Anchor','metal',1.5,0),
'boomshroom':('natural/mushroom/natural_boomshroom','Boomshroom','vegetation',.4,8),
'cave_mushroom':('natural/mushroom/natural_mushroom_1x1_0','Cave Mushroom','vegetation',.2,0),
'round_shroom':('natural/mushroom/natural_mushCave_roundShroom_1x1_0','Round Shroom','vegetation',.3,6),
'pointy_shroom':('natural/mushroom/natural_mushCave_pointyShroom_1x1_0','Pointy Shroom','vegetation',.3,6),
'light_plant':('natural/lushCave/natural_lushCave_lightPlant_1x1_0','Light Plant','vegetation',.2,14),
'cave_fern':('natural/lushCave/natural_lushCave_fern_1x1_0','Cave Fern','vegetation',.1,0),
'cattail':('natural/lushCave/natural_lushCave_cattail_1x1x3_0','Cattail','vegetation',.1,0)}
for o in ['clay','coal','copper','iron','lead','sand','sulfur']:
    B[o+'_chunk']=('natural/ore/natural_ore_1x1_'+o,'Go Deep '+('Clay' if o=='clay' else 'Sand' if o=='sand' else o.title()+' Ore'),'dirt' if o in('clay','sand') else 'stone',1 if o in('clay','sand') else 3,0)
def comps(idx,n):
    p=list(range(n))
    def f(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for a,b,c in idx: p[f(a)]=f(b); p[f(b)]=f(c)
    g={}
    for i,t in enumerate(idx): g.setdefault(f(t[0]),[]).append(i)
    return list(g.values())
def build(name,pre,T=512):
    V=[];U=[];ch=[]   # tri verts, uv, charts
    ms=[m for m in R[pre] if m['on'] and 'LOD' not in m['name'].split('/')[-1]]
    allv=np.concatenate([m['v'] for m in ms]); lo,hi=allv.min(0),allv.max(0)
    ntri=0
    for m in ms:
        tr='Transparent' in m['mats'][0]; at=TR if tr else OP
        idx=np.concatenate(m['subs']).reshape(-1,3)
        if m['flip']: idx=idx[:,::-1]
        idx=idx[:,::-1]                       # mirror z -> flip winding
        c=(m['col']*255).round().astype(int)
        # weld by position+uv+colour so charts connect
        key=np.round(np.concatenate([m['v'],m['uv'],c],1),4); _,w=np.unique(key,axis=0,return_inverse=True); w=w.reshape(-1)
        for g in comps(w[idx].tolist(),w.max()+1):
            t=idx[g]; uv=m['uv'][t]; col=c[t[0][0]]; s=col[3]; flat=not tr and (s>=len(at) or at[s].std()<1)
            u0=uv.reshape(-1,2).min(0);u1=uv.reshape(-1,2).max(0)
            ch.append(dict(v=m['v'][t],uv=uv,u0=u0,sz=u1-u0,col=c[t],s=s,flat=flat,at=at,tr=tr))
            ntri+=len(t)
    # density: texels per uv unit, shrink until packed
    dens=256.
    while True:
        rects=[]
        for i,k in enumerate(ch):
            if k['flat']: w=h=1
            else:
                w,h=[max(1,min(T-6,math.ceil(z*dens))) for z in k['sz']]
            rects.append((h+4,w+4,i))
        rects.sort(reverse=True); x=y=sh=0; pos={}; ok=True
        # identical flat colours share a cell
        flat={}
        for h,w,i in rects:
            if ch[i]['flat']:
                fk=tuple(ch[i]['col'][0][0][:3])
                if fk in flat: pos[i]=flat[fk]; continue
            if x+w>T: x=0;y+=sh;sh=0
            if y+h>T: ok=False;break
            pos[i]=(x+2,y+2,w-4,h-4); x+=w; sh=max(sh,h)
            if ch[i]['flat']: flat[fk]=pos[i]
        if ok: break
        dens*=.92
    tex=np.zeros((T,T,4),'f4')
    for i,k in enumerate(ch):
        x,y,w,h=pos[i]; tint=srgb(k['col'].reshape(-1,4)[0][:3]/255.)*255
        if k['flat']: tex[y-2:y+h+2,x-2:x+w+2]=[*tint,255]; k['p']=np.full(k['uv'].shape,0.)+[(x+w/2)/T,(y+h/2)/T]; continue
        gx=(np.arange(-2,w+2)+.5)/w*k['sz'][0]+k['u0'][0]; gy=k['u0'][1]+k['sz'][1]*(1-(np.arange(-2,h+2)+.5)/h)
        X,Y=np.meshgrid(gx,gy); img=k['at'][min(k['s'],len(k['at'])-1)]
        mip=1/ (dens/256) ; 
        if mip>1.5: b=int(mip)|1; img=cv2.blur(cv2.copyMakeBorder(img,b,b,b,b,cv2.BORDER_WRAP),(b,b))[b:-b,b:-b]
        smp=cv2.remap(np.tile(img,(2,2,1)),((X%1)*256-.5).astype('f4'),(((1-Y)%1)*256-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        mean=max(img[...,:3].mean(),215.) if not k['tr'] else 255.
        rgb=np.clip(smp[...,:3]/mean*tint,0,255); al=np.where(smp[...,3:]>127,255,0) if k['tr'] else np.full(smp.shape[:2]+(1,),255.)
        tex[y-2:y+h+2,x-2:x+w+2]=np.concatenate([rgb,al],2)
        q=(k['uv']-k['u0'])/np.maximum(k['sz'],1e-9); q=np.stack([(x+q[...,0]*w)/T,(y+(1-q[...,1])*h)/T],-1); k['p']=q
    v=np.concatenate([k['v'] for k in ch]).reshape(-1,3); uv=np.concatenate([k['p'] for k in ch])
    # cells: 0.5 game units = 1 block
    size=(hi-lo)*2; n=[max(1,int(math.floor(s+.6 if a!=1 else s+.75))) for a,s in enumerate(size)]
    if name in('challenges_board',): n=[4,4,1]
    if 'natural' in pre: n[0]=n[2]=1
    if name in('torch','wall_torch','zipline_anchor','brain_infuser','skewer_basket'): n={'brain_infuser':[2,4,2],'zipline_anchor':[1,2,1],'skewer_basket':[1,2,1]}.get(name,[1,1,1])
    if name=='primitive_crafting_table': n=[2,1,1]
    cx,cz=(lo[0]+hi[0])/2,(lo[2]+hi[2])/2
    sc=2.
    if name=='challenges_board': pass
    if n[0]*n[2]==1: sc=min(2.,1.1/max(hi[0]-lo[0],hi[2]-lo[2]))   # plants fit their block
    o=np.stack([(v[:,0]-cx)*sc+n[0]/2,(v[:,1]-lo[1])*sc,-(v[:,2]-cz)*sc+n[2]/2],1)
    if name=='wall_torch': o[:,2]-=o[:,2].min(); o[:,1]+=.15
    return o.reshape(-1,3,3),uv,tex,n,ntri,dens
def disp(ext,ctr):
    s=max(ext.max(),1.); g=.62/ (s if s>1 else 1); 
    def t(sc,rot,extra=(0,0,0)):
        # centre the shape: undo offset after rotation
        rx,ry=[math.radians(a) for a in rot[:2]]; d=(ctr-.5)*16*sc
        x=d[0]*math.cos(ry)+d[2]*math.sin(ry); z=-d[0]*math.sin(ry)+d[2]*math.cos(ry); y=d[1]
        y2=y*math.cos(rx)-z*math.sin(rx); z2=y*math.sin(rx)+z*math.cos(rx)
        return {'rotation':rot,'translation':[round(float(-a+b),2) for a,b in zip((x,y2,z2),extra)],'scale':[round(sc,3)]*3}
    return {'gui':t(g,[30,225,0]),'ground':t(g*.45,[0,0,0],(0,2,0)),'fixed':t(g*.8,[0,0,0]),'thirdperson_righthand':t(g*.6,[75,45,0],(0,2.5,0)),'firstperson_righthand':t(g*.65,[0,45,0]),'firstperson_lefthand':t(g*.65,[0,225,0])}
reg=[];prev=[]
for name,(pre,title,snd,st,li) in B.items():
    t,uv,tex,n,ntri,dens=build(name,pre)
    rgba=np.clip(tex,0,255).astype('u1'); cv2.imwrite(A+f'textures/block/gd_{name}.png',rgba[...,[2,1,0,3]] if rgba[...,3].min()<255 and 'Transparent' in str([m['mats'] for m in R[pre]]) else np.where(rgba[...,3:]>0,rgba,[[[90,86,82,255]]]).astype('u1')[...,[2,1,0]])
    # cells anchored at part 0 = (0,0,0); object front faces +z like the existing blocks
    cell=np.clip(np.floor(t.mean(1)).astype(int),0,np.array(n)-1); keep=[]
    tx={'palette':f'yeepmod:block/gd_{name}','particle':f'yeepmod:block/gd_{name}'}
    q=lambda T,U:[[round(float(z),4) for a,b in zip(x,y) for z in (*a,*b)] for x,y in zip(T,U)]
    parts=sorted({tuple(c) for c in cell}|{(0,0,0)},key=lambda c:(c!=(0,0,0),c))
    # keep every bottom cell so nothing can be placed inside
    spec=[]
    for i,c in enumerate(parts):
        s=(cell==c).all(1); P=t[s]-np.array(c)
        json.dump({'fabric:type':'yeepmod:mesh','textures':tx,'triangles':q(P,uv[s])},open(A+f'models/block/{name}_{i}.json','w'),separators=(',',':'))
        # collision: 2x2 columns clipped to the cell
        W=t.reshape(-1,3); bx=[]
        if len(P):
            a=np.clip(P.reshape(-1,3).min(0),0,1);b=np.clip(P.reshape(-1,3).max(0),0,1)
            a16=np.floor(a*16).astype(int);b16=np.ceil(b*16).astype(int)
            for k in range(3):
                if b16[k]-a16[k]<2: a16[k]=max(0,min(14,a16[k]-1)); b16[k]=a16[k]+2
            bx=[','.join(map(str,[*a16,*b16]))]
        spec.append(','.join(map(str,c))+':'+' '.join(bx))
    ext=t.reshape(-1,3).max(0)-t.reshape(-1,3).min(0); ctr=(t.reshape(-1,3).max(0)+t.reshape(-1,3).min(0))/2
    json.dump({'fabric:type':'yeepmod:mesh','textures':tx,'triangles':q(t,uv),'display':disp(ext,ctr)},open(A+f'models/block/{name}_item.json','w'),separators=(',',':'))
    json.dump({'model':{'type':'minecraft:model','model':f'yeepmod:block/{name}_item'}},open(A+f'items/{name}.json','w'))
    N=8 if len(parts)<=8 else 128
    prop='part'
    vs={}
    for f,y in [('south',0),('west',90),('north',180),('east',270)]:
        for i in range(N):
            m={'model':f'yeepmod:block/{name}_{i if i<len(parts) else 0}'}; 
            if y: m['y']=y
            vs[f'facing={f},part={i}']=m
    json.dump({'variants':vs},open(A+f'blockstates/{name}.json','w'),separators=(',',':'))
    json.dump({"type":"minecraft:block","pools":[{"rolls":1.0,"condition":{"type":"minecraft:match_block","blocks":f"yeepmod:{name}","state":{"part":"0"}},"entries":[{"type":"minecraft:item","name":f"yeepmod:{name}"}]}]},open(OUT+f'/data/yeepmod/loot_table/blocks/{name}.json','w'))
    reg.append((name,title,snd,st,li,';'.join(spec),len(parts))); prev.append((name,t,uv,rgba,n,ntri))
    print(name,n,'parts',len(parts),'tris',ntri,'dens',round(dens),'ext',ext.round(2))
json.dump(reg,open('reg.json','w')); pickle.dump(prev,open('prev.pkl','wb'))
