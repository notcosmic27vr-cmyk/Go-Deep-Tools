import json,os,shutil,tarfile,glob,re,zipfile
J='/home/claude/b/jar'; shutil.rmtree(J,ignore_errors=True); shutil.copytree('/home/claude/ym',J); shutil.copytree('res',J,dirs_exist_ok=True)
for c in glob.glob('cls/lukas/yeepmod/G*Deep*.class')+['cls/lukas/yeepmod/FlameBlock.class']+glob.glob('cls/lukas/yeepmod/GoDeep*'): shutil.copy(c,J+'/lukas/yeepmod/')
# older blocks: send their sound lookups to the Go Deep set
p=J+'/lukas/yeepmod/YeepMod.class'; b=open(p,'rb').read()
a=b'net/minecraft/world/level/block/SoundType'; o=b'\x01'+len(a).to_bytes(2,'big')+a; n=b'lukas/yeepmod/GoDeepSounds'
assert b.count(o)==1; open(p,'wb').write(b.replace(o,b'\x01'+len(n).to_bytes(2,'big')+n))
reg=json.load(open('reg.json')); L=json.load(open(J+'/assets/yeepmod/lang/en_us.json'))
plant={'boomshroom','cave_mushroom','round_shroom','pointy_shroom','light_plant','cave_fern','cattail'}
kind={'torch':'torch,0.5,0.92,0.5','wall_torch':'torch,0.5,1.02,0.26','campfire':'fire,1,0.75,1'}
with open(J+'/godeep_blocks.txt','w') as f:
    for name,title,snd,st,li,spec,parts in reg:
        f.write('|'.join([name,snd,str(st),str(li),kind.get(name,'plant' if name in plant else 'shape'),str(parts),spec])+'\n')
        L['block.yeepmod.'+name]=L['item.yeepmod.'+name]=title
json.dump(L,open(J+'/assets/yeepmod/lang/en_us.json','w'),indent=0)
S=J+'/assets/yeepmod/sounds/'; os.makedirs(S); tarfile.open('/mnt/user-data/uploads/Go Deep/Minecraft mod/work/sounds.tar').extractall(S,filter='data')
ev={}
for f in sorted(os.listdir(S)):
    n=re.sub(r'\d+\.ogg$','',f)
    if n in('ignite','chest_open','chest_close','warp'): os.remove(S+f); continue
    ev.setdefault(n,{'sounds':[]})['sounds'].append('yeepmod:'+f[:-4])
json.dump(ev,open(J+'/assets/yeepmod/sounds.json','w'),indent=1)
# ---- recipes
D=J+'/data/yeepmod/recipe/'; os.makedirs(D); cnt=0
ids=set(f[:-5] for f in os.listdir(J+'/assets/yeepmod/items'))
def w(n,r):
    global cnt; assert r['result']['id'].split(':')[1] in ids,r; json.dump(r,open(D+n+'.json','w')); cnt+=1
X={'P':'#minecraft:planks','L':'#minecraft:logs','S':'minecraft:stick','C':'#minecraft:stone_crafting_materials','B':'minecraft:bricks','I':'minecraft:iron_ingot','U':'minecraft:copper_ingot','R':'minecraft:redstone','G':'minecraft:glass','T':'minecraft:torch','c':'minecraft:clay_ball','p':'minecraft:paper','s':'minecraft:string','g':'minecraft:gold_ingot','l':'minecraft:lapis_lazuli','E':'minecraft:ender_pearl','W':'minecraft:wheat_seeds','D':'minecraft:dirt','X':'minecraft:gunpowder','F':'minecraft:furnace','K':'minecraft:chest','r':'minecraft:red_dye','m':'minecraft:red_mushroom','n':'minecraft:brown_mushroom','q':'minecraft:glowstone_dust','A':'minecraft:sandstone','b':'minecraft:barrel','w':'minecraft:water_bucket','y':'minecraft:yellow_dye','v':'minecraft:green_dye','H':'minecraft:short_grass','u':'minecraft:sugar','k':'minecraft:cobblestone','t':'#minecraft:coals','M':'minecraft:smooth_stone','N':'minecraft:crafting_table','o':'minecraft:book','x':'minecraft:poppy','1':'yeepmod:primitive_crafting_table','2':'yeepmod:stone_crafting_table','3':'yeepmod:crafting_table_tier2','4':'yeepmod:crafting_table_tier3','5':'yeepmod:block_cutter_tier1','6':'yeepmod:block_cutter_tier2','7':'yeepmod:sandstone_furnace','8':'yeepmod:dark_furnace','9':'yeepmod:supply_crate','0':'yeepmod:smart_storage'}
def sh(n,pat,c=1):
    P=pat.split('/'); w(n,{'type':'minecraft:crafting_shaped','key':{k:X[k] for k in sorted(set(''.join(P))-{' '})},'pattern':P,'result':{'count':c,'id':'yeepmod:'+n}})
