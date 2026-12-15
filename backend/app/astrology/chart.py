import swisseph as swe

# chart.py is your static blueprint (your personality, strengths, tendencies).

RASHIS = [
    "Aries (Mesha)", "Taurus (Vrishabha)", "Gemini (Mithuna)",
    "Cancer (Karka)", "Leo (Simha)", "Virgo (Kanya)",
    "Libra (Tula)", "Scorpio (Vrishchika)", "Sagittarius (Dhanu)",
    "Capricorn (Makara)", "Aquarius (Kumbha)", "Pisces (Meena)",
]

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta",
    "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]

GRAHAS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
    "Rahu": swe.MEAN_NODE,
}

# Western astrology uses the Tropical zodiac (anchored to seasons). 
# Vedic astrology uses the Sidereal zodiac (anchored to fixed stars). 
# Because Earth’s axis wobbles over millennia, the two are currently ~24° apart.
# That offset is called the Ayanamsa—we use Lahiri (swe.SIDM_LAHIRI), the Indian standard.

def _degree_details(lon: float) -> dict:
    """Convert ecliptic longitude (0-360) into Rashi, degree-in-sign, Nakshatra, and Pada."""
    """ 12 Rashi's so each is 30 degrees. 
    So int(lon // 30) gives the sign (0 = Aries … 11 = Pisces) and 
    lon % 30 gives us the degree inside that sign.

    360 degrees has 27 nakshatras so 360/27 = 13.333 so 13 degrees 20 mins 13°20' 
    divided into 4 padas of 3degrees 20mins each - 3°20'

    Rahu and Ketu + Whole-Sign Houses -> Rahu is Moon's North Node - swe.MEAN_NODE
    Ketu is alwaus 180° opposite to Rahu

In Vedic (Parashari) astrology, the sign containing your Lagna (Ascendant)
becomes House 1, and each subsequent sign is Houses 2–12: 
((planet_sign - lagna_sign) % 12) + 1
    """
    lon = lon % 360.0
    sign_idx = int(lon // 30)
    deg_in_sign = lon % 30

    nak_span = 360.0 / 27.0  # 13°20'
    nak_idx = int(lon // nak_span)
    pada = int((lon % nak_span) // (nak_span / 4.0)) + 1

    return {
        "longitude": round(lon, 4),
        "sign_index": sign_idx,
        "rashi": RASHIS[sign_idx],
        "degree": round(deg_in_sign, 2),
        "nakshatra": NAKSHATRAS[nak_idx],
        "pada": pada,
    }


def compute_vedic_chart(jd_ut: float, lat: float, lon: float) -> dict:
    """Compute Sidereal (Lahiri) Lagna and all 9 Graha placements."""
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED

    # 1. Lagna (Ascendant) using Whole Sign houses
    _, ascmc = swe.houses_ex(jd_ut, lat, lon, b"W", swe.FLG_SIDEREAL)
    lagna_details = _degree_details(ascmc[0])
    lagna_sign_idx = lagna_details["sign_index"]

    # 2. All 9 Grahas
    planets = {}
    for name, planet_id in GRAHAS.items():
        xx, _ = swe.calc_ut(jd_ut, planet_id, flags)
        details = _degree_details(xx[0])
        details["house"] = ((details["sign_index"] - lagna_sign_idx) % 12) + 1
        details["retrograde"] = xx[3] < 0  # Negative speed = Vakri (Retrograde)
        planets[name] = details

    # 3. Ketu is always 180° opposite Rahu
    ketu_lon = (planets["Rahu"]["longitude"] + 180.0) % 360.0
    ketu_details = _degree_details(ketu_lon)
    ketu_details["house"] = ((ketu_details["sign_index"] - lagna_sign_idx) % 12) + 1
    ketu_details["retrograde"] = True
    planets["Ketu"] = ketu_details

    return {
        "ayanamsa": "Lahiri",
        "lagna": lagna_details,
        "planets": planets,
    }

# Lagna (Ascendant): Sagittarius (Dhanu) 4.14° — Mula, Pada 2
# Moon: Cancer (Karka) 7.14° — Pushya, Pada 2 (House 8)
# Sun: Pisces (Meena) 22.87° — Revati, Pada 2 (House 4)
# Mars: Gemini 1.89° (House 7) | Mercury: Aquarius 25.26° (House 3)
# Jupiter: Libra 23.28° Retrograde (House 11) | Venus: Aquarius 6.81° (House 3)
# Saturn: Cancer 10.43° (House 8) | Rahu: Pisces 9.98° (House 4) | Ketu: Virgo 9.98° (House 10)