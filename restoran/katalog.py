"""Restoranın menüsü: kategorilere ayrılmış ürünler, kombo menüler ve fiyatları (TL)."""

from __future__ import annotations

from restoran.hatalar import RestoranHatasi
from restoran.menu_ogeleri import KomboMenu, MenuOgesi, Urun

KATALOG: dict[str, list[Urun]] = {
    "Çorbalar": [
        Urun("Mercimek Çorbası", 70),
        Urun("Ezogelin Çorbası", 70),
    ],
    "Ana Yemekler": [
        Urun("Adana Kebap", 260),
        Urun("Tavuk Şiş", 220),
        Urun("Lahmacun", 90),
        Urun("Pide", 150),
        Urun("Köfte Ekmek", 120),
    ],
    "Tatlılar": [
        Urun("Künefe", 110),
        Urun("Sütlaç", 80),
    ],
    "İçecekler": [
        Urun("Ayran", 25),
        Urun("Kola", 45),
        Urun("Çay", 15),
    ],
}


class UrunBulunamadiHatasi(RestoranHatasi):
    """Menüde olmayan bir ürün istendi."""


def urun_bul(ad: str) -> Urun:
    for urunler in KATALOG.values():
        for urun in urunler:
            if urun.ad == ad:
                return urun
    raise UrunBulunamadiHatasi(f"Menüde '{ad}' adında bir ürün yok.")


def _kombo(ad: str, indirim_orani: float, *ogeler: MenuOgesi) -> KomboMenu:
    kombo = KomboMenu(ad, indirim_orani)
    for oge in ogeler:
        kombo.ekle(oge)
    return kombo


def ogrenci_menusu() -> KomboMenu:
    return _kombo("Öğrenci Menüsü", 0.10, urun_bul("Lahmacun"), urun_bul("Ayran"))


def kebap_menusu() -> KomboMenu:
    return _kombo(
        "Kebap Menüsü", 0.10,
        urun_bul("Mercimek Çorbası"), urun_bul("Adana Kebap"), urun_bul("Kola"),
    )


def tatli_menusu() -> KomboMenu:
    return _kombo("Tatlı Menüsü", 0.10, urun_bul("Künefe"), urun_bul("Çay"))


def aile_menusu() -> KomboMenu:
    """Diğer kombolardan oluşan kombo: iki öğrenci, bir kebap, bir tatlı menüsü."""
    return _kombo(
        "Aile Menüsü", 0.05,
        ogrenci_menusu(), ogrenci_menusu(), kebap_menusu(), tatli_menusu(),
    )


def kombo_menuler() -> list[KomboMenu]:
    """Kombolar değiştirilebilir nesneler olduğu için her çağrıda yeniden kurulur;
    böylece bir siparişteki kombo başka bir siparişi etkilemez."""
    return [ogrenci_menusu(), kebap_menusu(), tatli_menusu(), aile_menusu()]


def numarali_menu() -> list[tuple[str, MenuOgesi]]:
    """Menüyü ekranda gösterilecek sırayla (kategori, öğe) olarak verir."""
    menu: list[tuple[str, MenuOgesi]] = [
        (kategori, urun) for kategori, urunler in KATALOG.items() for urun in urunler
    ]
    menu.extend(("Kombo Menüler", kombo) for kombo in kombo_menuler())
    return menu


def menude_bul(ad: str) -> MenuOgesi:
    """Tek ürünü ya da kombo menüyü adıyla bulur."""
    for kombo in kombo_menuler():
        if kombo.ad == ad:
            return kombo
    return urun_bul(ad)
