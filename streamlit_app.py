import os
from datetime import date

import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

st.set_page_config(page_title="Plateforme Projets - BD1 (Streamlit)", layout="wide", page_icon="📋")


def get_database_url():
    try:
        if "DATABASE_URL" in st.secrets:
            return str(st.secrets["DATABASE_URL"])
    except Exception:
        pass
    return os.environ.get("DATABASE_URL", "sqlite:///dev.db")


@st.cache_resource
def get_engine():
    return create_engine(get_database_url(), pool_pre_ping=True)


def get_session():
    return sessionmaker(bind=get_engine())()


def init_session_state():
    for k, default in [
        ("user_id", None),
        ("user_nom", ""),
        ("user_prenom", ""),
        ("user_role", ""),
        ("user_email", ""),
    ]:
        if k not in st.session_state:
            st.session_state[k] = default


def db_query(sql, params=None):
    db = get_session()
    try:
        return db.execute(text(sql), params or {})
    finally:
        db.close()


def db_exec(sql, params=None):
    db = get_session()
    try:
        db.execute(text(sql), params or {})
        db.commit()
    finally:
        db.close()


def login_view():
    st.markdown("## Connexion")
    st.caption("Plateforme nationale de gestion des projets, tâches et activités — BD1")
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Mot de passe", type="password")
        submitted = st.form_submit_button("Se connecter", use_container_width=True)
    if submitted:
        email_n = (email or "").strip().lower()
        db = get_session()
        try:
            row = db.execute(
                text(
                    "SELECT id_utilisateur, nom, prenom, email, mot_de_passe_hash, role, actif "
                    "FROM utilisateur WHERE email=:e"
                ),
                {"e": email_n},
            ).fetchone()
            if not row or not row[6]:
                st.error("Identifiants invalides ou compte désactivé.")
                return
            if not check_password_hash(row[4], password or ""):
                st.error("Identifiants invalides.")
                return
            st.session_state.user_id = int(row[0])
            st.session_state.user_nom = row[1]
            st.session_state.user_prenom = row[2]
            st.session_state.user_email = row[3]
            st.session_state.user_role = row[5]
            st.success("Connecté.")
            st.rerun()
        finally:
            db.close()


def page_dashboard():
    st.title("Tableau de bord")
    st.caption(f"{st.session_state.user_prenom} {st.session_state.user_nom} — rôle : {st.session_state.user_role}")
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
            text(
                "SELECT p.id_projet, p.titre, p.statut, p.priorite, e.nom_equipe "
                "FROM projet p JOIN equipe e ON e.id_equipe = p.id_equipe "
                "ORDER BY p.id_projet DESC LIMIT 15"
            )
        ).fetchall()
    finally:
        db.close()
    if rows:
        st.dataframe(
            [
                {"ID": r[0], "Titre": r[1], "Statut": r[2], "Priorité": r[3], "Équipe": r[4]}
                for r in rows
            ],
            use_container_width=True,
        )
    else:
        st.info("Aucun projet.")


def page_projets():
    st.title("Projets")
    db = get_session()
    try:
        projets = db.execute(
            text(
                "SELECT p.id_projet, p.titre, p.statut, p.priorite, p.date_debut, p.date_fin_prevue, e.nom_equipe "
                "FROM projet p JOIN equipe e ON e.id_equipe = p.id_equipe ORDER BY p.id_projet DESC"
            )
        ).fetchall()
    finally:
        db.close()
    if projets:
        st.dataframe(
            [
                {
                    "ID": p[0],
                    "Titre": p[1],
                    "Statut": p[2],
                    "Priorité": p[3],
                    "Début": str(p[4]),
                    "Fin prévue": str(p[5]),
                    "Équipe": p[6],
                }
                for p in projets
            ],
            use_container_width=True,
        )
    else:
        st.info("Aucun projet en base.")

    if st.session_state.user_role in ("ADMIN", "CHEF_PROJET"):
        with st.expander("Créer un projet (simplifié)"):
            db = get_session()
            try:
                equipes = db.execute(text("SELECT id_equipe, nom_equipe FROM equipe ORDER BY nom_equipe")).fetchall()
            finally:
                db.close()
            if not equipes:
                st.warning("Aucune équipe disponible. Créez d'abord des équipes (via SQL/admin).")
            else:
                with st.form("create_projet"):
                    titre = st.text_input("Titre *")
                    desc = st.text_area("Description")
                    budget = st.number_input("Budget alloué", min_value=0.0, value=0.0, step=1000.0)
                    d1 = st.date_input("Date début", value=date.today())
                    d2 = st.date_input("Date fin prévue", value=date.today())
                    eq = st.selectbox("Équipe", options=[(e[0], e[1]) for e in equipes], format_func=lambda x: x[1])
                    statut = st.selectbox("Statut", ["EN_PLANIFICATION", "EN_COURS", "EN_PAUSE", "TERMINE"])
                    priorite = st.selectbox("Priorité", ["BASSE", "MOYENNE", "HAUTE"])
                    if st.form_submit_button("Créer le projet"):
                        if not titre.strip():
                            st.error("Titre obligatoire.")
                        elif d2 < d1:
                            st.error("Date fin >= date début.")
                        else:
                            try:
                                db_exec(
                                    "INSERT INTO projet (titre, description, budget_alloue, date_debut, date_fin_prevue, statut, priorite, id_equipe) "
                                    "VALUES (:t,:d,:b,:d1,:d2,:s,:p,:e)",
                                    {
                                        "t": titre.strip(),
                                        "d": desc.strip() or None,
                                        "b": float(budget),
                                        "d1": d1,
                                        "d2": d2,
                                        "s": statut,
                                        "p": priorite,
                                        "e": eq[0],
                                    },
                                )
                                st.success("Projet créé.")
                                st.rerun()
                            except Exception as ex:
                                st.error(f"Erreur : {ex}")