def sl(n,ing,c=1,fn=None): w(fn or n,{'type':'minecraft:crafting_shapeless','ingredients':[X.get(i,i) for i in ing],'result':{'count':c,'id':'yeepmod:'+n}})
def cut(n,i,c=1): w(n+'_cutting' ,{'type':'minecraft:stonecutting','ingredient':i,'result':{'count':c,'id':'yeepmod:'+n}})
for n,p,*c in [('lantern',' I /GTG/ I '),('torch','t/S/S',4),('campfire','kSk/StS/kkk'),('skewer_basket','SSS/PSP/ P '),
 ('primitive_crafting_table','LL/SS'),('stone_crafting_table','kkk/k1k/P P'),('crafting_table_tier2','UUU/P2P/P P'),('crafting_table_tier3','III/B3B/B B'),('crafting_table_tier4','IgI/I4I/I I'),
 ('block_cutter_tier1',' k /PPP/L L'),('block_cutter_tier2',' U /P5P/P P'),('block_cutter_tier3',' I /U6U/B B'),
 ('sandstone_furnace','AAA/AFA/AAA'),('dark_furnace','kkk/k7k/BBB'),('furnace_tier3','BIB/B8B/MMM'),
 ('mixing_table','cGo/MMM/B B'),('brain_infuser','lGr/rRr/lIl'),('atm','rrr/IGI/IRI'),('megashop','rgr/GGG/IRI'),
 ('clay_pot','c c/c c/ccc'),('clay_pot_slim','c c/ c /ccc'),('clay_pot_round',' c /c c/ccc'),
 ('supply_crate','kSk/SKS/kSk'),('weapon_crate','vIv/IKI'),('tool_crate','yIy/IKI'),('large_supply_crate','99'),
 ('colony_crate','PLP/LKL/PLP'),('cardboard_box','ppp/p p/ppp'),('wheelbarrow','I I/III/S S'),('wire_spool','PsP/sSs/PsP'),('sturdy_table','PPP/I I'),
 ('zipline_anchor',' s / U / k '),('boomshroom','mXm/ X / S '),('light_plant',' q /HqH/ H '),
 ('achievements_board','PgP/ppp/P P'),('research_tree','ooo/PNP/ S '),('smart_storage','III/bKb/IRI'),('smart_storage_input','IKI/ R '),('smart_storage_output',' R /IKI'),
 ('warp_beacon',' E /rIr/gIg'),('water_cooler','G/w/I'),('basic_bomb',' s /IXI/ I '),('garden_gnome',' r /ccc/ l '),('wooden_chest','LPL/PKP/LPL'),('copper_chest','UUU/UKU/UUU'),('ration_box','PPP/uKu/PPP'),
 ('wood_post_1x1','L/L',4),('go_deep_character','lll/lcl/l l'),('go_deep_character_posed','l l/lcl/lll')]: sh(n,p,*c)
