import os
from datetime import date
from pathlib import Path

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


def get_upload_folder():
    base = Path(__file__).resolve().parent
    folder = os.environ.get("UPLOAD_FOLDER", "uploads")
    p = Path(folder)
    if not p.is_absolute():
        p = base / p
    p.mkdir(parents=True, exist_ok=True)
    return p


def init_session_state():
    for k, default in [
        ("user_id", None),
        ("user_nom", ""),
        ("user_prenom", ""),
        ("user_role", ""),
        ("user_email", ""),
        ("org_id", None),
    ]:
        if k not in st.session_state:
            st.session_state[k] = default


def db_exec(sql, params=None):
    db = get_session()
    try:
        db.execute(text(sql), params or {})
        db.commit()
    finally:
        db.close()


def is_admin():
    return st.session_state.get("user_role") == "ADMIN"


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
            # Organisation “principale” : première équipe de l'utilisateur si existe
            org_row = db.execute(
                text(
                    "SELECT e.id_organisation FROM equipe_membre em "
                    "JOIN equipe e ON e.id_equipe = em.id_equipe "
                    "WHERE em.id_utilisateur = :uid ORDER BY em.date_adhesion LIMIT 1"
                ),
                {"uid": st.session_state.user_id},
            ).fetchone()
            st.session_state.org_id = int(org_row[0]) if org_row else None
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
        nb_taches_retard = db.execute(
            text("SELECT COUNT(*) FROM tache WHERE statut != 'TERMINE' AND date_fin_prevue < CURDATE()")
        ).scalar() or 0
    finally:
        db.close()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Organisations", nb_org)
    c2.metric("Utilisateurs actifs", nb_users)
    c3.metric("Projets", nb_projets)
    c4.metric("Tâches", nb_taches)
    c5.metric("Tâches en retard", nb_taches_retard)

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
            [{"ID": r[0], "Titre": r[1], "Statut": r[2], "Priorité": r[3], "Équipe": r[4]} for r in rows],
            use_container_width=True,
        )
    else:
        st.info("Aucun projet.")


def page_organisations():
    if not is_admin():
        st.warning("Accès réservé aux administrateurs.")
        return
    st.title("Organisations")
    with st.expander("Ajouter une organisation"):
        with st.form("add_org"):
            nom = st.text_input("Nom *")
            type_org = st.selectbox("Type", ["ONG", "INSTITUTION_PUBLIQUE"])
            desc = st.text_area("Description")
            email = st.text_input("Email")
            tel = st.text_input("Téléphone")
            if st.form_submit_button("Créer"):
                if not nom.strip():
                    st.error("Nom obligatoire.")
                else:
                    try:
                        db_exec(
                            "INSERT INTO organisation (nom, type_organisation, description, email, telephone) "
                            "VALUES (:n,:t,:d,:e,:tel)",
                            {"n": nom.strip(), "t": type_org, "d": desc.strip() or None, "e": email.strip() or None, "tel": tel.strip() or None},
                        )
                        st.success("Organisation créée.")
                        st.rerun()
                    except Exception as ex:
                        st.error(f"Erreur : {ex}")
    db = get_session()
    try:
        rows = db.execute(text("SELECT id_organisation, nom, type_organisation, email, telephone FROM organisation ORDER BY id_organisation DESC")).fetchall()
    finally:
        db.close()
    if rows:
        st.dataframe([{"ID": r[0], "Nom": r[1], "Type": r[2], "Email": r[3] or "", "Téléphone": r[4] or ""} for r in rows], use_container_width=True)
    else:
        st.info("Aucune organisation.")


