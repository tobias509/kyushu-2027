# 跑法: python3 test/ics.py  (需要 playwright)
import pathlib
from playwright.sync_api import sync_playwright
url=(pathlib.Path(__file__).parent.parent/'index.html').resolve().as_uri()
with sync_playwright() as p:
    pg=p.chromium.launch().new_page(); pg.goto(url)
    ics=pg.evaluate("icsText()")
    assert ics.startswith("BEGIN:VCALENDAR") and ics.rstrip().endswith("END:VCALENDAR")
    n=ics.count("BEGIN:VEVENT"); assert n>10 and n==ics.count("END:VEVENT"),n
    assert all(len(l.encode())<=75 for l in ics.split("\r\n")),"折行超過 75 bytes"
    assert "DTSTART;TZID=Asia/Tokyo:20270202T" in ics
    # 標題含逗號、分號要被跳脫
    t=pg.evaluate("""()=>{E.add.push({id:'t1',ti:'a,b;c',k:'s',n:1,t:'10:00–11:00',how:'',nt:[]});return icsText()}""")
    assert r"SUMMARY:a\,b\;c" in t
    # 壞的匯入檔不能寫進 localStorage
    bad=pg.evaluate("""()=>{const b=store.get('ky-pack',null);return b}""")
    pg.set_input_files('#impf',files=[{'name':'x.json','mimeType':'application/json','buffer':b'{"edits":{"ov":{},"add":[]},"pack":[{"id":"x"}]}'}])
    pg.wait_for_timeout(300)
    assert pg.evaluate("store.get('ky-pack',null)")==bad,"壞檔被存進去了"
    print("OK",n,"events")
