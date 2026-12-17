"""Application Streamlit — Plateforme nationale de gestion des projets (BD1).

Lancement local :
    streamlit run streamlit_app.py

Le stockage des documents est assuré en base de données (table document_blob),
afin de rester persistant sur un hébergement à disque éphémère.
"""
from __future__ import annotations

import csv
import html
import io
import logging
import os
import time
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

import services as svc

logger = logging.getLogger("bd1.app")
RUN_REQUEST_ID = uuid.uuid4().hex[:32]

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

def get_build_version() -> str:
    for name in ("APP_BUILD_VERSION.txt", "BUILD_VERSION.txt"):
        p = BASE_DIR / name
        if p.exists():
            v = p.read_text(encoding="utf-8").strip()
            if v:
                return v
    return "DEV-LOCAL"

APP_BUILD_VERSION = get_build_version()

st.set_page_config(
    page_title="FASO-BARA — Gestion collaborative",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded",
)


def inject_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        :root { --navy:#0B1F33; --navy2:#132C45; --blue:#1E5EFF; --cyan:#06B6D4; --bg:#F6F8FB; --surface:#FFFFFF; --surface2:#F8FAFC; --border:#E6EAF0; --text:#111827; --muted:#6B7280; --success:#16A34A; --warn:#D97706; --danger:#DC2626; --shadow:0 1px 2px rgba(16,24,40,.04),0 8px 24px rgba(16,24,40,.06); --radius:14px; }
        html, body, [class*="css"] { font-family: Inter, system-ui, -apple-system, sans-serif; }
        .stApp { background: var(--bg); color: var(--text); }
        .block-container { padding-top: 1.1rem; padding-bottom: 2rem; max-width: 1480px; }
        [data-testid="stSidebar"] { background: linear-gradient(180deg, var(--navy) 0%, #091a2b 100%); border-right: 1px solid rgba(255,255,255,.06); }
        [data-testid="stSidebar"] * { color: #E5EDF5; }
        [data-testid="stSidebar"] .stCaption, [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#B8C7D8 !important; }
        [data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.08); margin: .7rem 0; }
        [data-testid="stSidebar"] .stRadio label { padding: .45rem .65rem; border-radius: 10px; margin: 1px 0; }
        [data-testid="stSidebar"] .stRadio label:hover { background: rgba(255,255,255,.06); }
        [data-testid="stSidebar"] .stRadio label:has(input:checked) { background: rgba(30,94,255,.22); color: #fff !important; }
        .brand { padding: 8px 4px 14px 4px; border-bottom: 1px solid rgba(255,255,255,.08); margin-bottom: 10px; }
        .brand-mark { display:flex; align-items:center; gap:10px; }
        .brand-logo { width:38px; height:38px; border-radius:11px; background: linear-gradient(135deg,#1E5EFF,#06B6D4); display:flex; align-items:center; justify-content:center; font-weight:800; color:white; font-size:1rem; box-shadow:0 8px 20px rgba(30,94,255,.35); }
        .brand-name { font-size:1rem; font-weight:800; color:#fff; line-height:1.1; }
        .brand-sub { font-size:.72rem; color:#9FB2C7; margin-top:2px; }
        .user-pill { background: rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.08); border-radius:12px; padding:10px 12px; margin:10px 0 6px 0; }
        .user-pill .name { font-weight:700; color:#fff; font-size:.88rem; }
        .user-pill .email { color:#AFC0D2; font-size:.72rem; margin-top:2px; word-break:break-word; }
        .topbar { background: var(--surface); border:1px solid var(--border); border-radius: 16px; padding: 16px 20px; box-shadow: var(--shadow); margin-bottom: 16px; display:flex; justify-content:space-between; align-items:flex-start; gap:16px; }
        .topbar-title { font-size:1.55rem; font-weight:800; color:var(--navy); line-height:1.2; margin:0; }
        .topbar-sub { color:var(--muted); font-size:.9rem; margin-top:4px; }
        .topbar-meta { text-align:right; color:var(--muted); font-size:.75rem; }
        .kpi-grid { display:grid; grid-template-columns: repeat(5, minmax(0,1fr)); gap:14px; margin: 10px 0 6px 0; }
        @media (max-width: 1200px){ .kpi-grid{ grid-template-columns: repeat(3, minmax(0,1fr)); } }
        @media (max-width: 700px){ .kpi-grid{ grid-template-columns: repeat(2, minmax(0,1fr)); } .topbar{flex-direction:column;} .topbar-meta{text-align:left;} }
        .kpi-card { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius); padding:16px 16px 14px 16px; box-shadow:var(--shadow); min-height:104px; }
        .kpi-label { font-size:.72rem; color:var(--muted); font-weight:700; text-transform:uppercase; letter-spacing:.05em; }
        .kpi-value { font-size:1.85rem; font-weight:800; color:var(--navy); margin-top:8px; line-height:1; }
        .kpi-hint { font-size:.75rem; color:#7B8794; margin-top:8px; }
        .card { background:var(--surface); border:1px solid var(--border); border-radius:16px; padding:18px 18px; box-shadow:var(--shadow); margin-bottom:14px; }
        .card-title { font-size:.95rem; font-weight:800; color:var(--navy); margin-bottom:2px; }
        .card-sub { font-size:.8rem; color:var(--muted); margin-bottom:12px; }
        .badge { display:inline-block; padding:4px 10px; border-radius:999px; font-size:.68rem; font-weight:700; margin-right:4px; border:1px solid transparent; }
        .badge-green { background:#ECFDF3; color:#166534; border-color:#BBF7D0; }
        .badge-blue { background:#EFF6FF; color:#1D4ED8; border-color:#BFDBFE; }
        .badge-orange { background:#FFF7ED; color:#C2410C; border-color:#FED7AA; }
        .badge-red { background:#FEF2F2; color:#B91C1C; border-color:#FECACA; }
        .badge-gray { background:#F3F4F6; color:#374151; border-color:#E5E7EB; }
        .section-gap { height: 6px; }
        .stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] { background: var(--blue); border:1px solid var(--blue); color:white; border-radius:10px; font-weight:600; }
        .stButton > button { border-radius:10px; font-weight:500; }
        div[data-testid="stDataFrame"] { border:1px solid var(--border); border-radius:12px; overflow:hidden; background:#fff; }
        .streamlit-expanderHeader { font-weight:700; color:var(--navy); }
        div[data-testid="stMetric"] { background:var(--surface); border:1px solid var(--border); border-radius:12px; padding:10px 14px; box-shadow:var(--shadow); }
        .login-wrap { max-width: 460px; margin: 4vh auto; }
        .login-brand { text-align:center; margin-bottom: 18px; }
        .login-logo { width:58px; height:58px; border-radius:18px; margin:0 auto 12px auto; background: linear-gradient(135deg,#1E5EFF,#06B6D4); display:flex; align-items:center; justify-content:center; font-weight:800; color:white; font-size:1.3rem; box-shadow:0 10px 28px rgba(30,94,255,.35); }
        .muted { color: var(--muted); font-size:.86rem; }
        .kanban-col { background:#F8FAFC; border:1px solid var(--border); border-radius:14px; padding:12px; min-height:120px; }
        .kanban-head { font-size:.78rem; font-weight:800; color:var(--navy); text-transform:uppercase; letter-spacing:.04em; margin-bottom:10px; display:flex; justify-content:space-between; }
        .kanban-card { background:#fff; border:1px solid var(--border); border-radius:12px; padding:12px; margin-bottom:10px; box-shadow:0 1px 2px rgba(16,24,40,.04); }
        .kanban-title { font-weight:700; font-size:.88rem; color:var(--text); margin-bottom:6px; }
        .kanban-meta { font-size:.72rem; color:var(--muted); }
        @media (max-width: 900px) { .block-container { padding-left:.8rem; padding-right:.8rem; } }
        </style>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, hint: str = "") -> str:
    return f"""<div class="kpi-card"><div class="kpi-label">{html.escape(str(label))}</div>
    <div class="kpi-value">{html.escape(str(value))}</div><div class="kpi-hint">{html.escape(str(hint))}</div></div>"""


def badge_html(text:str) -> str:
    t=(text or "").upper()
    cls="badge-muted"
    if t in {"TERMINE","LU","ACTIF","ADMIN"}: cls="badge-ok"
    elif t in {"EN_COURS","CHEF_PROJET"}: cls="badge-info"
    elif t in {"EN_PLANIFICATION","A_FAIRE","NON_LU","MEMBRE","EN_ATTENTE","OUVERT"}: cls="badge-warn"
    elif t in {"BLOQUE","EN_PAUSE","INACTIF","SUSPENDU","ANNULE"}: cls="badge-danger"
    safe = html.escape(str(text or ""))
    return f'<span class="badge {cls}">{safe}</span>'


def page_header(title: str, caption: str = "") -> None:
    st.title(title)
    meta = f"{html.escape(str(st.session_state.user_role))} · {html.escape(str(st.session_state.user_prenom))} {html.escape(str(st.session_state.user_nom))}"
    st.markdown(
        f"""<div class="topbar"><div><div class="topbar-sub">{html.escape(str(caption))}</div></div>
        <div class="topbar-meta">FASO-BARA<br>{meta}</div></div>""",
        unsafe_allow_html=True)


def empty_state(message: str, hint: str = "") -> None:
    h = f"<small>{html.escape(str(hint))}</small>" if hint else ""
    st.markdown(f'<div class="empty">{html.escape(str(message))}{h}</div>', unsafe_allow_html=True)



# ---------------------------------------------------------------------------
# Infrastructure
# ---------------------------------------------------------------------------
def get_database_url() -> str:
    try:
        if "DATABASE_URL" in st.secrets:
            return svc.normalize_database_url(str(st.secrets["DATABASE_URL"]))
    except Exception:
        pass
    return svc.normalize_database_url(os.environ.get("DATABASE_URL", "sqlite:///dev.db"))


@st.cache_resource
def get_engine(database_url: str):
    return create_engine(database_url, pool_pre_ping=True, pool_recycle=1800)


def get_session():
    return sessionmaker(bind=get_engine(get_database_url()))()


def get_upload_folder() -> Path:
    folder = os.environ.get("UPLOAD_FOLDER", "uploads")
    path = Path(folder)
    if not path.is_absolute():
        path = BASE_DIR / path
    path.mkdir(parents=True, exist_ok=True)
    return path


@st.cache_resource
def ensure_audit_schema(database_url: str) -> bool:
    db = sessionmaker(bind=get_engine(database_url))()
    try:
        svc.ensure_audit_tables(db)
        return True
    except Exception:
        logger.exception("Migration des tables d'audit impossible.")
        return False
    finally:
        db.close()


def init_session_state() -> None:
    defaults = {
        "user_id": None,
        "user_nom": "",
        "user_prenom": "",
        "user_role": "",
        "user_email": "",
        "login_time": 0.0,
        "session_token": "",
        "login_attempts": 0,
        "login_locked_until": 0.0,
    }
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default


def is_admin() -> bool:
    return st.session_state.get("user_role") == svc.ROLE_ADMIN


def can_create_content() -> bool:
    return svc.can_manage_org_content(st.session_state.get("user_role"))


def current_uid() -> int:
    return int(st.session_state.user_id)


def user_org_ids(db) -> list[int]:
    return svc.user_org_ids(db, current_uid())


def user_org_id(db=None) -> int | None:
    """Compatibilité : première organisation de l'utilisateur."""
    if db is None:
        db = get_session()
        try:
            ids = svc.user_org_ids(db, current_uid())
        finally:
            db.close()
    else:
        ids = svc.user_org_ids(db, current_uid())
    return ids[0] if ids else None


def visible_project_ids(db) -> list[int]:
    return svc.visible_project_ids(db, current_uid(), st.session_state.user_role)


def visible_task_ids(db) -> list[int]:
    return svc.visible_task_ids(db, current_uid(), st.session_state.user_role)


def as_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return date.today()
    return date.today()


def as_float(value, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def show_error(context: str, ex: Exception) -> None:
    logger.exception("%s (%s)", context, type(ex).__name__)
    if os.environ.get("APP_DEBUG") == "1":
        st.error(f"{context} Détail technique : {type(ex).__name__}.")
    else:
        st.error(f"{context} Veuillez réessayer ou contacter l'administrateur.")


def _request_metadata() -> dict:
    headers = {}
    try:
        ctx = getattr(st, "context", None)
        if ctx is not None and getattr(ctx, "headers", None) is not None:
            headers = dict(ctx.headers)
    except Exception:
        headers = {}
    forwarded = str(headers.get("X-Forwarded-For") or "").split(",")[0].strip()
    ip_address = forwarded or str(headers.get("Remote-Addr") or "").strip() or None
    return {
        "ip_address": ip_address,
        "user_agent": str(headers.get("User-Agent") or "").strip() or None,
        "request_id": RUN_REQUEST_ID,
        "session_id": st.session_state.get("session_token") or None,
    }


def audit_event(
    db,
    action: str,
    category: str,
    entity_type: str | None = None,
    entity_id: int | None = None,
    description: str | None = None,
    old_values=None,
    new_values=None,
    status: str = "SUCCESS",
    failure_reason: str | None = None,
    user_id: int | None = None,
    organization_id: int | None = None,
) -> bool:
    return svc.audit_event(
        db,
        action=action,
        category=category,
        user_id=user_id if user_id is not None else st.session_state.get("user_id"),
        organization_id=organization_id,
        entity_type=entity_type,
        entity_id=entity_id,
        description=description,
        old_values=old_values,
        new_values=new_values,
        status=status,
        failure_reason=failure_reason,
        **_request_metadata(),
    )


def task_stakeholders(db, task_id: int) -> set[int]:
    pid = svc.task_project_id(db, task_id)
    users = set(svc.task_assignee_ids(db, task_id))
    if pid:
        users.update(svc.project_participant_ids(db, pid))
    return users


def project_chef_ids(db, project_id: int) -> list[int]:
    rows = db.execute(
        text(
            "SELECT id_utilisateur FROM projet_utilisateur "
            "WHERE id_projet = :pid AND role_projet = 'CHEF_PROJET'"
        ),
        {"pid": int(project_id)},
    ).fetchall()
    return sorted({int(r[0]) for r in rows})


def can_manage_project(db, project_id: int) -> bool:
    return svc.user_can_manage_project(db, current_uid(), st.session_state.user_role, int(project_id))


def can_manage_task(db, task_id: int) -> bool:
    return svc.user_can_manage_task(db, current_uid(), st.session_state.user_role, int(task_id))


def can_contribute_task(db, task_id: int) -> bool:
    return svc.user_can_contribute_task(db, current_uid(), st.session_state.user_role, int(task_id))


def can_manage_org(db, org_id: int) -> bool:
    return svc.user_can_manage_org(db, current_uid(), st.session_state.user_role, int(org_id))


def can_manage_team(db, team_id: int) -> bool:
    return svc.user_can_manage_team(db, current_uid(), st.session_state.user_role, int(team_id))


def require_login() -> None:
    if st.session_state.get("user_id") is None:
        st.warning("Veuillez vous connecter.")
        st.stop()


# ---------------------------------------------------------------------------
# Authentification
# ---------------------------------------------------------------------------
def _set_authenticated_session(row, db=None) -> None:
    st.session_state.user_id = int(row[0])
    st.session_state.user_nom = row[1]
    st.session_state.user_prenom = row[2]
    st.session_state.user_email = row[3]
    st.session_state.user_role = row[5]
    st.session_state.login_time = time.time()
    st.session_state.session_token = uuid.uuid4().hex
    st.session_state.login_attempts = 0
    st.session_state.login_locked_until = 0.0


def login_view() -> None:
    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg,#0B1F33 0%,#163A5F 55%,#1E5EFF 100%);border-radius:20px;padding:28px 28px 22px 28px;color:#fff;margin-bottom:14px;box-shadow:0 10px 30px rgba(11,31,51,.18);">
          <div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap;">
            <div style="width:52px;height:52px;border-radius:14px;background:linear-gradient(135deg,#1E5EFF,#06B6D4);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:1.1rem;">FB</div>
            <div>
              <div style="font-size:1.8rem;font-weight:800;line-height:1.1;">FASO-BARA</div>
              <div style="color:#D7E6F7;margin-top:4px;">Organisez. Collaborez. Avancez.</div>
            </div>
          </div>
          <p style="margin:14px 0 0 0;color:#D7E6F7;max-width:900px;line-height:1.6;">Plateforme collaborative de gestion du travail, des projets, des équipes et des organisations. Centralisez vos espaces, suivez vos tâches, collaborez en sécurité et pilotez l'avancement avec des indicateurs réels.</p>
          <div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:16px;">
            <div style="background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.12);border-radius:12px;padding:12px;"><div style="font-weight:700;">Espaces & organisations</div><div style="font-size:.8rem;color:#D7E6F7;margin-top:4px;">Données isolées par organisation.</div></div>
            <div style="background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.12);border-radius:12px;padding:12px;"><div style="font-weight:700;">Projets & tâches</div><div style="font-size:.8rem;color:#D7E6F7;margin-top:4px;">Planification, statuts, priorités, Kanban.</div></div>
            <div style="background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.12);border-radius:12px;padding:12px;"><div style="font-weight:700;">Collaboration</div><div style="font-size:.8rem;color:#D7E6F7;margin-top:4px;">Commentaires, documents, notifications.</div></div>
            <div style="background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.12);border-radius:12px;padding:12px;"><div style="font-weight:700;">Sécurité</div><div style="font-size:.8rem;color:#D7E6F7;margin-top:4px;">RBAC, audit, sessions protégées.</div></div>
          </div>
          <div style="margin-top:10px;font-size:.72rem;color:#C7D8EA;">Version : {html.escape(APP_BUILD_VERSION)} · Démo/production: utilisez des comptes autorisés. Aucune donnée fictive n'est affichée.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    left, center, right = st.columns([1, 1.6, 1])
    with center:
        st.markdown(
            f"""<div class="login-brand">
                <div class="logo">FB</div>
                <h2>Accès sécurisé</h2>
                <p>Connectez-vous ou créez votre compte pour accéder à votre espace FASO-BARA.</p>
            </div>""",
            unsafe_allow_html=True,
        )
        tab_login, tab_signup = st.tabs(["Connexion", "Créer un compte"])

        with tab_login:
            st.markdown("#### Connexion")
            st.caption("Accédez à votre espace avec votre adresse e-mail et votre mot de passe.")
            show_login_pw = st.toggle("Afficher le mot de passe", key="show_login_pw")
            with st.form("login_form"):
                email = st.text_input("Email", autocomplete="username", placeholder="nom@exemple.com")
                password = st.text_input("Mot de passe", type="default" if show_login_pw else "password", autocomplete="current-password")
                submitted = st.form_submit_button("Se connecter", width="stretch")
            if submitted:
                db = get_session()
                try:
                    locked, remaining, _failures = svc.login_is_locked(db, email)
                    if locked:
                        audit_event(
                            db, "LOGIN_BLOCKED", "AUTH", entity_type="utilisateur",
                            description="Tentative de connexion pendant le verrouillage temporaire.",
                            status="DENIED", failure_reason="Trop de tentatives échouées", user_id=None,
                        )
                        db.commit()
                        minutes = max(1, (int(remaining) + 59) // 60)
                        st.error(f"Trop de tentatives. Réessayez dans {minutes} minute(s).")
                    else:
                        row = svc.authenticate(db, email, password)
                        if not row:
                            svc.record_login_attempt(db, email, False)
                            existing = svc.get_user_by_email(db, email)
                            existing_id = int(existing[0]) if existing else None
                            audit_event(
                                db, "LOGIN_FAILED", "AUTH", entity_type="utilisateur",
                                entity_id=existing_id, user_id=existing_id,
                                description="Échec de connexion (identifiants invalides ou compte désactivé).",
                                status="FAILURE", failure_reason="Identifiants invalides ou compte désactivé",
                            )
                            db.commit()
                            st.error("Identifiants invalides ou compte désactivé.")
                        else:
                            svc.record_login_attempt(db, email, True)
                            svc.clear_login_attempts(db, email)
                            org_ids = svc.user_org_ids(db, int(row[0]))
                            audit_event(
                                db, "LOGIN_SUCCESS", "AUTH", entity_type="utilisateur",
                                entity_id=int(row[0]), user_id=int(row[0]),
                                organization_id=org_ids[0] if org_ids else None,
                                description="Connexion réussie.",
                            )
                            db.commit()
                            _set_authenticated_session(row)
                            st.success("Connexion réussie. Redirection vers votre espace...")
                            st.rerun()
                except Exception as ex:
                    db.rollback()
                    show_error("Connexion impossible pour le moment.", ex)
                    st.stop()
                finally:
                    db.close()

        with tab_signup:
            st.markdown("#### Créer un compte")
            st.caption("Créez votre compte membre. L'accès administrateur est attribué uniquement par un administrateur.")
            show_signup_pw = st.toggle("Afficher les mots de passe", key="show_signup_pw")
            with st.form("signup_form"):
                s_prenom = st.text_input("Prénom *", max_chars=100)
                s_nom = st.text_input("Nom *", max_chars=100)
                s_email = st.text_input("Email *", max_chars=150, placeholder="nom@exemple.com")
                s_pwd = st.text_input("Mot de passe *", type="default" if show_signup_pw else "password", help="8 caractères minimum, avec minuscule, majuscule et chiffre.")
                s_pwd2 = st.text_input("Confirmer le mot de passe *", type="default" if show_signup_pw else "password")
                submitted_signup = st.form_submit_button("Créer mon compte", width="stretch")
            if submitted_signup:
                errors = []
                if not (s_prenom or "").strip() or not (s_nom or "").strip() or not (s_email or "").strip():
                    errors.append("Veuillez renseigner le prénom, le nom et l'adresse e-mail.")
                if s_pwd != s_pwd2:
                    errors.append("La confirmation du mot de passe ne correspond pas.")
                if len(s_pwd) < 8 or not any(c.islower() for c in s_pwd) or not any(c.isupper() for c in s_pwd) or not any(c.isdigit() for c in s_pwd):
                    errors.append("Le mot de passe doit contenir au moins 8 caractères, une minuscule, une majuscule et un chiffre.")
                if errors:
                    for err in errors:
                        st.error(err)
                else:
                    db = get_session()
                    try:
                        # Rôle attribué côté serveur: MEMBRE (jamais admin via inscription publique)
                        new_id = svc.create_user(db, s_nom, s_prenom, s_email, s_pwd, role=svc.ROLE_MEMBRE)
                        row = svc.get_user_by_email(db, s_email)
                        audit_event(
                            db, "SIGNUP", "AUTH", entity_type="utilisateur",
                            entity_id=int(new_id), user_id=int(new_id),
                            description="Création de compte via le formulaire public.",
                        )
                        # connexion automatique uniquement si compte actif (règle métier actuelle: actif=1)
                        if row and int(row[6]) == 1:
                            org_ids = svc.user_org_ids(db, int(row[0]))
                            audit_event(
                                db, "LOGIN_SUCCESS", "AUTH", entity_type="utilisateur",
                                entity_id=int(row[0]), user_id=int(row[0]),
                                organization_id=org_ids[0] if org_ids else None,
                                description="Connexion automatique après inscription.",
                            )
                            db.commit()
                            _set_authenticated_session(row)
                            st.success("Compte créé avec succès. Bienvenue sur FASO-BARA.")
                            st.rerun()
                        else:
                            db.commit()
                            st.info("Compte créé. Votre compte est en attente d'activation par un administrateur avant la connexion.")
                    except Exception as ex:
                        db.rollback()
                        show_error("Inscription impossible.", ex)
                    finally:
                        db.close()

        st.caption("Accès réservé aux comptes autorisés. Les mots de passe sont protégés par une empreinte sécurisée (jamais stockés en clair).")


def logout() -> None:
    uid = st.session_state.get("user_id")
    if uid is not None:
        db = get_session()
        try:
            audit_event(
                db, "LOGOUT", "AUTH", entity_type="utilisateur",
                entity_id=int(uid),
                description="Déconnexion de l'utilisateur.",
            )
            db.commit()
        except Exception:
            db.rollback()
            logger.exception("Audit de déconnexion impossible.")
        finally:
            db.close()
    # purge session-scoped state to prevent cross-user leakage
    for key in list(st.session_state.keys()):
        if key not in {"login_attempts", "login_locked_until"}:
            del st.session_state[key]
    init_session_state()
    st.rerun()


# ---------------------------------------------------------------------------
# Tableau de bord
# ---------------------------------------------------------------------------
def page_dashboard() -> None:
    uid = current_uid()
    st.title("Tableau de bord")
    st.markdown(
        f"""<div class="hero" style="margin-top:-8px;">
            <p style="font-size:1.05rem;margin:0;">Bienvenue, {html.escape(str(st.session_state.user_prenom))} {html.escape(str(st.session_state.user_nom))} — vue d'ensemble de vos projets et activités.</p>
        </div>""",
        unsafe_allow_html=True,
    )
    db = get_session()
    try:
        pids = visible_project_ids(db)
        tids = visible_task_ids(db)
        n_projects = len(pids)
        n_tasks = len(tids)
        n_orgs = len(user_org_ids(db))
        if tids:
            n_late = db.execute(
                text(
                    "SELECT COUNT(*) FROM tache WHERE id_tache IN " + svc.sql_id_list(tids) +
                    " AND statut != 'TERMINE' AND date_fin_prevue < CURRENT_DATE"
                )
            ).scalar() or 0
            mine = db.execute(
                text(
                    "SELECT COUNT(*) FROM tache t JOIN tache_assignee ta ON ta.id_tache = t.id_tache "
                    "WHERE ta.id_utilisateur = :uid AND t.statut != 'TERMINE'"
                ),
                {"uid": uid},
            ).scalar() or 0
        else:
            n_late = 0
            mine = 0
        n_notifs = db.execute(
            text(
                "SELECT COUNT(*) FROM notification WHERE id_utilisateur = :uid "
                "AND statut_lecture = 'NON_LU'"
            ),
            {"uid": uid},
        ).scalar() or 0
        if pids:
            recent = db.execute(
                text(
                    "SELECT p.id_projet, p.titre, p.statut, p.priorite, p.date_fin_prevue, "
                    "e.nom_equipe, o.nom "
                    "FROM projet p JOIN equipe e ON e.id_equipe = p.id_equipe "
                    "JOIN organisation o ON o.id_organisation = e.id_organisation "
                    "WHERE p.id_projet IN " + svc.sql_id_list(pids) +
                    " ORDER BY p.id_projet DESC LIMIT 10"
                )
            ).fetchall()
        else:
            recent = []
        assigned = db.execute(
            text(
                "SELECT t.id_tache, t.titre, t.statut, t.avancement, t.date_fin_prevue, p.titre "
                "FROM tache t JOIN projet p ON p.id_projet = t.id_projet "
                "JOIN tache_assignee ta ON ta.id_tache = t.id_tache "
                "WHERE ta.id_utilisateur = :uid AND t.statut != 'TERMINE' "
                "ORDER BY t.date_fin_prevue LIMIT 10"
            ),
            {"uid": uid},
        ).fetchall()
    except Exception as ex:
        show_error("Lecture du tableau de bord impossible.", ex)
        st.stop()
    finally:
        db.close()

    # KPI supplémentaires + données graphiques (réelles, périmètre utilisateur)
    n_done_tasks = 0
    n_inprogress_tasks = 0
    n_overdue_projects = 0
    n_members = 0
    status_rows, task_status_rows, org_project_rows, activity_rows, workload_rows, progress_rows = [], [], [], [], [], []
    try:
        db2 = get_session()
        try:
            if tids:
                n_done_tasks = int(db2.execute(text("SELECT COUNT(*) FROM tache WHERE id_tache IN " + svc.sql_id_list(tids) + " AND statut='TERMINE'")).scalar() or 0)
                n_inprogress_tasks = int(db2.execute(text("SELECT COUNT(*) FROM tache WHERE id_tache IN " + svc.sql_id_list(tids) + " AND statut='EN_COURS'")).scalar() or 0)
                task_status_rows = db2.execute(text("SELECT statut, COUNT(*) FROM tache WHERE id_tache IN " + svc.sql_id_list(tids) + " GROUP BY statut")).fetchall()
                workload_rows = db2.execute(text(
                    "SELECT CONCAT(u.prenom,' ',u.nom) label, COUNT(*) n "
                    "FROM tache t JOIN tache_assignee ta ON ta.id_tache=t.id_tache "
                    "JOIN utilisateur u ON u.id_utilisateur=ta.id_utilisateur "
                    "WHERE t.id_tache IN " + svc.sql_id_list(tids) + " AND t.statut!='TERMINE' "
                    "GROUP BY u.id_utilisateur, u.prenom, u.nom ORDER BY n DESC LIMIT 8"
                )).fetchall()
                progress_rows = db2.execute(text(
                    "SELECT p.titre, ROUND(AVG(t.avancement),1) av, COUNT(t.id_tache) nt "
                    "FROM projet p JOIN tache t ON t.id_projet=p.id_projet "
                    "WHERE p.id_projet IN " + svc.sql_id_list(pids) + " GROUP BY p.id_projet, p.titre "
                    "ORDER BY av DESC LIMIT 8"
                )).fetchall() if pids else []
            if pids:
                status_rows = db2.execute(text("SELECT statut, COUNT(*) FROM projet WHERE id_projet IN " + svc.sql_id_list(pids) + " GROUP BY statut")).fetchall()
                n_overdue_projects = int(db2.execute(text("SELECT COUNT(*) FROM projet WHERE id_projet IN " + svc.sql_id_list(pids) + " AND statut!='TERMINE' AND statut!='ANNULE' AND date_fin_prevue < CURRENT_DATE")).scalar() or 0)
                org_project_rows = db2.execute(text(
                    "SELECT o.nom, COUNT(*) n FROM projet p JOIN equipe e ON e.id_equipe=p.id_equipe "
                    "JOIN organisation o ON o.id_organisation=e.id_organisation "
                    "WHERE p.id_projet IN " + svc.sql_id_list(pids) + " GROUP BY o.id_organisation, o.nom ORDER BY n DESC"
                )).fetchall()
                activity_rows = db2.execute(text(
                    "SELECT DATE(a.date_heure) d, COUNT(*) n FROM activite a JOIN tache t ON t.id_tache=a.id_tache "
                    "WHERE t.id_projet IN " + svc.sql_id_list(pids) + " AND a.date_heure >= :since "
                    "GROUP BY DATE(a.date_heure) ORDER BY d"
                ), {"since": datetime.now(timezone.utc) - timedelta(days=30)}).fetchall()
            org_ids = user_org_ids(db2)
            if org_ids:
                n_members = int(db2.execute(text(
                    "SELECT COUNT(DISTINCT em.id_utilisateur) FROM equipe_membre em "
                    "JOIN equipe e ON e.id_equipe=em.id_equipe WHERE e.id_organisation IN " + svc.sql_id_list(org_ids)
                )).scalar() or 0)
        finally:
            db2.close()
    except Exception:
        pass
    rate = int(round((n_done_tasks / n_tasks) * 100)) if n_tasks else 0

    st.markdown(
        '<div class="kpi-grid">'
        + kpi_card("Projets visibles", str(n_projects), "périmètre de vos organisations")
        + kpi_card("Projets actifs", str(sum(int(r[1]) for r in status_rows if r[0] == 'EN_COURS')), "en cours d'exécution")
        + kpi_card("Projets terminés", str(sum(int(r[1]) for r in status_rows if r[0] == 'TERMINE')), "clôturés")
        + kpi_card("Projets en retard", str(n_overdue_projects), "échéance dépassée")
        + kpi_card("Tâches visibles", str(n_tasks), "dans votre périmètre")
        + kpi_card("Tâches terminées", str(n_done_tasks), f"taux global {rate}%")
        + kpi_card("Tâches en cours", str(n_inprogress_tasks), "en traitement")
        + kpi_card("Tâches en retard", str(n_late), "hors tâches terminées")
        + kpi_card("Membres actifs", str(n_members), "membres de vos équipes")
        + kpi_card("Organisations", str(n_orgs), "rattachées à votre compte")
        + '</div>',
        unsafe_allow_html=True,
    )

    # Graphiques (données réelles)
    st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
    chart_colors = ["#0A2540", "#00B4D8", "#22C55E", "#F59E0B", "#EF4444", "#6366F1", "#8B5CF6"]
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="card"><div class="card-title">Répartition des projets par statut</div>', unsafe_allow_html=True)
        if status_rows:
            df = pd.DataFrame([{"Statut": r[0], "Nombre": int(r[1])} for r in status_rows])
            fig = px.pie(df, names="Statut", values="Nombre", hole=0.55, color_discrete_sequence=chart_colors)
            fig.update_layout(margin=dict(t=10,b=10,l=10,r=10), height=300, legend_title_text="")
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("Aucun projet dans votre périmètre.")
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><div class="card-title">Répartition des tâches par statut</div>', unsafe_allow_html=True)
        if task_status_rows:
            df = pd.DataFrame([{"Statut": r[0], "Nombre": int(r[1])} for r in task_status_rows])
            fig = px.bar(df, x="Statut", y="Nombre", color="Statut", color_discrete_sequence=chart_colors, text="Nombre")
            fig.update_layout(margin=dict(t=10,b=10,l=10,r=10), height=300, showlegend=False)
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("Aucune tâche visible.")
        st.markdown('</div>', unsafe_allow_html=True)

    c3, c4 = st.columns(2)
    with c3:
        st.markdown('<div class="card"><div class="card-title">Avancement moyen par projet (%)</div>', unsafe_allow_html=True)
        if progress_rows:
            df = pd.DataFrame([{"Projet": str(r[0])[:28], "Avancement %": float(r[1] or 0), "Tâches": int(r[2])} for r in progress_rows])
            fig = px.bar(df, x="Avancement %", y="Projet", orientation="h", text="Avancement %", color="Avancement %",
                         color_continuous_scale=["#EF4444","#F59E0B","#22C55E"], range_x=[0,100])
            fig.update_layout(margin=dict(t=10,b=10,l=10,r=10), height=320, coloraxis_showscale=False)
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("Aucune donnée d'avancement disponible.")
        st.markdown('</div>', unsafe_allow_html=True)
    with c4:
        st.markdown('<div class="card"><div class="card-title">Activité des 30 derniers jours</div>', unsafe_allow_html=True)
        if activity_rows:
            df = pd.DataFrame([{"Date": pd.to_datetime(r[0]), "Activités": int(r[1])} for r in activity_rows])
            fig = px.area(df, x="Date", y="Activités", markers=True, color_discrete_sequence=["#00B4D8"])
            fig.update_layout(margin=dict(t=10,b=10,l=10,r=10), height=320)
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("Aucune activité enregistrée sur les 30 derniers jours.")
        st.markdown('</div>', unsafe_allow_html=True)

    c5, c6 = st.columns(2)
    with c5:
        st.markdown('<div class="card"><div class="card-title">Charge par membre (tâches non terminées)</div>', unsafe_allow_html=True)
        if workload_rows:
            df = pd.DataFrame([{"Membre": str(r[0]), "Tâches": int(r[1])} for r in workload_rows])
            fig = px.bar(df, x="Membre", y="Tâches", color_discrete_sequence=["#0A2540"], text="Tâches")
            fig.update_layout(margin=dict(t=10,b=10,l=10,r=10), height=300)
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("Aucune affectation active.")
        st.markdown('</div>', unsafe_allow_html=True)
    with c6:
        st.markdown('<div class="card"><div class="card-title">Projets par organisation</div>', unsafe_allow_html=True)
        if org_project_rows:
            df = pd.DataFrame([{"Organisation": str(r[0]), "Projets": int(r[1])} for r in org_project_rows])
            fig = px.pie(df, names="Organisation", values="Projets", hole=0.45, color_discrete_sequence=chart_colors)
            fig.update_layout(margin=dict(t=10,b=10,l=10,r=10), height=300, legend_title_text="")
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("Aucune donnée organisation/projet.")
        st.markdown('</div>', unsafe_allow_html=True)

    left, right = st.columns(2)
    with left:
        st.markdown('<div class="card"><div class="card-title">Projets récents</div><div class="card-sub">Derniers projets de votre périmètre</div>', unsafe_allow_html=True)
        if recent:
            st.dataframe(
                [{"ID": r[0], "Titre": r[1], "Statut": r[2], "Priorité": r[3], "Fin prévue": str(r[4]), "Équipe": r[5], "Organisation": r[6]} for r in recent],
                width="stretch", hide_index=True,
            )
        else:
            st.info("Aucun projet visible pour votre compte.")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="card"><div class="card-title">Mes tâches en cours</div><div class="card-sub">Tâches assignées à votre compte</div>', unsafe_allow_html=True)
        if assigned:
            st.dataframe(
                [{"ID": r[0], "Tâche": r[1], "Statut": r[2], "Avancement %": as_float(r[3]), "Fin prévue": str(r[4]), "Projet": r[5]} for r in assigned],
                width="stretch", hide_index=True,
            )
        else:
            st.info("Aucune tâche assignée en cours.")
        st.markdown('</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Mon espace (SaaS onboarding)
# ---------------------------------------------------------------------------
def page_mon_espace() -> None:
    page_header("Mon espace de travail", "Créez ou consultez l'espace de votre organisation (isolation des données par organisation).")
    db = get_session()
    try:
        uid = current_uid()
        org_ids = svc.user_org_ids(db, uid)
        if not org_ids and not is_admin():
            st.info("Vous n'appartenez encore à aucun espace de travail. Créez votre organisation pour commencer.")
            with st.form("create_workspace"):
                org_name = st.text_input("Nom de l'organisation / espace *", max_chars=150)
                org_type = st.selectbox("Type *", svc.ORG_TYPES)
                team_name = st.text_input("Nom de l'équipe principale (optionnel)", max_chars=150, placeholder="Équipe principale")
                desc = st.text_area("Description (optionnel)")
                if st.form_submit_button("Créer mon espace", width="stretch"):
                    try:
                        out = svc.create_workspace_for_user(db, uid, org_name, org_type=org_type, org_description=desc, team_name=team_name)
                        audit_event(db, "ORG_CREATED", "ORGANISATION", entity_type="organisation", entity_id=out["organization_id"], organization_id=out["organization_id"], description=f"Création d'espace de travail « {org_name.strip()} ».")
                        audit_event(db, "TEAM_CREATED", "ORGANISATION", entity_type="equipe", entity_id=out["team_id"], organization_id=out["organization_id"], description="Création de l'équipe principale de l'espace.")
                        audit_event(db, "TEAM_MEMBER_ADDED", "ORGANISATION", entity_type="equipe", entity_id=out["team_id"], organization_id=out["organization_id"], description="Ajout du créateur à l'équipe principale.", new_values={"id_utilisateur": uid})
                        db.commit()
                        if out.get("role") and out["role"] != st.session_state.user_role:
                            st.session_state.user_role = out["role"]
                        st.success("Espace créé. Vous pouvez maintenant créer des projets et des tâches.")
                        st.rerun()
                    except Exception as ex:
                        db.rollback(); show_error("Création de l'espace impossible.", ex)
            st.caption("Rôle attribué après création d'un premier espace : CHEF_PROJET (jamais ADMIN).")
            return

        if is_admin() and not org_ids:
            st.info("Compte administrateur global : vous pouvez gérer toutes les organisations depuis le menu Organisations.")
            orgs = db.execute(text("SELECT id_organisation, nom, type_organisation, email, telephone FROM organisation ORDER BY nom")).fetchall()
        else:
            orgs = db.execute(text("SELECT id_organisation, nom, type_organisation, email, telephone FROM organisation WHERE id_organisation IN " + svc.sql_id_list(org_ids) + " ORDER BY nom")).fetchall()
        st.dataframe([{ "ID":o[0], "Nom":o[1], "Type":o[2], "Email":o[3] or "", "Téléphone":o[4] or "" } for o in orgs], width="stretch", hide_index=True)
        st.caption("Les données affichées sont limitées à votre/vos organisation(s).")
        # résumé rapide
        pids = visible_project_ids(db)
        tids = visible_task_ids(db)
        c1,c2,c3 = st.columns(3)
        c1.metric("Projets visibles", len(pids)); c2.metric("Tâches visibles", len(tids)); c3.metric("Organisations", len(orgs))
    except Exception as ex:
        show_error("Chargement de l'espace impossible.", ex)
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Organisations (administrateur)
# ---------------------------------------------------------------------------
def page_organisations() -> None:
    if not is_admin():
        st.warning("Accès réservé aux administrateurs.")
        return
    page_header("Organisations", "Gestion des organisations, structures et informations de contact. Suppression refusée si des équipes existent.")

    with st.expander("Ajouter une organisation", expanded=False):
        with st.form("add_org"):
            nom = st.text_input("Nom *", max_chars=150)
            type_org = st.selectbox("Type *", svc.ORG_TYPES)
            desc = st.text_area("Description")
            email = st.text_input("Email")
            tel = st.text_input("Téléphone", max_chars=30)
            if st.form_submit_button("Créer l'organisation"):
                db = get_session()
                try:
                    if not nom.strip():
                        raise svc.ValidationError("Le nom est obligatoire.")
                    result = db.execute(
                        text(
                            "INSERT INTO organisation (nom, type_organisation, description, email, telephone) "
                            "VALUES (:nom, :type, :desc, :email, :tel)"
                        ),
                        {
                            "nom": nom.strip(),
                            "type": type_org,
                            "desc": (desc or "").strip() or None,
                            "email": (email or "").strip() or None,
                            "tel": (tel or "").strip() or None,
                        },
                    )
                    audit_event(
                        db, "ORG_CREATED", "ORGANISATION", entity_type="organisation",
                        entity_id=int(result.lastrowid), description=f"Création de l'organisation « {nom.strip()} ».",
                        new_values={"nom": nom.strip(), "type_organisation": type_org},
                    )
                    db.commit()
                    st.success("Organisation créée.")
                    st.rerun()
                except Exception as ex:
                    db.rollback()
                    show_error("Création impossible.", ex)
                finally:
                    db.close()

    db = get_session()
    try:
        orgs = db.execute(
            text(
                "SELECT o.id_organisation, o.nom, o.type_organisation, o.description, "
                "o.email, o.telephone, COUNT(DISTINCT e.id_equipe) "
                "FROM organisation o LEFT JOIN equipe e ON e.id_organisation = o.id_organisation "
                "GROUP BY o.id_organisation, o.nom, o.type_organisation, o.description, o.email, o.telephone "
                "ORDER BY o.nom"
            )
        ).fetchall()
    except Exception as ex:
        show_error("Lecture des organisations impossible.", ex)
        st.stop()
    finally:
        db.close()

    if not orgs:
        st.info("Aucune organisation.")
        return
    total = len(orgs)
    n_equipes = sum(int(o[6] or 0) for o in orgs)
    n_ong = sum(1 for o in orgs if o[2] == "ONG")
    n_inst = sum(1 for o in orgs if o[2] == "INSTITUTION_PUBLIQUE")
    m1,m2,m3,m4 = st.columns(4)
    m1.metric("Organisations", total)
    m2.metric("Équipes rattachées", n_equipes)
    m3.metric("Institutions publiques", n_inst)
    m4.metric("ONG", n_ong)
    st.dataframe(
        [
            {
                "ID": o[0],
                "Nom": o[1],
                "Type": o[2],
                "Email": o[4] or "",
                "Téléphone": o[5] or "",
                "Équipes": o[6],
            }
            for o in orgs
        ],
        width="stretch",
        hide_index=True,
    )

    st.subheader("Modifier / supprimer une organisation")
    sel = st.selectbox(
        "Organisation", options=[(o[0], o[1]) for o in orgs], format_func=lambda x: x[1], key="org_edit_sel"
    )
    org = next(o for o in orgs if int(o[0]) == int(sel[0]))
    with st.form(f"edit_org_{org[0]}"):
        nom = st.text_input("Nom *", value=org[1], max_chars=150)
        type_org = st.selectbox(
            "Type *", svc.ORG_TYPES, index=svc.ORG_TYPES.index(org[2]) if org[2] in svc.ORG_TYPES else 0
        )
        desc = st.text_area("Description", value=org[3] or "")
        email = st.text_input("Email", value=org[4] or "")
        tel = st.text_input("Téléphone", value=org[5] or "", max_chars=30)
        if st.form_submit_button("Enregistrer les modifications"):
            db = get_session()
            try:
                if not nom.strip():
                    raise svc.ValidationError("Le nom est obligatoire.")
                db.execute(
                    text(
                        "UPDATE organisation SET nom=:nom, type_organisation=:type, description=:desc, "
                        "email=:email, telephone=:tel WHERE id_organisation=:id"
                    ),
                    {
                        "nom": nom.strip(),
                        "type": type_org,
                        "desc": (desc or "").strip() or None,
                        "email": (email or "").strip() or None,
                        "tel": (tel or "").strip() or None,
                        "id": int(org[0]),
                    },
                )
                audit_event(
                    db, "ORG_UPDATED", "ORGANISATION", entity_type="organisation",
                    entity_id=int(org[0]), organization_id=int(org[0]),
                    description=f"Mise à jour de l'organisation « {nom.strip()} ».",
                    old_values={"nom": org[1], "type_organisation": org[2], "email": org[4], "telephone": org[5]},
                    new_values={"nom": nom.strip(), "type_organisation": type_org,
                                "email": (email or "").strip() or None, "telephone": (tel or "").strip() or None},
                )
                db.commit()
                st.success("Organisation mise à jour.")
                st.rerun()
            except Exception as ex:
                db.rollback()
                show_error("Mise à jour impossible.", ex)
            finally:
                db.close()

    with st.expander("Supprimer cette organisation"):
        st.caption("La suppression est définitive et refusée tant que des équipes sont rattachées.")
        confirm = st.checkbox("Je confirme la suppression définitive.", key=f"del_org_{org[0]}")
        if st.button("Supprimer l'organisation", disabled=not confirm, key=f"del_org_btn_{org[0]}"):
            db = get_session()
            try:
                count = db.execute(
                    text("SELECT COUNT(*) FROM equipe WHERE id_organisation=:id"), {"id": int(org[0])}
                ).scalar() or 0
                if count:
                    raise svc.ValidationError(f"Suppression refusée : {count} équipe(s) rattachée(s).")
                db.execute(text("DELETE FROM organisation WHERE id_organisation=:id"), {"id": int(org[0])})
                audit_event(
                    db, "ORG_DELETED", "ORGANISATION", entity_type="organisation",
                    entity_id=int(org[0]), organization_id=int(org[0]),
                    description=f"Suppression de l'organisation « {org[1]} ».",
                    old_values={"nom": org[1], "type_organisation": org[2]},
                )
                db.commit()
                st.success("Organisation supprimée.")
                st.rerun()
            except Exception as ex:
                db.rollback()
                show_error("Suppression impossible.", ex)
            finally:
                db.close()


# ---------------------------------------------------------------------------
# Équipes et membres
# ---------------------------------------------------------------------------
def page_equipes() -> None:
    page_header("Équipes", "Équipes de vos organisations, membres et rattachements.")
    uid = current_uid()
    db = get_session()
    try:
        my_orgs = user_org_ids(db)
        if is_admin():
            equipes = db.execute(
                text(
                    "SELECT e.id_equipe, e.nom_equipe, e.description, e.id_organisation, o.nom "
                    "FROM equipe e JOIN organisation o ON o.id_organisation = e.id_organisation "
                    "ORDER BY o.nom, e.nom_equipe"
                )
            ).fetchall()
            orgs_creation = db.execute(
                text("SELECT id_organisation, nom FROM organisation ORDER BY nom")
            ).fetchall()
        else:
            equipes = (
                db.execute(
                    text(
                        "SELECT e.id_equipe, e.nom_equipe, e.description, e.id_organisation, o.nom "
                        "FROM equipe e JOIN organisation o ON o.id_organisation = e.id_organisation "
                        "WHERE e.id_organisation IN " + svc.sql_id_list(my_orgs) +
                        " ORDER BY o.nom, e.nom_equipe"
                    )
                ).fetchall()
                if my_orgs
                else []
            )
            orgs_creation = (
                db.execute(
                    text("SELECT id_organisation, nom FROM organisation WHERE id_organisation IN " +
                         svc.sql_id_list(my_orgs) + " ORDER BY nom")
                ).fetchall()
                if my_orgs
                else []
            )
    except Exception as ex:
        show_error("Lecture des équipes impossible.", ex)
        st.stop()
    finally:
        db.close()

    st.caption(
        "Les équipes rattachent les utilisateurs aux organisations. "
        "Un chef de projet peut gérer les équipes de son organisation."
    )

    if can_create_content() and orgs_creation:
        with st.expander("Créer une équipe", expanded=False):
            with st.form("add_equipe"):
                nom = st.text_input("Nom de l'équipe *", max_chars=150)
                desc = st.text_area("Description")
                org = st.selectbox(
                    "Organisation *", options=[(o[0], o[1]) for o in orgs_creation],
                    format_func=lambda x: x[1],
                )
                if st.form_submit_button("Créer l'équipe"):
                    db = get_session()
                    try:
                        if not nom.strip():
                            raise svc.ValidationError("Le nom est obligatoire.")
                        if not can_manage_org(db, int(org[0])):
                            raise svc.PermissionDenied("Vous ne pouvez pas créer d'équipe dans cette organisation.")
                        result = db.execute(
                            text(
                                "INSERT INTO equipe (nom_equipe, description, id_organisation) "
                                "VALUES (:nom, :desc, :org)"
                            ),
                            {"nom": nom.strip(), "desc": (desc or "").strip() or None, "org": int(org[0])},
                        )
                        audit_event(
                            db, "TEAM_CREATED", "ORGANISATION", entity_type="equipe",
                            entity_id=int(result.lastrowid), organization_id=int(org[0]),
                            description=f"Création de l'équipe « {nom.strip()} ».",
                            new_values={"nom_equipe": nom.strip(), "id_organisation": int(org[0])},
                        )
                        db.commit()
                        st.success("Équipe créée.")
                        st.rerun()
                    except Exception as ex:
                        db.rollback()
                        show_error("Création impossible.", ex)
                    finally:
                        db.close()
    elif can_create_content():
        st.info("Créez d'abord une organisation et rattachez-vous à une équipe pour créer des équipes.")

    if not equipes:
        st.info("Aucune équipe visible.")
        return

    st.dataframe(
        [
            {
                "ID": e[0],
                "Équipe": e[1],
                "Organisation": e[4],
                "Description": (e[2] or "")[:100],
            }
            for e in equipes
        ],
        width="stretch",
        hide_index=True,
    )

    st.subheader("Membres d'une équipe")
    eq_sel = st.selectbox(
        "Équipe", options=[(e[0], e[1], e[4]) for e in equipes],
        format_func=lambda x: f"{x[1]} — {x[2]}", key="team_members_sel",
    )
    team_id = int(eq_sel[0])
    db = get_session()
    try:
        manager = can_manage_team(db, team_id)
        org_row = db.execute(
            text("SELECT id_organisation FROM equipe WHERE id_equipe=:id"), {"id": team_id}
        ).fetchone()
        team_org = int(org_row[0]) if org_row else None
        if team_org is None:
            st.error("Équipe introuvable.")
            return
        members = db.execute(
            text(
                "SELECT u.id_utilisateur, u.prenom, u.nom, u.email, u.role, em.date_adhesion "
                "FROM equipe_membre em JOIN utilisateur u ON u.id_utilisateur = em.id_utilisateur "
                "WHERE em.id_equipe = :eid ORDER BY u.nom, u.prenom"
            ),
            {"eid": team_id},
        ).fetchall()
        if manager:
            if is_admin():
                candidates = db.execute(
                    text(
                        "SELECT id_utilisateur, prenom, nom, email FROM utilisateur "
                        "WHERE actif = 1 ORDER BY nom, prenom"
                    )
                ).fetchall()
            else:
                candidates = svc.users_in_org(db, team_org, include_admin=False)
    except Exception as ex:
        show_error("Lecture des membres impossible.", ex)
        st.stop()
    finally:
        db.close()

    if members:
        st.dataframe(
            [
                {
                    "ID": m[0],
                    "Prénom": m[1],
                    "Nom": m[2],
                    "Email": m[3],
                    "Rôle global": m[4],
                    "Adhésion": str(m[5]),
                }
                for m in members
            ],
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("Aucun membre dans cette équipe.")

    if manager:
        existing_ids = {int(m[0]) for m in members}
        options = [(c[0], f"{c[1]} {c[2]} ({c[3]})") for c in candidates if int(c[0]) not in existing_ids]
        with st.form(f"add_member_{team_id}"):
            if options:
                user_pick = st.selectbox("Ajouter un utilisateur", options=options, format_func=lambda x: x[1])
                if st.form_submit_button("Ajouter à l'équipe"):
                    db = get_session()
                    try:
                        if not can_manage_team(db, team_id):
                            raise svc.PermissionDenied("Action non autorisée.")
                        db.execute(
                            text("INSERT INTO equipe_membre (id_equipe, id_utilisateur) VALUES (:eid, :uid)"),
                            {"eid": team_id, "uid": int(user_pick[0])},
                        )
                        audit_event(
                            db, "TEAM_MEMBER_ADDED", "ORGANISATION", entity_type="equipe",
                            entity_id=team_id, organization_id=team_org,
                            description=f"Ajout de l'utilisateur #{int(user_pick[0])} à l'équipe #{team_id}.",
                            new_values={"id_utilisateur": int(user_pick[0])},
                        )
                        db.commit()
                        st.success("Membre ajouté.")
                        st.rerun()
                    except Exception as ex:
                        db.rollback()
                        show_error("Ajout impossible (doublon ou contrainte).", ex)
                    finally:
                        db.close()
            else:
                st.caption("Aucun utilisateur disponible à ajouter.")
        if members:
            with st.form(f"remove_member_{team_id}"):
                to_remove = st.selectbox(
                    "Retirer un utilisateur", options=[(m[0], f"{m[1]} {m[2]}") for m in members],
                    format_func=lambda x: x[1],
                )
                if st.form_submit_button("Retirer de l'équipe"):
                    db = get_session()
                    try:
                        if not can_manage_team(db, team_id):
                            raise svc.PermissionDenied("Action non autorisée.")
                        db.execute(
                            text("DELETE FROM equipe_membre WHERE id_equipe=:eid AND id_utilisateur=:uid"),
                            {"eid": team_id, "uid": int(to_remove[0])},
                        )
                        audit_event(
                            db, "TEAM_MEMBER_REMOVED", "ORGANISATION", entity_type="equipe",
                            entity_id=team_id, organization_id=team_org,
                            description=f"Retrait de l'utilisateur #{int(to_remove[0])} de l'équipe #{team_id}.",
                            old_values={"id_utilisateur": int(to_remove[0])},
                        )
                        db.commit()
                        st.success("Membre retiré.")
                        st.rerun()
                    except Exception as ex:
                        db.rollback()
                        show_error("Retrait impossible.", ex)
                    finally:
                        db.close()

        with st.expander("Modifier / supprimer cette équipe"):
            with st.form(f"edit_team_{team_id}"):
                current_name, current_desc = next(
                    ((e[1], e[2]) for e in equipes if int(e[0]) == team_id), ("", "")
                )
                new_name = st.text_input("Nom *", value=current_name, max_chars=150)
                new_desc = st.text_area("Description", value=current_desc or "")
                if st.form_submit_button("Enregistrer"):
                    db = get_session()
                    try:
                        if not new_name.strip():
                            raise svc.ValidationError("Le nom est obligatoire.")
                        if not can_manage_team(db, team_id):
                            raise svc.PermissionDenied("Action non autorisée.")
                        db.execute(
                            text("UPDATE equipe SET nom_equipe=:nom, description=:desc WHERE id_equipe=:id"),
                            {"nom": new_name.strip(), "desc": (new_desc or "").strip() or None, "id": team_id},
                        )
                        audit_event(
                            db, "TEAM_UPDATED", "ORGANISATION", entity_type="equipe",
                            entity_id=team_id, organization_id=team_org,
                            description=f"Mise à jour de l'équipe « {new_name.strip()} ».",
                            old_values={"nom_equipe": current_name, "description": current_desc},
                            new_values={"nom_equipe": new_name.strip(), "description": (new_desc or "").strip() or None},
                        )
                        db.commit()
                        st.success("Équipe mise à jour.")
                        st.rerun()
                    except Exception as ex:
                        db.rollback()
                        show_error("Mise à jour impossible.", ex)
                    finally:
                        db.close()
            confirm = st.checkbox("Je confirme la suppression de cette équipe.", key=f"del_team_{team_id}")
            if st.button("Supprimer l'équipe", disabled=not confirm, key=f"del_team_btn_{team_id}"):
                db = get_session()
                try:
                    if not can_manage_team(db, team_id):
                        raise svc.PermissionDenied("Action non autorisée.")
                    count = db.execute(
                        text("SELECT COUNT(*) FROM projet WHERE id_equipe=:id"), {"id": team_id}
                    ).scalar() or 0
                    if count:
                        raise svc.ValidationError(f"Suppression refusée : {count} projet(s) rattaché(s).")
                    db.execute(text("DELETE FROM equipe WHERE id_equipe=:id"), {"id": team_id})
                    audit_event(
                        db, "TEAM_DELETED", "ORGANISATION", entity_type="equipe",
                        entity_id=team_id, organization_id=team_org,
                        description=f"Suppression de l'équipe #{team_id}.",
                    )
                    db.commit()
                    st.success("Équipe supprimée.")
                    st.rerun()
                except Exception as ex:
                    db.rollback()
                    show_error("Suppression impossible.", ex)
                finally:
                    db.close()


# ---------------------------------------------------------------------------
# Projets
# ---------------------------------------------------------------------------
def page_projets() -> None:
    page_header("Projets", "Suivi des projets, statuts, priorités et participants.")
    uid = current_uid()
    role = st.session_state.user_role
    db = get_session()
    try:
        pids = visible_project_ids(db)
        if is_admin():
            teams_creation = db.execute(
                text("SELECT id_equipe, nom_equipe FROM equipe ORDER BY nom_equipe")
            ).fetchall()
        else:
            my_orgs = user_org_ids(db)
            teams_creation = (
                db.execute(
                    text("SELECT id_equipe, nom_equipe FROM equipe WHERE id_organisation IN " +
                         svc.sql_id_list(my_orgs) + " ORDER BY nom_equipe")
                ).fetchall()
                if my_orgs
                else []
            )
        orgs_map = {
            int(r[0]): r[1]
            for r in db.execute(text("SELECT id_organisation, nom FROM organisation")).fetchall()
        }
        if pids:
            projets = db.execute(
                text(
                    "SELECT p.id_projet, p.titre, p.description, p.budget_alloue, p.date_debut, "
                    "p.date_fin_prevue, p.statut, p.priorite, p.id_equipe, e.nom_equipe, e.id_organisation "
                    "FROM projet p JOIN equipe e ON e.id_equipe = p.id_equipe "
                    "WHERE p.id_projet IN " + svc.sql_id_list(pids) +
                    " ORDER BY p.id_projet DESC"
                )
            ).fetchall()
        else:
            projets = []
        manageable_ids = {int(pid) for pid in pids if svc.user_can_manage_project(db, uid, role, pid)}
    except Exception as ex:
        show_error("Lecture des projets impossible.", ex)
        st.stop()
    finally:
        db.close()

    if projets:
        total = len(projets)
        en_cours = sum(1 for p in projets if p[6] == "EN_COURS")
        termines = sum(1 for p in projets if p[6] == "TERMINE")
        en_retard = sum(1 for p in projets if p[6] not in ("TERMINE","ANNULE") and p[5] is not None and str(p[5]) < str(date.today()))
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Projets visibles", total)
        m2.metric("En cours", en_cours)
        m3.metric("Terminés", termines)
        m4.metric("En retard", en_retard)
        f1, f2, f3 = st.columns([1, 1, 2])
        statut_filter = f1.selectbox("Statut", ["TOUS"] + list(svc.PROJECT_STATUS), key="proj_filter_statut")
        prio_filter = f2.selectbox("Priorité", ["TOUS"] + list(svc.PRIORITIES), key="proj_filter_prio")
        search = f3.text_input("Recherche (titre)", key="proj_search").strip().lower()
        filtered = [
            p for p in projets
            if (statut_filter == "TOUS" or p[6] == statut_filter)
            and (prio_filter == "TOUS" or p[7] == prio_filter)
            and (not search or search in (p[1] or "").lower())
        ]
        st.dataframe(
            [
                {
                    "ID": p[0],
                    "Titre": p[1],
                    "Statut": p[6],
                    "Priorité": p[7],
                    "Budget": f"{as_float(p[3]):,.0f}",
                    "Début": str(p[4]),
                    "Fin prévue": str(p[5]),
                    "Équipe": p[9],
                    "Organisation": orgs_map.get(int(p[10]), ""),
                }
                for p in filtered
            ],
            width="stretch",
            hide_index=True,
            column_config={
                "ID": st.column_config.NumberColumn("ID", width="small"),
                "Titre": st.column_config.TextColumn("Titre", width="medium"),
            },
        )
    else:
        st.info("Aucun projet visible pour votre compte.")

    if can_create_content() and teams_creation:
        with st.expander("Créer un projet", expanded=False):
            with st.form("create_projet"):
                titre = st.text_input("Titre *", max_chars=200)
                desc = st.text_area("Description")
                budget = st.number_input("Budget alloué", min_value=0.0, value=0.0, step=1000.0)
                d1 = st.date_input("Date de début *", value=date.today())
                d2 = st.date_input("Date de fin prévue *", value=date.today())
                eq = st.selectbox(
                    "Équipe responsable *", options=[(e[0], e[1]) for e in teams_creation],
                    format_func=lambda x: x[1],
                )
                statut = st.selectbox("Statut initial", svc.PROJECT_STATUS)
                priorite = st.selectbox("Priorité", svc.PRIORITIES)
                if st.form_submit_button("Créer le projet"):
                    db = get_session()
                    try:
                        if not titre.strip():
                            raise svc.ValidationError("Le titre est obligatoire.")
                        svc.validate_date_range(d1, d2)
                        if not can_manage_team(db, int(eq[0])):
                            raise svc.PermissionDenied("Vous ne pouvez pas créer de projet dans cette équipe.")
                        result = db.execute(
                            text(
                                "INSERT INTO projet (titre, description, budget_alloue, date_debut, "
                                "date_fin_prevue, statut, priorite, id_equipe) "
                                "VALUES (:titre, :desc, :budget, :d1, :d2, :statut, :prio, :eq)"
                            ),
                            {
                                "titre": titre.strip(),
                                "desc": (desc or "").strip() or None,
                                "budget": float(budget),
                                "d1": d1,
                                "d2": d2,
                                "statut": statut,
                                "prio": priorite,
                                "eq": int(eq[0]),
                            },
                        )
                        project_id = int(result.lastrowid)
                        org_id = db.execute(
                            text("SELECT id_organisation FROM equipe WHERE id_equipe=:id"),
                            {"id": int(eq[0])},
                        ).scalar()
                        audit_event(
                            db, "PROJECT_CREATED", "PROJET", entity_type="projet",
                            entity_id=project_id,
                            organization_id=int(org_id) if org_id is not None else None,
                            description=f"Création du projet « {titre.strip()} ».",
                            new_values={"titre": titre.strip(), "statut": statut, "priorite": priorite,
                                        "id_equipe": int(eq[0])},
                        )
                        db.commit()
                        st.success("Projet créé.")
                        st.rerun()
                    except Exception as ex:
                        db.rollback()
                        show_error("Création impossible.", ex)
                    finally:
                        db.close()
    elif can_create_content():
        st.info("Aucune équipe disponible : créez une organisation puis une équipe.")

    if not projets:
        return

    editable = [p for p in projets if int(p[0]) in manageable_ids]
    if editable:
        st.subheader("Modifier un projet")
        sel = st.selectbox(
            "Projet à modifier", options=[(p[0], p[1]) for p in editable],
            format_func=lambda x: x[1], key="proj_edit_sel",
        )
        project = next(p for p in projets if int(p[0]) == int(sel[0]))
        with st.form(f"edit_projet_{project[0]}"):
            titre = st.text_input("Titre *", value=project[1], max_chars=200)
            desc = st.text_area("Description", value=project[2] or "")
            budget = st.number_input(
                "Budget alloué", min_value=0.0, value=as_float(project[3]), step=1000.0
            )
            d1 = st.date_input("Date de début *", value=as_date(project[4]), key=f"pd1_{project[0]}")
            d2 = st.date_input("Date de fin prévue *", value=as_date(project[5]), key=f"pd2_{project[0]}")
            statut = st.selectbox(
                "Statut", svc.PROJECT_STATUS,
                index=svc.PROJECT_STATUS.index(project[6]) if project[6] in svc.PROJECT_STATUS else 0,
            )
            priorite = st.selectbox(
                "Priorité", svc.PRIORITIES,
                index=svc.PRIORITIES.index(project[7]) if project[7] in svc.PRIORITIES else 1,
            )
            if st.form_submit_button("Enregistrer les modifications"):
                db = get_session()
                try:
                    if not titre.strip():
                        raise svc.ValidationError("Le titre est obligatoire.")
                    svc.validate_date_range(d1, d2)
                    if not can_manage_project(db, int(project[0])):
                        raise svc.PermissionDenied("Action non autorisée.")
                    db.execute(
                        text(
                            "UPDATE projet SET titre=:titre, description=:desc, budget_alloue=:budget, "
                            "date_debut=:d1, date_fin_prevue=:d2, statut=:statut, priorite=:prio "
                            "WHERE id_projet=:id"
                        ),
                        {
                            "titre": titre.strip(),
                            "desc": (desc or "").strip() or None,
                            "budget": float(budget),
                            "d1": d1,
                            "d2": d2,
                            "statut": statut,
                            "prio": priorite,
                            "id": int(project[0]),
                        },
                    )
                    audit_event(
                        db, "PROJECT_UPDATED", "PROJET", entity_type="projet",
                        entity_id=int(project[0]), organization_id=int(project[10]),
                        description=f"Mise à jour du projet « {titre.strip()} ».",
                        old_values={"titre": project[1], "statut": project[6], "priorite": project[7],
                                    "budget_alloue": str(project[3]), "date_fin_prevue": str(project[5])},
                        new_values={"titre": titre.strip(), "statut": statut, "priorite": priorite,
                                    "budget_alloue": float(budget), "date_fin_prevue": str(d2)},
                    )
                    db.commit()
                    st.success("Projet mis à jour.")
                    st.rerun()
                except Exception as ex:
                    db.rollback()
                    show_error("Mise à jour impossible.", ex)
                finally:
                    db.close()

        st.subheader("Participants du projet")
        db = get_session()
        try:
            participants = db.execute(
                text(
                    "SELECT pu.id_utilisateur, u.prenom, u.nom, u.email, pu.role_projet, pu.date_association "
                    "FROM projet_utilisateur pu JOIN utilisateur u ON u.id_utilisateur = pu.id_utilisateur "
                    "WHERE pu.id_projet=:pid ORDER BY pu.role_projet, u.nom"
                ),
                {"pid": int(project[0])},
            ).fetchall()
            existing = {int(p[0]) for p in participants}
            project_org = svc.project_org_id(db, int(project[0]))
            if is_admin():
                candidates = db.execute(
                    text("SELECT id_utilisateur, prenom, nom, email FROM utilisateur WHERE actif=1 ORDER BY nom")
                ).fetchall()
            else:
                candidates = svc.users_in_org(db, project_org, include_admin=False) if project_org else []
        except Exception as ex:
            show_error("Lecture des participants impossible.", ex)
            st.stop()
        finally:
            db.close()
        if participants:
            st.dataframe(
                [
                    {
                        "ID": p[0],
                        "Nom": f"{p[1]} {p[2]}",
                        "Email": p[3],
                        "Rôle projet": p[4],
                        "Depuis": str(p[5]),
                    }
                    for p in participants
                ],
                width="stretch",
                hide_index=True,
            )
        else:
            st.info("Aucun participant associé à ce projet.")
        options = [(c[0], f"{c[1]} {c[2]} ({c[3]})") for c in candidates if int(c[0]) not in existing]
        with st.form(f"add_participant_{project[0]}"):
            if options:
                user_pick = st.selectbox("Ajouter un participant", options=options, format_func=lambda x: x[1])
                role_pick = st.selectbox("Rôle projet", svc.PROJECT_ROLES)
                if st.form_submit_button("Associer au projet"):
                    db = get_session()
                    try:
                        if not can_manage_project(db, int(project[0])):
                            raise svc.PermissionDenied("Action non autorisée.")
                        if not is_admin():
                            allowed = {int(c[0]) for c in candidates}
                            if int(user_pick[0]) not in allowed:
                                raise svc.PermissionDenied("Cet utilisateur n'appartient pas à l'organisation du projet.")
                        db.execute(
                            text(
                                "INSERT INTO projet_utilisateur (id_projet, id_utilisateur, role_projet) "
                                "VALUES (:pid, :uid, :role)"
                            ),
                            {"pid": int(project[0]), "uid": int(user_pick[0]), "role": role_pick},
                        )
                        svc.notify_user(
                            db, int(user_pick[0]),
                            f"Vous avez été associé au projet « {project[1]} » ({role_pick}).",
                            "PROJET",
                        )
                        audit_event(
                            db, "PROJECT_PARTICIPANT_ADDED", "PROJET", entity_type="projet",
                            entity_id=int(project[0]), organization_id=project_org,
                            description=f"Ajout du participant #{int(user_pick[0])} au projet « {project[1]} » ({role_pick}).",
                            new_values={"id_utilisateur": int(user_pick[0]), "role_projet": role_pick},
                        )
                        db.commit()
                        st.success("Participant associé.")
                        st.rerun()
                    except Exception as ex:
                        db.rollback()
                        show_error("Association impossible (déjà participant ?).", ex)
                    finally:
                        db.close()
            else:
                st.caption("Aucun utilisateur supplémentaire disponible.")
        if participants:
            with st.form(f"remove_participant_{project[0]}"):
                to_remove = st.selectbox(
                    "Retirer un participant", options=[(p[0], f"{p[1]} {p[2]} ({p[4]})") for p in participants],
                    format_func=lambda x: x[1],
                )
                if st.form_submit_button("Retirer du projet"):
                    db = get_session()
                    try:
                        if not can_manage_project(db, int(project[0])):
                            raise svc.PermissionDenied("Action non autorisée.")
                        db.execute(
                            text("DELETE FROM projet_utilisateur WHERE id_projet=:pid AND id_utilisateur=:uid"),
                            {"pid": int(project[0]), "uid": int(to_remove[0])},
                        )
                        audit_event(
                            db, "PROJECT_PARTICIPANT_REMOVED", "PROJET", entity_type="projet",
                            entity_id=int(project[0]), organization_id=project_org,
                            description=f"Retrait du participant #{int(to_remove[0])} du projet « {project[1]} ».",
                            old_values={"id_utilisateur": int(to_remove[0])},
                        )
                        db.commit()
                        st.success("Participant retiré.")
                        st.rerun()
                    except Exception as ex:
                        db.rollback()
                        show_error("Retrait impossible.", ex)
                    finally:
                        db.close()

        if is_admin():
            with st.expander("Supprimer ce projet (administrateur)"):
                st.warning("Cette action supprime aussi les tâches, activités et documents liés.")
                confirm = st.checkbox(
                    "Je confirme la suppression définitive.", key=f"del_proj_{project[0]}"
                )
                typed = st.text_input("Saisissez le titre exact pour confirmer", key=f"del_proj_txt_{project[0]}")
                if st.button(
                    "Supprimer le projet",
                    disabled=not (confirm and typed.strip() == project[1]),
                    key=f"del_proj_btn_{project[0]}",
                ):
                    db = get_session()
                    try:
                        if not is_admin():
                            raise svc.PermissionDenied("Seul un administrateur peut supprimer un projet.")
                        db.execute(text("DELETE FROM projet WHERE id_projet=:id"), {"id": int(project[0])})
                        audit_event(
                            db, "PROJECT_DELETED", "PROJET", entity_type="projet",
                            entity_id=int(project[0]), organization_id=int(project[10]),
                            description=f"Suppression du projet « {project[1]} ».",
                            old_values={"titre": project[1], "statut": project[6]},
                        )
                        db.commit()
                        st.success("Projet supprimé.")
                        st.rerun()
                    except Exception as ex:
                        db.rollback()
                        show_error("Suppression impossible.", ex)
                    finally:
                        db.close()


# ---------------------------------------------------------------------------
# Tâches
# ---------------------------------------------------------------------------
def page_taches() -> None:
    page_header("Tâches", "Pilotage des tâches, avancement, échéances et affectations.")
    uid = current_uid()
    role = st.session_state.user_role
    db = get_session()
    try:
        tids = visible_task_ids(db)
        pids = visible_project_ids(db)
        if is_admin():
            projets_creation = db.execute(
                text("SELECT id_projet, titre FROM projet ORDER BY titre")
            ).fetchall()
        else:
            projets_creation = (
                db.execute(
                    text(
                        "SELECT p.id_projet, p.titre FROM projet p JOIN equipe e ON e.id_equipe=p.id_equipe "
                        "WHERE e.id_organisation IN " + svc.sql_id_list(user_org_ids(db)) +
                        " ORDER BY p.titre"
                    )
                ).fetchall()
                if user_org_ids(db)
                else []
            )
        if tids:
            taches = db.execute(
                text(
                    "SELECT t.id_tache, t.titre, t.description, t.date_debut_prevue, t.date_fin_prevue, "
                    "t.avancement, t.statut, t.priorite, t.id_projet, p.titre "
                    "FROM tache t JOIN projet p ON p.id_projet=t.id_projet "
                    "WHERE t.id_tache IN " + svc.sql_id_list(tids) +
                    " ORDER BY t.id_tache DESC"
                )
            ).fetchall()
        else:
            taches = []
        manageable_project_ids = {
            int(p[0]) for p in projets_creation if can_manage_project(db, int(p[0]))
        }
        manageable_task_ids = {
            int(t[0]) for t in taches if can_manage_task(db, int(t[0]))
        }
        contributable_task_ids = {
            int(t[0]) for t in taches if can_contribute_task(db, int(t[0]))
        }
    except Exception as ex:
        show_error("Lecture des tâches impossible.", ex)
        st.stop()
    finally:
        db.close()

    if taches:
        total = len(taches)
        a_faire = sum(1 for t in taches if t[6] == "A_FAIRE")
        en_cours = sum(1 for t in taches if t[6] == "EN_COURS")
        en_retard = sum(1 for t in taches if t[6] != "TERMINE" and t[4] is not None and str(t[4]) < str(date.today()))
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Tâches visibles", total)
        m2.metric("À faire", a_faire)
        m3.metric("En cours", en_cours)
        m4.metric("En retard", en_retard)
        f1, f2, f3 = st.columns([1, 1, 2])
        statut_filter = f1.selectbox("Statut", ["TOUS"] + list(svc.TASK_STATUS), key="task_filter_statut")
        prio_filter = f2.selectbox("Priorité", ["TOUS"] + list(svc.PRIORITIES), key="task_filter_prio")
        search = f3.text_input("Recherche (titre)", key="task_search").strip().lower()
        filtered = [
            t for t in taches
            if (statut_filter == "TOUS" or t[6] == statut_filter)
            and (prio_filter == "TOUS" or t[7] == prio_filter)
            and (not search or search in (t[1] or "").lower())
        ]
        st.dataframe(
            [
                {
                    "ID": t[0],
                    "Tâche": t[1],
                    "Statut": t[6],
                    "Priorité": t[7],
                    "Avancement %": as_float(t[5]),
                    "Début": str(t[3]),
                    "Fin prévue": str(t[4]),
                    "Projet": t[9],
                }
                for t in filtered
            ],
            width="stretch",
            hide_index=True,
            column_config={
                "ID": st.column_config.NumberColumn("ID", width="small"),
                "Tâche": st.column_config.TextColumn("Tâche", width="medium"),
                "Avancement %": st.column_config.ProgressColumn("Avancement", min_value=0, max_value=100, format="%.0f%%"),
            },
        )
    else:
        st.info("Aucune tâche visible.")

    manageable_projects = [p for p in projets_creation if int(p[0]) in manageable_project_ids]
    if manageable_projects:
        with st.expander("Créer une tâche", expanded=False):
            with st.form("create_tache"):
                titre = st.text_input("Titre *", max_chars=200)
                desc = st.text_area("Description")
                proj = st.selectbox(
                    "Projet *", options=[(p[0], p[1]) for p in manageable_projects],
                    format_func=lambda x: x[1],
                )
                d1 = st.date_input("Date de début prévue *", value=date.today(), key="td1")
                d2 = st.date_input("Date de fin prévue *", value=date.today(), key="td2")
                av = st.slider("Avancement %", 0, 100, 0)
                statut = st.selectbox("Statut initial", svc.TASK_STATUS, key="tst")
                priorite = st.selectbox("Priorité", svc.PRIORITIES, key="tpr")
                if st.form_submit_button("Créer la tâche"):
                    db = get_session()
                    try:
                        if not titre.strip():
                            raise svc.ValidationError("Le titre est obligatoire.")
                        svc.validate_date_range(d1, d2)
                        if not can_manage_project(db, int(proj[0])):
                            raise svc.PermissionDenied("Action non autorisée sur ce projet.")
                        result = db.execute(
                            text(
                                "INSERT INTO tache (titre, description, date_debut_prevue, date_fin_prevue, "
                                "avancement, statut, priorite, id_projet) "
                                "VALUES (:titre, :desc, :d1, :d2, :av, :statut, :prio, :pid)"
                            ),
                            {
                                "titre": titre.strip(),
                                "desc": (desc or "").strip() or None,
                                "d1": d1,
                                "d2": d2,
                                "av": av,
                                "statut": statut,
                                "prio": priorite,
                                "pid": int(proj[0]),
                            },
                        )
                        task_id = int(result.lastrowid)
                        svc.log_activity(
                            db, task_id, uid, "CREATION",
                            f"Création de la tâche « {titre.strip()} ».",
                        )
                        svc.notify_users(
                            db,
                            project_chef_ids(db, int(proj[0])),
                            f"Nouvelle tâche « {titre.strip()} » dans le projet « {proj[1]} ».",
                            "TACHE",
                            exclude_user_id=uid,
                        )
                        audit_event(
                            db, "TASK_CREATED", "TACHE", entity_type="tache",
                            entity_id=task_id, organization_id=svc.project_org_id(db, int(proj[0])),
                            description=f"Création de la tâche « {titre.strip()} » dans le projet « {proj[1]} ».",
                            new_values={"titre": titre.strip(), "statut": statut, "priorite": priorite,
                                        "avancement": av, "id_projet": int(proj[0])},
                        )
                        db.commit()
                        st.success("Tâche créée.")
                        st.rerun()
                    except Exception as ex:
                        db.rollback()
                        show_error("Création impossible.", ex)
                    finally:
                        db.close()

    if not taches:
        return

    # Kanban (persistant: changement de statut réel)
    st.subheader("Vue Kanban")
    kanban_source = filtered
    cols = st.columns(4)
    for i, status in enumerate(svc.TASK_STATUS):
        with cols[i]:
            items = [x for x in kanban_source if x[6] == status]
            cards = [f"<div class='kanban-card'><div class='kanban-title'>#{int(x[0])} {html.escape(str(x[1]))}</div><div class='kanban-meta'>{html.escape(str(x[9]))}<br>Priorité: {html.escape(str(x[7]))} · {as_float(x[5]):.0f}%</div></div>" for x in items[:20]]
            more = f"<div class='kanban-meta'>+{len(items)-20} autres</div>" if len(items) > 20 else ""
            empty = "<div class='kanban-meta'>Aucune tâche</div>"
            st.markdown(f"<div class='kanban-col'><div class='kanban-head'><span>{html.escape(status.replace('_',' '))}</span><span>{len(items)}</span></div>{''.join(cards) or empty}{more}</div>", unsafe_allow_html=True)
    with st.expander("Déplacer une tâche (Kanban)"):
        movable = [x for x in taches if int(x[0]) in manageable_task_ids or int(x[0]) in contributable_task_ids]
        if movable:
            with st.form("kanban_move_form"):
                k_task = st.selectbox("Tâche", options=[(x[0], f"#{x[0]} {x[1]} ({x[6]})") for x in movable], format_func=lambda x: x[1], key="kanban_task")
                k_status = st.selectbox("Nouveau statut", svc.TASK_STATUS, key="kanban_status")
                k_submit = st.form_submit_button("Déplacer")
            if k_submit:
                db = get_session()
                try:
                    task_obj = next(x for x in taches if int(x[0]) == int(k_task[0]))
                    if not (can_manage_task(db, int(task_obj[0])) or can_contribute_task(db, int(task_obj[0]))):
                        raise svc.PermissionDenied("Action non autorisée.")
                    db.execute(text("UPDATE tache SET statut=:st WHERE id_tache=:id"), {"st": k_status, "id": int(task_obj[0])})
                    svc.log_activity(db, int(task_obj[0]), uid, "MISE_A_JOUR_STATUT", f"Statut changé via Kanban: {task_obj[6]} -> {k_status}.")
                    audit_event(db, "TASK_UPDATED", "TACHE", entity_type="tache", entity_id=int(task_obj[0]), organization_id=svc.project_org_id(db, int(task_obj[8])), description=f"Déplacement Kanban: {task_obj[6]} -> {k_status}.", old_values={"statut": task_obj[6]}, new_values={"statut": k_status})
                    db.commit()
                    st.success("Tâche déplacée.")
                    st.rerun()
                except Exception as ex:
                    db.rollback(); show_error("Déplacement impossible.", ex)
                finally:
                    db.close()
        else:
            st.caption("Aucune tâche déplaçable avec vos droits.")

    editable_manage = [t for t in taches if int(t[0]) in manageable_task_ids]
    if editable_manage:
        st.subheader("Modifier / supprimer une tâche")
        tsel = st.selectbox(
            "Tâche", options=[(t[0], f"#{t[0]} {t[1]} — {t[9]}") for t in editable_manage],
            format_func=lambda x: x[1], key="task_edit_sel",
        )
        task = next(t for t in taches if int(t[0]) == int(tsel[0]))
        with st.form(f"edit_task_{task[0]}"):
            titre = st.text_input("Titre *", value=task[1], max_chars=200)
            desc = st.text_area("Description", value=task[2] or "")
            d1 = st.date_input("Date de début *", value=as_date(task[3]), key=f"td1_{task[0]}")
            d2 = st.date_input("Date de fin prévue *", value=as_date(task[4]), key=f"td2_{task[0]}")
            av = st.slider("Avancement %", 0, 100, int(as_float(task[5])), key=f"tav_{task[0]}")
            statut = st.selectbox(
                "Statut", svc.TASK_STATUS,
                index=svc.TASK_STATUS.index(task[6]) if task[6] in svc.TASK_STATUS else 0,
                key=f"tst_{task[0]}",
            )
            priorite = st.selectbox(
                "Priorité", svc.PRIORITIES,
                index=svc.PRIORITIES.index(task[7]) if task[7] in svc.PRIORITIES else 1,
                key=f"tpr_{task[0]}",
            )
            if st.form_submit_button("Enregistrer"):
                db = get_session()
                try:
                    if not titre.strip():
                        raise svc.ValidationError("Le titre est obligatoire.")
                    svc.validate_date_range(d1, d2)
                    if not can_manage_task(db, int(task[0])):
                        raise svc.PermissionDenied("Action non autorisée.")
                    db.execute(
                        text(
                            "UPDATE tache SET titre=:titre, description=:desc, date_debut_prevue=:d1, "
                            "date_fin_prevue=:d2, avancement=:av, statut=:statut, priorite=:prio "
                            "WHERE id_tache=:id"
                        ),
                        {
                            "titre": titre.strip(),
                            "desc": (desc or "").strip() or None,
                            "d1": d1,
                            "d2": d2,
                            "av": av,
                            "statut": statut,
                            "prio": priorite,
                            "id": int(task[0]),
                        },
                    )
                    svc.log_activity(
                        db, int(task[0]), uid, "MISE_A_JOUR",
                        f"Mise à jour de la tâche : statut {statut}, avancement {av} %.",
                    )
                    if statut != task[6] or av != int(as_float(task[5])):
                        svc.notify_users(
                            db, task_stakeholders(db, int(task[0])),
                            f"La tâche « {titre.strip()} » a été mise à jour "
                            f"(statut {statut}, avancement {av} %).",
                            "TACHE", exclude_user_id=uid,
                        )
                    audit_event(
                        db, "TASK_UPDATED", "TACHE", entity_type="tache",
                        entity_id=int(task[0]), organization_id=svc.project_org_id(db, int(task[8])),
                        description=f"Mise à jour de la tâche « {titre.strip()} ».",
                        old_values={"titre": task[1], "statut": task[6], "priorite": task[7],
                                    "avancement": int(as_float(task[5])), "date_fin_prevue": str(task[4])},
                        new_values={"titre": titre.strip(), "statut": statut, "priorite": priorite,
                                    "avancement": av, "date_fin_prevue": str(d2)},
                    )
                    db.commit()
                    st.success("Tâche mise à jour.")
                    st.rerun()
                except Exception as ex:
                    db.rollback()
                    show_error("Mise à jour impossible.", ex)
                finally:
                    db.close()
        with st.expander("Supprimer cette tâche"):
            st.warning("La suppression efface aussi les activités et documents liés.")
            confirm = st.checkbox("Je confirme la suppression.", key=f"del_task_{task[0]}")
            if st.button("Supprimer la tâche", disabled=not confirm, key=f"del_task_btn_{task[0]}"):
                db = get_session()
                try:
                    if not can_manage_task(db, int(task[0])):
                        raise svc.PermissionDenied("Action non autorisée.")
                    db.execute(text("DELETE FROM tache WHERE id_tache=:id"), {"id": int(task[0])})
                    audit_event(
                        db, "TASK_DELETED", "TACHE", entity_type="tache",
                        entity_id=int(task[0]), organization_id=svc.project_org_id(db, int(task[8])),
                        description=f"Suppression de la tâche « {task[1]} ».",
                        old_values={"titre": task[1], "statut": task[6], "id_projet": int(task[8])},
                    )
                    db.commit()
                    st.success("Tâche supprimée.")
                    st.rerun()
                except Exception as ex:
                    db.rollback()
                    show_error("Suppression impossible.", ex)
                finally:
                    db.close()

    # Mise à jour rapide par un membre affecté
    contributable = [
        t for t in taches
        if int(t[0]) in contributable_task_ids and int(t[0]) not in manageable_task_ids
    ]
    if contributable:
        st.subheader("Mettre à jour mon avancement")
        tsel2 = st.selectbox(
            "Tâche affectée", options=[(t[0], f"#{t[0]} {t[1]}") for t in contributable],
            format_func=lambda x: x[1], key="task_contrib_sel",
        )
        task2 = next(t for t in taches if int(t[0]) == int(tsel2[0]))
        with st.form(f"contrib_task_{task2[0]}"):
            av2 = st.slider("Avancement %", 0, 100, int(as_float(task2[5])), key=f"cav_{task2[0]}")
            statut2 = st.selectbox(
                "Statut", svc.TASK_STATUS,
                index=svc.TASK_STATUS.index(task2[6]) if task2[6] in svc.TASK_STATUS else 0,
                key=f"cst_{task2[0]}",
            )
            if st.form_submit_button("Mettre à jour"):
                db = get_session()
                try:
                    if not can_contribute_task(db, int(task2[0])):
                        raise svc.PermissionDenied("Action non autorisée.")
                    db.execute(
                        text("UPDATE tache SET avancement=:av, statut=:statut WHERE id_tache=:id"),
                        {"av": av2, "statut": statut2, "id": int(task2[0])},
                    )
                    svc.log_activity(
                        db, int(task2[0]), uid, "MISE_A_JOUR_STATUT",
                        f"Avancement mis à jour : {av2} %, statut {statut2}.",
                    )
                    svc.notify_users(
                        db, task_stakeholders(db, int(task2[0])),
                        f"La tâche « {task2[1]} » a été mise à jour par "
                        f"{st.session_state.user_prenom} {st.session_state.user_nom} "
                        f"(avancement {av2} %, statut {statut2}).",
                        "TACHE", exclude_user_id=uid,
                    )
                    audit_event(
                        db, "TASK_UPDATED", "TACHE", entity_type="tache",
                        entity_id=int(task2[0]), organization_id=svc.project_org_id(db, int(task2[8])),
                        description=f"Mise à jour de l'avancement par un membre affecté : {av2} %, statut {statut2}.",
                        old_values={"statut": task2[6], "avancement": int(as_float(task2[5]))},
                        new_values={"statut": statut2, "avancement": int(av2)},
                    )
                    db.commit()
                    st.success("Avancement enregistré.")
                    st.rerun()
                except Exception as ex:
                    db.rollback()
                    show_error("Mise à jour impossible.", ex)
                finally:
                    db.close()

    # Affectations
    assignable = [t for t in taches if int(t[0]) in manageable_task_ids]
    if assignable:
        st.subheader("Affectations")
        tsel3 = st.selectbox(
            "Tâche à affecter", options=[(t[0], f"#{t[0]} {t[1]}") for t in assignable],
            format_func=lambda x: x[1], key="task_assign_sel",
        )
        task3 = next(t for t in taches if int(t[0]) == int(tsel3[0]))
        db = get_session()
        try:
            pid = svc.task_project_id(db, int(task3[0]))
            participant_ids = svc.project_participant_ids(db, pid) if pid else []
            current_assignees = svc.task_assignee_ids(db, int(task3[0]))
            if participant_ids:
                rows = db.execute(
                    text(
                        "SELECT id_utilisateur, prenom, nom, email FROM utilisateur "
                        "WHERE id_utilisateur IN " + svc.sql_id_list(participant_ids) +
                        " AND actif=1 ORDER BY nom, prenom"
                    )
                ).fetchall()
            else:
                rows = []
        except Exception as ex:
            show_error("Lecture des affectations impossible.", ex)
            st.stop()
        finally:
            db.close()
        if not rows:
            st.info("Ajoutez d'abord des participants au projet concerné (page Projets).")
        else:
            options = [(r[0], f"{r[1]} {r[2]} ({r[3]})") for r in rows]
            with st.form(f"assign_task_{task3[0]}"):
                selected = st.multiselect(
                    "Utilisateurs affectés", options=options,
                    default=[o for o in options if int(o[0]) in current_assignees],
                    format_func=lambda x: x[1],
                )
                if st.form_submit_button("Enregistrer les affectations"):
                    db = get_session()
                    try:
                        if not can_manage_task(db, int(task3[0])):
                            raise svc.PermissionDenied("Action non autorisée.")
                        new_ids = {int(o[0]) for o in selected}
                        added = new_ids - set(current_assignees)
                        removed = set(current_assignees) - new_ids
                        for target_uid in removed:
                            db.execute(
                                text("DELETE FROM tache_assignee WHERE id_tache=:tid AND id_utilisateur=:uid"),
                                {"tid": int(task3[0]), "uid": int(target_uid)},
                            )
                        for target_uid in added:
                            db.execute(
                                text("INSERT INTO tache_assignee (id_tache, id_utilisateur) VALUES (:tid, :uid)"),
                                {"tid": int(task3[0]), "uid": int(target_uid)},
                            )
                            svc.notify_user(
                                db, int(target_uid),
                                f"Vous êtes affecté à la tâche « {task3[1]} ».",
                                "AFFECTATION",
                            )
                        if added or removed:
                            audit_event(
                                db, "TASK_ASSIGNED", "TACHE", entity_type="tache",
                                entity_id=int(task3[0]),
                                organization_id=svc.project_org_id(db, pid) if pid else None,
                                description=f"Affectations de la tâche « {task3[1]} » modifiées : +{len(added)} / -{len(removed)}.",
                                old_values={"assignes": sorted(current_assignees)},
                                new_values={"assignes": sorted(new_ids), "ajoutes": sorted(added), "retires": sorted(removed)},
                            )
                            svc.log_activity(
                                db, int(task3[0]), uid, "REASSIGNATION",
                                f"Affectations mises à jour : +{len(added)} / -{len(removed)}.",
                            )
                            svc.notify_users(
                                db, task_stakeholders(db, int(task3[0])),
                                f"Les affectations de la tâche « {task3[1]} » ont été modifiées.",
                                "AFFECTATION", exclude_user_id=uid,
                            )
                            db.commit()
                            st.success("Affectations enregistrées.")
                            st.rerun()
                        else:
                            st.info("Aucun changement.")
                    except Exception as ex:
                        db.rollback()
                        show_error("Enregistrement impossible.", ex)
                    finally:
                        db.close()


# ---------------------------------------------------------------------------
# Activités / commentaires
# ---------------------------------------------------------------------------
def page_activites() -> None:
    page_header("Activités et commentaires", "Historique des actions et commentaires sur les tâches visibles.")
    db = get_session()
    try:
        tids = visible_task_ids(db)
        taches = (
            db.execute(
                text(
                    "SELECT t.id_tache, t.titre, p.titre FROM tache t "
                    "JOIN projet p ON p.id_projet=t.id_projet "
                    "WHERE t.id_tache IN " + svc.sql_id_list(tids) +
                    " ORDER BY t.id_tache DESC"
                )
            ).fetchall()
            if tids else []
        )
    except Exception as ex:
        show_error("Lecture des tâches impossible.", ex)
        st.stop()
    finally:
        db.close()
    if not taches:
        st.info("Aucune tâche accessible.")
        return
    tid = st.selectbox(
        "Tâche", options=[(t[0], f"#{t[0]} {t[1]} — {t[2]}") for t in taches],
        format_func=lambda x: x[1],
    )
    db = get_session()
    try:
        acts = db.execute(
            text(
                "SELECT a.id_activite, a.type_activite, a.description, a.date_heure, u.prenom, u.nom "
                "FROM activite a JOIN utilisateur u ON u.id_utilisateur=a.id_utilisateur "
                "WHERE a.id_tache=:tid ORDER BY a.date_heure DESC, a.id_activite DESC LIMIT 200"
            ),
            {"tid": int(tid[0])},
        ).fetchall()
    except Exception as ex:
        show_error("Lecture de l'historique impossible.", ex)
        st.stop()
    finally:
        db.close()
    if acts:
        st.dataframe(
            [
                {
                    "ID": a[0],
                    "Type": a[1],
                    "Description": a[2],
                    "Date": str(a[3]),
                    "Auteur": f"{a[4]} {a[5]}",
                }
                for a in acts
            ],
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("Aucune activité pour cette tâche.")

    with st.form("add_comment"):
        comment = st.text_area("Commentaire *", max_chars=5000)
        if st.form_submit_button("Publier le commentaire"):
            db = get_session()
            try:
                if not svc.user_can_view_task(db, current_uid(), st.session_state.user_role, int(tid[0])):
                    raise svc.PermissionDenied("Vous n'avez pas accès à cette tâche.")
                svc.log_activity(db, int(tid[0]), current_uid(), "COMMENTAIRE", comment or "")
                svc.notify_users(
                    db, task_stakeholders(db, int(tid[0])),
                    f"Nouveau commentaire de {st.session_state.user_prenom} "
                    f"{st.session_state.user_nom} sur la tâche « {tid[1]} ».",
                    "COMMENTAIRE", exclude_user_id=current_uid(),
                )
                task_project = svc.task_project_id(db, int(tid[0]))
                audit_event(
                    db, "COMMENT_ADDED", "COLLABORATION", entity_type="tache",
                    entity_id=int(tid[0]),
                    organization_id=svc.project_org_id(db, task_project) if task_project else None,
                    description=f"Commentaire ajouté sur la tâche « {tid[1]} ».",
                )
                db.commit()
                st.success("Commentaire publié.")
                st.rerun()
            except Exception as ex:
                db.rollback()
                show_error("Publication impossible.", ex)
            finally:
                db.close()


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------
def page_documents() -> None:
    page_header("Documents", "Documents liés aux projets et tâches, stockés en base de données pour rester disponibles après redéploiement.")
    uid = current_uid()
    db = get_session()
    try:
        pids = visible_project_ids(db)
        tids = visible_task_ids(db)
        projets = (
            db.execute(
                text("SELECT id_projet, titre FROM projet WHERE id_projet IN " +
                     svc.sql_id_list(pids) + " ORDER BY titre")
            ).fetchall()
            if pids else []
        )
        taches = (
            db.execute(
                text("SELECT id_tache, titre FROM tache WHERE id_tache IN " +
                     svc.sql_id_list(tids) + " ORDER BY id_tache DESC")
            ).fetchall()
            if tids else []
        )
    except Exception as ex:
        show_error("Lecture des cibles impossible.", ex)
        st.stop()
    finally:
        db.close()

    targets = ["— Choisir —"] + [f"PROJET|{p[0]}|{p[1]}" for p in projets] + [
        f"TACHE|{t[0]}|{t[1]}" for t in taches
    ]
    with st.expander("Téléverser un document", expanded=False):
        cible = st.selectbox("Rattacher à *", targets, key="doc_target")
        up = st.file_uploader("Fichier (16 Mo maximum)", key="doc_file")
        if st.button("Envoyer le document"):
            if cible == "— Choisir —":
                st.error("Choisissez un projet ou une tâche.")
            elif up is None:
                st.error("Aucun fichier sélectionné.")
            else:
                db = get_session()
                try:
                    kind, raw_id, label = cible.split("|", 2)
                    target_id = int(raw_id)
                    data = up.getvalue()
                    if kind == "PROJET":
                        if target_id not in set(visible_project_ids(db)):
                            raise svc.PermissionDenied("Projet non accessible.")
                        doc_id = svc.create_document(
                            db, uid, up.name, up.type or "application/octet-stream", data,
                            project_id=target_id,
                        )
                        svc.notify_users(
                            db, svc.project_participant_ids(db, target_id),
                            f"Nouveau document « {up.name} » sur le projet « {label} ».",
                            "DOCUMENT", exclude_user_id=uid,
                        )
                    else:
                        if target_id not in set(visible_task_ids(db)):
                            raise svc.PermissionDenied("Tâche non accessible.")
                        doc_id = svc.create_document(
                            db, uid, up.name, up.type or "application/octet-stream", data,
                            task_id=target_id,
                        )
                        project_id = svc.task_project_id(db, target_id)
                        svc.log_activity(
                            db, target_id, uid, "AJOUT_DOCUMENT",
                            f"Ajout du document « {up.name} » ({len(data)} octets).",
                        )
                        if project_id:
                            svc.notify_users(
                                db, task_stakeholders(db, target_id),
                                f"Nouveau document « {up.name} » sur la tâche « {label} ».",
                                "DOCUMENT", exclude_user_id=uid,
                            )
                    target_project = target_id if kind == "PROJET" else svc.task_project_id(db, target_id)
                    audit_event(
                        db, "DOCUMENT_UPLOADED", "DOCUMENT", entity_type="document",
                        entity_id=int(doc_id),
                        organization_id=svc.project_org_id(db, target_project) if target_project else None,
                        description=f"Téléversement du document « {up.name} » ({len(data)} octets, {kind} #{target_id}).",
                        new_values={"nom_fichier": up.name, "taille_octets": len(data),
                                    "cible": kind, "id_cible": target_id},
                    )
                    db.commit()
                    st.success(f"Document enregistré (ID {doc_id}).")
                    st.rerun()
                except Exception as ex:
                    db.rollback()
                    show_error("Téléversement impossible.", ex)
                finally:
                    db.close()

    db = get_session()
    try:
        docs = db.execute(
            text(
                "SELECT d.id_document, d.nom_fichier, d.type_mime, d.taille_octets, d.date_upload, "
                "d.chemin_stockage, d.id_utilisateur, d.id_projet, d.id_tache, u.prenom, u.nom, "
                "p.titre, t.titre "
                "FROM document d JOIN utilisateur u ON u.id_utilisateur=d.id_utilisateur "
                "LEFT JOIN projet p ON p.id_projet=d.id_projet "
                "LEFT JOIN tache t ON t.id_tache=d.id_tache "
                "ORDER BY d.id_document DESC LIMIT 500"
            )
        ).fetchall()
        pids_set = set(visible_project_ids(db))
        tids_set = set(visible_task_ids(db))
    except Exception as ex:
        show_error("Lecture des documents impossible.", ex)
        st.stop()
    finally:
        db.close()

    visible_docs = [
        d for d in docs
        if (d[7] is not None and int(d[7]) in pids_set)
        or (d[8] is not None and int(d[8]) in tids_set)
    ]
    if not visible_docs:
        st.info("Aucun document accessible.")
        return
    for d in visible_docs:
        col1, col2, col3, col4 = st.columns([3, 2, 1.3, 1])
        cible_txt = f"Projet : {d[11]}" if d[7] else f"Tâche : {d[12]}"
        col1.text(f"{d[1]} — {cible_txt} — déposé par {d[9]} {d[10]} — {d[4]}")
        col2.caption(f"{d[2]} — {int(d[3])} octets")
        db = get_session()
        try:
            blob = svc.get_document_blob(db, int(d[0]))
        except Exception:
            blob = None
        finally:
            db.close()
        if blob is None and not str(d[5]).startswith("db://"):
            legacy = get_upload_folder() / Path(str(d[5])).name
            if legacy.exists():
                blob = legacy.read_bytes()
        if blob is not None:
            if col3.download_button(
                "Télécharger", data=blob, file_name=d[1], mime=d[2],
                key=f"dl_doc_{d[0]}", width="stretch",
            ):
                db = get_session()
                try:
                    doc_project = int(d[7]) if d[7] else svc.task_project_id(db, int(d[8]))
                    audit_event(
                        db, "DOCUMENT_DOWNLOADED", "DOCUMENT", entity_type="document",
                        entity_id=int(d[0]),
                        organization_id=svc.project_org_id(db, doc_project) if doc_project else None,
                        description=f"Téléchargement du document « {d[1]} ».",
                    )
                    db.commit()
                except Exception:
                    db.rollback()
                    logger.exception("Audit du téléchargement impossible.")
                finally:
                    db.close()
        else:
            col3.caption("Fichier indisponible")
        doc_dict = {
            "id_document": d[0],
            "id_utilisateur": int(d[6]),
            "id_projet": int(d[7]) if d[7] else None,
            "id_tache": int(d[8]) if d[8] else None,
            "chemin_stockage": d[5],
        }
        db = get_session()
        try:
            allowed = svc.user_can_delete_document(
                db, uid, st.session_state.user_role, doc_dict
            )
        finally:
            db.close()
        if allowed:
            if col4.button("Supprimer", key=f"rm_doc_{d[0]}"):
                db = get_session()
                try:
                    svc.delete_document(db, int(d[0]))
                    doc_project = int(d[7]) if d[7] else svc.task_project_id(db, int(d[8]))
                    audit_event(
                        db, "DOCUMENT_DELETED", "DOCUMENT", entity_type="document",
                        entity_id=int(d[0]),
                        organization_id=svc.project_org_id(db, doc_project) if doc_project else None,
                        description=f"Suppression du document « {d[1]} ».",
                        old_values={"nom_fichier": d[1], "taille_octets": int(d[3])},
                    )
                    db.commit()
                    st.success("Document supprimé.")
                    st.rerun()
                except Exception as ex:
                    db.rollback()
                    show_error("Suppression impossible.", ex)
                finally:
                    db.close()
        st.divider()


# ---------------------------------------------------------------------------
# Notifications
# ---------------------------------------------------------------------------
def page_notifications() -> None:
    page_header("Notifications", "Suivez les événements importants et marquez-les comme lus.")
    uid = current_uid()
    db = get_session()
    try:
        rows = db.execute(
            text(
                "SELECT id_notification, message, type_notification, statut_lecture, date_creation "
                "FROM notification WHERE id_utilisateur=:uid ORDER BY date_creation DESC LIMIT 200"
            ),
            {"uid": uid},
        ).fetchall()
    except Exception as ex:
        show_error("Lecture des notifications impossible.", ex)
        st.stop()
    finally:
        db.close()
    if not rows:
        empty_state("Aucune notification.", "Les notifications liées à vos projets et tâches apparaîtront ici.")
        return
    total = len(rows)
    non_lues = sum(1 for r in rows if r[3] == "NON_LU")
    m1,m2,m3 = st.columns(3)
    m1.metric("Total", total)
    m2.metric("Non lues", non_lues)
    m3.metric("Lues", total - non_lues)
    st.dataframe(
        [
            {
                "ID": r[0],
                "Message": r[1],
                "Type": r[2],
                "Statut": r[3],
                "Date": str(r[4]),
            }
            for r in rows
        ],
        width="stretch",
        hide_index=True,
        column_config={
            "ID": st.column_config.NumberColumn("ID", width="small"),
            "Message": st.column_config.TextColumn("Message", width="large"),
            "Statut": st.column_config.TextColumn("Statut"),
        },
    )
    unread = [int(r[0]) for r in rows if r[3] == "NON_LU"]
    c1, c2 = st.columns(2)
    if unread and c1.button("Marquer tout comme lu"):
        db = get_session()
        try:
            result = db.execute(
                text("UPDATE notification SET statut_lecture='LU' WHERE id_utilisateur=:uid AND statut_lecture='NON_LU'"),
                {"uid": uid},
            )
            audit_event(
                db, "NOTIFICATIONS_READ", "COLLABORATION", entity_type="notification",
                description=f"Marquage de {int(result.rowcount or 0)} notification(s) comme lue(s).",
            )
            db.commit()
            st.success("Notifications marquées comme lues.")
            st.rerun()
        except Exception as ex:
            db.rollback()
            show_error("Mise à jour impossible.", ex)
        finally:
            db.close()
    if c2.button("Supprimer les notifications lues"):
        db = get_session()
        try:
            result = db.execute(
                text("DELETE FROM notification WHERE id_utilisateur=:uid AND statut_lecture='LU'"),
                {"uid": uid},
            )
            audit_event(
                db, "NOTIFICATIONS_DELETED", "COLLABORATION", entity_type="notification",
                description=f"Suppression de {int(result.rowcount or 0)} notification(s) lue(s).",
            )
            db.commit()
            st.success("Notifications lues supprimées.")
            st.rerun()
        except Exception as ex:
            db.rollback()
            show_error("Suppression impossible.", ex)
        finally:
            db.close()


# ---------------------------------------------------------------------------
# Mot de passe
# ---------------------------------------------------------------------------
def page_mot_de_passe() -> None:
    page_header("Changer mon mot de passe", "Mettez à jour votre mot de passe en toute sécurité.")
    with st.form("pwd_form"):
        cur = st.text_input("Mot de passe actuel", type="password")
        new = st.text_input("Nouveau mot de passe (8 min., minuscule + majuscule + chiffre)", type="password")
        conf = st.text_input("Confirmer le nouveau mot de passe", type="password")
        if st.form_submit_button("Enregistrer"):
            if new != conf:
                st.error("La confirmation ne correspond pas.")
            else:
                db = get_session()
                try:
                    svc.validate_password(new)
                    ok = svc.change_user_password(db, current_uid(), cur or "", new)
                    if not ok:
                        audit_event(
                            db, "PASSWORD_CHANGED", "AUTH", entity_type="utilisateur",
                            entity_id=current_uid(), description="Échec de changement de mot de passe (mot de passe actuel incorrect).",
                            status="FAILURE", failure_reason="Mot de passe actuel incorrect",
                        )
                        db.commit()
                        st.error("Mot de passe actuel incorrect.")
                    else:
                        audit_event(
                            db, "PASSWORD_CHANGED", "AUTH", entity_type="utilisateur",
                            entity_id=current_uid(), description="Changement de mot de passe réussi.",
                        )
                        db.commit()
                        st.success("Mot de passe mis à jour.")
                except Exception as ex:
                    db.rollback()
                    show_error("Mise à jour impossible.", ex)
                finally:
                    db.close()


# ---------------------------------------------------------------------------
# Administration des utilisateurs
# ---------------------------------------------------------------------------
def page_admin_utilisateurs() -> None:
    if not is_admin():
        st.warning("Accès réservé aux administrateurs.")
        return
    page_header("Utilisateurs", "Administration des comptes, rôles et accès.")
    db = get_session()
    try:
        users = db.execute(
            text(
                "SELECT id_utilisateur, nom, prenom, email, telephone, role, actif, date_inscription "
                "FROM utilisateur ORDER BY id_utilisateur DESC"
            )
        ).fetchall()
        active_admins = db.execute(
            text("SELECT COUNT(*) FROM utilisateur WHERE role='ADMIN' AND actif=1")
        ).scalar() or 0
    except Exception as ex:
        show_error("Lecture des utilisateurs impossible.", ex)
        st.stop()
    finally:
        db.close()
    total_users = len(users)
    actifs = sum(1 for u in users if int(u[6] or 0) == 1)
    admins = sum(1 for u in users if u[5] == "ADMIN")
    m1,m2,m3 = st.columns(3)
    m1.metric("Utilisateurs", total_users)
    m2.metric("Actifs", actifs)
    m3.metric("Administrateurs", admins)
    st.dataframe(
        [
            {
                "ID": u[0],
                "Nom": u[1],
                "Prénom": u[2],
                "Email": u[3],
                "Téléphone": u[4] or "",
                "Rôle": u[5],
                "Actif": bool(u[6]),
                "Inscription": str(u[7]),
            }
            for u in users
        ],
        width="stretch",
        hide_index=True,
        column_config={
            "ID": st.column_config.NumberColumn("ID", width="small"),
            "Actif": st.column_config.CheckboxColumn("Actif", disabled=True),
            "Rôle": st.column_config.TextColumn("Rôle"),
        },
    )

    st.subheader("Créer un utilisateur")
    with st.form("create_user"):
        c1, c2 = st.columns(2)
        nom = c1.text_input("Nom *", max_chars=100)
        prenom = c2.text_input("Prénom *", max_chars=100)
        c3, c4 = st.columns(2)
        email = c3.text_input("Email *", max_chars=150)
        tel = c4.text_input("Téléphone", max_chars=30)
        c5, c6 = st.columns(2)
        role = c5.selectbox("Rôle global", svc.VALID_ROLES, index=2)
        password = c6.text_input("Mot de passe initial * (8 min., minuscule + majuscule + chiffre)", type="password")
        confirm = st.text_input("Confirmer le mot de passe *", type="password")
        if st.form_submit_button("Créer le compte"):
            db = get_session()
            try:
                if password != confirm:
                    raise svc.ValidationError("La confirmation du mot de passe ne correspond pas.")
                new_id = svc.create_user(
                    db, nom, prenom, email, password, role=role, telephone=tel
                )
                audit_event(
                    db, "USER_CREATED", "ADMINISTRATION", entity_type="utilisateur",
                    entity_id=int(new_id),
                    description=f"Création du compte utilisateur #{int(new_id)} (rôle {role}).",
                    new_values={"email": email.strip().lower(), "role": role, "actif": True},
                )
                db.commit()
                st.success(f"Utilisateur créé (ID {new_id}). Communiquez-lui son mot de passe par un canal sûr.")
                st.rerun()
            except Exception as ex:
                db.rollback()
                show_error("Création impossible.", ex)
            finally:
                db.close()

    st.subheader("Gérer un utilisateur")
    sel = st.selectbox(
        "Utilisateur", options=[(u[0], f"{u[2]} {u[1]} — {u[3]} ({u[5]})") for u in users],
        format_func=lambda x: x[1], key="admin_user_sel",
    )
    user = next(u for u in users if int(u[0]) == int(sel[0]))
    is_self = int(user[0]) == current_uid()
    with st.form(f"manage_user_{user[0]}"):
        role_new = st.selectbox(
            "Rôle global", svc.VALID_ROLES,
            index=svc.VALID_ROLES.index(user[5]) if user[5] in svc.VALID_ROLES else 2,
            disabled=is_self,
        )
        actif_new = st.checkbox("Compte actif", value=bool(user[6]), disabled=is_self)
        if st.form_submit_button("Enregistrer rôle / état", disabled=is_self):
            db = get_session()
            try:
                if is_self:
                    raise svc.PermissionDenied("Vous ne pouvez pas modifier votre propre rôle ou désactiver votre compte.")
                if user[5] == svc.ROLE_ADMIN and bool(user[6]):
                    will_remove_admin = role_new != svc.ROLE_ADMIN or not actif_new
                    if will_remove_admin and int(active_admins) <= 1:
                        raise svc.ValidationError("Impossible de retirer le dernier administrateur actif.")
                svc.set_user_role(db, int(user[0]), role_new)
                svc.set_user_active(db, int(user[0]), actif_new)
                old_role, old_active = user[5], bool(user[6])
                if role_new != old_role:
                    audit_event(
                        db, "USER_ROLE_CHANGED", "ADMINISTRATION", entity_type="utilisateur",
                        entity_id=int(user[0]),
                        description=f"Changement de rôle de l'utilisateur #{int(user[0])} : {old_role} → {role_new}.",
                        old_values={"role": old_role}, new_values={"role": role_new},
                    )
                if bool(actif_new) != old_active:
                    action = "USER_ACTIVATED" if bool(actif_new) else "USER_DEACTIVATED"
                    audit_event(
                        db, action, "ADMINISTRATION", entity_type="utilisateur",
                        entity_id=int(user[0]),
                        description=f"Compte utilisateur #{int(user[0])} {'activé' if bool(actif_new) else 'désactivé'}.",
                        old_values={"actif": old_active}, new_values={"actif": bool(actif_new)},
                    )
                if role_new == old_role and bool(actif_new) == old_active:
                    audit_event(
                        db, "USER_UPDATED", "ADMINISTRATION", entity_type="utilisateur",
                        entity_id=int(user[0]),
                        description=f"Mise à jour sans changement effectif de l'utilisateur #{int(user[0])}.",
                    )
                db.commit()
                st.success("Utilisateur mis à jour.")
                st.rerun()
            except Exception as ex:
                db.rollback()
                show_error("Mise à jour impossible.", ex)
            finally:
                db.close()
    if is_self:
        st.caption("Utilisez « Changer mon mot de passe » pour votre propre compte.")

    with st.expander("Réinitialiser le mot de passe"):
        with st.form(f"reset_pwd_{user[0]}"):
            new_pwd = st.text_input("Nouveau mot de passe (8 min., minuscule + majuscule + chiffre)", type="password")
            new_pwd2 = st.text_input("Confirmer", type="password")
            if st.form_submit_button("Réinitialiser"):
                if new_pwd != new_pwd2:
                    st.error("La confirmation ne correspond pas.")
                else:
                    db = get_session()
                    try:
                        svc.reset_user_password(db, int(user[0]), new_pwd)
                        audit_event(
                            db, "PASSWORD_RESET", "ADMINISTRATION", entity_type="utilisateur",
                            entity_id=int(user[0]),
                            description=f"Réinitialisation du mot de passe de l'utilisateur #{int(user[0])} par un administrateur.",
                        )
                        db.commit()
                        st.success("Mot de passe réinitialisé. Communiquez-le par un canal sûr.")
                    except Exception as ex:
                        db.rollback()
                        show_error("Réinitialisation impossible.", ex)
                    finally:
                        db.close()


# ---------------------------------------------------------------------------
# Journal d'audit (administrateurs)
# ---------------------------------------------------------------------------
def _audit_csv(rows) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow([
        "id", "event_id", "date_utc", "user_id", "organization_id", "category", "action",
        "entity_type", "entity_id", "status", "description", "failure_reason",
        "old_values", "new_values", "ip_address",
    ])
    for row in rows:
        writer.writerow([
            row[0], row[1], str(row[11]), row[2] or "", row[3] or "", row[5], row[4],
            row[6] or "", row[7] or "", row[16], row[8] or "", row[17] or "",
            row[9] or "", row[10] or "", row[12] or "",
        ])
    return buffer.getvalue()


def page_audit() -> None:
    if not is_admin():
        st.warning("Accès réservé aux administrateurs.")
        return
    page_header(
        "Journal d'audit",
        "Traçabilité horodatée (UTC) des actions sensibles : authentification, organisations, "
        "projets, tâches, documents, administration. Le journal est en lecture seule et "
        "protégé par une chaîne d'intégrité SHA-256.",
    )
    db = get_session()
    try:
        if not st.session_state.get("audit_view_logged"):
            audit_event(
                db, "AUDIT_VIEWED", "ADMINISTRATION", entity_type="audit_log",
                description="Consultation du journal d'audit par un administrateur.",
            )
            db.commit()
            st.session_state.audit_view_logged = True
        users = db.execute(
            text("SELECT id_utilisateur, prenom, nom, email FROM utilisateur ORDER BY nom, prenom")
        ).fetchall()
        orgs = db.execute(
            text("SELECT id_organisation, nom FROM organisation ORDER BY nom")
        ).fetchall()
        actions_db = [
            r[0] for r in db.execute(text("SELECT DISTINCT action FROM audit_log ORDER BY action")).fetchall()
        ]
    except Exception as ex:
        db.rollback()
        show_error("Lecture du journal d'audit impossible.", ex)
        st.stop()
    finally:
        db.close()

    user_options = [("TOUS", "Tous les utilisateurs")] + [
        (int(u[0]), f"{u[1]} {u[2]} — {u[3]}") for u in users
    ]
    org_options = [("TOUS", "Toutes les organisations")] + [
        (int(o[0]), o[1]) for o in orgs
    ]
    action_options = ["TOUS"] + sorted(set(actions_db) | set(svc.AUDIT_ACTIONS))

    c1, c2, c3, c4 = st.columns(4)
    user_sel = c1.selectbox("Utilisateur", user_options, format_func=lambda x: x[1], key="audit_user")
    org_sel = c2.selectbox("Organisation", org_options, format_func=lambda x: x[1], key="audit_org")
    cat_sel = c3.selectbox("Catégorie", ["TOUS"] + list(svc.AUDIT_CATEGORIES), key="audit_cat")
    status_sel = c4.selectbox("Statut", ["TOUS"] + list(svc.AUDIT_STATUSES), key="audit_status")
    c5, c6, c7, c8 = st.columns([1.4, 1, 1, 2])
    action_sel = c5.selectbox("Action", action_options, key="audit_action")
    date_from = c6.date_input("Du (UTC)", value=date.today() - timedelta(days=30), key="audit_from")
    date_to = c7.date_input("Au (UTC)", value=date.today(), key="audit_to")
    keyword = c8.text_input("Recherche", key="audit_keyword").strip()

    filters = {
        "user_id": int(user_sel[0]) if user_sel[0] != "TOUS" else None,
        "organization_id": int(org_sel[0]) if org_sel[0] != "TOUS" else None,
        "category": None if cat_sel == "TOUS" else cat_sel,
        "action": None if action_sel == "TOUS" else action_sel,
        "status": None if status_sel == "TOUS" else status_sel,
        "date_from": datetime.combine(date_from, datetime.min.time()) if date_from else None,
        "date_to": datetime.combine(date_to, datetime.max.time()) if date_to else None,
        "keyword": keyword or None,
    }
    if date_from and date_to and date_from > date_to:
        st.error("La date de début doit précéder la date de fin.")
        return

    db = get_session()
    try:
        total = svc.count_audit_logs(db, **filters)
        a1, a2, a3 = st.columns(3)
        a1.metric("Événements filtrés", total)
        failed = svc.count_audit_logs(db, **{**filters, "status": "FAILURE"})
        denied = svc.count_audit_logs(db, **{**filters, "status": "DENIED"})
        a2.metric("Échecs", failed)
        a3.metric("Refus / accès bloqués", denied)
        page_size = st.selectbox("Lignes par page", [25, 50, 100, 200], index=1, key="audit_page_size")
        max_page = max(1, (int(total) + int(page_size) - 1) // int(page_size))
        current_page = int(st.session_state.get("audit_page", 1) or 1)
        st.session_state.audit_page = min(max(1, current_page), max_page)
        page_num = st.number_input(
            "Page", min_value=1, max_value=max_page, step=1, key="audit_page"
        )
        offset = (int(page_num) - 1) * int(page_size)
        rows = svc.list_audit_logs(db, **filters, limit=int(page_size), offset=offset)
        export_rows = svc.list_audit_logs(db, **filters, limit=5000, offset=0)
    except Exception as ex:
        show_error("Lecture des événements impossible.", ex)
        st.stop()
    finally:
        db.close()

    users_map = {int(u[0]): f"{u[1]} {u[2]} ({u[3]})" for u in users}
    orgs_map = {int(o[0]): o[1] for o in orgs}
    if rows:
        st.dataframe(
            [
                {
                    "ID": r[0],
                    "Date (UTC)": str(r[11]),
                    "Utilisateur": users_map.get(int(r[2]), "Système / anonyme") if r[2] else "Système / anonyme",
                    "Organisation": orgs_map.get(int(r[3]), "") if r[3] else "",
                    "Catégorie": r[5],
                    "Action": r[4],
                    "Entité": f"{r[6] or ''} #{r[7]}" if r[7] else (r[6] or ""),
                    "Description": r[8] or "",
                    "Statut": r[16],
                    "Motif d'échec": r[17] or "",
                    "IP": r[12] or "",
                }
                for r in rows
            ],
            width="stretch",
            hide_index=True,
            column_config={
                "ID": st.column_config.NumberColumn("ID", width="small"),
                "Description": st.column_config.TextColumn("Description", width="large"),
            },
        )
    else:
        empty_state("Aucun événement d'audit pour ces filtres.", "Élargissez la période ou retirez des filtres.")

    st.divider()
    col_exp, col_ver = st.columns(2)
    csv_data = _audit_csv(export_rows)
    if col_exp.download_button(
        "Exporter en CSV (5 000 événements max.)",
        data=csv_data,
        file_name="audit_log_export.csv",
        mime="text/csv",
        key="audit_export_csv",
    ):
        db = get_session()
        try:
            audit_event(
                db, "AUDIT_EXPORTED", "ADMINISTRATION", entity_type="audit_log",
                description=f"Export CSV de {len(export_rows)} événement(s) du journal d'audit.",
                new_values={"filtres": {k: str(v) for k, v in filters.items() if v is not None},
                            "nb_evenements": len(export_rows)},
            )
            db.commit()
        except Exception:
            db.rollback()
            logger.exception("Audit de l'export impossible.")
        finally:
            db.close()
    if col_ver.button("Vérifier l'intégrité de la chaîne", key="audit_verify_btn"):
        db = get_session()
        try:
            verification = svc.verify_audit_chain(db, limit=5000)
        except Exception as ex:
            show_error("Vérification impossible.", ex)
            verification = None
        finally:
            db.close()
        if verification:
            if verification["ok"]:
                st.success(verification["message"])
            else:
                st.error(verification["message"])

    if st.session_state.get("audit_export_csv"):
        st.caption(
            "Export journalisé. Les données d'audit peuvent contenir des informations sensibles : "
            "diffusez-les uniquement aux personnes autorisées."
        )


# ---------------------------------------------------------------------------
# Navigation
# ---------------------------------------------------------------------------
def page_recherche() -> None:
    page_header("Recherche globale", "Recherchez projets, tâches, documents et membres dans votre périmètre autorisé.")
    q = st.text_input("Mot-clé", placeholder="Titre, nom, email...", key="global_search")
    if not q or len(q.strip()) < 2:
        st.info("Saisissez au moins 2 caractères.")
        return
    like = f"%{q.strip().lower()}%"
    db = get_session()
    try:
        pids = visible_project_ids(db)
        tids = visible_task_ids(db)
        org_ids = svc.user_org_ids(db, current_uid()) if not is_admin() else [int(r[0]) for r in db.execute(text("SELECT id_organisation FROM organisation")).fetchall()]
        projects = db.execute(text("SELECT id_projet, titre, statut, priorite FROM projet WHERE id_projet IN " + svc.sql_id_list(pids) + " AND LOWER(titre) LIKE :q ORDER BY id_projet DESC LIMIT 20"), {"q": like}).fetchall() if pids else []
        tasks = db.execute(text("SELECT t.id_tache, t.titre, t.statut, p.titre FROM tache t JOIN projet p ON p.id_projet=t.id_projet WHERE t.id_tache IN " + svc.sql_id_list(tids) + " AND LOWER(t.titre) LIKE :q ORDER BY t.id_tache DESC LIMIT 20"), {"q": like}).fetchall() if tids else []
        docs = db.execute(text(
            "SELECT d.id_document, d.nom_original, d.date_depot FROM document d "
            "WHERE (d.id_projet IN " + svc.sql_id_list(pids) + " OR d.id_tache IN " + svc.sql_id_list(tids) + ") "
            "AND LOWER(d.nom_original) LIKE :q ORDER BY d.id_document DESC LIMIT 20"
        ), {"q": like}).fetchall() if (pids or tids) else []
        users = []
        if org_ids:
            users = db.execute(text(
                "SELECT DISTINCT u.id_utilisateur, u.prenom, u.nom, u.email, u.role FROM utilisateur u "
                "JOIN equipe_membre em ON em.id_utilisateur=u.id_utilisateur JOIN equipe e ON e.id_equipe=em.id_equipe "
                "WHERE e.id_organisation IN " + svc.sql_id_list(org_ids) + " AND (LOWER(u.nom) LIKE :q OR LOWER(u.prenom) LIKE :q OR LOWER(u.email) LIKE :q) LIMIT 20"
            ), {"q": like}).fetchall()
    except Exception as ex:
        show_error("Recherche impossible.", ex); return
    finally:
        db.close()
    c1,c2 = st.columns(2)
    with c1:
        st.markdown('<div class="card"><div class="card-title">Projets</div>', unsafe_allow_html=True)
        if projects:
            st.dataframe([{"ID":r[0],"Titre":r[1],"Statut":r[2],"Priorité":r[3]} for r in projects], width="stretch", hide_index=True)
        else: st.caption("Aucun projet correspondant.")
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="card"><div class="card-title">Documents</div>', unsafe_allow_html=True)
        if docs:
            st.dataframe([{"ID":r[0],"Nom":r[1],"Date":str(r[2])} for r in docs], width="stretch", hide_index=True)
        else: st.caption("Aucun document correspondant.")
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><div class="card-title">Tâches</div>', unsafe_allow_html=True)
        if tasks:
            st.dataframe([{"ID":r[0],"Titre":r[1],"Statut":r[2],"Projet":r[3]} for r in tasks], width="stretch", hide_index=True)
        else: st.caption("Aucune tâche correspondante.")
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="card"><div class="card-title">Membres</div>', unsafe_allow_html=True)
        if users:
            st.dataframe([{"ID":r[0],"Nom":f"{r[1]} {r[2]}","Email":r[3],"Rôle":r[4]} for r in users], width="stretch", hide_index=True)
        else: st.caption("Aucun membre correspondant.")
        st.markdown('</div>', unsafe_allow_html=True)


def page_rapports() -> None:
    page_header("Rapports & analytique", "Indicateurs calculés sur les données réelles de votre périmètre.")
    db = get_session()
    try:
        pids = visible_project_ids(db)
        tids = visible_task_ids(db)
        if not pids and not tids:
            st.info("Aucune donnée disponible dans votre périmètre."); return
        rows_proj = db.execute(text("SELECT statut, priorite, COUNT(*) FROM projet WHERE id_projet IN " + svc.sql_id_list(pids) + " GROUP BY statut, priorite")).fetchall() if pids else []
        rows_task = db.execute(text("SELECT statut, COUNT(*) FROM tache WHERE id_tache IN " + svc.sql_id_list(tids) + " GROUP BY statut")).fetchall() if tids else []
        rows_overdue = db.execute(text("SELECT id_tache,titre,date_fin_prevue,statut FROM tache WHERE id_tache IN " + svc.sql_id_list(tids) + " AND statut!='TERMINE' AND date_fin_prevue < CURRENT_DATE ORDER BY date_fin_prevue LIMIT 50")).fetchall() if tids else []
        rows_team = db.execute(text(
            "SELECT e.nom_equipe, COUNT(DISTINCT p.id_projet) projets, COUNT(DISTINCT t.id_tache) taches "
            "FROM equipe e LEFT JOIN projet p ON p.id_equipe=e.id_equipe AND p.id_projet IN " + svc.sql_id_list(pids) +
            " LEFT JOIN tache t ON t.id_projet=p.id_projet " + ("AND t.id_tache IN " + svc.sql_id_list(tids) if tids else "AND 1=0") +
            " WHERE e.id_organisation IN " + svc.sql_id_list(svc.user_org_ids(db, current_uid()) or [-1]) +
            " GROUP BY e.id_equipe,e.nom_equipe ORDER BY projets DESC LIMIT 20"
        )).fetchall() if pids else []
    except Exception as ex:
        show_error("Lecture des rapports impossible.", ex); return
    finally:
        db.close()
    c1,c2,c3 = st.columns(3)
    c1.metric("Projets (périmètre)", len(pids))
    c2.metric("Tâches (périmètre)", len(tids))
    c3.metric("Tâches en retard", len(rows_overdue))
    a,b = st.columns(2)
    with a:
        st.markdown('<div class="card"><div class="card-title">Tâches par statut</div>', unsafe_allow_html=True)
        if rows_task:
            df=pd.DataFrame([{"Statut":r[0],"Nombre":int(r[1])} for r in rows_task])
            fig=px.bar(df,x="Statut",y="Nombre",color="Statut",color_discrete_sequence=["#0A2540","#00B4D8","#22C55E","#F59E0B","#EF4444"])
            fig.update_layout(margin=dict(t=10,b=10,l=10,r=10),height=300,showlegend=False)
            st.plotly_chart(fig, width='stretch')
        else: st.info("Aucune donnée.")
        st.markdown('</div>', unsafe_allow_html=True)
    with b:
        st.markdown('<div class="card"><div class="card-title">Projets par statut/priorité</div>', unsafe_allow_html=True)
        if rows_proj:
            df=pd.DataFrame([{"Statut":r[0],"Priorité":r[1],"Nombre":int(r[2])} for r in rows_proj])
            fig=px.bar(df,x="Statut",y="Nombre",color="Priorité",barmode="group",color_discrete_sequence=["#EF4444","#F59E0B","#22C55E"])
            fig.update_layout(margin=dict(t=10,b=10,l=10,r=10),height=300)
            st.plotly_chart(fig, width='stretch')
        else: st.info("Aucune donnée.")
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="card"><div class="card-title">Charge par équipe</div>', unsafe_allow_html=True)
    if rows_team:
        df=pd.DataFrame([{"Équipe":r[0],"Projets":int(r[1] or 0),"Tâches":int(r[2] or 0)} for r in rows_team])
        st.dataframe(df, width='stretch', hide_index=True)
    else: st.info("Aucune donnée.")
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="card"><div class="card-title">Tâches en retard (top 50)</div>', unsafe_allow_html=True)
    if rows_overdue:
        st.dataframe([{"ID":r[0],"Titre":r[1],"Échéance":str(r[2]),"Statut":r[3]} for r in rows_overdue], width='stretch', hide_index=True)
    else:
        st.info("Aucune tâche en retard dans votre périmètre.")
    st.markdown('</div>', unsafe_allow_html=True)


PAGES = {
    "Tableau de bord": page_dashboard,
    "Mon espace": page_mon_espace,
    "Projets": page_projets,
    "Tâches": page_taches,
    "Équipes": page_equipes,
    "Documents": page_documents,
    "Activités / Journal": page_activites,
    "Notifications": page_notifications,
    "Recherche": page_recherche,
    "Rapports": page_rapports,
    "Organisations": page_organisations,
    "Utilisateurs (admin)": page_admin_utilisateurs,
    "Journal d'audit": page_audit,
    "Changer mot de passe": page_mot_de_passe,
}


def render_sidebar() -> str:
    with st.sidebar:
        st.markdown(
            """<div class="brand"><div class="brand-mark"><div class="brand-logo">FB</div>
            <div><div class="brand-name">FASO-BARA</div><div class="brand-sub">Organisez. Collaborez. Avancez.</div></div></div></div>""",
            unsafe_allow_html=True)
        st.markdown(
            f"""<div class="user-pill"><div class="name">{html.escape(str(st.session_state.user_prenom))} {html.escape(str(st.session_state.user_nom))}</div>
            <div class="email">{html.escape(str(st.session_state.user_email))}</div></div>""", unsafe_allow_html=True)
        st.markdown(badge_html(st.session_state.user_role), unsafe_allow_html=True)
        db = get_session()
        try:
            org_ids = svc.user_org_ids(db, current_uid())
            if org_ids:
                orgs = db.execute(text("SELECT nom FROM organisation WHERE id_organisation IN " + svc.sql_id_list(org_ids) + " ORDER BY nom")).fetchall()
                orgs_label = ", ".join(o[0] for o in orgs)
            else:
                orgs_label = "Toutes (accès admin)" if is_admin() else "Aucune organisation"
            notifications = db.execute(text("SELECT COUNT(*) FROM notification WHERE id_utilisateur=:uid AND statut_lecture='NON_LU'"), {"uid": current_uid()}).scalar() or 0
        except Exception:
            orgs_label = "-"
            notifications = 0
        finally:
            db.close()
        st.caption(f"Espace : {orgs_label}")
        menu = ["Tableau de bord", "Mon espace", "Projets", "Tâches", "Équipes", "Documents", "Activités / Journal", "Notifications", "Recherche", "Rapports"]
        if is_admin():
            menu += ["Organisations", "Utilisateurs (admin)", "Journal d'audit"]
        menu += ["Changer mot de passe"]
        labels = {n: (f"{n} ({int(notifications)})" if n == "Notifications" and int(notifications) > 0 else n) for n in menu}
        page = st.radio("Navigation", menu, key="menu", format_func=lambda x: labels.get(x, x))
        st.markdown("<hr>", unsafe_allow_html=True)
        st.caption(f"Version : {APP_BUILD_VERSION}")
        if st.button("Déconnexion", width='stretch'):
            logout()
    return page


def main() -> None:
    init_session_state()
    inject_css()
    try:
        ensure_audit_schema(get_database_url())
    except Exception:
        logger.exception("Initialisation du schéma d'audit impossible.")
    if st.session_state.user_id is None:
        login_view()
        return
    login_time = float(st.session_state.get("login_time", 0) or 0)
    if login_time and (time.time() - login_time) > 8 * 60 * 60:
        db = get_session()
        try:
            audit_event(
                db, "SESSION_EXPIRED", "AUTH", entity_type="utilisateur",
                entity_id=int(st.session_state.user_id),
                description="Expiration de session après 8 heures.",
            )
            db.commit()
        except Exception:
            db.rollback()
            logger.exception("Audit d'expiration de session impossible.")
        finally:
            db.close()
        logout()
    page = render_sidebar()
    handler = PAGES.get(page)
    if handler:
        handler()


if __name__ == "__main__":
    main()
