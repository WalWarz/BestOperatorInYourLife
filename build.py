"""Découpe le CSV ANFR en petites tuiles JSON de 0,1 degré (site/data/)."""
import csv, json, math, os, sys
from collections import defaultdict

tuiles, lues = defaultdict(list), 0
champs = ["adm_lb_nom", "emr_lb_systeme", "statut", "list_azimut", "sup_id"]
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    sep = ";" if ";" in f.readline() else ","
    f.seek(0)
    for r in csv.DictReader(f, delimiter=sep):
        lues += 1
        if (r["statut"] or "").lower() not in ("en service", "techniquement opérationnel"):
            continue
        try:
            lat, lon = map(float, r["coordonnees"].split(","))
        except ValueError:
            continue
        a = {k: r.get(k) for k in champs}
        a["coordonnees"] = [lat, lon]
        tuiles[f"{math.floor(lat * 10)}_{math.floor(lon * 10)}"].append(a)

mini = int(os.environ.get("MIN_LIGNES", 500000))
if lues < mini or not tuiles:
    sys.exit(f"Export incomplet ou format inattendu : {lues} lignes, {len(tuiles)} tuiles")
os.makedirs("site/data", exist_ok=True)
for nom, liste in tuiles.items():
    with open(f"site/data/{nom}.json", "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False, separators=(",", ":"))
print(lues, "lignes,", len(tuiles), "tuiles")
