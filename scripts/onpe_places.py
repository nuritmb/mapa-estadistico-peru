"""
ONPE place names for the 2026 general election, keyed by ONPE's own ubigeo.

ONPE codes districts with RENIEC ubigeos, which differ from INEI's for every
department from Cusco onward (RENIEC 140101 = Lima, but INEI 140101 = Chiclayo).
Looking names up in an INEI-keyed table by RENIEC code therefore mislabels
most of the country, so the 2026 build scripts take names from ONPE's own
place list instead: `ubicaciones.txt` from the runoff scraper, which covers
every code ONPE used in 2026 (1,892 domestic districts + 210 abroad) with
accents and ñ intact.

Abroad rows get DEPARTAMENTO = "EXTRANJERO", PROVINCIA = country,
DISTRITO = city. The app drops them (ubigeo >= 90) but the CSVs keep them.
"""

import io

import pandas as pd
import requests

# Pinned to the runoff scraper's final commit (data frozen 2026-06-29).
ONPE_2026_R2_SHA = "f8c62fe46ea7b2cdf602893eaf02ef33f3fe4194"
ONPE_2026_R2_RAW = (
    "https://raw.githubusercontent.com/oscarzamora/onpe-scraper-2026-2/"
    + ONPE_2026_R2_SHA
)


def load_onpe_places() -> pd.DataFrame:
    """Return one row per ONPE ubigeo: ubigeo, DEPARTAMENTO, PROVINCIA, DISTRITO."""
    url = f"{ONPE_2026_R2_RAW}/output/ubicaciones.txt"
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    u = pd.read_csv(io.StringIO(r.text), sep="\t", dtype=str).fillna("")
    u["ubigeo"] = u["ubigeo"].str.zfill(6)

    abroad = u["ambito"] == "exterior"
    out = pd.DataFrame({
        "ubigeo":       u["ubigeo"],
        "DEPARTAMENTO": u["departamento"].where(~abroad, "EXTRANJERO"),
        "PROVINCIA":    u["provincia"].where(~abroad, u["pais"]),
        "DISTRITO":     u["distrito"].where(~abroad, u["ciudad"]),
    })
    if out["ubigeo"].duplicated().any():
        raise ValueError("ubicaciones.txt has duplicate ubigeos")
    return out
