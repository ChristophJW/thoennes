import uuid

from django.conf import settings
from django.db import models


def dokument_pfad(instance: "Dokument", filename: str) -> str:
    # Random key: file names from users never become object keys.
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "bin"
    return f"dokumente/{instance.uuid.hex[:2]}/{instance.uuid.hex}.{ext}"


class Dokument(models.Model):
    class Typ(models.TextChoices):
        MIETVERTRAG = "mietvertrag", "Mietvertrag"
        PROTOKOLL = "protokoll", "Protokoll"
        RECHNUNG = "rechnung", "Rechnung"
        KUENDIGUNG = "kuendigung", "Kündigung"
        SCHREIBEN = "schreiben", "Schreiben"
        FOTO = "foto", "Foto"
        SONSTIGES = "sonstiges", "Sonstiges"

    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    datei = models.FileField(upload_to=dokument_pfad, max_length=255)
    dateiname = models.CharField(max_length=255)
    content_type = models.CharField(max_length=100)
    groesse = models.PositiveBigIntegerField("Größe (Bytes)")
    sha256 = models.CharField("SHA-256", max_length=64, db_index=True)
    typ = models.CharField(max_length=20, choices=Typ.choices, default=Typ.SONSTIGES)
    vertrag = models.ForeignKey(
        "bestand.Mietvertrag", on_delete=models.SET_NULL, null=True, blank=True, related_name="dokumente"
    )
    objekt = models.ForeignKey(
        "bestand.Objekt", on_delete=models.SET_NULL, null=True, blank=True, related_name="dokumente"
    )
    hochgeladen_von = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    hochgeladen_am = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Dokument"
        verbose_name_plural = "Dokumente"
        ordering = ["-hochgeladen_am"]

    def __str__(self) -> str:
        return self.dateiname
