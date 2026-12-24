"""State kalıbı: siparişin her durumu kendi kurallarını kendi sınıfında taşır.

Akış: Alındı -> Hazırlanıyor -> (Yolda) -> Teslim Edildi, ya da İptal.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, NoReturn

from restoran.hatalar import RestoranHatasi

if TYPE_CHECKING:
    from restoran.menu_ogeleri import MenuOgesi
    from restoran.siparis import Siparis


class GecersizIslemHatasi(RestoranHatasi):
    """Siparişin o anki durumunda izin verilmeyen bir işlem istendi."""


# [State] State
class SiparisDurumu(ABC):
    @property
    @abstractmethod
    def ad(self) -> str: ...

    # Teslim ve iptal son durumlardır; bu durumlardan çıkış yoktur.
    son_durum = False

    # Varsayılan olarak hiçbir işleme izin verilmez; her durum yalnızca
    # kendisinde geçerli olan işlemleri yeniden tanımlar.
    def urun_ekle(self, siparis: Siparis, oge: MenuOgesi) -> None:
        self._reddet("ürün eklenemez")

    def urun_cikar(self, siparis: Siparis, ad: str) -> MenuOgesi:
        self._reddet("ürün çıkarılamaz")

    def hazirla(self, siparis: Siparis) -> None:
        self._reddet("hazırlığa alınamaz")

    def yola_cikar(self, siparis: Siparis) -> None:
        self._reddet("yola çıkarılamaz")

    def teslim_et(self, siparis: Siparis) -> None:
        self._reddet("teslim edilemez")

    def iptal_et(self, siparis: Siparis) -> None:
        self._reddet("iptal edilemez")

    def _reddet(self, islem: str) -> NoReturn:
        raise GecersizIslemHatasi(f"'{self.ad}' durumundaki sipariş {islem}.")


# [State] ConcreteState
class AlindiDurumu(SiparisDurumu):
    ad = "Alındı"

    def urun_ekle(self, siparis: Siparis, oge: MenuOgesi) -> None:
        siparis.urunler.append(oge)

    def urun_cikar(self, siparis: Siparis, ad: str) -> MenuOgesi:
        # Aynı üründen birden fazla varsa en son ekleneni çıkarılır.
        for i in range(len(siparis.urunler) - 1, -1, -1):
            if siparis.urunler[i].ad == ad:
                return siparis.urunler.pop(i)
        raise GecersizIslemHatasi(f"Siparişte '{ad}' yok.")

    def hazirla(self, siparis: Siparis) -> None:
        if not siparis.urunler:
            raise GecersizIslemHatasi("Boş sipariş hazırlığa alınamaz.")
        siparis.durum_degistir(HazirlaniyorDurumu())

    def iptal_et(self, siparis: Siparis) -> None:
        siparis.durum_degistir(IptalDurumu())


# [State] ConcreteState
class HazirlaniyorDurumu(SiparisDurumu):
    ad = "Hazırlanıyor"

    def yola_cikar(self, siparis: Siparis) -> None:
        if not siparis.kurye_gerekir:
            self._reddet("yola çıkarılamaz (kurye gerektirmeyen sipariş)")
        siparis.durum_degistir(YoldaDurumu())

    def teslim_et(self, siparis: Siparis) -> None:
        if siparis.kurye_gerekir:
            self._reddet("kuryeye verilmeden teslim edilemez")
        siparis.durum_degistir(TeslimEdildiDurumu())

    def iptal_et(self, siparis: Siparis) -> None:
        siparis.durum_degistir(IptalDurumu())


# [State] ConcreteState
class YoldaDurumu(SiparisDurumu):
    ad = "Yolda"

    def teslim_et(self, siparis: Siparis) -> None:
        siparis.durum_degistir(TeslimEdildiDurumu())


# [State] ConcreteState
class TeslimEdildiDurumu(SiparisDurumu):
    ad = "Teslim Edildi"
    son_durum = True


# [State] ConcreteState
class IptalDurumu(SiparisDurumu):
    ad = "İptal Edildi"
    son_durum = True
