from ve import *
bpy.ops.wm.read_factory_settings(use_empty=True)
par=int(sys.argv[1]);x=0
if par==0:L=[('male_worksuit01','shoes01'),('male_casualsuit01','shoes02'),('male_casualsuit02','shoes03'),('male_casualsuit03','shoes04'),('male_casualsuit04','shoes05')]
else:L=[('male_casualsuit05','shoes06'),('male_casualsuit06','shoes01'),('female_casualsuit01','shoes02'),('female_casualsuit02','shoes03'),('female_sportsuit01','shoes04')]
Hh=['short01','short02','short03','short04','afro01','bob01','bob02','braid01','long01','ponytail01']
for i,(r,z) in enumerate(L):
    s='female' if 'female' in r else 'male';V=mh.cuerpo({f'caucasian-{s}-young':1,f'universal-{s}-young-averagemuscle-averageweight':1});nb=[k for k,g in enumerate(mh._b[4]) if g=='body']
    if i==0:print(V[:13380].min(0),V[:13380].max(0),sorted(set(mh._b[4]))[:8])
    tap=set()
    for q in(r,z,Hh[i+5*par]):
        d='hair' if q in Hh else 'clothes';c=mh.ropa(mh.A+f'{d}/{q}/{q}.mhclo',V);t=tex(c['mat']);tap|=set(c['bo'].tolist());malla(q,c['V'],c['T'],c['F'],c['FT'],t.get('diffuseTexture'),t.get('normalmapTexture'),x)
    sk=mh.A+f'skins/young_caucasian_{s}/';kk=[k for k in nb if not all(v in tap for v in mh._b[2][k])]
    malla('b',V,mh._b[1],[mh._b[2][k] for k in kk],[mh._b[3][k] for k in kk],[sk+f for f in os.listdir(sk) if f.endswith('.png') and 'diffuse' in f][0],None,x);x+=1.75
escena(1500,620,(3.5,-17,.3),(3.5,0,0),29);saca(S+f'mh{par}.png')
