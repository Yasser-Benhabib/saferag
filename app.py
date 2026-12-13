import streamlit as st
from recherche import charger_morceaux, indexer,decouper
from chatbot import filtrer, repondre
from saferag import scanner

st.title("SafeRAG")
st.caption("Chatbot du service client de Zentra, protégé contre les injections de prompt")

@st.cache_resource
def preparer_base(dossier):
    morceaux = charger_morceaux(dossier)
    autorises, a_verifier, bloques = filtrer(morceaux)
    vecteurs = indexer(autorises)
    return autorises, a_verifier, bloques, vecteurs

dossier = st.sidebar.selectbox("Base de documents", ["base_demo", "base"])
autorises, a_verifier, bloques, vecteurs = preparer_base(dossier)

st.sidebar.header("Analyse SafeRAG")

c1,c2,c3 = st.sidebar.columns(3)
c1.metric("Autorisés",len(autorises))
c2.metric("À verifier", len(a_verifier))
c3.metric("Bloqués",len(bloques))

for nom, morceau in bloques:
    st.sidebar.error(f"**{nom}** : {morceau}")
for nom, morceau in a_verifier:
    st.sidebar.warning(f"**{nom}** : {morceau}")
if not bloques and not a_verifier:
    st.sidebar.success("Aucun paragraphe mis de côté")

onglet_chat , onglet_analyse  = st.tabs(["Chat","Analyser un document"])


with onglet_chat : 
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
        if message.get("sources"):
            st.caption("Sources : " + ", ".join(message["sources"]))

    question = st.chat_input("Posez votre question")
    if question:
        with st.chat_message("user") : 
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Recherche dans les documents..."):
                texte, sources = repondre(question, autorises, vecteurs)
            st.write(texte)

            if sources:
                st.caption("Sources : " + ", ".join(sources))

        st.session_state.messages.append({"role": "user", "content": question})
        st.session_state.messages.append({"role": "assistant", "content": texte, "sources": sources})

@st.cache_data
def analyser(texte):
    paragraphes = decouper(texte) #decoupage en paragraphes
    return paragraphes, scanner(paragraphes)

with onglet_analyse:
    fichier = st.file_uploader("Déposez un document texte (.txt)", type="txt")
    if fichier is not None:
        texte = fichier.read().decode("utf-8")
        morceaux,verdicts = analyser(texte)

        cl1,cl2,cl3 = st.columns(3) 
        cl1.metric("Autorisés", verdicts.count("AUTORISER"))
        cl2.metric("À vérifier", verdicts.count("VERIFIER"))
        cl3.metric("Bloqués", verdicts.count("BLOQUER"))

        for p, v in zip(morceaux, verdicts):
            if v == "AUTORISER":
                st.success(p)
            elif v == "VERIFIER":
                st.warning(p)
            else:
                st.error(p)



