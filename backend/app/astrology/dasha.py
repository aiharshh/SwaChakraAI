from datetime import datetime, timedelta, timezone

# Vimshottari Dasha is your timeline—it tells the AI what period you are in right
#  now, what happened in the past, and what’s coming next. Without this, 
# an astrologer can’t answer "how is my current situation?" or
#  "when will X happen?".

#  It's a 120 year cycle - Pure Math
# 9 Lords in Fixed Order (120 years total):
# Ketu (7y) → Venus (20y) → Sun (6y) → Moon (10y) → Mars (7y) → 
# Rahu (18y) → Jupiter (16y) → Saturn (19y) → Mercury (17y)

DASHA_ORDER = [
    ("Ketu", 7),
    ("Venus", 20),
    ("Sun", 6),
    ("Moon", 10),
    ("Mars", 7),
    ("Rahu", 18),
    ("Jupiter", 16),
    ("Saturn", 19),
    ("Mercury", 17),
]

DAYS_PER_YEAR = 365.25

# Starting lord from your moon, Your moon's nakshatra at birth ( nak_idx % 9)
# decides which mahadasha you are born into 
#  so for me moon is in pushya --> index 7 -> Saturn Mahadasha at birth

def _build_antardashas(maha_lord: str, maha_years: float, maha_start: datetime) -> list[dict]:
    """Subdivide a Mahadasha into its 9 Antardasha sub-periods."""
    start_idx = next(i for i, (name, _) in enumerate(DASHA_ORDER) if name == maha_lord)
    sub_periods = []
    cursor = maha_start

    for offset in range(9):
        lord, antar_years = DASHA_ORDER[(start_idx + offset) % 9]
        duration_days = (maha_years * (antar_years / 120.0)) * DAYS_PER_YEAR
        end = cursor + timedelta(days=duration_days)
        sub_periods.append({
            "lord": lord,
            "start": cursor.date().isoformat(),
            "end": end.date().isoformat(),
            "_start_dt": cursor,
            "_end_dt": end,
        })
        cursor = end

    return sub_periods

# Balance at Birth:
# However far your Moon has already traveled through that Nakshatra (0% to 100%) is
# already spent; the remaining fraction is how much of that first Mahadasha is left.

def compute_vimshottari_dasha(
    moon_lon: float,
    birth_utc: datetime,
    target_utc: datetime | None = None,
) -> dict:
    """Compute Vimshottari Mahadasha timeline and active Mahadasha/Antardasha for target_utc."""
    if target_utc is None:
        target_utc = datetime.now(timezone.utc)

    nak_span = 360.0 / 27.0
    nak_idx = int((moon_lon % 360.0) // nak_span)
    elapsed_fraction = ((moon_lon % 360.0) % nak_span) / nak_span
    remaining_fraction = 1.0 - elapsed_fraction

    start_lord_idx = nak_idx % 9
    first_lord, first_years = DASHA_ORDER[start_lord_idx]

    # Rewind to the theoretical start of the birth Mahadasha so Antardashas align cleanly
    theoretical_start = birth_utc - timedelta(days=elapsed_fraction * first_years * DAYS_PER_YEAR)

    timeline = []
    active_maha = None
    active_antar = None
    cursor = theoretical_start

    for offset in range(9):
        lord, years = DASHA_ORDER[(start_lord_idx + offset) % 9]
        maha_end = cursor + timedelta(days=years * DAYS_PER_YEAR)
        antars = _build_antardashas(lord, years, cursor)

        # Clamp display start of the first Mahadasha to birth date
        display_start = max(cursor, birth_utc)

        if cursor <= target_utc < maha_end:
            active_maha = {
                "lord": lord,
                "start": display_start.date().isoformat(),
                "end": maha_end.date().isoformat(),
            }
            for a in antars:
                if a["_start_dt"] <= target_utc < a["_end_dt"]:
                    active_antar = {
                        "lord": a["lord"],
                        "start": max(a["_start_dt"], birth_utc).date().isoformat(),
                        "end": a["_end_dt"].date().isoformat(),
                    }
                    break

        timeline.append({
            "lord": lord,
            "years": round(years * remaining_fraction, 2) if offset == 0 else years,
            "start": display_start.date().isoformat(),
            "end": maha_end.date().isoformat(),
        })
        cursor = maha_end

    return {
        "birth_nakshatra_lord": first_lord,
        "active_mahadasha": active_maha,
        "active_antardasha": active_antar,
        "timeline": timeline,
    }