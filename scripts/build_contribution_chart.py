"""Draw a weekly activity trace from the public GitHub contribution calendar."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

USER = "Adil307"
ASSET = Path(__file__).resolve().parents[1] / "assets/contributions-live.svg"


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        cell = dict(attrs)
        if tag == "td" and "data-date" in cell and "data-level" in cell:
            day = date.fromisoformat(cell["data-date"])
            level = int(cell["data-level"])
            if not 0 <= level <= 4 or day in self.days:
                raise ValueError("Unexpected calendar cell")
            self.days[day] = level > 0


def render(html):
    calendar = Calendar()
    calendar.feed(html)
    days = calendar.days
    if len(days) < 360 or (max(days) - min(days)).days + 1 != len(days):
        raise ValueError("Incomplete calendar")
    first, last = min(days), max(days)
    weeks = []
    for offset in range(0, len(days), 7):
        weeks.append(sum(days.get(first + timedelta(days=i), False)
                         for i in range(offset, min(offset + 7, len(days)))))
    points = [(56 + i * 888 / (len(weeks) - 1), 225 - count * 16)
              for i, count in enumerate(weeks)]
    trace = "M" + " L".join(f"{x:.1f},{y}" for x, y in points)
    ticks = "".join(f'<path d="M56 {225-n*16}h888" stroke="#263544"/><text x="34" y="{230-n*16}" fill="#a8b6c5">{n}</text>'
                    for n in (0, 3, 7))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 288" role="img" aria-labelledby="title desc">
<title id="title">Weekly activity on GitHub</title>
<desc id="desc">{sum(days.values())} active days between {first} and {last}. Each point counts active days in a seven-day period starting {first}. The last period may be shorter.</desc>
<defs>
  <linearGradient id="fill" x2="0" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#5cd9cd" stop-opacity=".38"/><stop offset="1" stop-color="#5cd9cd" stop-opacity=".03"/></linearGradient>
</defs>
<style>
text{{font-family:system-ui,sans-serif}}
@media (prefers-reduced-motion:no-preference){{
  .ink{{stroke-dasharray:1;animation:draw 2.4s cubic-bezier(.22,.61,.36,1) both}}
  @keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
}}
</style>
<rect width="1000" height="288" rx="18" fill="#101924"/>
<g transform="translate(40 0)"><text y="42" fill="#77dcd1" font-size="16" letter-spacing="2">GITHUB ACTIVITY</text>
<text y="83" fill="#f1f5f9" font-size="31" font-weight="650">Active days per week</text></g>
<text x="944" y="76" text-anchor="end" fill="#a9bbca" font-size="20">{sum(days.values())} active days in this period</text>
{ticks}
<path d="{trace} L944,225 H56 Z" fill="url(#fill)"/>
<path d="{trace}" stroke="#48877f" fill="none" stroke-width="2"/>
<path class="ink" pathLength="1" d="{trace}" stroke="#80eadc" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
<g fill="#b5c1ce" font-size="16"><text x="56" y="261">{first:%d %b %Y}</text><text x="944" y="261" text-anchor="end">{last:%d %b %Y}</text></g>
</svg>'''


if __name__ == "__main__":
    request = Request(f"https://github.com/users/{USER}/contributions",
                      headers={"User-Agent": "Adil307-profile"})
    with urlopen(request, timeout=25) as response:
        chart = render(response.read().decode())
    ASSET.write_text(chart, encoding="utf-8")
