from decimal import Decimal, InvalidOperation
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .models import Gra


def index(request):
    return render(request, 'katalog/index.html')


def api_gry(request):
    dostepna_param = request.GET.get('dostepna')
    gry = Gra.objects.all().order_by('tytul')

    if dostepna_param == 'true':
        gry = gry.filter(dostepna=True)
    elif dostepna_param == 'false':
        gry = gry.filter(dostepna=False)

    data = []
    for g in gry:
        data.append({
            "id": g.id,
            "tytul": g.tytul,
            "gatunek": g.gatunek,
            "ocena": g.ocena,
            "cena": str(g.cena),
            "dostepna": g.dostepna,
            "wydawca": g.wydawca,
            "opis": g.opis,
        })
    return JsonResponse({"items": data})


@require_POST
def dodaj_gre(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "Niepoprawny format JSON."}, status=400)

    if not isinstance(data, dict):
        return JsonResponse({"ok": False, "error": "Dane muszą być obiektem JSON."}, status=400)

    tytul = str(data.get("tytul", "")).strip()
    gatunek = str(data.get("gatunek", "")).strip()
    wydawca = str(data.get("wydawca", "")).strip()
    opis = str(data.get("opis", "")).strip()
    ocena_raw = data.get("ocena", "")
    cena_raw = data.get("cena", "")

    dostepna_raw = data.get("dostepna", True)
    if isinstance(dostepna_raw, bool):
        dostepna = dostepna_raw
    else:
        dostepna = str(dostepna_raw).lower() in ("true", "1", "on", "yes")

    if not tytul:
        return JsonResponse({"ok": False, "error": "Pole 'Tytuł' jest wymagane."}, status=400)
    if len(tytul) > 100:
        return JsonResponse({"ok": False, "error": "Tytuł może mieć maksymalnie 100 znaków."}, status=400)

    if not gatunek:
        return JsonResponse({"ok": False, "error": "Pole 'Gatunek' jest wymagane."}, status=400)
    if len(gatunek) > 50:
        return JsonResponse({"ok": False, "error": "Gatunek może mieć maksymalnie 50 znaków."}, status=400)

    if len(wydawca) > 100:
        return JsonResponse({"ok": False, "error": "Wydawca może mieć maksymalnie 100 znaków."}, status=400)
    if len(opis) > 1000:
        return JsonResponse({"ok": False, "error": "Opis może mieć maksymalnie 1000 znaków."}, status=400)

    try:
        ocena = int(str(ocena_raw).strip())
        if ocena < 1 or ocena > 10:
            return JsonResponse({"ok": False, "error": "Ocena musi być liczbą całkowitą od 1 do 10."}, status=400)
    except (ValueError, TypeError):
        return JsonResponse({"ok": False, "error": "Niepoprawna wartość pola 'Ocena'."}, status=400)

    try:
        cena = Decimal(str(cena_raw).strip().replace(",", "."))
        if cena < 0:
            return JsonResponse({"ok": False, "error": "Cena nie może być ujemna."}, status=400)
        if cena >= Decimal("10000"):
            return JsonResponse({"ok": False, "error": "Cena przekracza maksymalny limit (9999.99)."}, status=400)
    except InvalidOperation:
        return JsonResponse({"ok": False, "error": "Niepoprawny format pola 'Cena'."}, status=400)

    try:
        gra = Gra.objects.create(
            tytul=tytul,
            gatunek=gatunek,
            ocena=ocena,
            cena=cena,
            dostepna=dostepna,
            wydawca=wydawca,
            opis=opis,
        )
    except Exception:
        return JsonResponse({"ok": False, "error": "Nie udało się zapisać gry w bazie danych."}, status=500)

    return JsonResponse({
        "ok": True,
        "item": {
            "id": gra.id,
            "tytul": gra.tytul,
            "gatunek": gra.gatunek,
            "ocena": gra.ocena,
            "cena": str(gra.cena),
            "dostepna": gra.dostepna,
            "wydawca": gra.wydawca,
            "opis": gra.opis,
        }
    }, status=201)