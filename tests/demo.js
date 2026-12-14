// Exercise the exact WASM payload embedded in the offline player.
const fs = require('node:fs'), assert = require('node:assert/strict');
const page = fs.readFileSync('docs/index.html','utf8');
const bytes = Buffer.from(page.match(/atob\('([^']+)'/)[1],'base64');
const c = new WebAssembly.Instance(new WebAssembly.Module(bytes),{env:{sinf:Math.sin,pow:Math.pow}}).exports;
c.__wasm_call_ctors();
c.start(44100);
function peak(){
    const buffer = new Float32Array(c.memory.buffer,c.render(512),512);
    return Math.max(...buffer.map(Math.abs));
}
assert.equal(peak(),0);
c.frame(0,0,0,0,0,false);
c.frame(5,0,0,0,2048,false);
assert(peak()>.001);
c.frame(10,0,0,0,16,false);
peak(); assert.equal(peak(),0);
assert.equal(c.frame(20,0,0,0,0,false),512);
console.log('PASS offline audio, panic and startup levels');
