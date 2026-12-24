import csv
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    engine = os.getenv("BROWSER", "chromium")
    browser = pw[engine].launch(executable_path=os.getenv("CHROME_PATH") if engine == "chromium" else None)
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(20000)
    page.goto(Path(__file__).with_name('index.html').as_uri())
    assert not errors, errors
    page.evaluate("document.fonts.ready")
    assert page.evaluate("""() => [...document.fonts].some(
      f => f.family.includes('Manrope') && f.status === 'loaded')""")
    for selector in ['h1', 'button', 'select', 'svg text', '.value', 'summary', 'footer', 'td']:
        assert 'Manrope' in page.locator(selector).first.evaluate('(e) => getComputedStyle(e).fontFamily')
    for width in [360, 768, 1280]:
        page.set_viewport_size({'width': width, 'height': 900})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    for s in range(1,23):
        page.click('#station'+str(s))
        assert page.locator('#chart circle').count()
    page.click('#station14')
    page.select_option('#overlay','1')
    page.check('#match')
    assert 'shared calendar months' in page.inner_text('#annotation')
    assert 'Only readings' in page.inner_text('#annotation')
    page.uncheck('#match')
    page.select_option('#overlay','forest')
    page.set_viewport_size({'width':360,'height':800})
    page.select_option('#site','5')
    assert 'Pobuzke' in page.inner_text('#place')
    page.select_option('#site','14')
    page.set_viewport_size({'width':1280,'height':900})
    for i in range(6):
        page.select_option('#metric',str(i))
        assert page.locator('#chart circle').count()
    page.select_option('#from','2021')
    page.select_option('#to','2018')
    assert page.input_value('#from') == '2018'
    with page.expect_download() as event:
        page.click('#download')
    with event.value.path().open() as f:
        rows = list(csv.reader(f))[1:]
        assert len(rows) == 2861
    page.click("#about")
    page.click("#example")
    assert "147 shared" in page.inner_text("#annotation")
    assert "8.6088" in page.inner_text("#summary")
    page.uncheck("#match")
    assert "8.9123" in page.inner_text("#summary")
    page.click('#compare')
    assert '5 of 6' in page.inner_text('#finding')
    page.select_option('#weight','station')
    assert '26.672' in page.inner_text('#results')
    page.select_option('#weight','reading')
    for year in range(2016,2022):
        page.select_option('#period',str(year))
        assert page.locator('.best').count()==6
    with page.expect_download() as event:
        page.click('#export')
    with event.value.path().open() as f:
        rows = list(csv.reader(f))[1:]
        assert rows and all(r[0].startswith('2021') for r in rows)
    page.click('#explore')
    page.click('#openImport')
    def upload(text):
        page.set_input_files('#file', {'name':'demo.csv','mimeType':'text/csv','buffer':text.encode()})
    upload('id,date,NO3\n14,2018-02-29,3')
    page.wait_for_selector('#message:text("Import failed")')
    upload('id,date,NO3\n14,2018-02-02,3\n14,2018-03-01,5')
    page.wait_for_selector('#restore')
    assert page.inner_text('#summary').find('4') >= 0
    assert not page.is_visible('#compare')
    assert page.locator('#chart circle').count()>=1
    with page.expect_download() as event:
        page.click('#download')
    assert event.value.path().read_text().splitlines() == ['id,date,NO3','14,2018-02-02,3','14,2018-03-01,5']
    page.click('#restore')
    assert page.is_visible('#compare')
    assert not errors, errors
    from datetime import date, timedelta
    from time import perf_counter
    from hashlib import sha256
    from river_atlas import compare_months, read_data

    page.click("#study")
    result=compare_months(read_data(),14,13,'O2')
    assert str(result['shared_months']) in page.inner_text('#pairStats')
    assert f"{result['mean_difference']:+.4f}" in page.inner_text('#pairStats')
    assert f"{result['mean_without_that_month']:+.4f}" in page.inner_text('#sensitivity')
    assert page.input_value('#inspect') == result['largest_absolute_gap_month']
    assert '2009-12-08' in page.inner_text('#gapDetail') and '63' in page.inner_text('#gapDetail')
    page.select_option('#inspect','2006-07')
    page.click('#extreme')
    assert 'Dec 2009' in page.inner_text('#gapDetail')
    page.click('#swap')
    assert '-0.0791' in page.inner_text('#pairStats')
    page.click('#station1')
    page.select_option('#overlay','5')
    assert "no months" in page.inner_text('#pairHint')
    page.click('#station14')
    with page.expect_download() as event:
        page.click('#download')
    assert sha256(event.value.path().read_bytes()).hexdigest() == '55a9595fc0499692af38d0162187201fd236acb9731c98f415842b83639e4225'
    requests=[]
    page.on("request", lambda req: requests.append(req.url))
    # Run the first contribution exercise straight from the guide.
    guide = Path(__file__).with_name("CONTRIBUTING.md").read_text(encoding="utf-8")
    sample = guide.split("```csv\n", 1)[1].split("```", 1)[0]
    page.click("#openImport")
    upload(sample)
    page.wait_for_selector('#restore')
    for metric, mean, count in [('0', 9.0, '2'), ('1', 1.1, '1')]:
        page.select_option('#metric', metric)
        row = page.locator('#annual tbody tr').filter(has_text='2020')
        cells = row.locator('td').all_text_contents()
        assert float(cells[-2]) == mean and cells[-1] == count, cells
    page.click('#restore')
    page.click('#openImport')
    upload('id,date,CL\n1,2023-01-01,4\n1,2023-01-01,5')
    page.wait_for_selector('#message:text("Duplicate")')
    upload('id,date,CL,"field ""A""; note, label"\n1,2023-01-01,,"near,bank"\n2,2023-02-01,7,"river"')
    page.wait_for_selector('#restore')
    assert page.input_value('#site')=='2'
    assert page.input_value('#metric')=='5'
    page.click('#openImport')
    text='id,date,O2\n'+'\n'.join(f'1,{date(1990,1,1)+timedelta(days=i)},{i%15}' for i in range(10000))
    start=perf_counter()
    upload(text)
    page.wait_for_selector('#status:text("10000")')
    print('10,000 sample import in seconds',round(perf_counter()-start,3))
    page.click('#records summary')
    assert page.locator('#rows tbody tr').count()==50
    page.click('#nextPage')
    assert '51–100' in page.inner_text('#pageCount')
    page.click('#restore')
    assert not requests, requests
    # v0.5.0 — exercise the same calendar as the Python reference test.
    page.click('#station14')
    page.select_option('#metric','0')
    page.click('#findPairs')
    page.select_option('#rank','dates')
    page.fill('#searchSite','nothing-matches')
    assert 'No results' in page.inner_text('#findCount')
    page.fill('#searchSite','13')
    assert page.locator('#matches button').count() == 1
    assert page.get_by_role("button", name="141 shared dates").count() == 1
    page.click('#matches button')
    assert page.is_checked('#exact') and page.is_disabled('#match')
    assert '141 matching dates across 139 of 147' in page.inner_text('#basis')
    assert '+0.0964' in page.inner_text('#pairStats')
    page.evaluate('window.print = () => {window.reportText = document.querySelector("#printSheet").textContent}')
    page.click('#printPair')
    assert 'Same dates only' in page.evaluate('window.reportText')
    assert not page.inner_text('#printSheet')
    page.click('#swap')
    assert '-0.0964' in page.inner_text('#pairStats')
    page.click('#toggleDate')
    assert '-0.0791' in page.inner_text('#pairStats')
    page.click('#findPairs')
    page.keyboard.press('Escape')
    assert page.locator('#findPairs').evaluate('(e) => document.activeElement === e')
    page.click('#openImport')
    upload('id,date,O2\n1,2020-02-29,0\n2,2020-02-28,4\n3,2020-02-29,2')
    page.wait_for_selector('#restore')
    page.click('#station1')
    page.select_option('#overlay','2')
    page.check('#exact')
    assert 'No readings on the same date' in page.inner_text('#pairHint')
    assert page.is_hidden('#printPair')
    for width in (320,390,768,1440):
        page.set_viewport_size({'width':width,'height':700})
        page.click('#findPairs')
        assert page.locator('#finder').evaluate('(e)=> e.scrollWidth <= e.clientWidth+1')
        assert page.locator('#matches button:disabled').count()==1
        page.keyboard.press('Escape')
    page.select_option('#overlay','3')
    assert '141' not in page.inner_text('#basis')
    assert '-2' in page.inner_text('#pairStats')
    page.click('#printPair')
    assert 'Local CSV' in page.evaluate('window.reportText')
    page.click('#restore')
    assert not page.is_checked('#exact')
    # Reproduce the public classroom example through the actual import controls.
    page.click("#openImport")
    upload(Path(__file__).with_name("examples").joinpath("field.csv").read_text())
    page.wait_for_selector("#restore")
    page.click("#station1")
    page.select_option("#overlay", "2")
    assert "+1" in page.inner_text("#pairStats")
    page.check("#exact")
    assert "-0.5" in page.inner_text("#pairStats")
    page.click("#restore")
    assert not requests and not errors, (requests, errors)
    browser.close()
    print('Browser checks passed')
