/* Streaming adapter for the existing, unchanged conservative AST family audit.
 * Solidity is parsed as data, never compiled or executed.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const readline = require('readline');
const original = fs.readFileSync(path.join(__dirname, 'normalize_solidity_families.cjs'), 'utf8');
const boundary = original.indexOf("const input=JSON.parse(fs.readFileSync(0,'utf8'))");
if (boundary < 0) throw new Error('Existing normalizer interface changed');
const normalize = new Function('require', 'process', '__dirname', original.slice(0, boundary) + '\nreturn normalize;')(require, process, __dirname);
const digest = s => crypto.createHash('sha256').update(s).digest('hex');
const rl = readline.createInterface({input: process.stdin, crlfDelay: Infinity});
rl.on('line', line => {
  const item = JSON.parse(line);
  const n = normalize(item.source);
  const value = {id: item.id, mode: n.mode,
    family_sha256: digest(n.mode + '\n' + n.canonical), warning: n.warning};
  process.stdout.write(JSON.stringify(value) + '\n');
});
