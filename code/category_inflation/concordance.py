"""Four-wave concordance from public SHS categories to published CPI series."""

from __future__ import annotations

from .paths import SURVEY_YEARS

# Internal CPI keys. Financial services is published on 200212=100 and is
# rebased inside the index. Other household services is Canada-only.
CPI_SERIES: dict[str, dict[str, str]] = {
    "all_items": {"label": "All-items", "uom": "2002=100"},
    "food": {"label": "Food", "uom": "2002=100"},
    "food_stores": {"label": "Food purchased from stores", "uom": "2002=100"},
    "food_restaurants": {"label": "Food purchased from restaurants", "uom": "2002=100"},
    "shelter": {"label": "Shelter", "uom": "2002=100"},
    "rent": {"label": "Rented accommodation", "uom": "2002=100"},
    "owned": {"label": "Owned accommodation", "uom": "2002=100"},
    "water_fuel": {"label": "Water, fuel and electricity", "uom": "2002=100"},
    "household": {"label": "Household operations, furnishings and equipment", "uom": "2002=100"},
    "household_operations": {"label": "Household operations", "uom": "2002=100"},
    "furnishings": {"label": "Household furnishings and equipment", "uom": "2002=100"},
    "communications": {"label": "Communications", "uom": "2002=100"},
    "child_care": {"label": "Child care services", "uom": "2002=100"},
    "clothing": {"label": "Clothing and footwear", "uom": "2002=100"},
    "transportation": {"label": "Transportation", "uom": "2002=100"},
    "private_transport": {"label": "Private transportation", "uom": "2002=100"},
    "public_transport": {"label": "Public transportation", "uom": "2002=100"},
    "health_personal": {"label": "Health and personal care", "uom": "2002=100"},
    "health_care": {"label": "Health care", "uom": "2002=100"},
    "personal_care": {"label": "Personal care", "uom": "2002=100"},
    "recreation_education": {"label": "Recreation, education and reading", "uom": "2002=100"},
    "recreation": {"label": "Recreation", "uom": "2002=100"},
    "education": {"label": "Education", "uom": "2002=100"},
    "reading": {"label": "Reading material (excluding textbooks)", "uom": "2002=100"},
    "alcohol_tobacco": {
        "label": "Alcoholic beverages, tobacco products and recreational cannabis",
        "uom": "2002=100",
    },
    "alcohol": {"label": "Alcoholic beverages", "uom": "2002=100"},
    "tobacco": {"label": "Tobacco products and smokers' supplies", "uom": "2002=100"},
    "financial_services": {"label": "Financial services (200212=100)", "uom": "200212=100"},
    "other_household_services": {"label": "Other household services", "uom": "2002=100"},
    "services": {"label": "Services", "uom": "2002=100"},
}

# Fine national basket. Parent and child spending are not both included.
FINE_CATEGORIES: tuple[str, ...] = (
    "food_stores",
    "food_restaurants",
    "rent",
    "owned",
    "water_fuel",
    "other_shelter",
    "communications",
    "child_care",
    "household_operations_other",
    "furnishings",
    "clothing",
    "private_transport",
    "public_transport",
    "health_care",
    "personal_care",
    "recreation",
    "education",
    "reading",
    "alcohol",
    "tobacco",
    "games_of_chance",
    "financial_services",
    "other_miscellaneous",
    "classification_gap",
)

# Provincial basket folds child care into other household operations, because
# Child care services is unpublished for the provinces. Other miscellaneous
# uses Services, because Other household services is Canada-only.
PROVINCIAL_CATEGORIES: tuple[str, ...] = (
    "food_stores",
    "food_restaurants",
    "rent",
    "owned",
    "water_fuel",
    "other_shelter",
    "communications",
    "household_operations_other",
    "furnishings",
    "clothing",
    "private_transport",
    "public_transport",
    "health_care",
    "personal_care",
    "recreation",
    "education",
    "reading",
    "alcohol",
    "tobacco",
    "games_of_chance",
    "financial_services",
    "other_miscellaneous",
    "classification_gap",
)

EIGHT_CATEGORIES: tuple[str, ...] = (
    "food",
    "shelter",
    "household",
    "clothing",
    "transportation",
    "health_personal",
    "recreation_education",
    "alcohol_tobacco",
    "residual",
)

