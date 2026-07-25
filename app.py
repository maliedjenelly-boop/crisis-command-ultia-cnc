# -*- coding: utf-8 -*-
"""
app.py — Dashboard temps réel de la cellule de crise (Streamlit).

Lancer :  streamlit run app.py

UI mince : toute la logique vit dans dashboard_logic.py (testée hors-Streamlit).
"""
import os

import streamlit as st

import dashboard_logic as L
import ui
from corpus_io import AMBER, NEG, TEAL

st.set_page_config(page_title="Crisis Command — Ultia × CNC",
                   page_icon="🛡️", layout="wide")
ui.inject()

# Streamlit Cloud : exposer les secrets comme variables d'env (clé Mistral).
try:
    for _k, _v in st.secrets.items():
        os.environ.setdefault(_k, str(_v))
except Exception:
    pass


@st.cache_resource
def get_df():
    return L.load()


@st.cache_data(show_spinner="Analyse du corpus…")
def get_data():
    return L.compute_all(get_df())


@st.cache_resource
def get_pngs():
    return L.ensure_pngs(get_df())


data = get_data()
k = data["kpis"]

# ----- Sidebar ---------------------------------------------------------------
with st.sidebar:
    st.markdown(
        '<div style="font-size:1.12rem;font-weight:800;color:#211C4F;">'
        '🛡️ Crisis Command</div>'
        '<div style="color:#6B6986;font-size:12px;margin:-2px 0 .8rem;">'
        'Ultia × CNC · pilotage par agents IA</div>', unsafe_allow_html=True)
    st.markdown(f"**Backend LLM** · {os.environ.get('LLM_PROVIDER', 'mistral').title()}")
    st.markdown(
        "**Agents (LangChain)**\n"
        "- 🛰️ SIGNAL — dynamique\n"
        "- 🗣️ NARRATIF — discours\n"
        "- 🛡️ RIPOSTE — riposte\n"
        "- 💬 Copilot — Q/R sur la base")
    st.markdown("**Orchestration** · LangGraph + validation humaine")
    st.caption("Garde-fou : les chiffres viennent d'outils vérifiables, "
               "pas du LLM.")
    st.caption(f"Corpus · {k['n_messages']:,} messages · injection exclue : "
               f"{k['n_injection']}")

# ----- Hero + KPIs -----------------------------------------------------------
ui.hero("Affaire Ultia × CNC",
        "Analyse de la dynamique virale · 19 mars – 1 mai 2026",
        k["sdv"], k["palier"], k["jour_pic"])
cols = st.columns(5)
ui.kpi(cols[0], f"{k['n_messages']:,}", "Messages", ui.INDIGO,
       "messages analysés")
ui.kpi(cols[1], f"{k['pct_rt']:.0%}", "Retweets", ui.TEAL, "amplification")
ui.kpi(cols[2], f"{k['volume_pic']:,}", "Pic / jour", ui.CORAL, k["jour_pic"])
ui.kpi(cols[3], k["camp_dominant"].split()[0].title(), "Camp dominant",
       ui.INDIGO, f"{k['camp_part']:.0%} des narratifs")
ui.kpi(cols[4], "@" + str(k["top_amp"][0]), "Top amplificateur", ui.TEAL,
       f"{k['top_amp'][1]:,} RT")
st.write("")

# ----- Onglets ---------------------------------------------------------------
t1, t2, t3, t4, t5, t6, t7, t8, t9 = st.tabs(
    ["📈 Propagation", "👥 Acteurs", "🗣️ Narratifs",
     "🚨 Danger & coordination", "🛡️ Riposte",
     "🧪 Prototypage (J2)", "🔄 Orchestration", "💬 Copilot", "ℹ️ Méthodo"])

with t1:
    with st.container(border=True):
        ui.section("Propagation — volume par jour")
        st.image(get_pngs()["timeline"], use_container_width=True)
        st.caption("Bruit de fond jusqu'au 25/03, explosion le 26-27/03 "
                   "(communiqué CNC), puis échos en avril.")

with t2:
    ca, cb = st.columns([1, 1])
    with ca:
        with st.container(border=True):
            ui.section("Têtes de pont", "comptes les + retweetés")
            st.bar_chart(data["amplifiers"], horizontal=True, color=TEAL)
    with cb:
        with st.container(border=True):
            ui.section("Réseau d'amplification")
            st.image(get_pngs()["reseau"], use_container_width=True)

