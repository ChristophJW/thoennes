from django.db import models


class Eigentuemer(models.Model):
    name = models.CharField(max_length=200)

    class Meta:
        verbose_name = "Eigentümer"
        verbose_name_plural = "Eigentümer"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Objekt(models.Model):
    class Typ(models.TextChoices):
        WOHNEN = "wohnen", "Wohnen"
        GEWERBE = "gewerbe", "Gewerbe"
        GEMISCHT = "gemischt", "Gemischt"

    name = models.CharField("Bezeichnung", max_length=200, help_text="z. B. Hochstraße 12")
    strasse = models.CharField(max_length=200)
    plz = models.CharField("PLZ", max_length=10)
    ort = models.CharField(max_length=100)
    typ = models.CharField(max_length=20, choices=Typ.choices, default=Typ.WOHNEN)
    eigentuemer = models.ForeignKey(
        Eigentuemer, on_delete=models.PROTECT, related_name="objekte", null=True, blank=True
    )
    erstellt_am = models.DateTimeField(auto_now_add=True)
    geaendert_am = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Objekt"
        verbose_name_plural = "Objekte"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Einheit(models.Model):
    class Art(models.TextChoices):
        WOHNUNG = "wohnung", "Wohnung"
        GEWERBE = "gewerbe", "Gewerbe"
        GARAGE = "garage", "Garage"
        STELLPLATZ = "stellplatz", "Stellplatz"

    objekt = models.ForeignKey(Objekt, on_delete=models.CASCADE, related_name="einheiten")
    bezeichnung = models.CharField(max_length=50, help_text="z. B. WE 03, Gewerbe 01")
    art = models.CharField(max_length=20, choices=Art.choices, default=Art.WOHNUNG)
    flaeche_qm = models.DecimalField("Fläche (m²)", max_digits=8, decimal_places=2, null=True, blank=True)

    class Meta:
        verbose_name = "Einheit"
        verbose_name_plural = "Einheiten"
        ordering = ["objekt__name", "bezeichnung"]
        constraints = [
            models.UniqueConstraint(fields=["objekt", "bezeichnung"], name="einheit_unique_per_objekt")
        ]

    def __str__(self) -> str:
        return f"{self.objekt} · {self.bezeichnung}"


class Mieter(models.Model):
    name = models.CharField(max_length=200, help_text="Person, Familie oder Firma")
    email = models.EmailField(blank=True)
    telefon = models.CharField(max_length=50, blank=True)

    class Meta:
        verbose_name = "Mieter"
        verbose_name_plural = "Mieter"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Mietvertrag(models.Model):
    class Status(models.TextChoices):
        AKTIV = "aktiv", "Aktiv"
        AUSLAUFEND = "auslaufend", "Auslaufend"
        GEKUENDIGT = "gekuendigt", "Gekündigt"
        BEENDET = "beendet", "Beendet"

    class Mietart(models.TextChoices):
        FESTMIETE = "festmiete", "Festmiete"
        INDEXMIETE = "indexmiete", "Indexmiete"
        STAFFELMIETE = "staffelmiete", "Staffelmiete"

    aktenzeichen = models.CharField(max_length=30, unique=True, help_text="z. B. MV-2021-0042")
    einheit = models.ForeignKey(Einheit, on_delete=models.PROTECT, related_name="vertraege")
    mieter = models.ForeignKey(Mieter, on_delete=models.PROTECT, related_name="vertraege")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AKTIV)
    mietart = models.CharField(max_length=20, choices=Mietart.choices, default=Mietart.FESTMIETE)
    mietbeginn = models.DateField()
    mietende = models.DateField(null=True, blank=True)
    kaltmiete = models.DecimalField(max_digits=10, decimal_places=2)
    nk_vorauszahlung = models.DecimalField("NK-Vorauszahlung", max_digits=10, decimal_places=2, default=0)
    kaution_soll = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    kaution_ist = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    erstellt_am = models.DateTimeField(auto_now_add=True)
    geaendert_am = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Mietvertrag"
        verbose_name_plural = "Mietverträge"
        ordering = ["-mietbeginn"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(mietende__isnull=True) | models.Q(mietende__gte=models.F("mietbeginn")),
                name="mietende_nach_mietbeginn",
                violation_error_message="Mietbeginn liegt nach Mietende.",
            )
        ]

    def __str__(self) -> str:
        return f"{self.aktenzeichen} · {self.mieter}"

    @property
    def warmmiete(self):
        return self.kaltmiete + self.nk_vorauszahlung

    @property
    def kaution_offen(self):
        return max(self.kaution_soll - self.kaution_ist, 0)
