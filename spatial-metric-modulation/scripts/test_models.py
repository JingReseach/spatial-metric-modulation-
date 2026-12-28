"""Optional local browser smoke test (requires Playwright and Chromium).
Run: python -m pip install playwright; python -m playwright install chromium
Then: python scripts/test_models.py
"""
from pathlib import Path
import math
import csv
import os
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
summary = {(r["model"],r["mode"]):r for r in csv.DictReader((root/"data/summary.csv").open())}
def close(actual,expected):
    assert math.isclose(actual,float(expected),rel_tol=1e-8,abs_tol=1e-10), (actual,expected)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path=os.getenv("CHROMIUM_PATH") or None, args=["--no-sandbox"])
    for model in ["pure","scaled-earth-moon","full-scale-earth-moon"]:
        page=browser.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto((root/"models"/(model+".html")).as_uri())
        page.wait_for_function("window.modelTest !== undefined")
        if model=="pure":
            row=summary[(model,"uniform")]
            result=page.evaluate("window.modelTest.compute(.999,.05)")
            close(result["L"],row["final_length_m"])
            close(result["reduction"]*100,row["reduction_percent"])
            assert page.locator("#pct").inner_text()=="95.52%"
            page.locator("#b1").fill("0.4")
            page.locator("#b1").press("Tab")
            assert page.locator("#pct").inner_text()!="95.52%"
            page.locator("#lang").click()
            assert page.locator("html").get_attribute("lang")=="zh-CN"
        else:
            for mode in ["adaptive","fixed"]:
                row=summary[(model,mode)]
                result=page.evaluate("m => ({length:window.modelTest.length(.05,m),initial:window.modelTest.base[m],R:window.modelTest.R(.05,m)})",mode)
                close(result["length"],row["final_length_m"])
                close(result["initial"],row["initial_length_m"])
                close(result["R"],row["reduction_percent"])
                page.locator(f'[data-mode="{mode}"]').click()
                assert page.locator("#R").inner_text()==f'{float(row["reduction_percent"]):.2f}%'
            page.locator("#initial").click()
            assert page.locator("#R").inner_text()=="0.00%"
            page.locator("#final").click()
            assert page.locator("#R").inner_text()=="5.09%"
            page.locator("#lang").click()
            assert page.locator("html").get_attribute("lang")=="zh-CN"
        assert not errors,errors
        print(f"PASS {model}: HTML loads, numerical output, controls, Chinese language, no JavaScript errors.")
        page.close()
    page=browser.new_page(viewport={"width":390,"height":844})
    page.goto((root/"index.html").as_uri())
    assert page.locator(".open").count()==3
    for element in page.locator("a[href], img[src]").all():
        src=element.get_attribute("href") or element.get_attribute("src")
        assert (root/src).is_file(),src
    print("PASS landing page: all local links and images exist.")
    browser.close()
