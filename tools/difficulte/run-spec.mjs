// Runs tools/difficulte/courbe.test.ts without Vitest (not installed yet): Node strips the TypeScript types, and a
// loader hook maps `import ... from 'vitest'` to a 30-line shim. Remove this file once vitest is a devDependency.
// Usage: node tools/difficulte/run-spec.mjs
import { register } from 'node:module';

const shim = `
const results = []; let prefix = '';
export function describe(name, fn) { const p = prefix; prefix = p + name + ' > '; fn(); prefix = p; }
export function it(name, fn) { try { fn(); results.push([true, prefix + name]); } catch (e) { results.push([false, prefix + name, e.message]); } }
const fail = (m) => { throw new Error(m); };
export function expect(a) {
  const eq = (x, y) => JSON.stringify(x) === JSON.stringify(y);
  return {
    toBe: (b) => Object.is(a, b) || fail(\`expected \${JSON.stringify(a)} to be \${JSON.stringify(b)}\`),
    toEqual: (b) => eq(a, b) || fail(\`expected \${JSON.stringify(a)} to equal \${JSON.stringify(b)}\`),
    toBeLessThan: (b) => a < b || fail(\`expected \${a} < \${b}\`),
    toBeLessThanOrEqual: (b) => a <= b || fail(\`expected \${a} <= \${b}\`),
    toBeGreaterThan: (b) => a > b || fail(\`expected \${a} > \${b}\`),
    toBeGreaterThanOrEqual: (b) => a >= b || fail(\`expected \${a} >= \${b}\`),
    toThrow: () => { try { a(); } catch { return; } fail('expected a throw'); },
  };
}
globalThis.__specResults = results;
`;
register(`data:text/javascript,${encodeURIComponent(`
export async function resolve(spec, ctx, next) {
  if (spec === 'vitest') return { url: 'data:text/javascript,' + ${JSON.stringify(encodeURIComponent(shim))}, shortCircuit: true };
  if (spec.startsWith('.') && !/\\.[cm]?[jt]s$/.test(spec)) { try { return await next(spec + '.ts', ctx); } catch {} }
  return next(spec, ctx);
}`)}`, import.meta.url);

await import(new URL('./courbe.test.ts', import.meta.url).href);
const r = globalThis.__specResults;
for (const [ok, name, msg] of r) console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${ok ? '' : `\n      ${msg}`}`);
const failed = r.filter((x) => !x[0]).length;
console.log(`\n${r.length - failed}/${r.length} passed`);
process.exit(failed ? 1 : 0);
