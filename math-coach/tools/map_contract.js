/* Static contracts for the ux-v2 graph view. See docs/STATE.md section 11.
   Reads source text only. Does not start a browser. */
const fs = require('fs');
const path = require('path');

/**
 * Read a text file from the repository root.
 * @param {string} rel path relative to the repository root
 * @return {string}
 */
function readRepo(rel) {
  return fs.readFileSync(path.join(__dirname, '..', rel), 'utf8');
}

var failed = 0;

/**
 * Record one failed contract.
 * @param {string} msg what is wrong
 * @return {void}
 */
function fail(msg) {
  failed += 1;
  console.log('FAIL', msg);
}

/**
 * Require a source snippet that the current picture depends on.
 * @param {string} label short name of the contract
 * @param {string} text file contents
 * @param {string} needle snippet that must be present
 * @return {void}
 */
function need(label, text, needle) {
  if (text.indexOf(needle) < 0) fail(label + ' missing: ' + needle);
}

/**
 * Reject a snippet that would bring back a known-bad picture.
 * @param {string} label short name of the contract
 * @param {string} text file contents
 * @param {string} needle snippet that must be absent
 * @return {void}
 */
function ban(label, text, needle) {
  if (text.indexOf(needle) >= 0) fail(label + ' still has: ' + needle);
}

/**
 * Check the ux-v2 graph source against the rules in STATE section 11.
 * @return {number} 0 when every contract holds
 */
function main() {
  const css = readRepo('runtime/web/app.css');
  const html = readRepo('runtime/web/index.html');
  const app = readRepo('runtime/web/app.js');
  need('ux-v2 shell', html, 'src="app.js');
  need('graph route', app, '["map", "图谱"]');
  ban('graph positions', app, 'Math.random');
  ban('right-hand column', css, '1fr 480px');
  if (failed) {
    console.log('map contract fail=' + failed);
    return 1;
  }
  console.log('map contract ok (ux-v2 graph)');
  return 0;
}

process.exit(main());