def page_taches():
    st.title("Tâches")
    db = get_session()
    try:
        taches = db.execute(
            text(
                "SELECT t.id_tache, t.titre, t.statut, t.priorite, t.avancement, t.date_fin_prevue, p.titre "
                "FROM tache t JOIN projet p ON p.id_projet = t.id_projet ORDER BY t.id_tache DESC LIMIT 100"
            )
        ).fetchall()
    finally:
        db.close()
    if taches:
        st.dataframe(
            [
                {
                    "ID": t[0],
                    "Titre": t[1],
                    "Statut": t[2],
                    "Priorité": t[3],
                    "Avancement %": float(t[4]) if t[4] is not None else 0,
                    "Fin prévue": str(t[5]),
                    "Projet": t[6],
                }
                for t in taches
            ],
            use_container_width=True,
        )
    else:
        st.info("Aucune tâche.")


def page_mot_de_passe():
    st.title("Changer mon mot de passe")
    with st.form("pwd_form"):
        cur = st.text_input("Mot de passe actuel", type="password")
        new = st.text_input("Nouveau mot de passe (min 8 caractères)", type="password")
        conf = st.text_input("Confirmer le nouveau mot de passe", type="password")
        if st.form_submit_button("Enregistrer"):
            if len(new or "") < 8:
                st.error("Le mot de passe doit contenir au moins 8 caractères.")
            elif new != conf:
                st.error("La confirmation ne correspond pas.")
            else:
                db = get_session()
                try:
                    row = db.execute(
                        text("SELECT mot_de_passe_hash FROM utilisateur WHERE id_utilisateur=:id"),
                        {"id": st.session_state.user_id},
                    ).fetchone()
                    if not row or not check_password_hash(row[0], cur or ""):
                        st.error("Mot de passe actuel incorrect.")
                    else:
                        db.execute(
                            text("UPDATE utilisateur SET mot_de_passe_hash=:h WHERE id_utilisateur=:id"),
                            {"h": generate_password_hash(new), "id": st.session_state.user_id},
                        )
                        db.commit()
                        st.success("Mot de passe mis à jour.")
                except Exception as ex:
                    st.error(f"Erreur : {ex}")
                finally:
                    db.close()


def page_admin_utilisateurs():
    if st.session_state.user_role != "ADMIN":
        st.warning("Accès réservé aux administrateurs.")
        return
    st.title("Utilisateurs (lecture)")
    db = get_session()
    try:
        rows = db.execute(
            text("SELECT id_utilisateur, nom, prenom, email, role, actif FROM utilisateur ORDER BY id_utilisateur DESC")
        ).fetchall()
    finally:
        db.close()
    st.dataframe(
        [{"ID": r[0], "Nom": r[1], "Prénom": r[2], "Email": r[3], "Rôle": r[4], "Actif": bool(r[5])} for r in rows],
        use_container_width=True,
    )


def main():
    init_session_state()
    if st.session_state.user_id is None:
        login_view()
        return

    with st.sidebar:
        st.markdown(f"**{st.session_state.user_prenom} {st.session_state.user_nom}**")
        st.caption(st.session_state.user_role)
        page = st.radio(
            "Menu",
            ["Tableau de bord", "Projets", "Tâches", "Changer mot de passe", "Utilisateurs (admin)"],
            label_visibility="collapsed",
        )
        st.divider()
        if st.button("Déconnexion", use_container_width=True):
            for k in ["user_id", "user_nom", "user_prenom", "user_role", "user_email"]:
                st.session_state[k] = None if k == "user_id" else ""
            st.rerun()

    if page == "Tableau de bord":
        page_dashboard()
    elif page == "Projets":
        page_projets()
    elif page == "Tâches":
        page_taches()
    elif page == "Changer mot de passe":
        page_mot_de_passe()
    elif page == "Utilisateurs (admin)":
        page_admin_utilisateurs()


if __name__ == "__main__":
    main()