sl('marshmallow_basket','uuuk'); sl('wall_torch',['yeepmod:torch']); sl('torch',['yeepmod:wall_torch'],1,'torch_from_wall_torch'); sl('red_pot',['yeepmod:clay_pot_round','r'])
sl('cave_mushroom','mv'); sl('round_shroom','nq'); sl('pointy_shroom','mq'); sl('cave_fern','HH'); sl('cattail','HS')
sl('yeep_soil','DDDD',4); sl('wheat_seeds','W'); sl('glass','GGGG',4)
sl('large_weapon_crate',['yeepmod:weapon_crate']*2); sl('large_tool_crate',['yeepmod:tool_crate']*2); sl('large_wooden_chest',['yeepmod:wooden_chest']*2); sl('large_cardboard_box',['yeepmod:cardboard_box']*4); sl('large_wire_spool',['yeepmod:wire_spool']*4)
for o,i in [('clay','minecraft:clay_ball'),('coal','minecraft:coal'),('copper','minecraft:raw_copper'),('iron','minecraft:raw_iron'),('lead','minecraft:lapis_lazuli'),('sand','minecraft:sand'),('sulfur','minecraft:yellow_dye')]: sl(o+'_chunk',['minecraft:cobblestone',i])
for s in ['1x2','1x4','1x8','corner','cross','end']: cut('wood_post_'+s,'yeepmod:wood_post_1x1')
for n in sorted(ids):
    if n.startswith('plankpile_') or n.startswith('palettepile'): cut(n,'#minecraft:planks')
dye={'red':'r','maroon':'red brown','coral':'pink orange','orange':'orange','gold':'yellow orange','rust':'orange brown','clay':'brown white','peach':'orange white','taupe':'brown light_gray','warm_grey':'gray white brown','dark_brown':'brown black','espresso':'brown black black','brick_red':'red gray','sand':'yellow white','lemon_lime':'lime yellow','lime':'lime','green':'green','pine':'green gray','sea_green':'green cyan','mint':'lime white','turquoise':'cyan lime','forest':'green black','moss':'green brown','teal':'cyan','sky_blue':'light_blue','periwinkle':'light_blue purple','slate':'gray light_blue','blue':'blue','purple':'purple','rose':'red pink','pink':'pink','violet':'purple blue','lavender':'purple white','dark_slate':'gray blue','silver':'light_gray','white':'white','black':'black','grey':'gray'}
dye['red']='red'; seen=set()
cols=[n[:-len('_wooden_block')] for n in ids if n.endswith('_wooden_block')]
for c in cols:
    ds=dye[c]; assert ds not in seen,ds; seen.add(ds); ds=ds.split()
    sl(c+'_wooden_block',['P']*(6)+['minecraft:'+d+'_dye' for d in ds],6)
    for n in ids:
        if n.startswith(c+'_wooden_') and not n.endswith('_block') and re.fullmatch(re.escape(c)+r'_wooden_.*',n): cut(n,'yeepmod:'+c+'_wooden_block',2 if n.endswith('slab') else 1)
have={json.load(open(D+f))['result']['id'][8:] for f in os.listdir(D)}; print('recipes',cnt,'no recipe:',sorted(ids-have))
# tools
T=J+'/data/minecraft/tags/block/mineable/'; ax=json.load(open(T+'axe.json')); sd={r[0]:r[2] for r in reg}
ax['values']+=['yeepmod:'+n for n,s in sd.items() if s=='wood']; json.dump(ax,open(T+'axe.json','w'))
old=['dark_furnace','sandstone_furnace','smart_storage','smart_storage_input','smart_storage_output','copper_chest','warp_beacon']
json.dump({'values':['yeepmod:'+n for n,s in sd.items() if s in('metal','stone')]+['yeepmod:'+n for n in old if 'yeepmod:'+n not in ax['values']]},open(T+'pickaxe.json','w'))
sv=json.load(open(T+'shovel.json')); sv['values']+=['yeepmod:'+n for n,s in sd.items() if s=='dirt']; json.dump(sv,open(T+'shovel.json','w'))
m=json.load(open(J+'/fabric.mod.json')); m['version']='1.14.0'; m['entrypoints']['main'].append('lukas.yeepmod.GoDeepExtras'); json.dump(m,open(J+'/fabric.mod.json','w'))
os.makedirs('/mnt/user-data/outputs',exist_ok=True); out='/mnt/user-data/outputs/yeepmod-1.14.0.jar'
z=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9)
z.write(J+'/META-INF/MANIFEST.MF','META-INF/MANIFEST.MF')
for r,_,fs in os.walk(J):
    for f in sorted(fs):
        p=os.path.join(r,f); a=os.path.relpath(p,J)
        if a!='META-INF/MANIFEST.MF': z.write(p,a)
z.close(); print(os.path.getsize(out)/1e6,'MB',len(reg),'blocks')
