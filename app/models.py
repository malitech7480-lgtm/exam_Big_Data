from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager

# SQLite ne gère l'auto-incrément que pour INTEGER PRIMARY KEY ; MySQL utilise BIGINT.
BigInt = db.BigInteger().with_variant(db.Integer, "sqlite")


class Organisation(db.Model):
    __tablename__ = "organisation"
    id_organisation = db.Column(BigInt, primary_key=True, autoincrement=True)
    nom = db.Column(db.String(150), nullable=False)
    type_organisation = db.Column(db.String(30), nullable=False)
    description = db.Column(db.Text)
    email = db.Column(db.String(150))
    telephone = db.Column(db.String(30))
    equipes = db.relationship("Equipe", backref="organisation", lazy=True)


class Utilisateur(UserMixin, db.Model):
    __tablename__ = "utilisateur"
    id_utilisateur = db.Column(BigInt, primary_key=True, autoincrement=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    telephone = db.Column(db.String(30))
    mot_de_passe_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="MEMBRE")
    date_inscription = db.Column(db.DateTime, default=datetime.utcnow)
    actif = db.Column(db.Boolean, default=True)

    def get_id(self):
        return str(self.id_utilisateur)

    def set_password(self, password: str):
        self.mot_de_passe_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.mot_de_passe_hash, password)


@login_manager.user_loader
def load_user(user_id):
    return Utilisateur.query.get(int(user_id))


class Equipe(db.Model):
    __tablename__ = "equipe"
    id_equipe = db.Column(BigInt, primary_key=True, autoincrement=True)
    nom_equipe = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    id_organisation = db.Column(BigInt, db.ForeignKey("organisation.id_organisation"), nullable=False)
    projets = db.relationship("Projet", backref="equipe", lazy=True)


class Projet(db.Model):
    __tablename__ = "projet"
    id_projet = db.Column(BigInt, primary_key=True, autoincrement=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    budget_alloue = db.Column(db.Numeric(14, 2), default=0)
    date_debut = db.Column(db.Date, nullable=False)
    date_fin_prevue = db.Column(db.Date, nullable=False)
    statut = db.Column(db.String(30), nullable=False, default="EN_PLANIFICATION")
    priorite = db.Column(db.String(20), nullable=False, default="MOYENNE")
    id_equipe = db.Column(BigInt, db.ForeignKey("equipe.id_equipe"), nullable=False)
    taches = db.relationship("Tache", backref="projet", lazy=True, cascade="all, delete-orphan")


class Tache(db.Model):
    __tablename__ = "tache"
    id_tache = db.Column(BigInt, primary_key=True, autoincrement=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    date_debut_prevue = db.Column(db.Date, nullable=False)
    date_fin_prevue = db.Column(db.Date, nullable=False)
    avancement = db.Column(db.Numeric(5, 2), default=0)
    statut = db.Column(db.String(20), nullable=False, default="A_FAIRE")
    priorite = db.Column(db.String(20), nullable=False, default="MOYENNE")
    id_projet = db.Column(BigInt, db.ForeignKey("projet.id_projet"), nullable=False)


class Activite(db.Model):
    __tablename__ = "activite"
    id_activite = db.Column(BigInt, primary_key=True, autoincrement=True)
    id_tache = db.Column(BigInt, db.ForeignKey("tache.id_tache"), nullable=False)
    id_utilisateur = db.Column(BigInt, db.ForeignKey("utilisateur.id_utilisateur"), nullable=False)
    type_activite = db.Column(db.String(40), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date_heure = db.Column(db.DateTime, default=datetime.utcnow)


class Notification(db.Model):
    __tablename__ = "notification"
    id_notification = db.Column(BigInt, primary_key=True, autoincrement=True)
    id_utilisateur = db.Column(BigInt, db.ForeignKey("utilisateur.id_utilisateur"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type_notification = db.Column(db.String(40), nullable=False)
    statut_lecture = db.Column(db.String(15), default="NON_LU")
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)


class EquipeMembre(db.Model):
    __tablename__ = "equipe_membre"
    id_equipe = db.Column(
        BigInt, db.ForeignKey("equipe.id_equipe", ondelete="CASCADE"), primary_key=True
    )
    id_utilisateur = db.Column(
        BigInt, db.ForeignKey("utilisateur.id_utilisateur", ondelete="CASCADE"), primary_key=True
    )
    date_adhesion = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class ProjetUtilisateur(db.Model):
    __tablename__ = "projet_utilisateur"
    id_projet = db.Column(
        BigInt, db.ForeignKey("projet.id_projet", ondelete="CASCADE"), primary_key=True
    )
    id_utilisateur = db.Column(
        BigInt, db.ForeignKey("utilisateur.id_utilisateur"), primary_key=True
    )
    role_projet = db.Column(db.String(30), nullable=False, default="MEMBRE")
    date_association = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class TacheAssignee(db.Model):
    __tablename__ = "tache_assignee"
    id_tache = db.Column(
        BigInt, db.ForeignKey("tache.id_tache", ondelete="CASCADE"), primary_key=True
    )
    id_utilisateur = db.Column(
        BigInt, db.ForeignKey("utilisateur.id_utilisateur"), primary_key=True
    )
    date_affectation = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class Document(db.Model):
    __tablename__ = "document"
    id_document = db.Column(BigInt, primary_key=True, autoincrement=True)
    nom_fichier = db.Column(db.String(255), nullable=False)
    type_mime = db.Column(db.String(150), nullable=False)
    taille_octets = db.Column(BigInt, nullable=False)
    chemin_stockage = db.Column(db.Text, nullable=False)
    date_upload = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    id_utilisateur = db.Column(BigInt, db.ForeignKey("utilisateur.id_utilisateur"), nullable=False)
    id_projet = db.Column(BigInt, db.ForeignKey("projet.id_projet", ondelete="CASCADE"))
    id_tache = db.Column(BigInt, db.ForeignKey("tache.id_tache", ondelete="CASCADE"))


class DocumentBlob(db.Model):
    __tablename__ = "document_blob"
    id_document = db.Column(
        BigInt, db.ForeignKey("document.id_document", ondelete="CASCADE"), primary_key=True
    )
    contenu = db.Column(db.LargeBinary, nullable=False)
    sha256 = db.Column(db.String(64), nullable=False)