EIGHT_SHELTER_CATEGORIES: tuple[str, ...] = (
    "food",
    "rent",
    "owned",
    "water_fuel",
    "other_shelter",
    "household",
    "clothing",
    "transportation",
    "health_personal",
    "recreation_education",
    "alcohol_tobacco",
    "residual",
)

FINE_CPI: dict[str, str] = {
    "food_stores": "food_stores",
    "food_restaurants": "food_restaurants",
    "rent": "rent",
    "owned": "owned",
    "water_fuel": "water_fuel",
    "other_shelter": "shelter",
    "communications": "communications",
    "child_care": "child_care",
    "household_operations_other": "household_operations",
    "furnishings": "furnishings",
    "clothing": "clothing",
    "private_transport": "private_transport",
    "public_transport": "public_transport",
    "health_care": "health_care",
    "personal_care": "personal_care",
    "recreation": "recreation",
    "education": "education",
    "reading": "reading",
    "alcohol": "alcohol",
    "tobacco": "tobacco",
    "games_of_chance": "all_items",
    "financial_services": "financial_services",
    "other_miscellaneous": "other_household_services",
    "classification_gap": "all_items",
}

PROVINCIAL_CPI: dict[str, str] = {
    **{key: value for key, value in FINE_CPI.items() if key != "child_care"},
    "household_operations_other": "household_operations",
    "other_miscellaneous": "services",
}

EIGHT_CPI: dict[str, str] = {
    "food": "food",
    "shelter": "shelter",
    "household": "household",
    "clothing": "clothing",
    "transportation": "transportation",
    "health_personal": "health_personal",
    "recreation_education": "recreation_education",
    "alcohol_tobacco": "alcohol_tobacco",
    "residual": "all_items",
    "rent": "rent",
    "owned": "owned",
    "water_fuel": "water_fuel",
    "other_shelter": "shelter",
}

FINE_LABELS: dict[str, str] = {
    "food_stores": "Food purchased from stores",
    "food_restaurants": "Food purchased from restaurants",
    "rent": "Rented accommodation",
    "owned": "Owned accommodation",
    "water_fuel": "Water, fuel and electricity",
    "other_shelter": "Other shelter",
    "communications": "Communications",
    "child_care": "Child care",
    "household_operations_other": "Other household operations",
    "furnishings": "Household furnishings and equipment",
    "clothing": "Clothing and footwear",
    "private_transport": "Private transportation",
    "public_transport": "Public transportation",
    "health_care": "Health care",
    "personal_care": "Personal care",
    "recreation": "Recreation",
    "education": "Education",
    "reading": "Reading materials",
    "alcohol": "Alcoholic beverages",
    "tobacco": "Tobacco and cannabis",
    "games_of_chance": "Games of chance",
    "financial_services": "Financial services",
    "other_miscellaneous": "Other miscellaneous goods and services",
    "classification_gap": "Classification gap",
}

# Harmonized household column -> wave-specific public-file variable.
WAVE_VARIABLES: dict[int, dict[str, str]] = {
    2017: {
        "caseid": "CASEID",
        "weight": "WEIGHTD",
        "prov": "PROV",
        "rp_agegp": "RP_AGEGRP",
        "tenure_code": "TENURE",
        "hhtotinc": "HH_TOTINC",
        "tc001": "TC001",
        "fd001": "FD001",
        "fd003": "FD003",
        "fd990": "FD990",
        "sh001": "SH001",
        "sh003": "SH003",
        "sh010": "SH010",
        "sh030": "SH030",
        "ho001": "HO001",
        "cs": "CS001",
        "cc001": "CC001",
        "hf001": "HF001",
        "cl": "CL001",
        "tr001": "TR001",
        "tr002": "TR002",
        "tr_public": "TR050",
        "hc001": "HC001",
        "pc001": "PC001",
        "re001": "RE001",
        "ed002": "ED002",
        "ro001": "RO001",
        "ta": "TA001",
        "ta_tobacco": "TA002",
        "ta005": "TA005",
        "gc001": "GC001",
        "me001": "ME001",
        "me_financial": "ME002",
        "me_other": "ME010",
    },
    2019: {
        "caseid": "CASEID",
        "weight": "WEIGHTD",
        "prov": "PROV",
        "rp_agegp": "RP_AGEGRP",
        "tenure_code": "TENURE",
        "hhtotinc": "HH_TOTINC",
        "tc001": "TC001",
        "fd001": "FD001",
        "fd003": "FD003",
        "fd990": "FD990",
        "sh001": "SH001",
        "sh003": "SH003",
        "sh010": "SH010",
        "sh030": "SH030",
        "ho001": "HO001",
        "cs": "CS030",
        "cc001": "CC001",
        "hf001": "HF001",
        "cl": "CL030",
        "tr001": "TR001",
        "tr002": "TR002",
        "tr_public": "TR070",
        "hc001": "HC001",
        "pc001": "PC001",
        "re001": "RE001",
        "ed002": "ED002",
        "ro001": "RO001",
        "ta": "TA018",
        "ta_tobacco": "TA990",
        "ta005": "TA005",
        "gc001": "GC001",
        "me001": "ME001",
        "me_financial": "ME039",
        "me_other": "ME040",
    },
}

