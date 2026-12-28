"""PBR library used for both GLB previews and shared Godot materials."""
materials = {}

def mat(name, color, rough=.55, metal=0, tex=None, scale=1., normal=.28, **flags):
    m = dict(color=color,rough=rough,metal=metal,**flags)
    if tex:m.update(texture=tex,scale=scale,normal=normal)
    materials[name] = m

mat('Plaster','fff6e6',.88,0,'chalk',1.1,.23)
mat('Ceiling','fffaf2',.91,0,'chalk',.6,.10)
mat('White','fff8ed',.43)
mat('Snow','fffdf8',.31)
mat('Fog','cac9bd')
mat('Carbon','232527',.45,.24)
mat('Ink','101716',.32,.38)
mat('Black','141918',.6)
mat('Bronze','be9157',.33,.8)
mat('Brass','f1c687',.24,.78)
mat('Steel','ced4d6',.23,.83)
mat('Nickel','a9a7a2',.36,.69)
mat('Terracotta','bd6240',.8,0,'chalk')
mat('Glaze','f4ead4',.2)
mat('Sage','818d74',.53)
mat('Jade','234d48',.32)
mat('Peacock','376763',.6)
mat('Clay','ce825d',.65)
mat('Wine','8d3f30')
mat('Lemon','f2b538')
mat('Coffee','43251b',.21)
mat('Soil','382b22',.95,0,'chalk',3)
mat('Stem','536236',.86)
for i,c in enumerate(['244a26','376336','668945','8da954','487e42','adb963']):
    mat('Leaf'+str(i),c,.66,0,'leaf',1,.38,double=True)
for i,c in enumerate(['3f6335','739346','a2b65a','63863e','315e3a']):
    mat('Crown'+str(i),c,.82,0,'leaves',1,0,double=True,art=True,foliage=True)
mat('Grass','ebf0bc',.96,0,'grass',.12,.55)
mat('Blade','89a855',.8,0,double=True)
mat('Bark','725438',.96,0,'timber',1.2,.75)
mat('Hedge','507239',.96,0,'grass',.6,.7)
mat('Paver','bab6a9',.91,0,'stone',.75,.55)
mat('Glass','a3d5db',.095,.10,alpha=.105,double=True)
mat('Shower','89b6bb',.12,.15,alpha=.19,double=True)
mat('Crystal','bed9dc',.11,.19,alpha=.26,double=True)
mat('Mirror','f3f6f5',.05,.98)
mat('TVglass','222a32',.16,.68)
mat('SteelDoor','424848',.33,.42)
mat('Oak','fff6ed',.54,0,'timber',.63,.32)
mat('Honey','f2cda3',.52,0,'timber',.75,.31)
mat('Ash','fffcf3',.6,0,'timber',.5,.36)
mat('Walnut','966448',.49,0,'timber',.79,.34)
mat('Teak','c18f6d',.51,0,'timber',.71,.4)
mat('Mocha','5e4538',.46,0,'timber',.8,.34)
mat('Planks','fff5df',.54,0,'planks',.25,.56)
mat('Marble','fffbf4',.34,0,'stone',.53,.32)
mat('Slate','565554',.48,0,'stone',.74,.4)
mat('Travertine','ddc6b3',.62,0,'stone',.46,.5)
mat('Tile','faf6ed',.4,0,'tile',.4166667,.5)
mat('PoolTile','93b7ad',.38,0,'tile',1.6,.63)
for name,c in [('Linen','e7d6bf'),('Sofa','c2b49e'),('Piping','b3a18c'),
               ('Ivory','fff8e7'),('Cloud','f5f2ee'),('Oat','dcc5a4'),('Canvas','b7b19d'),
               ('Moss','727958'),('Forest','344f45'),('Copper','b46039'),
               ('Ocean','365968'),('Midnight','343846'),('Leather','864c30')]:
    mat(name,c,.89 if name!='Leather' else .56,0,'weave',2.2,.48,double=True)
mat('Rug','fffbee',.98,0,'rug',1,.53)
mat('Wool','fffefa',.96,0,'wool',1,.44)
mat('Denim','ffffff',.89,0,'denim',1,.52)
mat('Stripe','fff5e6',.91,0,'stripe',1.9,.48,double=True)
mat('Paper','f4e8cc',.91)
for i,c in enumerate(['c05b38','ecd2a6','636951','303938','ae956c','854838','e6e1d6','587984','375149','bba593','31394e','d79953']):
    mat('Book'+str(i),c,.79)
for name,c,e in [('Bulb','ffd696',2.6),('Halo','ffe5b3',1.5),('LED','ffbc6a',1.36),
                 ('Ice','66dfe2',1.6),('Violet','a28aff',1.9),('Rose','ff92a5',1.67)]:
    mat(name,c,.35,emit=e)
for name,f,e in [('Print','dunes',0),('Print2','cliffs',0),('Print3','botany',0),
                 ('Vista','dawn',.55),('Night','night',.85),('Orbit','orbit',.75),
                 ('Editor','editor',.77),('Board','board',0)]:
    mat(name,'ffffff',.62 if not e else .28,0,f,1,0,emit=e,art=True)
