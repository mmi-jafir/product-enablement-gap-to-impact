/*
 * Proves that check_terms.js (used in n8n) and ../src/check_terms.py give the
 * same result on every test draft: same pass/fail and the same problem lines.
 * Run from this folder:  node test_check_terms.js
 * Needs Python 3 and the source files listed in CASES (paths from the repo root).
 */
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const { checkTerms } = require('./check_terms.js');

const ROOT = path.resolve(__dirname, '..', '..');
const r = (p) => path.join(ROOT, p);
const HC = 'spendstone_world/help_center';
const EB3_SOURCES = ['spendstone_world/product_facts.md', `${HC}/en/C004.md`, `${HC}/de/C004.md`];
const EB1_SOURCES = ['spendstone_world/product_facts.md', 'spendstone_world/support_policy.md', `${HC}/en/C003.md`,
  `${HC}/de/C003.md`, `${HC}/de/C012.md`];
const D = '02_gap_to_guide/drafts';
const T = '02_gap_to_guide/n8n/test_drafts';

const CASES = [
  // [draft, sources, english version (German drafts only), expected pass]
  [`${D}/EB-3/03_draft_en.md`, EB3_SOURCES, null, true],
  [`${D}/EB-3/05_draft_de.md`, EB3_SOURCES, `${D}/EB-3/03_draft_en.md`, true],
  [`${D}/EB-1/03_draft_en_v1.md`, EB1_SOURCES, null, false],
  [`${D}/EB-1/03_draft_en_v2.md`, EB1_SOURCES, null, true],
  [`${D}/EB-1/03_draft_en.md`, EB1_SOURCES, null, true],
  [`${D}/EB-1/05_draft_de.md`, EB1_SOURCES, `${D}/EB-1/03_draft_en.md`, true],
  [`${T}/fake_menu_and_number.md`, EB3_SOURCES, null, false],
  [`${T}/fake_german_number.md`, EB3_SOURCES, `${D}/EB-3/03_draft_en.md`, false],
  [`${T}/fake_bot_too_long.md`, EB3_SOURCES, null, false],
];

const problemLines = (report) =>
  report.split('\n').filter((l) => /MISSING|MISMATCH|TOO LONG/.test(l))
    .map((l) => l.replace(/\[|\]|'|,\s*/g, ' ').replace(/\s+/g, ' ').trim()).sort();

let failures = 0;
for (const [draft, sources, english, expected] of CASES) {
  const sourceText = sources.map((s) => fs.readFileSync(r(s), 'utf8')).join('\n');
  const js = checkTerms(fs.readFileSync(r(draft), 'utf8'), sourceText, english ? fs.readFileSync(r(english), 'utf8') : null);
  const args = [r('02_gap_to_guide/src/check_terms.py'), r(draft), ...sources.map(r)];
  if (english) args.push('--english', r(english));
  let py, pyPass = true;
  try { py = execFileSync('python3', args, { encoding: 'utf8' }); } catch (e) { py = e.stdout; pyPass = false; }
  const same = js.pass === pyPass && JSON.stringify(problemLines(js.report)) === JSON.stringify(problemLines(py));
  const ok = same && js.pass === expected;
  if (!ok) failures++;
  console.log(`${ok ? 'OK  ' : 'FAIL'} ${path.basename(path.dirname(draft))}/${path.basename(draft)}: ` +
    `JS ${js.pass ? 'pass' : `${js.problems} problem(s)`}, Python ${pyPass ? 'pass' : 'fail'}, expected ${expected ? 'pass' : 'fail'}`);
  if (!same) console.log('  JS:', problemLines(js.report), '\n  PY:', problemLines(py));
}
console.log(failures === 0 ? '\nAll cases agree.' : `\n${failures} case(s) failed.`);
process.exit(failures === 0 ? 0 : 1);