# 2021 and 2023 share the later names, with RP_AGEGP and HHTOTINC.
for _year in (2021, 2023):
    WAVE_VARIABLES[_year] = dict(WAVE_VARIABLES[2019])
    WAVE_VARIABLES[_year]["rp_agegp"] = "RP_AGEGP"
    WAVE_VARIABLES[_year]["hhtotinc"] = "HHTOTINC"
    WAVE_VARIABLES[_year]["fd1100"] = "FD1100"


def wave_variables(year: int) -> dict[str, str]:
    year = int(year)
    if year not in WAVE_VARIABLES:
        raise KeyError(year)
    return dict(WAVE_VARIABLES[year])


def concordance_rows() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    notes = {
        "food_stores": "Food purchased from stores.",
        "food_restaurants": "Restaurants. From 2021, ready-to-cook meal delivery (FD1100) is included and priced with restaurants.",
        "rent": "Rented principal residence. CPI label is Rented accommodation.",
        "owned": (
            "Owned principal residence. SHS includes mortgage principal; the CPI owned-accommodation "
            "index prices mortgage interest, replacement cost, taxes, insurance, and maintenance."
        ),
        "water_fuel": "Water, fuel and electricity for the principal accommodation.",
        "other_shelter": "Remainder of shelter after rent, owned accommodation, and utilities, priced with Shelter.",
        "communications": "Communications. 2017 public-file name is CS001; later waves use CS030.",
        "child_care": "Child care, priced with Child care services. Kept inside household operations on the provincial index.",
        "household_operations_other": "Household operations minus communications and child care.",
        "furnishings": "Household furnishings and equipment.",
        "clothing": "Clothing and accessories. 2017 name is CL001; later waves use CL030.",
        "private_transport": "Private transportation.",
        "public_transport": "Public transportation. 2017 name is TR050; later waves use TR070.",
        "health_care": "Health care.",
        "personal_care": "Personal care.",
        "recreation": "Recreation.",
        "education": "Education.",
        "reading": "Reading materials and other printed matter, priced with Reading material (excluding textbooks).",
        "alcohol": "Alcoholic beverages.",
        "tobacco": (
            "Tobacco. 2017 name is TA002 and has no cannabis line. Later waves use TA990, which includes "
            "recreational cannabis. Recreational cannabis CPI starts in December 2018, so this category "
            "is priced with Tobacco products and smokers' supplies."
        ),
        "games_of_chance": "No published CPI series prices gambling. Priced with All-items.",
        "financial_services": (
            "Financial services. CPI series is Financial services (200212=100), rebased inside the index. "
            "2017 name is ME002; later waves use ME039."
        ),
        "other_miscellaneous": (
            "Other miscellaneous goods and services. National price is Other household services. "
            "Provincial price is Services, because Other household services is Canada-only. "
            "2017 name is ME010; later waves use ME040."
        ),
        "classification_gap": "TC001 minus the mapped categories. Priced with All-items when it is not zero.",
    }
    sources = {
        2017: {
            "food_stores": "FD003",
            "food_restaurants": "FD990",
            "rent": "SH003",
            "owned": "SH010",
            "water_fuel": "SH030",
            "other_shelter": "SH001 - SH003 - SH010 - SH030",
            "communications": "CS001",
            "child_care": "CC001",
            "household_operations_other": "HO001 - CS001 - CC001",
            "furnishings": "HF001",
            "clothing": "CL001",
            "private_transport": "TR002",
            "public_transport": "TR050",
            "health_care": "HC001",
            "personal_care": "PC001",
            "recreation": "RE001",
            "education": "ED002",
            "reading": "RO001",
            "alcohol": "TA005",
            "tobacco": "TA002",
            "games_of_chance": "GC001",
            "financial_services": "ME002",
            "other_miscellaneous": "ME010",
            "classification_gap": "TC001 - mapped sum",
        },
        2019: {
            "food_stores": "FD003",
            "food_restaurants": "FD990",
            "rent": "SH003",
            "owned": "SH010",
            "water_fuel": "SH030",
            "other_shelter": "SH001 - SH003 - SH010 - SH030",
            "communications": "CS030",
            "child_care": "CC001",
            "household_operations_other": "HO001 - CS030 - CC001",
            "furnishings": "HF001",
            "clothing": "CL030",
            "private_transport": "TR002",
            "public_transport": "TR070",
            "health_care": "HC001",
            "personal_care": "PC001",
            "recreation": "RE001",
            "education": "ED002",
            "reading": "RO001",
            "alcohol": "TA005",
            "tobacco": "TA990",
            "games_of_chance": "GC001",
            "financial_services": "ME039",
            "other_miscellaneous": "ME040",
            "classification_gap": "TC001 - mapped sum",
        },
    }
    sources[2021] = dict(sources[2019])
    sources[2021]["food_restaurants"] = "FD990 + FD1100"
    sources[2023] = dict(sources[2021])
    for year in SURVEY_YEARS:
        for category in FINE_CATEGORIES:
            cpi_key = FINE_CPI[category]
            series = CPI_SERIES[cpi_key]
            rows.append(
                {
                    "survey_year": str(year),
                    "basket": "fine",
                    "geography": "Canada",
                    "category": category,
                    "shs_sources": sources[year][category],
                    "cpi_key": cpi_key,
                    "cpi_label": series["label"],
                    "cpi_uom": series["uom"],
                    "parent": _parent(category),
                    "notes": notes[category],
                }
            )
            if category == "child_care":
                continue
            prov_key = PROVINCIAL_CPI[category]
            if category == "household_operations_other":
                shs = (
                    "HO001 - CS001"
                    if year == 2017
                    else "HO001 - CS030"
                )
                note = "Provincial basket keeps child care inside other household operations."
            elif category == "other_miscellaneous":
                shs = sources[year][category]
                note = notes[category]
            else:
                shs = sources[year][category]
                note = notes[category]
            rows.append(
                {
                    "survey_year": str(year),
                    "basket": "fine",
                    "geography": "province",
                    "category": category,
                    "shs_sources": shs,
                    "cpi_key": prov_key,
                    "cpi_label": CPI_SERIES[prov_key]["label"],
                    "cpi_uom": CPI_SERIES[prov_key]["uom"],
                    "parent": _parent(category),
                    "notes": note,
                }
            )
    return rows


def _parent(category: str) -> str:
    parents = {
        "food_stores": "food",
        "food_restaurants": "food",
        "rent": "shelter",
        "owned": "shelter",
        "water_fuel": "shelter",
        "other_shelter": "shelter",
        "communications": "household",
        "child_care": "household",
        "household_operations_other": "household",
        "furnishings": "household",
        "clothing": "clothing",
        "private_transport": "transportation",
        "public_transport": "transportation",
        "health_care": "health_personal",
        "personal_care": "health_personal",
        "recreation": "recreation_education",
        "education": "recreation_education",
        "reading": "recreation_education",
        "alcohol": "alcohol_tobacco",
        "tobacco": "alcohol_tobacco",
        "games_of_chance": "residual",
        "financial_services": "residual",
        "other_miscellaneous": "residual",
        "classification_gap": "residual",
    }
    return parents[category]
