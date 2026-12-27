"""Command kalıbı: garsonun terminalden yaptığı her işlem bir komut nesnesidir.

Terminal işlemin ayrıntısını bilmez; komutu çalıştırır, geçmişe yazar ve
gerekirse son işlemi geri alır. Ürün ekleme, ürün çıkarma ve indirim seçimi
geri alınabilir. Mutfağa gönderme, kuryeye verme, teslim, ödeme ve iptal geri
alınamaz; bunlardan biri yapıldığında daha önceki işlemlere de geri dönülmez.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from restoran.durum import GecersizIslemHatasi
from restoran.hatalar import RestoranHatasi
from restoran.indirim import FiyatHesaplayici, IndirimStratejisi
from restoran.menu_ogeleri import MenuOgesi
from restoran.odeme import OdemeIslemcisi
from restoran.siparis import Siparis


class GeriAlinamazHatasi(RestoranHatasi):
    """Geri alınacak işlem yok ya da işlem geri alınamaz."""


class OdemeReddedildiHatasi(RestoranHatasi):
    """Ödeme servisi tahsilatı onaylamadı."""


# [Command] Command
class SiparisKomutu(ABC):
    geri_alinabilir = True

    @property
    @abstractmethod
    def aciklama(self) -> str:
        """Terminal geçmişinde görünecek kısa açıklama."""

    @abstractmethod
    def calistir(self) -> None: ...

    @abstractmethod
    def geri_al(self) -> None: ...


# [Command] ConcreteCommand
class UrunEkleKomutu(SiparisKomutu):
    def __init__(self, siparis: Siparis, oge: MenuOgesi) -> None:
        self._siparis = siparis
        self._oge = oge

    @property
    def aciklama(self) -> str:
        return f"#{self._siparis.no}: {self._oge.ad} eklendi ({self._oge.toplam_fiyat():g} TL)"

    def calistir(self) -> None:
        self._siparis.oge_ekle(self._oge)

    def geri_al(self) -> None:
        self._siparis.urun_cikar(self._oge.ad)


# [Command] ConcreteCommand
class UrunCikarKomutu(SiparisKomutu):
    def __init__(self, siparis: Siparis, ad: str) -> None:
        self._siparis = siparis
        self._ad = ad
        self._cikarilan: MenuOgesi | None = None

    @property
    def aciklama(self) -> str:
        return f"#{self._siparis.no}: {self._ad} çıkarıldı"

    def calistir(self) -> None:
        self._cikarilan = self._siparis.urun_cikar(self._ad)

    def geri_al(self) -> None:
        if self._cikarilan is not None:
            self._siparis.oge_ekle(self._cikarilan)


# [Command] ConcreteCommand
class IndirimUygulaKomutu(SiparisKomutu):
    def __init__(
        self, siparis: Siparis, hesaplayici: FiyatHesaplayici, strateji: IndirimStratejisi
    ) -> None:
        self._siparis = siparis
        self._hesaplayici = hesaplayici
        self._yeni = strateji
        self._onceki: IndirimStratejisi | None = None

    @property
    def aciklama(self) -> str:
        return f"#{self._siparis.no}: indirim seçildi - {self._yeni.ad}"

    def calistir(self) -> None:
        if self._siparis.odendi:
            raise GecersizIslemHatasi("Ödemesi alınan siparişin indirimi değiştirilemez.")
        self._onceki = self._hesaplayici.strateji
        self._hesaplayici.strateji_degistir(self._yeni)

    def geri_al(self) -> None:
        if self._onceki is not None:
            self._hesaplayici.strateji_degistir(self._onceki)


# [Command] ConcreteCommand
class MutfagaGonderKomutu(SiparisKomutu):
    geri_alinabilir = False

    def __init__(self, siparis: Siparis) -> None:
        self._siparis = siparis

    @property
    def aciklama(self) -> str:
        return f"#{self._siparis.no}: mutfağa gönderildi"

    def calistir(self) -> None:
        self._siparis.hazirla()

    def geri_al(self) -> None:
        raise GeriAlinamazHatasi("Mutfağa gönderilen sipariş geri çekilemez.")


# [Command] ConcreteCommand
class KuryeyeVerKomutu(SiparisKomutu):
    geri_alinabilir = False

    def __init__(self, siparis: Siparis) -> None:
        self._siparis = siparis

    @property
    def aciklama(self) -> str:
        return f"#{self._siparis.no}: kuryeye verildi"

    def calistir(self) -> None:
        self._siparis.yola_cikar()

    def geri_al(self) -> None:
        raise GeriAlinamazHatasi("Kuryeye verilen sipariş geri alınamaz.")


# [Command] ConcreteCommand
class TeslimEtKomutu(SiparisKomutu):
    geri_alinabilir = False

    def __init__(self, siparis: Siparis) -> None:
        self._siparis = siparis

    @property
    def aciklama(self) -> str:
        return f"#{self._siparis.no}: teslim edildi"

    def calistir(self) -> None:
        self._siparis.teslim_et()

    def geri_al(self) -> None:
        raise GeriAlinamazHatasi("Teslim edilen sipariş geri alınamaz.")


# [Command] ConcreteCommand
class OdemeAlKomutu(SiparisKomutu):
    geri_alinabilir = False

    def __init__(
        self, siparis: Siparis, hesaplayici: FiyatHesaplayici, islemci: OdemeIslemcisi
    ) -> None:
        self._siparis = siparis
        self._hesaplayici = hesaplayici
        self._islemci = islemci
        self.tutar: float | None = None

    @property
    def aciklama(self) -> str:
        tutar = "-" if self.tutar is None else f"{self.tutar:g} TL"
        return f"#{self._siparis.no}: ödeme alındı ({tutar})"

    def calistir(self) -> None:
        if self._siparis.odendi:
            raise GecersizIslemHatasi(f"#{self._siparis.no} numaralı siparişin ödemesi zaten alındı.")
        if self._siparis.iptal_edildi:
            raise GecersizIslemHatasi("İptal edilen siparişin ödemesi alınamaz.")
        if not self._siparis.urunler:
            raise GecersizIslemHatasi("Boş siparişin ödemesi alınamaz.")
        tutar = self._hesaplayici.hesapla(self._siparis)
        if not self._islemci.ode(tutar):
            raise OdemeReddedildiHatasi(f"#{self._siparis.no} için ödeme reddedildi.")
        self.tutar = tutar
        self._siparis.odenen_tutar = tutar
        self._siparis.odeme_yontemi = self._islemci.ad

    def geri_al(self) -> None:
        raise GeriAlinamazHatasi("Alınan ödeme terminalden geri alınamaz; iade ayrı yapılır.")


# [Command] ConcreteCommand
class SiparisIptalKomutu(SiparisKomutu):
    geri_alinabilir = False

    def __init__(self, siparis: Siparis) -> None:
        self._siparis = siparis

    @property
    def aciklama(self) -> str:
        return f"#{self._siparis.no}: iptal edildi"

    def calistir(self) -> None:
        self._siparis.iptal_et()

    def geri_al(self) -> None:
        raise GeriAlinamazHatasi("İptal edilen sipariş geri açılamaz.")


# [Command] Invoker
class GarsonTerminali:
    def __init__(self) -> None:
        self._geri_alinabilirler: list[SiparisKomutu] = []
        self._gecmis: list[str] = []
        # Geri almayı kesen son kalıcı işlem (mutfağa gönderme, ödeme, iptal).
        self._engelleyen: SiparisKomutu | None = None

    def calistir(self, komut: SiparisKomutu) -> None:
        # Komut hata verirse (ör. State izin vermezse) geçmişe hiçbir şey yazılmaz.
        komut.calistir()
        self._gecmis.append(komut.aciklama)
        if komut.geri_alinabilir:
            self._geri_alinabilirler.append(komut)
        else:
            self._geri_alinabilirler.clear()
            self._engelleyen = komut

    def geri_al(self) -> str:
        if not self._geri_alinabilirler:
            if self._engelleyen is not None:
                self._engelleyen.geri_al()  # kendi nedenini söyleyerek hata verir
            raise GeriAlinamazHatasi("Geri alınacak işlem yok.")
        komut = self._geri_alinabilirler.pop()
        try:
            komut.geri_al()
        except Exception:
            self._geri_alinabilirler.append(komut)
            raise
        kayit = f"Geri alındı -> {komut.aciklama}"
        self._gecmis.append(kayit)
        return kayit

    @property
    def geri_alinacak_var(self) -> bool:
        return bool(self._geri_alinabilirler)

    def gecmis(self) -> list[str]:
        return list(self._gecmis)
