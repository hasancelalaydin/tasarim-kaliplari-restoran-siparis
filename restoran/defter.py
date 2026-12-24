"""Singleton kalıbı: restoranın tek sipariş defteri.

Kasa, mutfak ekranı ve kurye aynı sipariş listesine bakar. Sipariş numaraları
da tek bir yerden verilir; böylece iki siparişe aynı numara verilemez.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from restoran.hatalar import RestoranHatasi

if TYPE_CHECKING:
    from restoran.siparis import Siparis


class SiparisBulunamadiHatasi(RestoranHatasi):
    """Defterde olmayan bir sipariş numarası istendi."""


# [Singleton] Singleton
class SiparisDefteri:
    _ornek: SiparisDefteri | None = None
    _siparisler: dict[int, Siparis]
    _son_no: int

    def __new__(cls) -> SiparisDefteri:
        # Defter ilk istendiğinde bir kez oluşturulur, sonraki her çağrıda
        # aynı nesne döner.
        if cls._ornek is None:
            ornek = super().__new__(cls)
            ornek._siparisler = {}
            ornek._son_no = 0
            cls._ornek = ornek
        return cls._ornek

    @classmethod
    def ornek(cls) -> SiparisDefteri:
        """Defterin tek örneğine erişim noktası."""
        return cls()

    @classmethod
    def sifirla(cls) -> None:
        """Yeni iş gününe temiz bir defterle başlar (testlerde de kullanılır)."""
        cls._ornek = None

    def yeni_numara(self) -> int:
        self._son_no += 1
        return self._son_no

    def kaydet(self, siparis: Siparis) -> None:
        self._siparisler[siparis.no] = siparis

    def bul(self, no: int) -> Siparis:
        try:
            return self._siparisler[no]
        except KeyError:
            raise SiparisBulunamadiHatasi(f"#{no} numaralı sipariş bulunamadı.") from None

    def tum_siparisler(self) -> list[Siparis]:
        return list(self._siparisler.values())

    def aktif_siparisler(self) -> list[Siparis]:
        """Teslim edilmemiş ve iptal edilmemiş siparişler."""
        return [s for s in self._siparisler.values() if not s.tamamlandi]

    def durum_ozeti(self) -> dict[str, int]:
        ozet: dict[str, int] = {}
        for siparis in self._siparisler.values():
            ozet[siparis.durum_adi] = ozet.get(siparis.durum_adi, 0) + 1
        return ozet

    def __len__(self) -> int:
        return len(self._siparisler)
