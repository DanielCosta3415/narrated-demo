"""Desktop contract tests. Pass runtime.json to include local Chromium recordings."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/narrated-demo"
SKILL = PLUGIN / "skills/narrated-demo"
FIXTURE = SKILL / "assets/fixture.html"
SPEC = importlib.util.spec_from_file_location("capture_self_test", PLUGIN / "app/self_test.py")
demo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(demo)
runtime = None


class DesktopCapture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="capture ação ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def test_reserve_before_writing(self):
        first = self.root / "first"
        demo.reserve_output(first)
        plan = first / "plan.json"
        plan.write_bytes(b"preserved")
        with self.assertRaisesRegex(FileExistsError, "pasta nova"):
            demo.reserve_output(first)
        demo.reserve_output(self.root / "second")
        self.assertEqual(plan.read_bytes(), b"preserved")

    def test_desktop_plans(self):
        node = runtime["node"] if runtime else "node"
        subprocess.run([node, "--input-type=module", "-e", """
            import assert from 'node:assert/strict';
            import { validatePlan, loadPlan } from './scripts/cutaway/plan.mjs';
            const wait = { action: 'wait' };
            const plan = { url: 'https://example.invalid', steps: [wait] };
            assert.equal(validatePlan(plan).viewport.width, 1440);
            assert.throws(() => validatePlan({ ...plan, steps: [{...wait, expectValidation: {}}] }),
                /expectValidation requires/);
            for (const url of ['https://', 'file:', 'http://:12', 'https:example', 'bad'])
                assert.throws(() => validatePlan({ ...plan, url }), /valid absolute/);
            assert.throws(() => validatePlan({ ...plan, device: 'Pixel 7' }), /desktop/);
            for (const action of ['tap', 'swipe'])
                assert.throws(() => validatePlan({ ...plan, steps: [{action}] }), /unsupported action/);
            const upload = file => ({ ...plan, steps: [{action:'upload', selector:'#file', file}] });
            for (const file of [[], '', ['  '], [null], [['a']]])
                assert.throws(() => validatePlan(upload(file)), /path/);
            const { writeFile } = await import('node:fs/promises');
            const name = process.argv[1];
            await writeFile(name, JSON.stringify(upload('missing.txt')));
            await assert.rejects(loadPlan(name), /not found/);
            await writeFile(name, JSON.stringify(upload('plan.json')));
            assert.deepEqual((await loadPlan(name)).steps[0].file, [name]);
            await writeFile(name, JSON.stringify({...plan, url:'file:./example.html'}));
            assert.ok((await loadPlan(name)).url.endsWith('/example.html'));
        """, str(self.root / "plan.json")], cwd=SKILL, check=True)

    def record(self, html, expected_error=None):
        if not runtime:
            self.skipTest("Pass runtime.json for Chromium tests")
        page = self.root / "fixture.html"
        page.write_text(html, encoding="utf-8")
        plan = self.root / "plan.json"
        plan.write_text(json.dumps(demo.fixture_plan(page)), encoding="utf-8")
        output = self.root / "recording"
        run = subprocess.run([runtime["node"], SKILL / "scripts/capture.mjs",
                              plan, output, runtime["node_deps"], "pt-BR"],
                             env=dict(os.environ, PLAYWRIGHT_BROWSERS_PATH=runtime["browsers"]),
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
        self.assertEqual(run.returncode == 0, expected_error is None, run.stderr)
        timeline = json.loads((output / "timeline.json").read_text(encoding="utf-8"))
        if expected_error:
            self.assertEqual(timeline["status"], "failed")
            self.assertIn(expected_error, timeline["error"])
            self.assertEqual(len(timeline["steps"]), 1)
        return timeline

    def test_validation_and_confirmation(self):
        timeline = self.record(FIXTURE.read_text(encoding="utf-8"))
        self.assertEqual(timeline["status"], "complete")
        self.assertEqual(timeline["points"][0]["t"], 0)
        self.assertEqual(len(timeline["steps"]), 3)
        self.assertEqual(timeline["steps"][0]["validation"], {"label": "Descrição", "resultEmpty": True})
        self.assertTrue(timeline["validationMessages"][0]["messages"][0]["message"].strip())

    def test_missing_required_stops_before_typing(self):
        self.record(FIXTURE.read_text(encoding="utf-8").replace(" required", ""), "missing required-field")

    def test_stale_result_stops_before_typing(self):
        self.record(FIXTURE.read_text(encoding="utf-8").replace('role="status">', 'role="status">Antigo'),
                    "unexpected result")

    def test_keyboard_validation_and_one_submit(self):
        if not runtime:
            self.skipTest("Pass runtime.json for Chromium tests")
        subprocess.run([runtime["node"], "--input-type=module", "-e", """
            import assert from 'node:assert/strict';
            import { createRequire } from 'node:module';
            const { chromium } = createRequire(process.argv[1])('playwright');
            const browser = await chromium.launch({channel:'chromium'});
            try {
                const page = await browser.newPage({locale:'pt-BR'});
                await page.goto(process.argv[2]);
                await page.evaluate(() => {
                    window.submitCount = 0;
                    document.addEventListener('submit', () => window.submitCount++);
                });
                const input = page.getByLabel('Descrição');
                await page.keyboard.press('Tab');
                assert.ok(await input.evaluate(el => document.activeElement === el));
                await page.keyboard.press('Enter');
                assert.ok(await input.evaluate(el => el.validity.valueMissing && document.activeElement === el));
                assert.equal(await page.evaluate(() => window.submitCount), 0);
                await page.keyboard.insertText('Ação');
                await page.keyboard.press('Enter');
                assert.equal(await page.evaluate(() => window.submitCount), 1);
                assert.equal(await page.getByRole('status').textContent(), 'Pedido fictício salvo: Ação');
            } finally {
                await browser.close();
            }
        """, Path(runtime["node_deps"]) / "package.json", FIXTURE.as_uri()],
                       env=dict(os.environ, PLAYWRIGHT_BROWSERS_PATH=runtime["browsers"]),
                       check=True, timeout=60)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].endswith(".json"):
        runtime = json.loads(Path(sys.argv.pop(1)).read_text(encoding="utf-8-sig"))
    unittest.main()
