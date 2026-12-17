"""Restoranın menüsü: kategorilere ayrılmış ürünler ve fiyatları (TL)."""

from __future__ import annotations

from restoran.siparis import Urun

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


def numarali_urunler() -> list[tuple[str, Urun]]:
    """Menüdeki ürünleri ekranda gösterilecek sırayla (kategori, ürün) olarak verir."""
    return [(kategori, urun) for kategori, urunler in KATALOG.items() for urun in urunler]
