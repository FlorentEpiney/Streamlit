"""Country name (as written in the source file) -> ISO-3166 alpha-3 code, used by the map.

Add a line here if a new country appears in the data; unmapped countries are
simply left off the map (they still count in every other chart).
"""

ISO3 = {
    "ALBANIA": "ALB", "ALGERIA": "DZA", "AUSTRIA": "AUT", "AZERBAIJAN": "AZE",
    "BANGLADESH": "BGD", "BELGIUM": "BEL", "BOSNIA AND HERZEGOVINA": "BIH",
    "BRAZIL": "BRA", "BULGARIA": "BGR", "CANADA": "CAN", "CHINA": "CHN",
    "CONGO, THE DEMOCRATIC REPUBLIC OF THE": "COD", "CROATIA": "HRV",
    "CYPRUS": "CYP", "CZECH REPUBLIC": "CZE", "DENMARK": "DNK", "EGYPT": "EGY",
    "ETHIOPIA": "ETH", "FINLAND": "FIN", "FRANCE": "FRA", "GAMBIA": "GMB",
    "GEORGIA": "GEO", "GERMANY": "DEU", "GREECE": "GRC", "GUINEA-BISSAU": "GNB",
    "HUNGARY": "HUN", "ICELAND": "ISL", "INDIA": "IND", "IRELAND": "IRL",
    "ISRAEL": "ISR", "ITALY": "ITA", "JORDAN": "JOR", "KENYA": "KEN",
    "KOSOVO": "XKX", "KUWAIT": "KWT", "LATVIA": "LVA", "LEBANON": "LBN",
    "LIBYAN ARAB JAMAHIRIYA": "LBY", "LITHUANIA": "LTU", "LUXEMBOURG": "LUX",
    "MACEDONIA, THE FORMER YUGOSLAV REPUBLIC OF": "MKD", "MALTA": "MLT",
    "MAURITIUS": "MUS", "MOLDOVA, REPUBLIC OF": "MDA", "MONTENEGRO": "MNE",
    "MOROCCO": "MAR", "NETHERLANDS": "NLD", "NIGER": "NER", "NIGERIA": "NGA",
    "NORWAY": "NOR", "POLAND": "POL", "PORTUGAL": "PRT", "QATAR": "QAT",
    "ROMANIA": "ROU", "RUSSIAN FEDERATION": "RUS", "SAUDI ARABIA": "SAU",
    "SENEGAL": "SEN", "SERBIA": "SRB", "SLOVAKIA": "SVK", "SLOVENIA": "SVN",
    "SPAIN": "ESP", "SWEDEN": "SWE", "SWITZERLAND": "CHE",
    "SYRIAN ARAB REPUBLIC": "SYR", "TUNISIA": "TUN", "TURKEY": "TUR",
    "UGANDA": "UGA", "UKRAINE": "UKR", "UNITED ARAB EMIRATES": "ARE",
    "UNITED KINGDOM": "GBR", "UNITED STATES": "USA", "VENEZUELA": "VEN",
}

# Friendlier display names for the long official names in the source.
DISPLAY_NAMES = {
    "CONGO, THE DEMOCRATIC REPUBLIC OF THE": "DR Congo",
    "LIBYAN ARAB JAMAHIRIYA": "Libya",
    "MACEDONIA, THE FORMER YUGOSLAV REPUBLIC OF": "North Macedonia",
    "MOLDOVA, REPUBLIC OF": "Moldova",
    "RUSSIAN FEDERATION": "Russia",
    "SYRIAN ARAB REPUBLIC": "Syria",
}


def display_name(raw: str) -> str:
    """'UNITED KINGDOM' -> 'United Kingdom', with overrides for long names."""
    return DISPLAY_NAMES.get(raw, raw.title())
