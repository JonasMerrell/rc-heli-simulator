#!/usr/bin/env python3
# Turns the two Barlow Semi Condensed files (OFL, node_modules/@fontsource) into src/font_data.blood: outlines, widths,
# kerning and ligatures of every letter in them, packed and written as base64. Needs fonttools, and node for Brotli.
#   python3 native/menu/tools/font.py
import base64, os, struct, subprocess, sys, types
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..', '..')
shim = types.ModuleType('brotli')
shim.decompress = lambda b: subprocess.run(['node', '-e', 'const c=[];process.stdin.on("data",d=>c.push(d)).on("end",()=>process.stdout.write(require("zlib").brotliDecompressSync(Buffer.concat(c))))'], input=b, capture_output=True, check=True).stdout
sys.modules['brotli'] = shim
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

def pack(weight):
    f = TTFont(f'{root}/node_modules/@fontsource/barlow-semi-condensed/files/barlow-semi-condensed-latin-{weight}-normal.woff2')
    cmap, hmtx, glyphs = f.getBestCmap(), f['hmtx'], f.getGlyphSet(); gsub = f['GSUB'].table
    subs = lambda tag: [getattr(s, 'ExtSubTable', s) for r in gsub.FeatureList.FeatureRecord if r.FeatureTag == tag for i in r.Feature.LookupListIndex for s in gsub.LookupList.Lookup[i].SubTable]
    # Figures of one width go to 0xE000 and up, by their own code; ligatures to 0xE100 and up.
    names = {c: n for c, n in cmap.items()}; back = {}
    for c, n in cmap.items(): back.setdefault(n, c)
    for s in subs('tnum'):
        for a, b in s.mapping.items():
            if a in back and back[a] < 0x100: names[0xE000 + back[a]] = b
    ligs = []
    for s in subs('liga'):
        for first, all_ in s.ligatures.items():
            for l in all_:
                if first in back and all(x in back for x in l.Component): code = 0xE100 + len(ligs); names[code] = l.LigGlyph; ligs.append((code, [back[first]] + [back[x] for x in l.Component]))
    ligs.sort(key=lambda l: -len(l[1])); names[0xFFFF] = '.notdef'; codes = sorted(names)
    gpos = f['GPOS'].table; lookups = sorted({i for r in gpos.FeatureList.FeatureRecord if r.FeatureTag == 'kern' for i in r.Feature.LookupListIndex})
    def kern(a, b):
        total = 0
        for i in lookups:
            for s in gpos.LookupList.Lookup[i].SubTable:
                s = getattr(s, 'ExtSubTable', s)
                if a not in s.Coverage.glyphs: continue
                if s.Format == 1:
                    hit = [r for r in s.PairSet[s.Coverage.glyphs.index(a)].PairValueRecord if r.SecondGlyph == b]
                    if hit: total += (hit[0].Value1.XAdvance if hit[0].Value1 else 0); break
                else:
                    r = s.Class1Record[s.ClassDef1.classDefs.get(a, 0)].Class2Record[s.ClassDef2.classDefs.get(b, 0)]; total += (getattr(r.Value1, 'XAdvance', 0) if r.Value1 else 0); break
        return total
    table = [[kern(names[a], names[b]) for b in codes] for a in codes]
    rows = []; left = [rows.index(r) if r in rows else (rows.append(r), len(rows) - 1)[1] for r in table]
    turned = [[r[i] for r in rows] for i in range(len(codes))]; cols = []; right = [cols.index(r) if r in cols else (cols.append(r), len(cols) - 1)[1] for r in turned]
    out = struct.pack('<HHHH', len(codes), len(rows), len(cols), len(ligs)); shapes = b''; heads = b''
    for k, c in enumerate(codes):
        pen = DecomposingRecordingPen(glyphs); glyphs[names[c]].draw(pen); contours = []
        for op, args in pen.value:
            if op == 'moveTo': contours.append([(args[0], 1)])
            elif op == 'lineTo': contours[-1].append((args[0], 1))
            elif op == 'qCurveTo':
                assert args[-1] is not None; contours[-1] += [(p, 0) for p in args[:-1]] + [(args[-1], 1)]
            else: assert op in ('closePath', 'endPath'), op
        body = struct.pack('<B', len(contours))
        for q in contours:
            body += struct.pack('<B', len(q))
            for (x, y), on in q: body += struct.pack('<hh', (round(x) << 1) | on, round(y))
        heads += struct.pack('<HHBBI', c, hmtx[names[c]][0], left[k], right[k], len(shapes)); shapes += body
    lig = b''.join(struct.pack('<HB', code, len(p)) + b''.join(struct.pack('<H', x) for x in p) for code, p in ligs)
    out += heads + b''.join(struct.pack('<h', v) for r in cols for v in r) + struct.pack('<H', len(lig)) + lig + shapes
    print(weight, len(codes), 'letters', len(rows), 'x', len(cols), 'kerning', [''.join(map(chr, p)) for _, p in ligs], len(out), 'bytes'); return out

with open(f'{here}/../src/font_data.blood', 'w') as o:
    o.write('/// The letters of Barlow Semi Condensed, made by tools/font.py. Copyright 2017 The Barlow Project Authors\n/// (https://github.com/jpt/barlow), under the SIL Open Font License, Version 1.1 (http://scripts.sil.org/OFL).\nnamespace menu\n\n')
    for w in (400, 600): o.write(f'fn font_{w}() -> str {{\n    "{base64.b64encode(pack(w)).decode()}"\n}}\n')
