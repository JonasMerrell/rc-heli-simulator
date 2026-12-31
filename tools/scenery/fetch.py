"""Downloads the CC0 scans used by the sites from Poly Haven into SRC. Only needed to rebuild assets/sites."""
import json, os, hashlib, urllib.request, concurrent.futures as cf
SRC = os.environ['SRC']
MODELS = 'fir_tree_01 street_lamp_01 jacaranda_tree island_tree_02 tree_small_02 searsia_lucida wooden_picnic_table painted_wooden_bench outdoor_table_chair_set_01 planter_pot_clay WoodenTable_03 Barrel_01 Barrel_02 metal_tool_chest worn_metal_rack wooden_crate_02 old_military_crate industrial_storage_cart ladder_sectioned_01 hanging_industrial_lamp tool_cart korean_fire_extinguisher_01 drawer_cabinet namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_04 namaqualand_boulder_05 namaqualand_boulder_06 namaqualand_boulders_01 namaqualand_rocks_01 namaqualand_stones_01 fern_02 moss_01 dead_quiver_branch_01 dead_tree_trunk dead_tree_trunk_02 dry_branches_medium_01 shrub_02 shrub_03 shrub_04 shrub_sorrel_01 weed_plant_02 nettle_plant periwinkle_plant wild_rooibos_bush rock_moss_set_01 rock_moss_set_02 quiver_tree_02 anthurium_botany_01 calathea_orbifolia_01 metal_stool_01'.split()
SKY = 'kloofendal_48d_partly_cloudy_puresky'
HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = sorted({m['tex'] for m in json.load(open(f'{HERE}/materials.json')).values() if 'tex' in m} | set('gravelly_sand rock_boulder_dry worn_rock_natural_01 dense_sand brown_mud ganges_river_pebbles dirty_carpet corrugated_iron weathered_brown_planks clean_asphalt bark_willow'.split()))

# What the other crawler worlds need on top: the lists SCANS and TEXTURES and the name SKY in their files.
import ast, glob
SKIES = {SKY}
for f in glob.glob(f'{HERE}/park/worlds/*.py'):
    for s in ast.parse(open(f).read()).body:
        if isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', '') in ('SCANS', 'TEXTURES', 'SKY'):
            v = ast.literal_eval(s.value); n = s.targets[0].id
            if n == 'SCANS': MODELS = sorted({*MODELS, *v})
            elif n == 'TEXTURES': TEXTURES = sorted({*TEXTURES, *v})
            else: SKIES.add(v)

def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=300).read()
def files(name): return json.loads(get(f'https://api.polyhaven.com/files/{name}'))
def save(entry, *path):
    f = os.path.realpath(os.path.join(SRC, *path))
    if not f.startswith(os.path.realpath(SRC) + os.sep): raise ValueError(f'outside SRC: {f}')
    if os.path.exists(f): return
    b = get(entry['url'])
    if hashlib.md5(b).hexdigest() != entry['md5']: raise ValueError(f'damaged download: {f}')
    os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(b)
def model(a):
    d = files(a); g = d['gltf']['1k']['gltf']; save(g, 'm', a, f'{a}.gltf')
    for k, v in g['include'].items(): save(v, 'm', a, k)
    for k in ('leaves_alpha', 'Alpha'):
        if k in d: save(d[k]['1k']['png'], 'm', a, f'{k}.png')
def texture(a):
    d = files(a)
    for k, s in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('arm', 'arm')):
        if k in d: save(d[k]['2k']['jpg'], 't', f'{a}_{s}.jpg')
def sky(a): save(files(a)['hdri']['8k' if a == SKY else '4k']['hdr'], f'{a}.hdr')
with cf.ThreadPoolExecutor(4) as ex:
    for f in [ex.submit(model, a) for a in MODELS] + [ex.submit(texture, a) for a in TEXTURES] + [ex.submit(sky, a) for a in SKIES]: f.result()