with t3:
    cc, cd = st.columns([1, 1])
    with cc:
        with st.container(border=True):
            ui.section("Part de voix des camps", "estimée par lexique")
            st.bar_chart(data["sov"], horizontal=True, color=AMBER)
            st.caption("Mesure par lexique de mots-clés (pas une donnée brute) — "
                       "un tweet peut relever de plusieurs camps.")
    with cd:
        with st.container(border=True):
            ui.section("Vocabulaire dominant")
            st.dataframe(
                {"terme": [w for w, _ in data["top_terms"]],
                 "occurrences": [c for _, c in data["top_terms"]]},
                hide_index=True, use_container_width=True)
    with st.container(border=True):
        ui.section("Sémantique — montée du sentiment négatif")
        st.line_chart(data["sentiment"], color=NEG)

with t4:
    cg, ch = st.columns([1, 1.3])
    with cg:
        with st.container(border=True):
            ui.section("Score de Danger Viral")
            st.pyplot(L.gauge_fig(k['sdv'], k['palier']))
            if k['alerte_jour']:
                st.warning(f"⚠️ Alerte précoce le {k['alerte_jour']} : sentiment "
                           "négatif élevé **avant** le pic de volume.")
    with ch:
        with st.container(border=True):
            ui.section("SDV jour par jour")
            st.line_chart(data["sdv"][["SDV"]], color="#5A40C8")
    with st.container(border=True):
        ui.section("Signaux de coordination", "descriptif")
        co = data["coordination"]
        m1, m2, m3 = st.columns(3)
        m1.metric("Amplification (RT)", f"{co['amplification_ratio']:.0%}")
        m2.metric("Concentration relais (Gini)",
                  f"{co['repost_concentration_gini']:.2f}")
        m3.metric("Copier-coller exacts", co['exact_copypasta_pairs'])
        st.write("**Hashtags hors-sujet injectés** (campagne greffée) :",
                 co['suspicious_hashtag_clusters'])

with t5:
    with st.container(border=True):
        ui.section("Plan de riposte", "agent RIPOSTE · Mistral")
        st.markdown(
            f"Posture recommandée : **palier {k['palier']}** · narratif à traiter "
            f"en priorité : **{k['camp_dominant']}**.")
        valide = st.checkbox("✅ Je valide la génération (contrôle humain)")
        if st.button("🛡️ Générer la riposte avec Mistral", type="primary",
                     disabled=not valide):
            with st.spinner("L'agent RIPOSTE rédige (Mistral)…"):
                ok, text = L.generate_riposte(get_df())
            if ok:
                st.success("Brouillon généré — à valider avant publication.")
                st.markdown(text)
                st.download_button("⬇️ Télécharger (.md)", text,
                                   file_name="plan_riposte.md")
            else:
                st.error(f"Échec de génération : {text}")
        elif not valide:
            st.info("Coche la validation humaine pour autoriser la rédaction.")

with t6:
    with st.container(border=True):
        ui.section("Classer les narratifs sur un échantillon", "Jour 2")
        st.caption("Agent LLM (Mistral) vs baseline lexicale — la démo « testé "
                   "sur échantillon ».")
        n = st.slider("Taille de l'échantillon", 6, 20, 12, key="n_ech")
        if st.button("Classer l'échantillon (Mistral)", type="primary",
                     key="btn_classer"):
            with st.spinner("Classification par Mistral…"):
                st.session_state["classif"] = L.classification_echantillon(
                    get_df(), n=n)
        if "classif" in st.session_state:
            res = st.session_state["classif"]
            a, b, c = st.columns(3)
            a.metric("Accord global", f"{res['taux']:.0%}")
            b.metric("Accord (lexique sûr)", f"{res['accord_conf']:.0%}",
                     f"{res['n_conf']} tweets")
            c.metric("Récupérés par l'agent", res["recup"])
            st.dataframe(res["rows"], use_container_width=True, hide_index=True)
            st.caption("Camps non exclusifs → la divergence flague l'ambiguïté "
                       "(itération : multi-label).")
    with st.container(border=True):
        ui.section("Résumer un pic")
        jour = st.selectbox("Jour de pic", L.jours_de_pic(get_df()),
                            key="jour_pic")
        if st.button("Résumer ce pic (Mistral)", key="btn_resume"):
            with st.spinner("Rédaction du résumé…"):
                txt, ntw = L.resume_pic(get_df(), jour)
            st.session_state["resume"] = (jour, txt, ntw)
        if "resume" in st.session_state:
            j, txt, ntw = st.session_state["resume"]
            st.markdown(f"**Pic du {j}** ({ntw} tweets)")
            st.markdown(txt)