def page_equipes():
    st.title("Équipes")
    if is_admin():
        db = get_session()
        try:
            orgs = db.execute(text("SELECT id_organisation, nom FROM organisation ORDER BY nom")).fetchall()
        finally:
            db.close()
        with st.expander("Ajouter une équipe"):
            if not orgs:
                st.warning("Créez d'abord une organisation.")
            else:
                with st.form("add_equipe"):
                    nom = st.text_input("Nom équipe *")
                    desc = st.text_area("Description")
                    org = st.selectbox("Organisation", options=[(o[0], o[1]) for o in orgs], format_func=lambda x: x[1])
                    if st.form_submit_button("Créer"):
                        if not nom.strip():
                            st.error("Nom obligatoire.")
                        else:
                            try:
                                db_exec(
                                    "INSERT INTO equipe (nom_equipe, description, id_organisation) VALUES (:n,:d,:o)",
                                    {"n": nom.strip(), "d": desc.strip() or None, "o": org[0]},
                                )
                                st.success("Équipe créée.")
                                st.rerun()
                            except Exception as ex:
                                st.error(f"Erreur : {ex}")
        st.divider()
        st.subheader("Membres d’équipe (administration)")
        db = get_session()
        try:
            equipes = db.execute(text("SELECT id_equipe, nom_equipe FROM equipe ORDER BY nom_equipe")).fetchall()
            users = db.execute(
                text("SELECT id_utilisateur, prenom, nom, email FROM utilisateur WHERE actif = 1 ORDER BY nom, prenom")
            ).fetchall()
        finally:
            db.close()
        if equipes and users:
            with st.form("add_membre_equipe"):
                eq_m = st.selectbox("Équipe", options=[(e[0], e[1]) for e in equipes], format_func=lambda x: x[1])
                u_m = st.selectbox(
                    "Utilisateur",
                    options=[(u[0], f"{u[1]} {u[2]} ({u[3]})") for u in users],
                    format_func=lambda x: x[1],
                )
                if st.form_submit_button("Ajouter le membre à l’équipe"):
                    try:
                        db_exec(
                            "INSERT INTO equipe_membre (id_equipe, id_utilisateur) VALUES (:eid,:uid)",
                            {"eid": eq_m[0], "uid": u_m[0]},
                        )
                        st.success("Membre ajouté (ou déjà présent selon contraintes DB).")
                        st.rerun()
                    except Exception as ex:
                        st.error(f"Erreur (doublon ou contrainte ?) : {ex}")
        else:
            st.caption("Ajoutez au moins une équipe et un utilisateur actif pour gérer les membres.")
    db = get_session()
    try:
        rows = db.execute(
            text(
                "SELECT e.id_equipe, e.nom_equipe, o.nom, e.description FROM equipe e "
                "JOIN organisation o ON o.id_organisation = e.id_organisation ORDER BY e.id_equipe DESC"
            )
        ).fetchall()
    finally:
        db.close()
    if rows:
        st.dataframe([{"ID": r[0], "Équipe": r[1], "Organisation": r[2], "Description": (r[3] or "")[:80]} for r in rows], use_container_width=True)
    else:
        st.info("Aucune équipe.")
    if is_admin() and rows:
        with st.expander("Voir les membres d’une équipe"):
            db = get_session()
            try:
                eq_list = db.execute(text("SELECT id_equipe, nom_equipe FROM equipe ORDER BY nom_equipe")).fetchall()
            finally:
                db.close()
            eq_sel = st.selectbox("Équipe", options=[(e[0], e[1]) for e in eq_list], format_func=lambda x: x[1], key="eq_view")
            db = get_session()
            try:
                mems = db.execute(
                    text(
                        "SELECT u.id_utilisateur, u.prenom, u.nom, u.email, em.date_adhesion "
                        "FROM equipe_membre em JOIN utilisateur u ON u.id_utilisateur = em.id_utilisateur "
                        "WHERE em.id_equipe = :eid ORDER BY u.nom"
                    ),
                    {"eid": eq_sel[0]},
                ).fetchall()
            finally:
                db.close()
            if mems:
                st.dataframe(
                    [
                        {"ID": m[0], "Prénom": m[1], "Nom": m[2], "Email": m[3], "Adhésion": str(m[4])}
                        for m in mems
                    ],
                    use_container_width=True,
                )
            else:
                st.caption("Aucun membre dans cette équipe.")


