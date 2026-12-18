// Runs the skin passes of the userscript (hidden parts, centring) on a GLB outside the browser and prints a JSON summary, usage: node tests/tidy_runner.js in.glb out.glb
const fs = require('fs'), vm = require('vm'), path = require('path');
const src = fs.readFileSync(process.env.RIPPER_SCRIPT || path.join(__dirname, '..', 'src', 'Sketchfab-ripper.user.js'), 'utf8').replace(/\r\n/g, '\n');

// Source of a top-level function of the userscript (4 spaces of indent)
function fn(name) {
    const a = src.indexOf('\n    function ' + name + '(');
    if (a < 0) throw new Error('no function ' + name);
    return src.slice(a + 1, src.indexOf('\n    }\n', a) + 6);
}
function line(re) { const m = src.match(re); if (!m) throw new Error('no line ' + re); return m[0]; }

const logs = [];
const names = ['identityMat4', 'mulMat4', 'invertMat4', 'composeTRS', 'pad4', 'readAccessor', 'compactGltf', 'dropGltfNodes',
    'restWorldMatrices', 'skinnedBounds', 'dropHiddenSkins', 'centreScene', 'packGlb'];
let code = line(/    const GL_ARRAY = .*\n/) + line(/    const GL_NCOMP = .*\n/) + line(/    const HIDDEN_SKIN_RATIO = .*\n/);
code += 'const CONFIG = { CENTRE_AT_ORIGIN: true, DROP_HIDDEN_SKINS: true };\n';
code += 'const log = (...a) => logs.push(a.join(" ")), warn = (...a) => logs.push("WARN " + a.join(" "));\n';
names.forEach((n) => { code += fn(n) + '\n'; });
code += 'this.api = { dropHiddenSkins, centreScene, packGlb };';
const ctx = vm.createContext({ logs, TextEncoder, Math, Array, Uint8Array, Uint16Array, Uint32Array, Int8Array, Int16Array, Float32Array, DataView, Set, Map, Object, JSON, Infinity, isFinite, Error });
vm.runInContext(code, ctx);

const buf = fs.readFileSync(process.argv[2]);
const jl = buf.readUInt32LE(12), bl = buf.readUInt32LE(20 + jl);
const gltf = JSON.parse(buf.slice(20, 20 + jl).toString('utf8'));
let bin = new Uint8Array(buf.buffer.slice(buf.byteOffset + 28 + jl, buf.byteOffset + 28 + jl + bl));
const count = (g) => ({ nodes: g.nodes.length, skins: (g.skins || []).length, meshes: g.meshes.length, animations: (g.animations || []).length });
const before = count(gltf);
bin = ctx.api.dropHiddenSkins(gltf, bin);
ctx.api.centreScene(gltf, bin);
fs.writeFileSync(process.argv[3], Buffer.from(ctx.api.packGlb(gltf, bin)));
console.log(JSON.stringify({ before, after: count(gltf), kept: gltf.nodes.filter((n) => n.mesh !== undefined).map((n) => n.name), logs }));
