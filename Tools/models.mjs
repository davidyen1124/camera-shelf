#!/usr/bin/env node
// blender/build/web/<id>.glb → public/m/<id>.glb (as it is, geometry squeezed) and <id>_s.glb (half textures, for the shelf)
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'; import { reorder, quantize, simplify, weld, dedup, prune } from '@gltf-transform/functions'; import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'; import sharp from 'sharp';
import { readdirSync, statSync, mkdirSync, copyFileSync, existsSync } from 'node:fs';
const I = 'blender/build/web/', O = 'public/m/'; mkdirSync(O, { recursive: true }); await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const want = process.argv.slice(2), ids = readdirSync(I).filter(f => f.endsWith('.glb')).map(f => f.slice(0, -4)).filter(f => !want.length || want.includes(f));
await Promise.all(ids.flatMap(id => (id === 'shelf' ? [0] : [0, 1]).map(async small => {
  const d = await io.read(`${I}${id}.glb`); for (const e of d.getRoot().listExtensionsUsed()) if (e.extensionName === 'EXT_meshopt_compression') e.dispose();
  if (small) { await Promise.all(d.getRoot().listTextures().map(async t => { const [w] = t.getSize(); if (w > 256) t.setImage(new Uint8Array(await sharp(Buffer.from(t.getImage())).resize({ width: Math.round(w / 2) }).webp({ quality: 82, smartSubsample: true }).toBuffer())).setMimeType('image/webp'); })); await d.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: .5, error: .0008 })); }
  await d.transform(dedup(), prune({ keepLeaves: true, keepAttributes: true, keepSolidTextures: true }), reorder({ encoder: MeshoptEncoder }), quantize({ quantizePosition: 16, quantizeNormal: 10, quantizeTexcoord: 14 })); d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  const f = `${O}${id}${small ? '_s' : ''}.glb`; await io.write(f, d); console.log(f, (statSync(f).size / 1e6).toFixed(2), 'MB', d.getRoot().listMeshes().flatMap(m => m.listPrimitives()).reduce((a, p) => a + p.getIndices().getCount() / 3, 0) | 0, 'triangles');
})));
for (const f of ['cameras.json', 'shelf.json', 'shelf_env.hdr']) if (existsSync(I + f)) copyFileSync(I + f, O + f);
