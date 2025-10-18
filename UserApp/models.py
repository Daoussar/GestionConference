# UserApp/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
import uuid

# -------- Utilitaires --------

def generate_userid():
    """
    Génère un identifiant de type USERXXXX
    (XXXX = 4 caractères hex/majuscule tirés d'un uuid).
    """
    return "USER" + uuid.uuid4().hex[:4].upper()

def verify_email(email: str):
    """
    Vérifie que le domaine de l'email (après le @) est autorisé.
    NB: EmailField vérifie déjà la présence de '@' et la forme générale.
    Ici, on ne vérifie que le domaine.
    """
    domaines_autorises = ["esprit.tn", "sesame.com", "tek.tn", "central.com"]
    domaine = email.split("@")[1]  # partie après '@' (ex: esprit.tn)
    if domaine not in domaines_autorises:
        raise ValidationError("L'email doit appartenir à un domaine universitaire autorisé.")

# Noms/prénoms: lettres + espace + tiret (simple, comme vu en classe)
name_validator = RegexValidator(
    regex=r'^[A-Za-z\s-]+$',
    message="Seules les lettres, espaces et tirets sont autorisés."
)

# -------- Modèles --------

class User(AbstractUser):
    """
    Utilisateur étendu basé sur AbstractUser :
    - PK métier user_id = 'USER' + 4 chars (généré auto)
    - email unique avec domaine universitaire
    - first_name/last_name validés par regex simple
    - role (participant / commitee)
    - timestamps
    """
    user_id = models.CharField(
        max_length=8,
        primary_key=True,
        unique=True,
        editable=False
    )

    first_name = models.CharField(max_length=50, validators=[name_validator])
    last_name  = models.CharField(max_length=50, validators=[name_validator])

    email = models.EmailField(unique=True, validators=[verify_email])

    affiliation = models.CharField(max_length=50)
    nationality = models.CharField(max_length=50)

    ROLE = [
        ("participant", "Participant"),
        ("commitee",   "Organizing commitee member"),  # libellé comme en classe
    ]
    # ⚠️ La valeur par défaut doit être la "valeur" (participant), pas le libellé.
    role = models.CharField(max_length=50, choices=ROLE, default="participant")

    created_at = models.DateTimeField(auto_now_add=True)  # date de création
    updated_at = models.DateTimeField(auto_now=True)      # dernière modif

    def save(self, *args, **kwargs):
        """
        Si user_id est vide, on génère USERXXXX,
        et on s'assure qu'il est unique.
        """
        if not self.user_id:
            new_id = generate_userid()
            while User.objects.filter(user_id=new_id).exists():
                new_id = generate_userid()
            self.user_id = new_id
        super().save(*args, **kwargs)


class OrganizingCommitee(models.Model):
    """
    Modèle pivot (User ↔ Conference) avec rôle dans le comité + date d'entrée.
    Placé ici (UserApp) comme vu en classe.
    """
    user = models.ForeignKey(
        "UserApp.User",
        on_delete=models.CASCADE,
        related_name="commitees"
    )
    conference = models.ForeignKey(
        "ConferenceApp.Conference",
        on_delete=models.CASCADE,
        related_name="commitees"
    )

    ROLES = [
        ("chair",   "Chair"),
        ("co-chair","Co-chair"),
        ("member",  "Member"),
    ]
    commitee_role = models.CharField(max_length=50, choices=ROLES)
    date_join     = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
