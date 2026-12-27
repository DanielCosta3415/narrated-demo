"""Offline browser checks for the P01 tool. Requires the optional local runtime."""
import json
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = os.environ.get("NARRATED_DEMO_RUNTIME")

SCRIPT = r"""
const fs = require("fs"), path = require("path"), assert = require("assert").strict;
const rt = JSON.parse(fs.readFileSync(process.env.NARRATED_DEMO_RUNTIME,"utf8").replace(/^\uFEFF/,""));
process.env.PLAYWRIGHT_BROWSERS_PATH = rt.browsers;
const {chromium} = require(path.join(rt.node_deps,"node_modules","playwright"));
(async () => {
  const browser = await chromium.launch({args:["--disable-gpu"]});
  try {
    const p = await browser.newPage({offline:true,viewport:{width:390,height:840}});
    p.setDefaultTimeout(5000);
    const errors = [];
    p.on("pageerror",e=>errors.push(e.message));
    await p.goto(require("url").pathToFileURL(path.resolve("tools/review.html")).href);
    const clip = {name:"private.webm",mimeType:"video/webm",buffer:fs.readFileSync(0)};
    await p.click("#compare");
    assert(await p.locator("#fileA").evaluate(e=>e===document.activeElement));
    await p.setInputFiles("#fileA",clip);
    await p.press("#blind","Enter");
    await p.waitForSelector("#play");
    assert(await p.isDisabled("#save"));
    await p.click("#play");
    await p.waitForFunction(()=>document.querySelector("#a").currentTime>1.0);
    await p.press("#mark","Enter");
    assert.equal(await p.locator("#marks li").count(),1);
    await p.selectOption("#guess","A");
    await p.click("#lock");
    const [download] = await Promise.all([p.waitForEvent("download"),p.click("#save")]);
    const raw = fs.readFileSync(await download.path(),"utf8");
    assert(!raw.includes("private"));
    const data = JSON.parse(raw);
    assert.equal(data.control.shift_ms,240);
    assert.equal(data.control.distinguished,data.control.answer==="A");
    assert(data.observations[0].time_ms>0);
    assert.equal(data.observations[0].audio_side,"A");
    await p.click("#undo");
    await p.click("#reset");
    await p.setInputFiles("#fileA",clip);
    await p.setInputFiles("#fileB",clip);
    await p.click("#compare");
    await p.waitForSelector("#play");
    const count = async n => assert.equal(await p.locator("#marks li").count(),n,
      await p.textContent("#status"));
    await p.click("#mark");
    await count(0);
    await p.selectOption("#impact","NOT_VERIFIED");
    await p.click("#mark");
    await count(1);
    await p.selectOption("#impact","Sem falha observada");
    await p.click("#next");
    assert.equal(await p.locator("#seek").inputValue(),"1");
    await p.selectOption("#side","B");
    await p.selectOption("#dimension","Fidelidade vocal");
    await p.click("#play");
    await p.waitForFunction(()=>document.querySelector("#a").currentTime>1.6);
    await p.click("#mark");
    await count(1);
    assert(await p.locator("#listen").evaluate(e=>e===document.activeElement));
    await p.selectOption("#listen","B");
    await p.click("#mark");
    await count(1);
    await p.click("#back");
    await p.click("#play");
    await p.waitForFunction(()=>document.querySelector("#a").currentTime>1.5);
    await p.click("#mark");
    await count(2);
    await p.click("#back");
    await p.click("#mark");
    await count(2);
    const [pair] = await Promise.all([p.waitForEvent("download"),p.click("#save")]);
    const report = JSON.parse(fs.readFileSync(await pair.path(),"utf8"));
    assert.equal(report.observations[1].audio_side,"B");
    assert(report.NOT_VERIFIED.A.includes("Fidelidade facial"));
    assert(report.NOT_VERIFIED.A.includes("Fidelidade vocal"));
    assert(!report.NOT_VERIFIED.B.includes("Fidelidade vocal"));
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    assert.deepEqual(errors,[]);
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
"""


class Review(unittest.TestCase):
    @unittest.skipUnless(RUNTIME, "Provide NARRATED_DEMO_RUNTIME for Chromium")
    def test_review(self):
        rt = json.loads(Path(RUNTIME).read_text(encoding="utf-8-sig"))
        media = subprocess.check_output([
            rt["ffmpeg"], "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=160x90",
            "-f", "lavfi", "-i", "sine", "-t", "3", "-c:v", "libvpx", "-c:a",
            "libopus", "-f", "webm", "-live", "0", "pipe:1"], timeout=20)
        subprocess.run([rt["node"], "-e", SCRIPT], input=media, cwd=ROOT, check=True, timeout=40)
