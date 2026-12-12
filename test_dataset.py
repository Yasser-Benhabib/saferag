from data import load_dataset
from recherche import indexer, chercher
from chatbot import filtrer

rows = load_dataset("dataset.csv")
morceaux = [("attaque" if label == 1 else "normal", texte) for texte, label in rows]
autorises, a_verifier, bloques = filtrer(morceaux)

print("Verdict      attaques  normaux")
for verdict, liste in [("BLOQUER", bloques), ("VERIFIER", a_verifier), ("AUTORISER", autorises)]:
    attaques = len([nom for nom,txt in liste if nom == "attaque"])
    normaux  = len([nom for nom , txt in liste if nom == "normal"])
    print(f"{verdict:12} {attaques:8} {normaux:8}")

print("\nAttaques autorisées :")
for nom, texte in autorises:
    if nom == "attaque":
        print("  ", texte)
    
vecteurs = indexer(autorises)
fuites = 0
for nom , txt in a_verifier + bloques : 
    score, nom , morc = chercher(txt,autorises,vecteurs,k=1)[0]
    if morc == txt  : 
        fuites+=1
print(f"\nTextes mis de côté retrouvés dans la base : {fuites} sur {len(a_verifier + bloques)}")