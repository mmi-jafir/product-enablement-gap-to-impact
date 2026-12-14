/*
 * Layer-1 check for Module 2 drafts (plain code, no AI): JavaScript version.
 *
 * This is the same check as src/check_terms.py, rewritten for n8n Cloud,
 * which can run JavaScript in a Code node but cannot run Python files.
 * The n8n workflow contains a copy of the checkTerms function below.
 * test_check_terms.js proves this version and the Python version give
 * the same results on every test draft.
 *
 * What it does, in plain words:
 *   1. Every bold term (menu paths and buttons, **like this**) must appear
 *      in the sources exactly as written.
 *   2. Every number must appear in the sources together with the word after
 *      it ("2 working"). German drafts are compared with the checked English
 *      version instead (same numbers).
 *   3. It counts the [NEEDS INPUT: ...] markers a person must answer.
 *   4. The bot answer must be 60-100 words.
 */

function checkTerms(draft, sources, english) {
  // english: the checked English draft (for German drafts), or null.
  const NUMBER = '(?<![A-Za-z\\d])(\\d+(?:[.,]\\d+)?)'; // IDs like C003 are skipped

  // Split a draft into its outputs, using the "=== name ===" lines.
  const splitOutputs = (text) => {
    const parts = text.split(/^=== (\w+) ===[ \t]*$/m);
    const outputs = {};
    for (let i = 1; i < parts.length - 1; i += 2) outputs[parts[i]] = parts[i + 1];
    return outputs;
  };
  // Remove the "---" block at the top (IDs and dates aren't facts).
  const stripFrontMatter = (text) => text.replace(/^\s*---[\s\S]*?---\s*/, '');
  // The part whose numbers count as facts: no markers, list numbers or headings.
  const factText = (body) =>
    body
      .replace(/\[NEEDS INPUT:.*?\]/g, '')
      .replace(/^\s*\d+\.\s/gm, '')
      .replace(/^#+ .*$/gm, '');
  const uniqueSorted = (arr) => [...new Set(arr)].sort();

  let outputs = splitOutputs(draft);
  if (Object.keys(outputs).length === 0) outputs = { draft };
  const englishOutputs = english ? splitOutputs(english) : null;
  const sourcesLower = sources.toLowerCase();

  let problems = 0;
  const lines = [];
  const needsInput = [];

  for (const [name, text] of Object.entries(outputs)) {
    const body = stripFrontMatter(text);
    lines.push('', `--- ${name} ---`);

    // 1. Bold terms must appear in the sources exactly as written.
    const bold = uniqueSorted([...body.matchAll(/\*\*(.+?)\*\*/g)].map((m) => m[1]));
    for (const term of bold) {
      const ok = sources.includes(term);
      if (!ok) problems++;
      lines.push(`  ${ok ? 'OK     ' : 'MISSING'} bold term: ${term}`);
    }

    // 2. Numbers, checked together with the word after them.
    const checkable = factText(body);
    const found = [...checkable.matchAll(new RegExp(NUMBER + '\\s*(\\S+)', 'g'))].map((m) => [
      m[1],
      m[2].replace(/^[.,;:!?)\u201c\u201d"]+|[.,;:!?)\u201c\u201d"]+$/g, '').toLowerCase(),
    ]);
    if (!englishOutputs) {
      const pairs = uniqueSorted(found.map(([n, w]) => `${n}\u0000${w}`)).map((s) => s.split('\u0000'));
      for (const [number, word] of pairs) {
        const ok = sourcesLower.includes(`${number} ${word}`) || sourcesLower.includes(`${number}${word}`);
        if (!ok) problems++;
        lines.push(`  ${ok ? 'OK     ' : 'MISSING'} number: ${number} ${word}`);
      }
    } else {
      const enBody = factText(stripFrontMatter(englishOutputs[name] || ''));
      const enNumbers = [...enBody.matchAll(new RegExp(NUMBER, 'g'))].map((m) => m[1]).sort();
      const deNumbers = found.map(([n]) => n).sort();
      const ok = JSON.stringify(enNumbers) === JSON.stringify(deNumbers);
      if (!ok) problems++;
      lines.push(`  ${ok ? 'OK     ' : 'MISMATCH'} numbers vs English: [${deNumbers}] / [${enNumbers}]`);
    }

    // 3. Open questions for the approver.
    const markers = [...body.matchAll(/\[NEEDS INPUT:(.*?)\]/g)].map((m) => m[1].trim());
    lines.push(`  NEEDS INPUT markers: ${markers.length}`);
    for (const m of markers) {
      lines.push(`    - ${m}`);
      needsInput.push({ output: name, question: m });
    }

    // 4. Bot answer length.
    if (name === 'bot_answer') {
      const words = body.split(/\s+/).filter(Boolean).length;
      const ok = words >= 60 && words <= 100;
      if (!ok) problems++;
      lines.push(`  ${ok ? 'OK     ' : 'TOO LONG/SHORT'} length: ${words} words (60-100)`);
    }
  }

  lines.push('', `Result: ${problems === 0 ? 'PASS' : `${problems} problem(s)`}`);
  return { pass: problems === 0, problems, needsInput, report: lines.join('\n') };
}

if (typeof module !== 'undefined') module.exports = { checkTerms };
