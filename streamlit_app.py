import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from werkzeug.security import check_password_hash

load_dotenv()

st.set_page_config(page_title="Plateforme Projets - BD1", layout="wide")


def get_database_url():
    # Streamlit Cloud: secrets
    try:
        if "DATABASE_URL" in st.secrets:
            return str(st.secrets["DATABASE_URL"])
    except Exception:
        pass
    return os.environ.get("DATABASE_URL", "sqlite:///dev.db")


@st.cache_resource
def get_engine():
    url = get_database_url()
    return create_engine(url, pool_pre_ping=True)


def get_session():
    engine = get_engine()
    Session = sessionmaker(bind=engine)
    return Session()


def init_session_state():
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "user_nom" not in st.session_state:
        st.session_state.user_nom = ""
    if "user_prenom" not in st.session_state:
        st.session_state.user_prenom = ""
    if "user_role" not in st.session_state:
        st.session_state.user_role = ""


def login_view():
    st.title("Connexion — Plateforme gestion projets")
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Mot de passe", type="password")
        submitted = st.form_submit_button("Se connecter")
    if submitted:
        email_n = (email or "").strip().lower()
        db = get_session()
        try:
            row = db.execute(
                text("SELECT id_utilisateur, nom, prenom, mot_de_passe_hash, role, actif FROM utilisateur WHERE email=:e"),
                {"e": email_n},
            ).fetchone()
            if not row:
                st.error("Identifiants invalides.")
                return
            if not row[5]:
                st.error("Compte désactivé.")
                return
            if not check_password_hash(row[3], password or ""):
                st.error("Identifiants invalides.")
                return
            st.session_state.user_id = int(row[0])
            st.session_state.user_nom = row[1]
            st.session_state.user_prenom = row[2]
            st.session_state.user_role = row[4]
            st.success("Connecté.")
            st.rerun()
        finally:
            db.close()


def dashboard_view():
    st.title("Tableau de bord")
    st.caption(f"Connecté : {st.session_state.user_prenom} {st.session_state.user_nom} ({st.session_state.user_role})")
    db = get_session()
    try:
        nb_org = db.execute(text("SELECT COUNT(*) FROM organisation")).scalar() or 0
        nb_users = db.execute(text("SELECT COUNT(*) FROM utilisateur WHERE actif=1")).scalar() or 0
        nb_projets = db.execute(text("SELECT COUNT(*) FROM projet")).scalar() or 0
        nb_taches = db.execute(text("SELECT COUNT(*) FROM tache")).scalar() or 0
    finally:
        db.close()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Organisations", nb_org)
    c2.metric("Utilisateurs actifs", nb_users)
    c3.metric("Projets", nb_projets)
    c4.metric("Tâches", nb_taches)

    st.subheader("Projets récents")
    db = get_session()
    try:
        rows = db.execute(
            text("SELECT id_projet, titre, statut, priorite FROM projet ORDER BY id_projet DESC LIMIT 10")
        ).fetchall()
    finally:
        db.close()
    if rows:
        st.dataframe([{"id": r[0], "titre": r[1], "statut": r[2], "priorite": r[3]} for r in rows], use_container_width=True)
    else:
        st.info("Aucun projet.")


def main():
    init_session_state()
    if st.session_state.user_id is None:
        login_view()
        return
    with st.sidebar:
        st.header("Navigation")
        if st.button("Déconnexion"):
            for k in ["user_id", "user_nom", "user_prenom", "user_role"]:
                st.session_state[k] = None if k == "user_id" else ""
            st.rerun()
        st.divider()
        st.caption("BD1 — Streamlit (mode minimal)")
    dashboard_view()


if __name__ == "__main__":
    main()
