KNOWN_COUNTRIES = {
    "Australia",
    "Austria",
    "Belgium",
    "Canada",
    "China",
    "France",
    "Germany",
    "Hong Kong",
    "India",
    "Italy",
    "Japan",
    "Macao",
    "Malaysia",
    "Mexico",
    "Netherlands",
    "Saudi Arabia",
    "Singapore",
    "Spain",
    "Sweden",
    "Switzerland",
    "Taiwan",
    "Thailand",
    "Turkiye",
    "United Arab Emirates",
    "United Kingdom",
    "United States",
}

REGION_MAP = {
    "Korea (Republic of)": ("South Korea", None),
    "Los Angeles Metro Area": ("United States", "Los Angeles Metro Area"),
    "New York City Metro Area": ("United States", "New York City Metro Area"),
    "San Francisco Bay Area": ("United States", "San Francisco Bay Area"),
}

CITY_TO_COUNTRY = {
    # Africa, Middle East, India
    "Bengaluru": "India",
    "Hyderabad": "India",
    "Haifa": "Israel",
    "Herzliya": "Israel",
    "Riyadh": "Saudi Arabia",
    "Dubai": "United Arab Emirates",
    # Asia Pacific
    "Sydney": "Australia",
    "Beijing": "China",
    "Chengdu": "China",
    "Shanghai": "China",
    "Shenzhen": "China",
    "Suzhou": "China",
    "Hong Kong": "Hong Kong",
    "Tokyo": "Japan",
    "Yokohama": "Japan",
    "Auckland": "New Zealand",
    "Singapore": "Singapore",
    "Seoul": "South Korea",
    "Taipei": "Taiwan",
    "Bangkok": "Thailand",
    "Hanoi": "Vietnam",
    "Ho Chi Minh City": "Vietnam",
    # Europe
    "Linz": "Austria",
    "Prague": "Czechia",
    "Paris": "France",
    "Strasbourg": "France",
    "Berlin": "Germany",
    "Munich": "Germany",
    "Cork": "Ireland",
    "Dublin": "Ireland",
    "Madrid": "Spain",
    "Zurich": "Switzerland",
    "Cambridge": "United Kingdom",
    "London": "United Kingdom",
    "Saint Albans": "United Kingdom",
    "Warwick": "United Kingdom",
    # United States
    "Cupertino": "United States",
    "Santa Clara": "United States",
    "San Jose": "United States",
    "Sunnyvale": "United States",
    "Elk Grove": "United States",
    "Los Angeles": "United States",
    "Culver City": "United States",
    "San Diego": "United States",
    "Boulder": "United States",
    "Washington DC": "United States",
    "Boston": "United States",
    "Cary": "United States",
    "Beaverton": "United States",
    "Pittsburgh": "United States",
    "Austin": "United States",
    "Seattle": "United States",
    "The Woodlands": "United States",
    "The Forum Shops": "United States",
    "Providence": "United States",
    "Levittown": "United States",
    # Canada
    "Vancouver": "Canada",
}

_VARIOUS_PREFIX = "Various Locations within "


def resolve_location(location: str) -> tuple[str | None, str | None]:
    """
    Returns (country, city) from a scraped location string.
    city is None when only a country-level region was scraped.
    Returns (None, None) when unmapped — caller should flag it.
    """
    if location.startswith(_VARIOUS_PREFIX):
        region = location[len(_VARIOUS_PREFIX):]
        if region in REGION_MAP:
            return REGION_MAP[region]
        if region in KNOWN_COUNTRIES:
            return (region, None)
        return (None, None)

    if location in CITY_TO_COUNTRY:
        return (CITY_TO_COUNTRY[location], location)

    return (None, None)
