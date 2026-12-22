"""Sipariş fişi: siparişin içeriğini ve hesabını yazdırılacak satırlara çevirir.

Fiş, siparişteki öğenin tek ürün mü kombo menü mü olduğunu sormaz; her öğe
kendi satırlarını verir (Composite). Kombolar fişte içindekilerle görünür.
"""

from __future__ import annotations

from restoran.indirim import FiyatHesaplayici
from restoran.siparis import Siparis

GENISLIK = 56
CIZGI = "-" * GENISLIK


def _tutar_satiri(baslik: str, tutar: float) -> str:
    return f"{baslik:<{GENISLIK - 13}}{tutar:>10.2f} TL"


def fis_satirlari(siparis: Siparis, hesaplayici: FiyatHesaplayici) -> list[str]:
    satirlar = [CIZGI, f"Sipariş #{siparis.no} | {siparis.tur_adi} | {siparis.musteri}"]
    if siparis.kurye_gerekir:
        satirlar.append(f"Adres: {siparis.adres}")
    satirlar.append(CIZGI)

    if not siparis.urunler:
        satirlar.append("(ürün yok)")
    for oge in siparis.urunler:
        satirlar.extend(oge.satirlar())
    satirlar.append(CIZGI)

    satirlar.append(_tutar_satiri("Ara toplam", siparis.ara_toplam()))
    indirim = hesaplayici.indirim_tutari(siparis)
    if indirim:
        satirlar.append(_tutar_satiri(hesaplayici.strateji.ad, -indirim))
    if siparis.teslimat_ucreti:
        satirlar.append(_tutar_satiri("Teslimat ücreti", siparis.teslimat_ucreti))
    if siparis.odenen_tutar is None:
        satirlar.append(_tutar_satiri("Ödenecek", hesaplayici.hesapla(siparis)))
    else:
        satirlar.append(_tutar_satiri("Ödendi", siparis.odenen_tutar))
    satirlar.append(CIZGI)
    return satirlar
