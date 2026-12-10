from datetime import date
from decimal import Decimal

from django.db.models import Count, OuterRef, Q, Subquery
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from ninja import Field, Router, Schema
from ninja.pagination import paginate

from .models import Einheit, Mietvertrag, Objekt

router = Router(tags=["Bestand"])


class ObjektOut(Schema):
    id: int
    name: str
    strasse: str
    plz: str
    ort: str
    typ: str
    eigentuemer: str | None = Field(None, alias="eigentuemer.name")
    einheiten_anzahl: int
    leerstand: int


class VertragListOut(Schema):
    id: int
    aktenzeichen: str
    status: Mietvertrag.Status
    mietart: Mietvertrag.Mietart
    mieter: str = Field(alias="mieter.name")
    objekt: str = Field(alias="einheit.objekt.name")
    einheit: str = Field(alias="einheit.bezeichnung")
    einheit_art: str = Field(alias="einheit.art")
    mietbeginn: date
    mietende: date | None
    kaltmiete: Decimal
    kaution_soll: Decimal
    kaution_ist: Decimal
    kaution_offen: Decimal


class VertragDetailOut(VertragListOut):
    nk_vorauszahlung: Decimal
    warmmiete: Decimal
    geaendert_am: str

    @staticmethod
    def resolve_geaendert_am(obj: Mietvertrag) -> str:
        return obj.geaendert_am.isoformat()


BELEGT = [Mietvertrag.Status.AKTIV, Mietvertrag.Status.AUSLAUFEND, Mietvertrag.Status.GEKUENDIGT]


@router.get("/objekte", response=list[ObjektOut])
def list_objekte(request):
    # A unit is vacant when none of its contracts is running; exclude() across the
    # multi-valued relation gives exactly that, a filter()/join would not.
    leer = (
        Einheit.objects.filter(objekt=OuterRef("pk"))
        .exclude(vertraege__status__in=BELEGT)
        .values("objekt")
        .annotate(c=Count("pk"))
        .values("c")
    )
    return Objekt.objects.select_related("eigentuemer").annotate(
        einheiten_anzahl=Count("einheiten"),
        leerstand=Coalesce(Subquery(leer), 0),
    )


@router.get("/vertraege", response=list[VertragListOut])
@paginate
def list_vertraege(request, status: Mietvertrag.Status | None = None, q: str | None = None):
    qs = Mietvertrag.objects.select_related("mieter", "einheit__objekt")
    if status:
        qs = qs.filter(status=status)
    else:
        qs = qs.exclude(status=Mietvertrag.Status.BEENDET)
    if q:
        qs = qs.filter(
            Q(mieter__name__icontains=q)
            | Q(einheit__objekt__name__icontains=q)
            | Q(einheit__bezeichnung__icontains=q)
            | Q(aktenzeichen__icontains=q)
        )
    return qs


@router.get("/vertraege/{vertrag_id}", response=VertragDetailOut)
def get_vertrag(request, vertrag_id: int):
    return get_object_or_404(
        Mietvertrag.objects.select_related("mieter", "einheit__objekt"), id=vertrag_id
    )