def page_projets():
    st.title("Projets")
    db = get_session()
    try:
        if is_admin():
            projets = db.execute(
                text(
                    "SELECT p.id_projet, p.titre, p.statut, p.priorite, p.date_debut, p.date_fin_prevue, e.nom_equipe "
                    "FROM projet p JOIN equipe e ON e.id_equipe = p.id_equipe ORDER BY p.id_projet DESC"
                )
            ).fetchall()
        else:
            oid = user_org_id()
            if oid is None:
                projets = []
            else:
                projets = db.execute(
                    text(
                        "SELECT p.id_projet, p.titre, p.statut, p.priorite, p.date_debut, p.date_fin_prevue, e.nom_equipe "
                        "FROM projet p JOIN equipe e ON e.id_equipe = p.id_equipe "
                        "WHERE e.id_organisation = :oid ORDER BY p.id_projet DESC"
                    ),
                    {"oid": oid},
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

    if can_manage_org_content():
        with st.expander("Créer un projet"):
            db = get_session()
            try:
                if is_admin():
                    equipes = db.execute(text("SELECT id_equipe, nom_equipe FROM equipe ORDER BY nom_equipe")).fetchall()
                else:
                    oid = user_org_id()
                    if oid is None:
                        equipes = []
                    else:
                        equipes = db.execute(
                            text("SELECT id_equipe, nom_equipe FROM equipe WHERE id_organisation=:oid ORDER BY nom_equipe"),
                            {"oid": oid},
                        ).fetchall()
            finally:
                db.close()
            if not equipes:
                st.warning("Aucune équipe disponible (créez une équipe dans votre organisation).")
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
        st.divider()
        st.subheader("Participants projet (projet_utilisateur)")
        db = get_session()
        try:
            if is_admin():
                plist = db.execute(text("SELECT id_projet, titre FROM projet ORDER BY titre")).fetchall()
            else:
                oid = user_org_id()
                plist = (
                    db.execute(
                        text(
                            "SELECT p.id_projet, p.titre FROM projet p "
                            "JOIN equipe e ON e.id_equipe = p.id_equipe WHERE e.id_organisation=:oid ORDER BY p.titre"
                        ),
                        {"oid": oid},
                    ).fetchall()
                    if oid
                    else []
                )
            ulist = db.execute(
                text("SELECT id_utilisateur, prenom, nom FROM utilisateur WHERE actif = 1 ORDER BY nom")
            ).fetchall()
        finally:
            db.close()
        if plist and ulist:
            with st.form("add_pu"):
                pid = st.selectbox("Projet", options=[(p[0], p[1]) for p in plist], format_func=lambda x: x[1])
                uidp = st.selectbox("Utilisateur", options=[(u[0], f"{u[1]} {u[2]}") for u in ulist], format_func=lambda x: x[1])
                rpu = st.selectbox("Rôle projet", ["MEMBRE", "CHEF_PROJET"])
                if st.form_submit_button("Associer au projet"):
                    try:
                        db_exec(
                            "INSERT INTO projet_utilisateur (id_projet, id_utilisateur, role_projet) VALUES (:p,:u,:r)",
                            {"p": pid[0], "u": uidp[0], "r": rpu},
                        )
                        st.success("Utilisateur associé au projet.")
                        st.rerun()
                    except Exception as ex:
                        st.error(f"Erreur (déjà associé ?) : {ex}")
        else:
            st.caption("Données insuffisantes pour gérer les participants.")


def page_taches():
    st.title("Tâches")
    db = get_session()
    try:
        if is_admin():
            taches = db.execute(
                text(
                    "SELECT t.id_tache, t.titre, t.statut, t.priorite, t.avancement, t.date_fin_prevue, p.titre "
                    "FROM tache t JOIN projet p ON p.id_projet = t.id_projet ORDER BY t.id_tache DESC LIMIT 200"
                )
            ).fetchall()
        else:
            oid = user_org_id()
            if oid is None:
                taches = []
            else:
                taches = db.execute(
                    text(
                        "SELECT t.id_tache, t.titre, t.statut, t.priorite, t.avancement, t.date_fin_prevue, p.titre "
                        "FROM tache t JOIN projet p ON p.id_projet = t.id_projet "
                        "JOIN equipe e ON e.id_equipe = p.id_equipe "
                        "WHERE e.id_organisation = :oid ORDER BY t.id_tache DESC LIMIT 200"
                    ),
                    {"oid": oid},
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

    if can_manage_org_content():
        with st.expander("Créer une tâche"):
            db = get_session()
            try:
                if is_admin():
                    projets = db.execute(text("SELECT id_projet, titre FROM projet ORDER BY titre")).fetchall()
                else:
                    oid = user_org_id()
                    if oid is None:
                        projets = []
                    else:
                        projets = db.execute(
                            text(
                                "SELECT p.id_projet, p.titre FROM projet p "
                                "JOIN equipe e ON e.id_equipe = p.id_equipe WHERE e.id_organisation=:oid ORDER BY p.titre"
                            ),
                            {"oid": oid},
                        ).fetchall()
            finally:
                db.close()
            if not projets:
                st.warning("Aucun projet disponible dans votre périmètre.")
            else:
                with st.form("create_tache"):
                    titre = st.text_input("Titre *")
                    desc = st.text_area("Description")
                    pid = st.selectbox("Projet", options=[(p[0], p[1]) for p in projets], format_func=lambda x: x[1])
                    d1 = st.date_input("Date début prévue", value=date.today(), key="td1")
                    d2 = st.date_input("Date fin prévue", value=date.today(), key="td2")
                    av = st.slider("Avancement %", 0, 100, 0)
                    statut = st.selectbox("Statut", ["A_FAIRE", "EN_COURS", "TERMINE", "BLOQUE"], key="tst")
                    priorite = st.selectbox("Priorité", ["BASSE", "MOYENNE", "HAUTE"], key="tpr")
                    if st.form_submit_button("Créer la tâche"):
                        if not titre.strip():
                            st.error("Titre obligatoire.")
                        elif d2 < d1:
                            st.error("Dates incohérentes.")
                        else:
                            try:
                                db_exec(
                                    "INSERT INTO tache (titre, description, date_debut_prevue, date_fin_prevue, avancement, statut, priorite, id_projet) "
                                    "VALUES (:t,:d,:d1,:d2,:av,:s,:p,:pid)",
                                    {
                                        "t": titre.strip(),
                                        "d": desc.strip() or None,
                                        "d1": d1,
                                        "d2": d2,
                                        "av": av,
                                        "s": statut,
                                        "p": priorite,
                                        "pid": pid[0],
                                    },
                                )
                                st.success("Tâche créée.")
                                st.rerun()
                            except Exception as ex:
                                st.error(f"Erreur : {ex}")
        st.divider()
        st.subheader("Affecter un utilisateur à une tâche (tache_assignee)")
        db = get_session()
        try:
            tlist = db.execute(
                text("SELECT id_tache, titre FROM tache ORDER BY id_tache DESC LIMIT 200")
            ).fetchall()
            ulist = db.execute(
                text("SELECT id_utilisateur, prenom, nom FROM utilisateur WHERE actif = 1 ORDER BY nom")
            ).fetchall()
        finally:
            db.close()
        if tlist and ulist:
            with st.form("assign_tache"):
                ta = st.selectbox("Tâche", options=[(t[0], f"#{t[0]} {t[1]}") for t in tlist], format_func=lambda x: x[1])
                ua = st.selectbox("Utilisateur", options=[(u[0], f"{u[1]} {u[2]}") for u in ulist], format_func=lambda x: x[1])
                if st.form_submit_button("Affecter"):
                    try:
                        db_exec(
                            "INSERT INTO tache_assignee (id_tache, id_utilisateur) VALUES (:t,:u)",
                            {"t": ta[0], "u": ua[0]},
                        )
                        st.success("Affectation enregistrée.")
                        st.rerun()
                    except Exception as ex:
                        st.error(f"Erreur (déjà affecté ?) : {ex}")
            tid_view = st.selectbox(
                "Voir affectations pour la tâche", options=[(t[0], f"#{t[0]} {t[1]}") for t in tlist], format_func=lambda x: x[1], key="tass_view"
            )
            db = get_session()
            try:
                ass = db.execute(
                    text(
                        "SELECT u.prenom, u.nom, u.email, ta.date_affectation "
                        "FROM tache_assignee ta JOIN utilisateur u ON u.id_utilisateur = ta.id_utilisateur "
                        "WHERE ta.id_tache = :id ORDER BY u.nom"
                    ),
                    {"id": tid_view[0]},
                ).fetchall()
            finally:
                db.close()
            if ass:
                st.dataframe(
                    [{"Prénom": a[0], "Nom": a[1], "Email": a[2], "Depuis": str(a[3])} for a in ass],
                    use_container_width=True,
                )
            else:
                st.caption("Aucune affectation pour cette tâche.")
        else:
            st.caption("Besoin d’au moins une tâche et un utilisateur actif.")


def page_activites():
    st.title("Activités / journal (par tâche)")
    db = get_session()
    try:
        taches = db.execute(text("SELECT id_tache, titre FROM tache ORDER BY id_tache DESC LIMIT 200")).fetchall()
    finally:
        db.close()
    if not taches:
        st.info("Aucune tâche.")
        return
    tid = st.selectbox("Tâche", options=[(t[0], t[1]) for t in taches], format_func=lambda x: f"#{x[0]} - {x[1]}")
    db = get_session()
    try:
        acts = db.execute(
            text(
                "SELECT a.id_activite, a.type_activite, a.description, a.date_heure, u.prenom, u.nom "
                "FROM activite a JOIN utilisateur u ON u.id_utilisateur = a.id_utilisateur "
                "WHERE a.id_tache = :id ORDER BY a.date_heure DESC LIMIT 100"
            ),
            {"id": tid[0]},
        ).fetchall()
    finally:
        db.close()
    if acts:
        st.dataframe(
            [{"ID": a[0], "Type": a[1], "Description": a[2], "Date": str(a[3]), "Auteur": f"{a[4]} {a[5]}"} for a in acts],
            use_container_width=True,
        )
    else:
        st.info("Aucune activité pour cette tâche.")

    with st.form("add_act"):
        type_act = st.selectbox("Type", ["COMMENTAIRE", "MISE_A_JOUR_STATUT", "MISE_A_JOUR", "CREATION", "REASSIGNATION", "AJOUT_DOCUMENT"])
        desc = st.text_area("Description *")
        if st.form_submit_button("Ajouter une activité/commentaire"):
            if not desc.strip():
                st.error("Description obligatoire.")
            else:
                try:
                    db_exec(
                        "INSERT INTO activite (id_tache, id_utilisateur, type_activite, description) VALUES (:t,:u,:ty,:d)",
                        {"t": tid[0], "u": st.session_state.user_id, "ty": type_act, "d": desc.strip()},
                    )
                    st.success("Activité ajoutée.")
                    st.rerun()
                except Exception as ex:
                    st.error(f"Erreur : {ex}")


def page_notifications():
    st.title("Notifications")
    uid = st.session_state.user_id
    db = get_session()
    try:
        rows = db.execute(
            text(
                "SELECT id_notification, message, type_notification, statut_lecture, date_creation "
                "FROM notification WHERE id_utilisateur = :uid ORDER BY date_creation DESC LIMIT 100"
            ),
            {"uid": uid},
        ).fetchall()
    finally:
        db.close()
    if rows:
        st.dataframe(
            [
                {"ID": r[0], "Message": r[1], "Type": r[2], "Statut": r[3], "Date": str(r[4])}
                for r in rows
            ],
            use_container_width=True,
        )
        non_lues = [r[0] for r in rows if r[3] == "NON_LU"]
        if non_lues and st.button("Marquer toutes comme lues (cette liste)"):
            try:
                for nid in non_lues:
                    db_exec(
                        "UPDATE notification SET statut_lecture='LU' WHERE id_notification=:id AND id_utilisateur=:uid",
                        {"id": nid, "uid": uid},
                    )
                st.success("Mises à jour effectuées.")
                st.rerun()
            except Exception as ex:
                st.error(f"Erreur : {ex}")
    else:
        st.info("Aucune notification.")


def page_documents():
    st.title("Documents")
    st.caption("Fichiers stockés localement (dossier uploads). Sur Streamlit Cloud, prévoir stockage persistant externe.")
    uid = st.session_state.user_id
    db = get_session()
    try:
        projets = db.execute(text("SELECT id_projet, titre FROM projet ORDER BY titre")).fetchall()
        taches = db.execute(text("SELECT id_tache, titre FROM tache ORDER BY id_tache DESC LIMIT 200")).fetchall()
    finally:
        db.close()
    cibles = ["Aucun (annuler)"] + [f"PROJET:{p[0]} — {p[1]}" for p in projets] + [f"TACHE:{t[0]} — {t[1]}" for t in taches]
    with st.expander("Téléverser un document"):
        cible = st.selectbox("Rattacher à", cibles, key="doc_cible")
        up = st.file_uploader("Fichier", key="doc_file")
        if st.button("Envoyer le document"):
            if cible == "Aucun (annuler)":
                st.error("Choisissez un projet ou une tâche.")
            elif not up:
                st.error("Aucun fichier sélectionné.")
            else:
                try:
                    import uuid

                    safe_name = up.name.replace("/", "_").replace("\\", "_")
                    stored = f"{uuid.uuid4().hex}_{safe_name}"
                    dest = get_upload_folder() / stored
                    dest.write_bytes(up.getvalue())
                    id_projet = None
                    id_tache = None
                    if cible.startswith("PROJET:"):
                        id_projet = int(cible.split(":", 1)[1].split(" —", 1)[0].strip())
                    else:
                        id_tache = int(cible.split(":", 1)[1].split(" —", 1)[0].strip())
                    db_exec(
                        "INSERT INTO document (nom_fichier, type_mime, taille_octets, chemin_stockage, id_utilisateur, id_projet, id_tache) "
                        "VALUES (:nf,:tm,:sz,:cs,:uid,:ip,:it)",
                        {
                            "nf": safe_name,
                            "tm": up.type or "application/octet-stream",
                            "sz": len(up.getvalue()),
                            "cs": stored,
                            "uid": uid,
                            "ip": id_projet,
                            "it": id_tache,
                        },
                    )
                    st.success("Document enregistré.")
                    st.rerun()
                except Exception as ex:
                    st.error(f"Erreur : {ex}")

    db = get_session()
    try:
        docs = db.execute(
            text(
                "SELECT d.id_document, d.nom_fichier, d.type_mime, d.taille_octets, d.date_upload, d.chemin_stockage, "
                "d.id_utilisateur, d.id_projet, d.id_tache, u.prenom, u.nom "
                "FROM document d JOIN utilisateur u ON u.id_utilisateur = d.id_utilisateur "
                "ORDER BY d.id_document DESC LIMIT 200"
            )
        ).fetchall()
    finally:
        db.close()
    if not docs:
        st.info("Aucun document.")
        return
    for d in docs:
        col1, col2, col3 = st.columns([3, 2, 2])
        cible_txt = f"Projet #{d[7]}" if d[7] else f"Tâche #{d[8]}"
        col1.markdown(f"**{d[1]}**  \n{cible_txt} — {d[9]} {d[10]} — {d[4]}")
        col2.caption(f"{d[2]} ({d[3]} o)")
        pfile = get_upload_folder() / str(d[5])
        if pfile.exists():
            col3.download_button("Télécharger", data=pfile.read_bytes(), file_name=d[1], key=f"dl_{d[0]}")
        else:
            col3.caption("Fichier absent (local)")
        if is_admin() or d[6] == uid:
            if st.button("Supprimer", key=f"rm_{d[0]}"):
                try:
                    if pfile.exists():
                        pfile.unlink()
                except Exception:
                    pass
                try:
                    db_exec("DELETE FROM document WHERE id_document=:id", {"id": d[0]})
                    st.success("Supprimé.")
                    st.rerun()
                except Exception as ex:
                    st.error(f"Erreur : {ex}")
        st.divider()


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
    if not is_admin():
        st.warning("Accès réservé aux administrateurs.")
        return
    st.title("Utilisateurs")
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
    st.caption("Création/suppression d’utilisateurs : privilégier scripts SQL/admin sécurisés pour cette version.")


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
            [
                "Tableau de bord",
                "Organisations",
                "Équipes",
                "Projets",
                "Tâches",
                "Activités / Journal",
                "Documents",
                "Notifications",
                "Changer mot de passe",
                "Utilisateurs (admin)",
            ],
            label_visibility="collapsed",
        )
        st.divider()
        if st.button("Déconnexion", use_container_width=True):
            for k in ["user_id", "user_nom", "user_prenom", "user_role", "user_email"]:
                st.session_state[k] = None if k == "user_id" else ""
            st.rerun()

    if page == "Tableau de bord":
        page_dashboard()
    elif page == "Organisations":
        page_organisations()
    elif page == "Équipes":
        page_equipes()
    elif page == "Projets":
        page_projets()
    elif page == "Tâches":
        page_taches()
    elif page == "Activités / Journal":
        page_activites()
    elif page == "Documents":
        page_documents()
    elif page == "Notifications":
        page_notifications()
    elif page == "Changer mot de passe":
        page_mot_de_passe()
    elif page == "Utilisateurs (admin)":
        page_admin_utilisateurs()


if __name__ == "__main__":
    main()
