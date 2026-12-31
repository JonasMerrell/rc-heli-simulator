"""A back garden on a summer afternoon, at its real size: the truck is 19 cm long and so are the bricks."""
TITLE, ABOUT = 'Back garden', 'The rockery, the woodpile and the pond, as big as they are'
X0, X1, Y0, Y1 = -5., 5., 0., 8.
REGIONS, LINKS, START = ['garden24'], {}, (-.25, 1.15, 0.)
TRUNK_W = .15
TRUNK = {
    'ring': curve([(-.1, .98, .055), (1.2, .85, .05), (2.15, .98, .055), (2.5, 1.7, .06), (2.5, 2.6, .06), (3.1, 3.3, .05), (3.85, 4.1, .045), (3.88, 5.2, .045), (3.3, 5.98, .045), (2.2, 6.06, .045), (1.0, 6.04, .045), (.48, 5.45, .05), (.4, 4.7, .055), (-.2, 4.32, .06), (-1.1, 4.22, .06), (-2.0, 3.72, .06), (-3.2, 3.5, .06), (-4.05, 3.15, .06), (-4.25, 2.2, .06), (-3.8, 1.15, .06), (-2.6, .85, .06), (-1.3, .95, .06), (-.1, .98, .055)]),
    'path': curve([(-.25, 1.0, .055), (-.3, 2.0, .06), (-.2, 3.0, .06), (.02, 3.8, .06), (.38, 4.6, .055)]),
}
SKY = 'studio_garden'
SKY_GAIN, SUN, APRON = 1., (4.9, 4.2, 3.1), (.03, .05)
DIRT = 'all'
SOILS, GAINS = {'rock': 'brown_mud_dry', 'sand': 'dry_decay_leaves'}, {'rock': (1.5, 1.5, 1.5)}
MEANS = {'sand': (.16, .1, .05), 'mud': (.085, .062, .045), 'grav': (.22, .2, .17), 'moss': (.062, .1, .022)}
if 'look' in sys.argv: MEANS = {n: tuple(v / t for v, t in zip(c, (.55, .33, .15))) for n, c in MEANS.items()}  # those pictures lay them over the brown of the soil
SCANS = ['planter_pot_clay', 'watering_can_metal_01', 'garden_gnome', 'trowel_01', 'rubber_boots', 'wooden_axe_03', 'rusted_spade_01', 'rubber_duck_toy', 'dead_tree_trunk', 'wooden_bucket_01']
TEXTURES = ['brown_mud_dry', 'dry_decay_leaves', 'raw_plank_wall', 'precast_stone_paving', 'large_red_bricks', 'rough_wood']
SOUNDS = {'green': [(-5, 5, 0, 8, 1)], 'open': [], 'bog': (-.8, 5.75), 'sea': 0}
