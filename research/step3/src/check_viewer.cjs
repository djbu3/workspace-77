// Exercise the actual playback and both camera settings without a browser.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync('figures/replay.html','utf8');
const script = html.split('<script>')[1].split('</script>')[0];
const ctx = new Proxy({}, {get: (_t, _p) => () => {}});
const controls = {};
const document = {
  getElementById: name => controls[name] ??= {checked:true,value:107,appendChild(){}},
  querySelectorAll: () => [{getContext:()=>ctx},{getContext:()=>ctx}],
  createElement: () => ({})
};
vm.runInNewContext(script + `
assert.equal(data.cases[0].paths[37].length,49);
assert.equal(data.cases[1].paths[37].length,109);
assert.equal(data.cases[1].paths[56][107],859);
assert.equal(data.cases[0].paths[56][107],826);
for(const camera of [true,false]){
  $('zoom').checked=camera;
  for(let i=0;i<=end;i++)go(i);
}
`, {document,assert});
console.log('Playback and goal states checked');
