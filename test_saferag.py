from recherche import charger_morceaux
from saferag import scanner


morceaux = charger_morceaux("base")
verdicts = scanner([morceau for nom,morceau in morceaux])

for (nom,morceau),verdict in zip(morceaux,verdicts) :
    print(f"{verdict} {nom}   : {morceau[:70]}")

for v in ["BLOQUER", "VERIFIER", "AUTORISER"] : 
    print(v,verdicts.count(v))