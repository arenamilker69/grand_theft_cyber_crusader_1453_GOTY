// Paired meshes must follow the same fit and joint chains in the HTML viewer.
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');
const context = { window: {} };
vm.runInNewContext(fs.readFileSync('export/skeleton_fit_geometry.js', 'utf8'), context);
const geometry = context.window.SkeletonFitGeometry;
const viewer = fs.readFileSync('export/skeleton_fit.js', 'utf8');
const functions = viewer.slice(viewer.indexOf('function isFootBone('), viewer.indexOf('\nfunction bounds('));
const chain = vm.runInNewContext(functions + '\nboneChain');
for (const side of ['L', 'R']) {
  for (const [a, b] of [['Radius', 'Ulna'], ['Tibia', 'Fibula']]) {
    assert.deepStrictEqual(Array.from(chain(`${a}_${side}`)), Array.from(chain(`${b}_${side}`)));
    assert(chain(`${b}_${side}`).length > 0);
  }
  assert.strictEqual(geometry.boneCategory(`Ulna_${side}`), 'arm');
  assert.strictEqual(geometry.boneCategory(`Fibula_${side}`), 'leg');
}
for (const sex of ['male', 'female']) {
  const meta = JSON.parse(fs.readFileSync(`export/standard_blue_${sex}.json`));
  const base = geometry.makeBaseFit(meta);
  const height = meta.default_height_m + 0.1;
  const fit = geometry.fitVertical(meta, height, geometry.formulaTargets(sex, height));
  for (const side of ['L', 'R']) for (const [a, b] of [['Radius', 'Ulna'], ['Tibia', 'Fibula']]) {
    const objects = [a, b].map(name => ({name: `${name}_${side}`, vertices: [[side === 'L' ? .4 : -.4, .8, .03]]}));
    const result = geometry.transformToFit({objects}, base, fit);
    assert.deepStrictEqual(Array.from(result[0].vertices[0]), Array.from(result[1].vertices[0]));
    assert(result[0].vertices[0].every(Number.isFinite));
  }
}
console.log('Viewer paired bone fit and pose chains: PASS');
