"""Strategy kalıbı: indirim hesabı kampanyaya göre çalışma anında değiştirilir."""

from __future__ import annotations

from abc import ABC, abstractmethod

from restoran.siparis import Siparis


# [Strategy] Strategy
class IndirimStratejisi(ABC):
    @property
    @abstractmethod
    def ad(self) -> str:
        """Ekranda ve işlem geçmişinde görünen ad."""

    @abstractmethod
    def indirim_hesapla(self, ara_toplam: float) -> float:
        """Ara toplamdan düşülecek indirim tutarını döner."""


# [Strategy] ConcreteStrategy
class IndirimYok(IndirimStratejisi):
    ad = "İndirim yok"

    def indirim_hesapla(self, ara_toplam: float) -> float:
        return 0.0


# [Strategy] ConcreteStrategy
class OgrenciIndirimi(IndirimStratejisi):
    ORAN = 0.15
    ad = "Öğrenci indirimi (%15)"

    def indirim_hesapla(self, ara_toplam: float) -> float:
        return ara_toplam * self.ORAN


# [Strategy] ConcreteStrategy
class KuponIndirimi(IndirimStratejisi):
    def __init__(self, tutar: float, alt_limit: float = 0.0) -> None:
        self.tutar = tutar
        self.alt_limit = alt_limit

    @property
    def ad(self) -> str:
        return f"Kupon ({self.tutar:g} TL, {self.alt_limit:g} TL üstü)"

    def indirim_hesapla(self, ara_toplam: float) -> float:
        if ara_toplam < self.alt_limit:
            return 0.0
        return min(self.tutar, ara_toplam)


# [Strategy] ConcreteStrategy
class SaatlikKampanya(IndirimStratejisi):
    """Belirli saatler arasında yüzde indirim (ör. 14:00-17:00 arası %20)."""

    def __init__(self, saat: int, baslangic: int = 14, bitis: int = 17, oran: float = 0.20) -> None:
        self.saat = saat
        self.baslangic = baslangic
        self.bitis = bitis
        self.oran = oran

    @property
    def ad(self) -> str:
        return f"Saatlik kampanya (%{self.oran * 100:g}, {self.baslangic}:00-{self.bitis}:00)"

    def indirim_hesapla(self, ara_toplam: float) -> float:
        if self.baslangic <= self.saat < self.bitis:
            return ara_toplam * self.oran
        return 0.0


# [Strategy] Context
class FiyatHesaplayici:
    def __init__(self, strateji: IndirimStratejisi | None = None) -> None:
        self._strateji = strateji or IndirimYok()

    @property
    def strateji(self) -> IndirimStratejisi:
        return self._strateji

    def strateji_degistir(self, strateji: IndirimStratejisi) -> None:
        self._strateji = strateji

    def hesapla(self, siparis: Siparis) -> float:
        tutar = siparis.ara_toplam() - self.indirim_tutari(siparis)
        return round(tutar + siparis.teslimat_ucreti, 2)

    def indirim_tutari(self, siparis: Siparis) -> float:
        """Uygulanan indirim; hiçbir zaman ara toplamı geçmez."""
        ara_toplam = siparis.ara_toplam()
        return round(min(self._strateji.indirim_hesapla(ara_toplam), ara_toplam), 2)
