/* Optional browser acceptance test. Model is fake; API and CrossHair are real.
 * CODETRUST_PYTHON=<SDK> CODETRUST_PLAYWRIGHT=<module path> node codetrust/tests/browser_repair.cjs
 */
const { chromium } = require(process.env.CODETRUST_PLAYWRIGHT || 'playwright');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

(async () => {
  const root = path.resolve(__dirname, '../..');
  const python = process.env.CODETRUST_PYTHON;
  if (!python) throw new Error('Set CODETRUST_PYTHON to the configured project interpreter.');
  const out = process.env.CODETRUST_BROWSER_OUTPUT || '/tmp/codetrust-s08-browser';
  fs.mkdirSync(out, { recursive: true });
  const child = spawn(python, ['-u', path.join(__dirname, 'browser_server.py')], {
    cwd: root, env: { ...process.env, PYTHONPATH: path.join(root, 'codetrust') }, stdio: ['ignore', 'pipe', 'inherit'] });
  let browser;
  try {
    const url = await Promise.race([
      new Promise((resolve, reject) => {
        let output = '';
        child.stdout.on('data', data => { output += data; const match = output.match(/http:\/\/127\.0\.0\.1:\d+/); if (match) resolve(match[0]); });
        child.once('exit', code => reject(new Error(`Fixture server exited: ${code}`)));
      }),
      new Promise((_, reject) => { const t=setTimeout(()=>reject(new Error('Server startup timed out')), 10000); t.unref(); }),
    ]);
    browser = await chromium.launch({ executablePath: process.env.CODETRUST_CHROME || '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, acceptDownloads: true });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('dialog', dialog => dialog.accept(dialog.type() === 'prompt' ? 'Không phù hợp với ý định reviewer.' : undefined));
    await page.goto(url);
    await page.click('#repair-sample-button');
    await page.waitForFunction(() => state.files.length === 1 && state.files[0].path === 'clamp.py');
    await page.click('#analyze-button');
    await page.waitForFunction(() => state.review?.statements.length > 0);
    const parent = await page.evaluate(() => state.review);
    const s = parent.statements.find(s => s.kind === 'return' && s.text.includes('`x`'));
    await page.locator(`[data-statement="${s.id}"][data-status="confirmed"]`).evaluate(button => button.closest('details').open=true);
    await page.locator(`[data-statement="${s.id}"][data-status="confirmed"]`).click();
    await page.waitForFunction(id=>state.review.statements.find(s=>s.id===id).validation.status==='confirmed', s.id);
    await page.fill('#contract-pre', 'hi >= 0');
    await page.fill('#contract-post', '0 <= __return__ <= hi');
    await page.click('#add-contract');
    await page.waitForSelector('[data-approve]');
    await page.check('[data-approve]');
    await page.click('#run-checks');
    await page.waitForFunction(()=>state.review.derived_checks?.[0]?.result?.status==='counterexample', { timeout: 30000 });
    const before = await page.evaluate(()=>state.review.derived_checks[0].result);
    async function propose() {
      const count=await page.evaluate(()=>state.review.repairs?.length || 0);
      await page.check('#repair-ai-consent');
      await page.click('#propose-repair');
      await page.waitForFunction(count=>(state.review.repairs?.length || 0)>count, count);
    }
    await propose();
    await page.locator('[data-reject-repair]').first().click();
    await page.waitForFunction(()=>state.review.repairs[0].status==='rejected');
    await propose();
    const proposed = await page.evaluate(()=>state.review.repairs.at(-1));
    assert.match(proposed.diff, /\+    return min/);
    await page.locator('.toast').waitFor({state:'detached'});
    const screenshots=[];
    for (const width of [1440, 768, 390]) {
      await page.setViewportSize({ width, height: 1000 });
      await page.locator('#repair-panel').scrollIntoViewIfNeeded();
      const file=path.join(out, `repair-${width}.png`);
      await page.screenshot({ path:file, fullPage:true });
      screenshots.push(file);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth), false, `Overflow at ${width}`);
    }
    await page.setViewportSize({ width: 1440, height: 1000 });
    await page.locator('[data-apply-repair]').first().click();
    await page.waitForFunction(id=>state.review?.parent_review_id===id,parent.id);
    const next = await page.evaluate(()=>state.review);
    assert.equal(next.crosshair.status,'not_run');
    assert.equal(next.acceptance_criteria,parent.acceptance_criteria);
    assert.ok(next.statements.every(s=>s.validation.status==='pending'));
    const target=next.statements.find(s=>s.kind==='return' && s.text.includes('min'));
    await page.locator(`[data-statement="${target.id}"][data-status="confirmed"]`).click();
    await page.waitForFunction(id=>state.review.statements.find(s=>s.id===id).validation.status==='confirmed',target.id);
    await page.locator('[data-draft-goal]').click();
    await page.click('#add-contract');
    await page.waitForSelector('[data-approve]');
    await page.check('[data-approve]');
    await page.click('#run-checks');
    await page.waitForFunction(()=>state.review.repair_verification?.status==='checked_within_bounds', { timeout:30000 });
    const after=await page.evaluate(()=>state.review.derived_checks[0].result);
    assert.ok(['confirmed_all_paths','no_counterexample_found'].includes(after.status));
    await page.locator('[data-open-review]').filter({hasText:'Xem phiên cha'}).click();
    await page.waitForFunction(id=>state.review.id===id,parent.id);
    assert.equal(await page.evaluate(()=>state.review.files[0].content),parent.files[0].content);
    await page.locator('[data-open-review]').filter({hasText:'Mở vòng'}).click();
    await page.waitForFunction(id=>state.review.id===id,next.id);
    const downloaded=page.waitForEvent('download');
    await page.click('#export-review');
    const download=await downloaded; const exportPath=path.join(out,'review.json'); await download.saveAs(exportPath);
    const exported=JSON.parse(fs.readFileSync(exportPath,'utf8'));
    assert.equal(exported.parent_review_id,parent.id);
    assert.equal(exported.required_checks[0].status,after.status);
    assert.deepEqual(errors,[]);
    const evidence={ at:new Date().toISOString(), model:'deterministic test fixture; not a real LLM',
      crosshair:'0.0.113', parent_id:parent.id, child_id:next.id, parent_hash:parent.snapshot_sha256,
      child_hash:next.snapshot_sha256, candidate_hash:proposed.candidate_sha256,
      before, after, checked:['proposal','reject','diff','apply','pending child','revalidation','contract approval','real CrossHair','parent/child navigation','JSON export','no page errors','no overflow at 1440/768/390'], screenshots };
    fs.writeFileSync(path.join(out,'evidence.json'),JSON.stringify(evidence,null,2));
    console.log(JSON.stringify(evidence,null,2));
  } finally {
    if(browser) await browser.close();
    child.kill('SIGTERM');
    if(child.exitCode===null) await once(child,'exit');
  }
})().catch(error=>{ console.error(error); process.exitCode=1; });
