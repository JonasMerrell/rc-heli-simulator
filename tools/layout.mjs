// Reads the field order of `heli.Sim` from its Blood declaration. Every field is made of
// eight-byte values, so a field's offset is just how many values come before it.
import { readFileSync } from 'node:fs';

const SIZES = { f64: 1, u64: 1, Vec3: 3, Rot: 4 };

export function layout(file) {
  const src = readFileSync(file, 'utf8');
  const body = src.slice(src.indexOf('pub struct Sim {'), src.indexOf('\n}\n', src.indexOf('pub struct Sim {')));
  const fields = {};
  let at = 0;
  for (const [, name, type] of body.matchAll(/^ {4}pub (\w+): (\[f64; \d+\]|\w+)/gm)) {
    const array = type.match(/^\[f64; (\d+)\]$/);
    const n = array ? Number(array[1]) : SIZES[type];
    if (!n) throw new Error(`unknown type ${type} for Sim.${name}`);
    fields[name] = [at, n];
    at += n;
  }
  return { fields, words: at };
}
