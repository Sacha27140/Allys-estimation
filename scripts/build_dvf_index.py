#!/usr/bin/env python3
"""Build a compact commune price index from the open DVF dataset."""
import csv, io, json, os, re, sys, unicodedata
from datetime import datetime, timezone
from urllib.request import Request, urlopen

SOURCE_URL = "https://www.data.gouv.fr/api/1/datasets/r/a5017c49-caa9-43bb-a844-a38cc2a62a35"

def norm(value):
    value = unicodedata.normalize("NFD", str(value or "").lower())
    value = "".join(c for c in value if unicodedata.category(c) != "Mn")
    return re.sub(r"(^-|-$)", "", re.sub(r"[^a-z0-9]+", "-", value))

def number(row, *names):
    for name in names:
        value = row.get(name)
        if value not in (None, ""):
            try:
                return float(str(value).replace("\u202f", "").replace(" ", "").replace(",", "."))
            except ValueError:
                pass
    return 0

def main():
    req = Request(SOURCE_URL, headers={"User-Agent": "AllysImmobilier-DVF/1.0"})
    with urlopen(req, timeout=90) as response:
        raw = response.read().decode("utf-8-sig")
    sample = raw[:10000]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(io.StringIO(raw), dialect=dialect)
    if not reader.fieldnames:
        raise RuntimeError("Le fichier DVF ne contient pas d'en-têtes.")
    # Normalize headers to tolerate minor source naming changes.
    rows = []
    for original in reader:
        row = {norm(k).replace("-", "_"): v for k, v in original.items() if k}
        insee = str(row.get("code_insee", "")).strip()
        city = str(row.get("commune", "")).strip()
        if not insee or not city:
            continue
        dep = insee[:2]
        houses = number(row, "prix_median_m2_maison", "prix_median_m2_maisons")
        apartments = number(row, "prix_median_m2_appartement", "prix_median_m2_appartements")
        house_sales = int(number(row, "ventes_maison", "ventes_maisons"))
        apt_sales = int(number(row, "ventes_appartement", "ventes_appartements"))
        key = norm(city) + "|" + dep
        rows.append((key, {
            "maison": houses,
            "appartement": apartments,
            "ventes_maison": house_sales,
            "ventes_appartement": apt_sales,
            "code_insee": insee,
            "commune": city
        }))
    if not rows:
        raise RuntimeError("Aucune commune reconnue dans le fichier DVF : vérifiez les noms de colonnes.")
    data = {
        "source": "DVF — DGFiP / OpenParcels, licence ouverte",
        "source_url": "https://www.data.gouv.fr/datasets/prix-immobiliers-medians-au-m2-par-commune-dvf-2024-2025",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "communes": {key: value for key, value in rows}
    }
    os.makedirs("data", exist_ok=True)
    with open("data/dvf-prices.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Index DVF généré : {len(data['communes'])} communes.")

if __name__ == "__main__":
    main()
