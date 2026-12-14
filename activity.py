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
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="180" viewBox="0 0 840 180">
<title>{period}. {sum(counts)} contributions across {active} active days. Peak month: {peak}.</title>
<rect width="840" height="180" rx="14" fill="#07382f"/>
<g font-family="Helvetica Neue,Arial,sans-serif" fill="#c6e7dc" font-size="18">
<text x="28" y="40" font-size="21"><tspan fill="#f3fff8" font-weight="bold">{sum(counts)} contributions</tspan> · {active} active days</text>
<text x="812" y="40" text-anchor="end">{period}</text>"""]
for i, (month, v) in enumerate(zip(months, values)):
    x = 57 + i * 66
    height = max(2, round(v * 56 / peak)) if v else 0
    best = v == peak and peak > 0
    color = '#b7fc86' if best else '#51b994'
    svg.append(f"""<g text-anchor="middle">
<title>{month:%B %Y}: {v} contributions</title>
<rect x="{x-17}" y="{134-height}" width="34" height="{height}" rx="3" fill="{color}"/>
<text x="{x}" y="161">{month:%b}</text></g>""")
    if best:
        svg.append(f'<text x="{x}" y="71" text-anchor="middle" fill="{color}" font-weight="bold">{v}</text>')
svg.append('</g></svg>')
Path('assets/activity.svg').write_text('\n'.join(svg)+'\n')
