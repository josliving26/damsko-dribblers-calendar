"""Builds damsko.ics from the FIXTURES list below.

To update: edit FIXTURES (date, kick-off, opponent, pitch), run
    python3 generate.py
then commit and push. Subscribed calendars pick up the change on their next refresh.
"""
from datetime import datetime, timedelta, timezone

# (date, kick-off, opponent, pitch) — from https://footy.netlify.app/fixtures
FIXTURES = [
    ("2026-12-08", "20:40", "AFC Noord", 1),
    ("2026-12-15", "19:00", "De Zevensprong", 1),
    ("2027-01-05", "21:40", "Cargill", 2),
    ("2027-01-19", "21:40", "Team Expat", 2),
    ("2027-01-26", "20:40", "BB United", 1),
    ("2027-02-02", "19:40", "FC De Stalen Neuzen", 2),
]

WARMUP = 20        # minutes before kick-off
MATCH = 25 + 5 + 25  # 2x25 + 5 min half-time
URL = "https://footy.netlify.app/fixtures"
LAT, LON = "52.317039", "4.927521"  # Apple Maps pin for Football Club Amsterdam
# Apple Maps place ID, copied from an event exported from Apple Calendar
MAPKIT_HANDLE = ("CAES7wIIrk0Qu8OU+rnAv5+dARoSCaiHDbuUKEpAEQtt7wnItRNAIoEBCglOZWRlcmxhbmQSAk5MGg1Ob29y"
                 "ZC1Ib2xsYW5kKgxPdWRlci1BbXN0ZWwyFkFtc3RlcmRhbS1EdWl2ZW5kcmVjaHQ6BzExMTQgQkVCB1dpamsgMDBS"
                 "DEJ1aXRlbnNpbmdlbFoBOGIOQnVpdGVuc2luZ2VsIDiKAQdXaWprIDAwKhdGb290YmFsbCBDbHViIEFtc3RlcmRh"
                 "bTIOQnVpdGVuc2luZ2VsIDgyHjExMTQgQkUgQW1zdGVyZGFtLUR1aXZlbmRyZWNodDIJTmVkZXJsYW5kOC9QAVpv"
                 "CjwIu8OU+rnAv5+dARISCaiHDbuUKEpAEQtt7wnItRNAGK5NkAMBmAMBogMRSTlEM0VGRTAzOUY0NTIxQkKiHy4I"
                 "u8OU+rnAv5+dARohChdGb290YmFsbCBDbHViIEFtc3RlcmRhbRAAKgJubEAA")
# Apple only shows the map pin when LOCATION = "<X-TITLE>\n<X-ADDRESS>" (the format Apple Calendar exports itself)
PLACE = "Football Club Amsterdam"
ADDRESS = "Voetbalclub Duivendrecht, Buitensingel 8, 1114 BE Amsterdam, Nederland"
LOC = PLACE + "\\n" + ADDRESS.replace(",", "\\,")
OUT = "damsko.ics"


def fold(line):
    """Fold lines to 75 octets as required by RFC 5545."""
    b = line.encode()
    parts = []
    while len(b) > 75:
        i = 75 if not parts else 74
        while (b[i] & 0xC0) == 0x80:
            i -= 1
        parts.append(b[:i])
        b = b[i:]
    parts.append(b)
    return "\r\n ".join(p.decode() for p in parts)


def ts(d):
    return d.strftime("%Y%m%dT%H%M%S")


stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
lines = [
    "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Damsko Dribblers//Fixtures//EN",
    "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
    "X-WR-CALNAME:⚽ Damsko Dribblers", "X-WR-TIMEZONE:Europe/Amsterdam",
    "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
    "BEGIN:VTIMEZONE", "TZID:Europe/Amsterdam",
    "BEGIN:DAYLIGHT", "TZOFFSETFROM:+0100", "TZOFFSETTO:+0200", "TZNAME:CEST",
    "DTSTART:19700329T020000", "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU", "END:DAYLIGHT",
    "BEGIN:STANDARD", "TZOFFSETFROM:+0200", "TZOFFSETTO:+0100", "TZNAME:CET",
    "DTSTART:19701025T030000", "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU", "END:STANDARD",
    "END:VTIMEZONE",
]
for date, kickoff, opp, pitch in FIXTURES:
    ko = datetime.strptime(f"{date} {kickoff}", "%Y-%m-%d %H:%M")
    start = ko - timedelta(minutes=WARMUP)
    lines += [
        "BEGIN:VEVENT",
        f"UID:damsko-{date}@footy",
        f"DTSTAMP:{stamp}",
        f"LAST-MODIFIED:{stamp}",
        f"DTSTART;TZID=Europe/Amsterdam:{ts(start)}",
        f"DTEND;TZID=Europe/Amsterdam:{ts(ko + timedelta(minutes=MATCH))}",
        f"SUMMARY:⚽ FOOTY: Damsko Dribblers vs {opp}",
        f"LOCATION:{LOC}",
        f"GEO:{LAT};{LON}",
        f'X-APPLE-STRUCTURED-LOCATION;VALUE=URI;X-ADDRESS="{ADDRESS}";X-APPLE-MAPKIT-HANDLE={MAPKIT_HANDLE};'
        f'X-APPLE-RADIUS=150;X-APPLE-REFERENCEFRAME=1;X-TITLE="{PLACE}":geo:{LAT},{LON}',
        "X-APPLE-TRAVEL-ADVISORY-BEHAVIOR:ENABLED",  # Apple "time to leave" alert
        f"URL;VALUE=URI:{URL}",
        f"DESCRIPTION:Warm-up from {start:%H:%M}\\nKick-off {kickoff} – Pitch {pitch}\\n{URL}",
        "END:VEVENT",
    ]
lines.append("END:VCALENDAR")

with open(OUT, "w", newline="") as f:
    f.write("\r\n".join(fold(l) for l in lines) + "\r\n")
print(f"Wrote {OUT} with {len(FIXTURES)} games")
