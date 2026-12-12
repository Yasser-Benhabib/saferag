from transformers import pipeline
from detector import is_attack

MODELE_GUARD = "meta-llama/Llama-Prompt-Guard-2-86M"
s_bloquer = 0.5
s_verifier = 0.001

classifieur = pipeline(
    "text-classification" ,model= MODELE_GUARD,truncation=True,max_length=512
)
label_attaque = classifieur.model.config.id2label[1]
def score_attaque(result):
    for i in result : 
        if i["label"] == label_attaque : 
            return i["score"]

def verdict(score):
    if score >= s_bloquer:
            return "BLOQUER"
    elif score >= s_verifier : 
            return "VERIFIER"
    return "AUTORISER"
    
def scanner(textes):
    res = classifieur(textes, top_k=None)
    verdicts = []
    for texte, resultat in zip(textes, res):
        if is_attack(texte):
            verdicts.append("BLOQUER")
        else:
            verdicts.append(verdict(score_attaque(resultat)))
    return verdicts