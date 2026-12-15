"""Generate a profile card from the anonymous public contribution calendar."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
import re
import sys

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.counts, self.day = {}, {}, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'td' and 'data-date' in a:
            self.ids[a['id']] = date.fromisoformat(a['data-date'])
        if tag == 'tool-tip':
            self.day = self.ids.get(a.get('for'))

    def handle_endtag(self, tag):
        if tag == 'tool-tip':
            self.day = None

    def handle_data(self, data):
        if self.day:
            m = re.match(r'(No|[0-9,]+) contributions? on ', data.strip())
            if m:
                self.counts[self.day] = 0 if m[1]=='No' else int(m[1].replace(',',''))

cal = Calendar()
cal.feed(sys.stdin.read())
end = max(cal.counts)
months = [end.replace(day=1)]
for _ in range(11):
    months.insert(0,(months[0]-timedelta(days=1)).replace(day=1))
days = [months[0]+timedelta(days=i) for i in range((end-months[0]).days+1)]
# Fail before writing anything if GitHub changes the calendar markup.
counts = [cal.counts[d] for d in days]
values = [sum(cal.counts[d] for d in days if d.replace(day=1)==m) for m in months]
peak = max(values)
period = f'{months[0]:%b %Y} – {end:%d %b %Y}'
active = sum(c > 0 for c in counts)
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="154" viewBox="0 0 840 154">
<title>Phillip Le-Roy · {period}. {sum(counts)} contributions across {active} active days.</title>
<rect width="840" height="154" rx="14" fill="#06392f"/>
<g font-family="Helvetica Neue,Arial,sans-serif" fill="#cef3df" font-size="17">
<text x="29" y="75" fill="#f3fff8" font-weight="bold" font-size="44" letter-spacing="-1.7">Phillip Le-Roy</text>
<text x="32" y="110" fill="#adf599" font-size="20">Amsterdam, NL</text>
<text x="421" y="38" font-size="18"><tspan fill="#f3fff8" font-weight="bold">{sum(counts)} contributions</tspan> · {active} active days</text>"""]
for i, (month, v) in enumerate(zip(months, values)):
    x = 423 + i * 33
    height = max(3, round(v * 48 / peak)) if v else 2
    best = v == peak and peak > 0
    color = '#b7fc86' if best else '#59c39d' if v else '#427164'
    svg.append(f"""<g>
<title>{month:%B %Y}: {v} contributions</title>
<rect x="{x}" y="{104-height}" width="23" height="{height}" rx="2" fill="{color}"/></g>""")
svg.append(f"""<text x="422" y="132" font-size="15">{months[0]:%b %Y}</text>
<text x="809" y="132" text-anchor="end" font-size="15">{end:%d %b %Y}</text>
</g></svg>""")
Path('assets/activity.svg').write_text('\n'.join(svg)+'\n')
