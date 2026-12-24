"""Composite kalıbı: restoran menüsündeki tek ürünler ve kombo menüler.

Kombo menü tek ürünleri ya da başka kombo menüleri içerebilir (ör. Aile
Menüsü içinde iki Öğrenci Menüsü). Sipariş, menü ekranı ve kasa; tek bir
ürünle bir kombo menüyü aynı şekilde kullanır: fiyatını sorar, mutfağa
gidecek içeriğini ve ekranda görünecek satırlarını ister.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from restoran.hatalar import RestoranHatasi


class GecersizKomboHatasi(RestoranHatasi):
    """Kombo menüye eklenemeyecek ya da menüden çıkarılamayacak bir öğe verildi."""


# [Composite] Component
class MenuOgesi(ABC):
    ad: str

    @abstractmethod
    def toplam_fiyat(self) -> float:
        """Müşterinin bu öğe için ödeyeceği tutar."""

    @abstractmethod
    def icerik(self) -> list[Urun]:
        """Mutfağa gidecek tek ürünler (kombolar açılmış hali)."""

    @abstractmethod
    def satirlar(self, girinti: int = 0) -> list[str]:
        """Menü ekranında ve fişte gösterilecek satırlar."""

    def icinde_mi(self, oge: MenuOgesi) -> bool:
        """Verilen öğe bu öğenin kendisi ya da içindeki bir öğe mi?"""
        return oge is self


# [Composite] Leaf
@dataclass(frozen=True)
class Urun(MenuOgesi):
    ad: str
    fiyat: float

    def toplam_fiyat(self) -> float:
        return self.fiyat

    def icerik(self) -> list[Urun]:
        return [self]

    def satirlar(self, girinti: int = 0) -> list[str]:
        return [f"{'  ' * girinti}{self.ad} - {self.fiyat:g} TL"]


# [Composite] Composite
class KomboMenu(MenuOgesi):
    def __init__(self, ad: str, indirim_orani: float = 0.0) -> None:
        if not 0 <= indirim_orani < 1:
            raise ValueError("Kombo indirimi 0 ile 1 arasında bir oran olmalı.")
        self.ad = ad
        self.indirim_orani = indirim_orani
        self._ogeler: list[MenuOgesi] = []

    @property
    def ogeler(self) -> list[MenuOgesi]:
        return list(self._ogeler)

    def ekle(self, oge: MenuOgesi) -> KomboMenu:
        # Eklenen öğe bu menünün kendisiyse ya da bu menüyü içeriyorsa
        # menü kendi kendini içerir ve fiyat hesabı sonsuza kadar döner.
        if oge.icinde_mi(self):
            raise GecersizKomboHatasi(
                f"'{oge.ad}' menüsü '{self.ad}' içine eklenemez; menü kendini içeremez."
            )
        self._ogeler.append(oge)
        return self

    def cikar(self, oge: MenuOgesi) -> None:
        for i, mevcut in enumerate(self._ogeler):
            if mevcut is oge:
                del self._ogeler[i]
                return
        raise GecersizKomboHatasi(f"'{oge.ad}' bu menüde yok.")

    def icinde_mi(self, oge: MenuOgesi) -> bool:
        return oge is self or any(alt.icinde_mi(oge) for alt in self._ogeler)

    def parcalarin_toplami(self) -> float:
        """Kombo indirimi uygulanmadan, içindeki öğelerin fiyatları toplamı."""
        return round(sum(oge.toplam_fiyat() for oge in self._ogeler), 2)

    def toplam_fiyat(self) -> float:
        return round(self.parcalarin_toplami() * (1 - self.indirim_orani), 2)

    def icerik(self) -> list[Urun]:
        urunler: list[Urun] = []
        for oge in self._ogeler:
            urunler.extend(oge.icerik())
        return urunler

    def satirlar(self, girinti: int = 0) -> list[str]:
        aciklama = f"{len(self.icerik())} ürün"
        if self.indirim_orani:
            aciklama += f", %{self.indirim_orani * 100:g} kombo indirimi"
        satirlar = [f"{'  ' * girinti}{self.ad} - {self.toplam_fiyat():g} TL ({aciklama})"]
        for oge in self._ogeler:
            satirlar.extend(oge.satirlar(girinti + 1))
        return satirlar
