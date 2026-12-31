"""Winter pass: a snowed-in mountain pass in low, clear sun. Snow is the cover `sand`, bare lake ice the cover `mud`."""
TITLE, ABOUT = 'Winter pass', 'Snow, ice and dark rock: a frozen lake, a glacier with a cave of blue light, and a road over the pass'
X0, X1, Y0, Y1 = -5., 5., 0., 8.
REGIONS, LINKS, START = ['winter'], {}, (-.55, .92, .9)
# Once round, anticlockwise: along the south, behind the lake, over the ford and back past the cabin.
TRUNK = {'ring': curve([(0., .84, .11), (-1.3, .8, .10), (-2.6, .82, .11), (-3.7, 1.0, .12), (-4.28, 1.7, .13), (-4.38, 2.8, .13), (-4.28, 3.8, .15), (-3.8, 4.55, .2), (-2.9, 4.75, .23), (-1.9, 4.6, .23), (-1.1, 4.42, .2), (-.3, 4.3, .135), (.45, 4.2, .17), (1.0, 3.75, .17), (1.2, 3.1, .14), (1.75, 2.6, .12), (2.8, 2.55, .13), (3.8, 2.5, .13), (4.3, 2.0, .12), (4.2, 1.25, .11), (3.5, .85, .11), (2.2, .82, .11), (1.1, .9, .11), (0., .84, .11)])}
SKY = 'passendorf_snow'
SKY_GAIN, SUN, APRON = 1., (9.5, 7.7, 5.9), (.16, .4)
# The rock with pale veins becomes clear black ice with white cracks when it is turned blue.
SOILS, MEANS = {'sand': 'snow_02', 'mud': 'dark_rock'}, {'sand': (.74, .77, .82), 'mud': (.05, .085, .10), 'grav': (.10, .105, .115), 'moss': (.2, .17, .09)}
GAINS = {'rock': (.88, 1., 1.2), 'sand': (1.62, 1.66, 1.74), 'mud': (3.2, 7.5, 13.), 'grav': (.55, .62, .74)}
DIRT = 'none'  # bare rock, no earth
KINDS = {1: 'snow', 2: 'ice'}
SCANS = []
TEXTURES = ['snow_02', 'dark_rock']
SOUNDS = {'green': [(-4.6, -2.4, .3, 1.7, .25), (1.6, 4.6, .3, 1.3, .25)], 'open': [(-5, 5, 0, 8, .8), (1, 4, 4.4, 7.4, 1)], 'sea': 0}
