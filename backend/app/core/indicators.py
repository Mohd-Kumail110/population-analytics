"""Registry of indicators the platform understands. CSV rows with other codes are rejected,
so every stored number has a known meaning and unit. Codes are World Bank indicator IDs."""
INDICATORS = {
    "SP.POP.TOTL":        dict(name="Population, total", unit="people", min=0, max=None, additive=True),
    "SP.POP.GROW":        dict(name="Population growth (annual %)", unit="annual %", min=-100, max=100, additive=False),
    "EN.POP.DNST":        dict(name="Population density", unit="people per sq. km of land area", min=0, max=None, additive=False),
    "SP.URB.TOTL":        dict(name="Urban population", unit="people", min=0, max=None, additive=True),
    "SP.URB.TOTL.IN.ZS":  dict(name="Urban population (% of total)", unit="% of total", min=0, max=100, additive=False),
    "SP.RUR.TOTL":        dict(name="Rural population", unit="people", min=0, max=None, additive=True),
    "SP.RUR.TOTL.ZS":     dict(name="Rural population (% of total)", unit="% of total", min=0, max=100, additive=False),
    "SP.POP.0014.TO.ZS":  dict(name="Population ages 0-14 (% of total)", unit="% of total", min=0, max=100, additive=False),
    "SP.POP.1564.TO.ZS":  dict(name="Population ages 15-64 (% of total)", unit="% of total", min=0, max=100, additive=False),
    "SP.POP.65UP.TO.ZS":  dict(name="Population ages 65 and above (% of total)", unit="% of total", min=0, max=100, additive=False),
}
