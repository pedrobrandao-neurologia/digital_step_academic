/* Coleta de ponta a ponta com sensores simulados (node tests/collect.js) — requer servidor em http://localhost:8080 */
const { chromium } = require('playwright');
const path = require('path');
const assert = require('assert');

(async () => {
  const browser = await chromium.launch();
  const run = async (name, ctxOpts, iosSign, shot) => {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, locale: 'pt-BR', ...ctxOpts });
    const page = await ctx.newPage();
    const errors = []; page.on('pageerror', (e) => errors.push(e.message));
    await page.goto('http://localhost:8080/index.html', { waitUntil: 'load' });
    await page.evaluate((sign) => {
      if (DeviceMotionEvent.requestPermission) DeviceMotionEvent.requestPermission = async () => 'granted';
      const s = window.GaitAnalysis.simulate({ duration: 60, stepTime: 0.56, stepCV: 0.02, vertExcursion: 0.036, iosSign: sign, seed: 3 }).samples;
      let i = 0; const t0 = performance.now();
      setInterval(() => { const el = (performance.now() - t0) / 1000; while (i < s.length && s[i].t - s[0].t <= el) { const x = s[i++]; const e = new Event('devicemotion'); Object.defineProperties(e, { accelerationIncludingGravity: { value: { x: x.ax, y: x.ay, z: x.az } }, rotationRate: { value: { beta: x.gx, gamma: x.gy, alpha: x.gz } }, timeStamp: { value: x.t * 1000 } }); window.dispatchEvent(e); } }, 8);
    }, iosSign);
    await page.click('#startBtn', { force: true }).catch(() => {});
    assert(await page.isDisabled('#startBtn'), 'coleta bloqueada antes do teste de sensores');
    await page.click('#testBtn');
    await page.waitForFunction(() => !document.getElementById('startBtn').disabled, null, { timeout: 8000 });
    await page.fill('#height', '170');
    await page.click('#delaySeg button[data-value="3"]');
    await page.click('#durationSeg button[data-value="20"]');
    await page.click('#startBtn');
    await page.waitForSelector('#sheet.open');
    assert.strictEqual(await page.evaluate(() => document.activeElement.id), 'stopBtn', 'foco no painel');
    if (shot) { await page.waitForTimeout(6000); await page.screenshot({ path: path.join(__dirname, shot) }); }
    await page.waitForSelector('#resultsSection:not(.hidden)', { timeout: 40000 });
    const r = await page.evaluate(() => { const s = window.MarchaKin.state; return { ios: s.results.participant.isIOS, ay: s.samples.reduce((a, x) => a + x.ay, 0) / s.samples.length, cad: s.results.metrics.cadence, hint: !document.getElementById('iosInstallHint').classList.contains('hidden') }; });
    console.log(name, r);
    assert(r.ay > 5, 'gravidade com sinal W3C no registro');
    assert(Math.abs(r.cad - 107) < 4, 'cadência recuperada');
    assert.deepStrictEqual(errors, []);
    await ctx.close();
    return r;
  };
  const a = await run('Android', { userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Mobile Safari/537.36' }, false, 'shot-collect.png');
  assert(!a.ios && !a.hint, 'Android não é tratado como iOS');
  const i = await run('iPhone', { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', colorScheme: 'dark' }, true, 'shot-collect-dark.png');
  assert(i.ios && i.hint, 'iPhone reconhecido');
  await browser.close();
  console.log('coleta OK');
})().catch((e) => { console.error(e); process.exit(1); });