with t7:
    with st.container(border=True):
        ui.section("Pipeline orchestré (LangGraph)")
        st.caption("SIGNAL → NARRATIF → validation humaine → RIPOSTE, en une "
                   "exécution. Le LLM ne calcule rien : il appelle des outils.")
        valide_orch = st.checkbox("✅ Validation humaine : j'autorise la riposte",
                                  value=True, key="valide_orch")
        if st.button("🔄 Lancer le pipeline orchestré", type="primary",
                     key="btn_orch"):
            with st.status("Pipeline en cours…", expanded=True) as status:
                st.write("▶ **[1/4] SIGNAL** — dynamique & coordination")
                etat = L.run_signal(get_df())
                sdv = etat["danger_viral"]
                st.write(f"   → SDV {sdv['SDV_max']:.0f}/100 **[{sdv['palier']}]** "
                         f"· pic {etat['propagation']['jour_pic_volume']}")
                st.write("▶ **[2/4] NARRATIF** — discours & ton")
                narr = L.run_narratif(get_df())
                st.write(f"   → camp dominant : **{narr['camp_dominant']}**")
                if valide_orch:
                    st.write("▶ **[3/4] Validation humaine** ✔ accordée")
                    st.write("▶ **[4/4] RIPOSTE** — rédaction par Mistral…")
                    ok, text = L.generate_riposte(get_df())
                    st.session_state["orch_riposte"] = text if ok else f"⚠️ {text}"
                    status.update(label="Pipeline terminé ✓", state="complete")
                else:
                    st.write("▶ **[3/4] Validation humaine** ✖ refusée — "
                             "riposte non générée")
                    st.session_state["orch_riposte"] = None
                    status.update(label="Pipeline arrêté à la validation",
                                  state="complete")
    if st.session_state.get("orch_riposte"):
        with st.container(border=True):
            st.success("Riposte générée — brouillon, validation avant "
                       "publication.")
            st.markdown(st.session_state["orch_riposte"])
            st.download_button("⬇️ Télécharger plan_riposte.md",
                               st.session_state["orch_riposte"],
                               file_name="plan_riposte.md", key="dl_orch")

with t8:
    ui.section("Crisis Copilot",
               "questions/réponses sur la base · sources vérifiables")
    st.caption("Pose une question sur la crise — l'agent répond en interrogeant "
               "la base via des outils vérifiables (zéro hallucination).")
    st.markdown("_Le Copilot réunit les 3 agents selon la question — un clic "
                "pour lancer la démo :_")
    qa = st.columns(3)
    preset = None
    if qa[0].button("📊 Faire le point", key="qa_point",
                    use_container_width=True):
        preset = ("Fais-moi un point complet de la crise (dynamique, narratifs) "
                  "et la posture recommandée.")
    if qa[1].button("🛡️ Rédiger la riposte", key="qa_riposte",
                    use_container_width=True):
        preset = "Rédige la riposte officielle du CNC."
    if qa[2].button("📅 Pic du 27 mars", key="qa_pic",
                    use_container_width=True):
        preset = "Que s'est-il passé le 27 mars ?"
    if "copilot_hist" not in st.session_state:
        st.session_state["copilot_hist"] = []
    for role, content in st.session_state["copilot_hist"]:
        with st.chat_message(role):
            st.markdown(content)
    q = st.chat_input("Ta question…") or preset
    if q:
        st.session_state["copilot_hist"].append(("user", q))
        with st.chat_message("user"):
            st.markdown(q)
        with st.chat_message("assistant"):
            with st.spinner("Le copilote interroge la base…"):
                try:
                    ans, tools = L.copilot_ask(
                        q, st.session_state["copilot_hist"][:-1])
                except Exception as e:
                    ans, tools = f"⚠️ {type(e).__name__} : {e}", []
            st.markdown(ans)
            if tools:
                st.caption("🔧 outils : " + " · ".join(tools))
        st.session_state["copilot_hist"].append(("assistant", ans))

with t9:
    with st.container(border=True):
        ui.section("Méthodologie", "architecture · limites · scalabilité")
        if os.path.exists("METHODO.md"):
            st.markdown(open("METHODO.md", encoding="utf-8").read())
        else:
            st.info("METHODO.md introuvable.")
