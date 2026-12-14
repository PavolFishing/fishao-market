import re,json,subprocess,datetime,pathlib
from zoneinfo import ZoneInfo
page=pathlib.Path("index.html")
def update(src,html,day):
    match=re.search(r'<script id="data" type="application/json">(.*?)</script>',html)
    data=json.loads(match[1])
    rows=re.findall(r'"(\d+)":\{price:(\d+),shiny:(\d+),change:(-?\d+)\}',src)
    prices={k:[int(p),int(s)] for k,p,s,c in rows}
    if not (len(rows)==len(prices) and prices.keys()==data['names'].keys() and all(min(v)>0 for v in prices.values())):
        raise ValueError(f"Neúplné alebo zmenené údaje ({len(rows)}). Skontroluj trh a zoznam ID.")
    days=data['days']
    if day in days:
        if days[day]!=prices: raise ValueError("Cena sa počas dňa zmenila, pôvodný záznam zachovaný")
        return html
    if days and prices==days[max(days)]:
        raise ValueError("Všetky ceny zhodné s posledným dňom, skontroluj aktuálnosť.")
    days[day]=prices
    return html[:match.start(1)]+json.dumps(data,separators=(',',':')).replace('<',r'\u003c')+html[match.end(1):]
if __name__ == '__main__':
    day = datetime.datetime.now(
        ZoneInfo('Europe/Bratislava')
    ).date().isoformat()

    url = 'https://www.fishao.net/wiki/market'

    result = subprocess.run(
        ['curl', '-sSL', '--max-time', '45',
         '-w', '\n%{http_code}', url],
        capture_output=True,
        text=True
    )

    result.check_returncode()
    src, status = result.stdout.rsplit('\n', 1)

    print('Datum:', day)
    print('HTTP status:', status)
    print('Velkost odpovede:', len(src))

    if status != '200':
        title = re.search(
            r'<title[^>]*>(.*?)</title>',
            src, re.I | re.S
        )
        if title:
            print('Nazov stranky:', title.group(1).strip()[:200])
        raise SystemExit('Server odmietol poziadavku.')

    page.write_text(update(src, page.read_text(), day))
    print(day, 'OK')
