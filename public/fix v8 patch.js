const fs = require('fs');
const path = require('path');
const FILE = path.join(__dirname, 'index.html');
let html = fs.readFileSync(FILE, 'utf8');
let count = 0;

function rep(desc, o, n) {
  if (!html.includes(o)) { console.error('SKIP ['+desc+']'); return; }
  html = html.split(o).join(n);
  count++; console.log('OK   ['+desc+']');
}

// 修正章号正则，兼容 "# 第1章" 格式
rep('Fix chapter num regex',
  "var m=l.match(/^第(\\d+)章/);if(m)chNums.push(parseInt(m[1]));",
  "var m=l.match(/^#?\\s*第(\\d+)章/);if(m)chNums.push(parseInt(m[1]));"
);

fs.writeFileSync(FILE, html, 'utf8');
console.log('\nDone: '+count+'/1 replaced.');
