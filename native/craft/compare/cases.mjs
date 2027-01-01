// What is compared: every vehicle as it comes, then with every tyre, size, width, finish, rim and extra at least once.
const cycle = { tyres: ['mud', 'trail', 'sticky', 'paddle', 'studs', 'slick'], size: ['small', 'large', 'huge', 'standard'], width: ['wide', 'narrow', 'standard'], finish: ['gloss', 'worn', 'satin'], rims: ['heat', 'black', 'silver', 'gold', 'yellow', 'white'], lift: ['5mm', 'none'], weights: ['brass', 'none'], paint: ['#24476b', '#a8322a', '#e9e6dc'], roof: ['#1f2123', '#3f6f9e'] };
const extras = ['rack', 'lightbar', 'spare', 'snorkel', 'bumper'], still = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
const pose = (i) => [0.004 - i * 0.001, -0.003 + i * 0.0013, 0.12 - i * 0.04, -0.2 + i * 0.05, 0.5 - i * 0.17, i % 3 ? -0.7 : 0.6, 3.3 * i + 0.4, 2.2 * i + 9, -1.7 * i, 0.8 - i * 0.6];
export const cases = [];
const trucks = ['pickup', 'scout', 'buggy', 'racer', 'van', 'crew', 'truggy'];
trucks.forEach((v, t) => {
  cases.push({ name: `${v}-0`, vehicle: v, build: {}, pose: still });
  for (let i = 0; i < 6; i++) {
    const build = Object.fromEntries(Object.entries(cycle).map(([k, l]) => [k, l[(i + (k === 'rims' ? t : k === 'size' ? (i >> 1) + t : 0)) % l.length]]));
    extras.forEach((x, k) => { build[x] = i === 0 || (i + k + t) % 3 === 0 ? 'yes' : 'no'; }); cases.push({ name: `${v}-${i + 1}`, vehicle: v, build, pose: pose(i) });
  }
});
[{}, { top: 'lid', hull: '#d4601a', cover: '#1c1d1f', wheels: '#e4e2da' }, { top: 'turret', hull: '#2c5f9e' }].forEach((build, i) => cases.push({ name: `tank-${i}`, vehicle: 'tank', build, pose: i ? pose(i) : still }));
