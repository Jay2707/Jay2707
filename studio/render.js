// node render.js <scene> <night|day> <samples> [fire]  ->  out/<scene>-<mode>[-fire].f32 (linear light)
const {chromium} = require('playwright'), fs = require('fs'), http = require('http'), path = require('path');
const [, , scene, mode, n, part = 'all'] = process.argv;
const srv = http.createServer((q, r) => {
  const f = path.join(__dirname, path.normalize(new URL(q.url, 'http://x').pathname));
  fs.readFile(f.endsWith('/') ? f + 'index.html' : f, (e, d) => { r.writeHead(e ? 404 : 200, {'content-type': /js$/.test(f) ? 'text/javascript' : 'text/html'}); r.end(d); });
}).listen(0, '127.0.0.1', async () => {
  const b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']});
  const p = await b.newPage();
  p.on('pageerror', e => { console.error(scene, e.message); process.exit(1); });
  await p.goto(`http://127.0.0.1:${srv.address().port}/?s=${scene}`);
  await p.waitForFunction('window.ready', null, {timeout: 40000});
  const s = await p.evaluate(a => shoot(...a), [mode, +n, part]);
  fs.mkdirSync(__dirname + '/out', {recursive: true});
  fs.writeFileSync(`${__dirname}/out/${scene}-${mode}${part == 'all' ? '' : '-' + part}.f32`, Buffer.from(s, 'base64'));
  await b.close(); srv.close();
});
