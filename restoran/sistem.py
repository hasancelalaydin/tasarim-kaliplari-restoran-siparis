"""Facade kalıbı: restoran sisteminin tek giriş kapısı.

Bir siparişi açıp teslim etmek için oluşturucular, katalog, komutlar, indirim
stratejileri, ödeme adaptörleri ve sipariş defteri birlikte çalışır. Ekran
tarafı bunları tek tek tanımak yerine yalnızca RestoranSistemi'ni kullanır;
siparişi numarasıyla, ürünü ve indirimi adıyla söyler.

Facade yeni bir iş kuralı eklemez, işi ilgili sınıfa iletir. Alt sistem
sınıfları gerektiğinde doğrudan da kullanılabilir.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Iterable

from restoran.bildirim import KuryeBildirimi, MusteriBildirimi, MutfakEkrani, SiparisGozlemcisi
from restoran.defter import SiparisDefteri
from restoran.durum import GecersizIslemHatasi
from restoran.fabrika import GelAlOlusturucu, MasaOlusturucu, PaketServisOlusturucu, SiparisOlusturucu
from restoran.fis import fis_satirlari
from restoran.hatalar import RestoranHatasi
from restoran.indirim import (
    FiyatHesaplayici,
    IndirimStratejisi,
    IndirimYok,
    KuponIndirimi,
    OgrenciIndirimi,
    SaatlikKampanya,
)
from restoran.katalog import menude_bul, numarali_menu
from restoran.komut import (
    GarsonTerminali,
    IndirimUygulaKomutu,
    KuryeyeVerKomutu,
    MutfagaGonderKomutu,
    OdemeAlKomutu,
    SiparisIptalKomutu,
    SiparisKomutu,
    TeslimEtKomutu,
    UrunCikarKomutu,
    UrunEkleKomutu,
)
from restoran.menu_ogeleri import MenuOgesi
from restoran.odeme import (
    KapidaOdemeAdaptoru,
    KapidaOdemeSistemi,
    KartOdemeAdaptoru,
    KartServisiApi,
    OdemeIslemcisi,
)
from restoran.rapor import GunSonuRaporu
from restoran.siparis import Siparis


class GecersizSecimHatasi(RestoranHatasi):
    """Tanınmayan bir indirim seçildi."""


@dataclass(frozen=True)
class SiparisBilgisi:
    """Ekranda gösterilecek sipariş özeti; siparişin kendisi dışarı verilmez."""

    no: int
    tur: str
    musteri: str
    durum: str
    odendi: bool
    ogeler: tuple[tuple[str, float], ...]


def _simdiki_saat() -> int:
    return datetime.now().hour


# [Facade] Facade
class RestoranSistemi:
    def __init__(
        self,
        gozlemciler: Iterable[SiparisGozlemcisi] | None = None,
        saat: Callable[[], int] = _simdiki_saat,
    ) -> None:
        if gozlemciler is None:
            gozlemciler = [MusteriBildirimi(), MutfakEkrani(), KuryeBildirimi()]
        self._gozlemciler = list(gozlemciler)
        self._saat = saat
        self._defter = SiparisDefteri.ornek()
        self._terminal = GarsonTerminali()
        self._hesaplayicilar: dict[int, FiyatHesaplayici] = {}
        self._kart_servisi = KartServisiApi()
        self._kasa = KapidaOdemeSistemi()

    # --- Sipariş açma (Factory Method) ---

    def masa_siparisi_ac(self, masa_no: int) -> int:
        return self._siparis_ac(MasaOlusturucu(masa_no), f"Masa {masa_no}")

    def gel_al_siparisi_ac(self, musteri: str) -> int:
        return self._siparis_ac(GelAlOlusturucu(), musteri)

    def paket_siparisi_ac(self, musteri: str, adres: str) -> int:
        return self._siparis_ac(PaketServisOlusturucu(adres), musteri)

    def _siparis_ac(self, olusturucu: SiparisOlusturucu, musteri: str) -> int:
        return olusturucu.yeni_siparis(musteri, self._gozlemciler).no

    # --- Menü ve ürünler (Composite) ---

    def menu(self) -> list[tuple[str, MenuOgesi]]:
        """Ekranda gösterilecek sırayla (kategori, ürün ya da kombo)."""
        return numarali_menu()

    def urun_ekle(self, no: int, ad: str) -> str:
        return self._calistir(UrunEkleKomutu(self._defter.bul(no), menude_bul(ad)))

    def urun_cikar(self, no: int, ad: str) -> str:
        return self._calistir(UrunCikarKomutu(self._defter.bul(no), ad))

    # --- İndirim (Strategy) ---

    def indirimler(self) -> list[str]:
        """Seçilebilecek indirimlerin adları."""
        return [strateji.ad for strateji in self._indirim_secenekleri()]

    def indirim_uygula(self, no: int, ad: str) -> str:
        siparis = self._defter.bul(no)
        if siparis.odendi:
            raise GecersizIslemHatasi("Ödemesi alınan siparişin indirimi değiştirilemez.")
        for strateji in self._indirim_secenekleri():
            if strateji.ad == ad:
                return self._calistir(IndirimUygulaKomutu(self._hesaplayici(no), strateji))
        raise GecersizSecimHatasi(f"'{ad}' adında bir indirim yok.")

    def _indirim_secenekleri(self) -> list[IndirimStratejisi]:
        return [
            IndirimYok(),
            OgrenciIndirimi(),
            KuponIndirimi(tutar=50, alt_limit=200),
            SaatlikKampanya(saat=self._saat()),
        ]

    # --- Siparişin ilerlemesi (State) ---

    def mutfaga_gonder(self, no: int) -> str:
        return self._calistir(MutfagaGonderKomutu(self._defter.bul(no)))

    def kuryeye_ver(self, no: int) -> str:
        return self._calistir(KuryeyeVerKomutu(self._defter.bul(no)))

    def teslim_et(self, no: int) -> str:
        return self._calistir(TeslimEtKomutu(self._defter.bul(no)))

    def ilerlet(self, no: int) -> str:
        """Mutfaktan çıkan siparişin sıradaki adımı: kurye gerekiyorsa kuryeye
        verilir, yoldaysa ya da kurye gerekmiyorsa teslim edilir. Adımın o anki
        durumda geçerli olup olmadığına yine State karar verir."""
        siparis = self._defter.bul(no)
        if siparis.kurye_gerekir and not siparis.yolda:
            return self.kuryeye_ver(no)
        return self.teslim_et(no)

    def iptal_et(self, no: int) -> str:
        return self._calistir(SiparisIptalKomutu(self._defter.bul(no)))

    # --- Ödeme (Adapter) ---

    def kartla_ode(self, no: int) -> str:
        return self._odeme_al(no, KartOdemeAdaptoru(self._kart_servisi, kart_token=f"pos-{no}"))

    def nakit_ode(self, no: int) -> str:
        return self._odeme_al(no, KapidaOdemeAdaptoru(self._kasa))

    def _odeme_al(self, no: int, islemci: OdemeIslemcisi) -> str:
        return self._calistir(OdemeAlKomutu(self._defter.bul(no), self._hesaplayici(no), islemci))

    # --- Geri alma ve işlem geçmişi (Command) ---

    def geri_al(self) -> str:
        return self._terminal.geri_al()

    def islem_gecmisi(self) -> list[str]:
        return self._terminal.gecmis()

    # --- Bilgi ekranları (Singleton defterden okunur) ---

    def siparis_bilgisi(self, no: int) -> SiparisBilgisi:
        return self._bilgi(self._defter.bul(no))

    def siparisler(self) -> list[SiparisBilgisi]:
        """Günün bütün siparişleri, numara sırasıyla."""
        return [self._bilgi(siparis) for siparis in self._defter.tum_siparisler()]

    def acik_siparisler(self) -> list[SiparisBilgisi]:
        return [self._bilgi(siparis) for siparis in self._defter.aktif_siparisler()]

    def fis(self, no: int) -> list[str]:
        return fis_satirlari(self._defter.bul(no), self._hesaplayici(no))

    def gun_sonu_raporu(self) -> GunSonuRaporu:
        return GunSonuRaporu(self._defter.tum_siparisler())

    # --- Ortak yardımcılar ---

    def _calistir(self, komut: SiparisKomutu) -> str:
        self._terminal.calistir(komut)
        return komut.aciklama

    def _hesaplayici(self, no: int) -> FiyatHesaplayici:
        # Her siparişin indirimi ayrıdır.
        return self._hesaplayicilar.setdefault(no, FiyatHesaplayici())

    @staticmethod
    def _bilgi(siparis: Siparis) -> SiparisBilgisi:
        return SiparisBilgisi(
            no=siparis.no,
            tur=siparis.tur_adi,
            musteri=siparis.musteri,
            durum=siparis.durum_adi,
            odendi=siparis.odendi,
            ogeler=tuple((oge.ad, oge.toplam_fiyat()) for oge in siparis.urunler),
        )
