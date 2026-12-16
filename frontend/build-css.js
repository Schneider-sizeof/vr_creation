/**
 * Builds static/css/site.min.css = compiled Tailwind + minified main.css
 * (same order as the former two <link> tags, so the cascade is unchanged).
 * One render-blocking request instead of two.
 */
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const bin = path.join(__dirname, 'node_modules', '.bin', 'tailwindcss');
const css = path.join(__dirname, '..', 'static', 'css');
const tmpMain = path.join(__dirname, '.main.min.css');
const tmpTw = path.join(__dirname, '.tailwind.min.css');

execFileSync(bin, ['-c', 'tailwind.config.js', '-i', 'src/tailwind.css', '-o', tmpTw, '--minify'], { cwd: __dirname, stdio: 'inherit' });
// main.css has no @tailwind directives: the CLI only minifies it.
execFileSync(bin, ['-c', 'tailwind.config.js', '-i', path.join(css, 'main.css'), '-o', tmpMain, '--minify'], { cwd: __dirname, stdio: 'inherit' });
const out = fs.readFileSync(tmpTw, 'utf8') + '\n' + fs.readFileSync(tmpMain, 'utf8');
fs.writeFileSync(path.join(css, 'site.min.css'), out);
fs.unlinkSync(tmpMain);
fs.unlinkSync(tmpTw);
console.log('site.min.css', (out.length / 1024).toFixed(1), 'KB');
