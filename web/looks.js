import { TRUGGY_LOOKS } from './trucks-truggy-spec.js';
// The colours the garage offers. USUAL is what each truck comes in. `only` and `not` name the trucks a choice is for or not for.
const paints = { '#7f9b79': 'Sage green', '#5f6b45': 'Olive', '#a8322a': 'Red', '#c9782b': 'Orange', '#d8b24a': 'Sand yellow', '#3f6f9e': 'Blue', '#24476b': 'Navy', '#6b8f98': 'Grey blue', '#7a5a3c': 'Brown', '#cdbf9f': 'Beige', '#e9e6dc': 'White', '#8b8f91': 'Silver', '#1f2123': 'Black' };
const swatches = (list) => Object.fromEntries(Object.entries(list).map(([color, label]) => [color, { label, color }]));
// Colours that filament comes in, for the printed tank.
const filaments = { '#8f8c86': 'Warm grey', '#b9bcbd': 'Light grey', '#55585c': 'Dark grey', '#1c1d1f': 'Black', '#e4e2da': 'White', '#d4601a': 'Orange', '#dfae1c': 'Yellow', '#a82a22': 'Red', '#5f6b45': 'Olive', '#2f7a4a': 'Green', '#2c5f9e': 'Blue', '#b7a27a': 'Sand' };
export const LOOKS = {
  paint: { label: 'Body', not: ['tank'], options: swatches(paints) },
  roof: { label: 'Roof', not: ['tank'], options: swatches({ '#ece6d8': 'White', '#1f2123': 'Black', '#7f9b79': 'Sage green', '#5f6b45': 'Olive', '#a8322a': 'Red', '#3f6f9e': 'Blue', '#cdbf9f': 'Beige' }) },
  rims: { label: 'Rims', not: ['tank'], options: { heat: { label: 'Burnt metal', color: 'linear-gradient(135deg, #6a3aa8, #c79a3f)' }, black: { label: 'Black', color: '#1b1c1e' }, silver: { label: 'Silver', color: '#b9bec4' }, gold: { label: 'Gold', color: '#b8923a' }, yellow: { label: 'Yellow', color: '#d08f1f' }, white: { label: 'White', color: '#ece9e1' } } },
  hull: { label: 'Hull', only: ['tank'], options: swatches(filaments) },
  cover: { label: 'Turret or lid', only: ['tank'], options: swatches(filaments) },
  wheels: { label: 'Wheels', only: ['tank'], options: swatches(filaments) },
  finish: { label: 'Paint finish', list: true, not: ['tank'], options: { satin: { label: 'Satin' }, gloss: { label: 'Glossy' }, worn: { label: 'Worn and scratched' } } },
};
const USUAL = {
  pickup: { paint: '#7f9b79', roof: '#ece6d8', rims: 'heat' }, scout: { paint: '#d8b24a', roof: '#1f2123', rims: 'white', spare: 'yes' }, buggy: { paint: '#c9782b', roof: '#1f2123', rims: 'black' },
  racer: { paint: '#3f6f9e', roof: '#ece6d8', rims: 'silver', tyres: 'trail' }, van: { paint: '#a8322a', roof: '#ece6d8', rims: 'silver', tyres: 'trail' }, crew: { paint: '#8b8f91', roof: '#1f2123', rims: 'black', tyres: 'trail' },
  truggy: TRUGGY_LOOKS, tank: { hull: '#8f8c86', cover: '#8f8c86', wheels: '#55585c' },
};
/** The choices of LOOKS that make sense for a truck. */
export const looksFor = (truck) => Object.fromEntries(Object.entries(LOOKS).filter(([, l]) => (l.only ? l.only.includes(truck) : !l.not?.includes(truck))));
export const usualLooks = (truck) => ({ ...(LOOKS.finish.not.includes(truck) ? {} : { finish: 'satin' }), ...USUAL[truck] });
