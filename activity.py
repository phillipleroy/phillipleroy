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
stats = [(sum(counts),'Contributions'),(sum(c>0 for c in counts),'Active days'),(peak,'Best month')]
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="365" viewBox="0 0 1000 365">
<title>GitHub activity, {period}. {sum(counts)} contributions across {stats[1][0]} active days.</title>
<defs><linearGradient id="bar" x2="0" y2="1"><stop stop-color="#6ce7ae"/><stop offset="1" stop-color="#22886e"/></linearGradient></defs>
<rect width="1000" height="365" rx="22" fill="#042d28"/>
<g font-family="Helvetica Neue,Arial,sans-serif" fill="#b9e8d8" font-size="21">
<text x="40" y="46" fill="#b7fc86" letter-spacing="3" font-weight="bold">GITHUB ACTIVITY</text>
<text x="960" y="46" text-anchor="end">{period}</text>
<path d="M40 69H960 M336 89v48 M650 89v48 M40 304H960" stroke="#347062" fill="none"/>"""]
for x,(number,label) in zip([40,365,680],stats):
    svg.append(f'<text x="{x}" y="128"><tspan fill="#f3fff8" font-weight="bold" font-size="44">{number}</tspan><tspan dx="12">{label}</tspan></text>')
for i,(month,v) in enumerate(zip(months,values)):
    x = 82+i*76
    height = round(v*112/max(peak,1),2)
    color = '#b7fc86' if v==peak and peak else 'url(#bar)'
    svg.append(f"""<g text-anchor="middle">
<rect x="{x-24}" y="{304-height:.2f}" width="48" height="{height}" rx="5" fill="{color}"/>
<text x="{x}" y="{293-height:.2f}" fill="#f3fff8">{v}</text>
<text x="{x}" y="339">{month:%b}</text></g>""")
svg.append('</g></svg>')
Path('assets/activity.svg').write_text('\n'.join(svg)+'\n')
