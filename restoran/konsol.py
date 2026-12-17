"""Konsol menüsü: restoran sistemini garson gözünden kullanmak için.

Menüde seçilen her işlem bir komut nesnesi olarak GarsonTerminali'ne verilir
(Command). Açık siparişler tek sipariş defterinden okunur (Singleton).
Giriş ve çıkış fonksiyonları dışarıdan verilebildiği için menü testlerde de
gerçek klavye olmadan çalıştırılabilir.
"""

from __future__ import annotations

from datetime import datetime
from typing import Callable, Iterable

from restoran.bildirim import KuryeBildirimi, MusteriBildirimi, MutfakEkrani, SiparisGozlemcisi
from restoran.defter import SiparisBulunamadiHatasi, SiparisDefteri
from restoran.durum import GecersizIslemHatasi
from restoran.fabrika import GelAlOlusturucu, MasaOlusturucu, PaketServisOlusturucu, SiparisOlusturucu
from restoran.indirim import (
    FiyatHesaplayici,
    IndirimStratejisi,
    IndirimYok,
    KuponIndirimi,
    OgrenciIndirimi,
    SaatlikKampanya,
)
from restoran.katalog import numarali_urunler
from restoran.komut import (
    GarsonTerminali,
    GeriAlinamazHatasi,
    IndirimUygulaKomutu,
    KuryeyeVerKomutu,
    MutfagaGonderKomutu,
    OdemeAlKomutu,
    OdemeReddedildiHatasi,
    SiparisIptalKomutu,
    SiparisKomutu,
    TeslimEtKomutu,
    UrunCikarKomutu,
    UrunEkleKomutu,
)
from restoran.odeme import (
    KapidaOdemeAdaptoru,
    KapidaOdemeSistemi,
    KartOdemeAdaptoru,
    KartServisiApi,
    OdemeIslemcisi,
)
from restoran.siparis import Siparis

ISLEM_ADLARI = [
    ("1", "Yeni sipariş aç"),
    ("2", "Sipariş seç"),
    ("3", "Ürün ekle"),
    ("4", "Ürün çıkar"),
    ("5", "İndirim seç"),
    ("6", "Siparişi göster"),
    ("7", "Mutfağa gönder"),
    ("8", "Ödeme al"),
    ("9", "Siparişi ilerlet (kuryeye ver / teslim et)"),
    ("10", "Siparişi iptal et"),
    ("11", "Son işlemi geri al"),
    ("12", "Açık siparişler"),
    ("13", "İşlem geçmişi"),
    ("0", "Çıkış"),
]

BEKLENEN_HATALAR = (
    GecersizIslemHatasi,
    GeriAlinamazHatasi,
    OdemeReddedildiHatasi,
    SiparisBulunamadiHatasi,
)


def _simdiki_saat() -> int:
    return datetime.now().hour


class _CikisIstegi(Exception):
    """Giriş kapandı (Ctrl+Z / Ctrl+D); menüden düzgünce çıkılır."""


class KonsolMenusu:
    def __init__(
        self,
        giris: Callable[[str], str] = input,
        cikis: Callable[[str], None] = print,
        gozlemciler: Iterable[SiparisGozlemcisi] | None = None,
        saat: Callable[[], int] | None = None,
    ) -> None:
        self._giris = giris
        self._yaz = cikis
        self._saat = saat or _simdiki_saat
        if gozlemciler is None:
            gozlemciler = [MusteriBildirimi(), MutfakEkrani(), KuryeBildirimi()]
        self._gozlemciler = list(gozlemciler)
        self._terminal = GarsonTerminali()
        self._defter = SiparisDefteri.ornek()
        self._hesaplayicilar: dict[int, FiyatHesaplayici] = {}
        self._kasa = KapidaOdemeSistemi()
        self._kart_servisi = KartServisiApi()
        self._secili: Siparis | None = None
        self._islemler: dict[str, Callable[[], None]] = {
            "1": self._yeni_siparis,
            "2": self._siparis_sec,
            "3": self._urun_ekle,
            "4": self._urun_cikar,
            "5": self._indirim_sec,
            "6": self._siparisi_goster,
            "7": self._mutfaga_gonder,
            "8": self._odeme_al,
            "9": self._siparisi_ilerlet,
            "10": self._iptal_et,
            "11": self._geri_al,
            "12": self._acik_siparisler,
            "13": self._islem_gecmisi,
        }

    # --- Ana döngü ---------------------------------------------------------

    def calistir(self) -> None:
        self._yaz("=== Restoran Sipariş ve Teslimat Sistemi ===")
        while True:
            self._menuyu_yaz()
            try:
                secim = self._sor("Seçiminiz: ")
                if secim == "0":
                    break
                islem = self._islemler.get(secim)
                if islem is None:
                    self._yaz("Geçersiz seçim.")
                    continue
                islem()
            except _CikisIstegi:
                break
            except BEKLENEN_HATALAR as hata:
                self._yaz(f"Hata: {hata}")
        self._gun_sonu()

    def _menuyu_yaz(self) -> None:
        self._yaz("")
        if self._secili is None:
            self._yaz("Seçili sipariş: yok")
        else:
            s = self._secili
            self._yaz(f"Seçili sipariş: #{s.no} {s.tur_adi} - {s.musteri} ({s.durum_adi})")
        for kod, ad in ISLEM_ADLARI:
            self._yaz(f"{kod:>3}) {ad}")

    # --- Giriş yardımcıları ------------------------------------------------

    def _sor(self, soru: str) -> str:
        try:
            return self._giris(soru).strip()
        except EOFError:
            raise _CikisIstegi from None

    def _sayi_sor(self, soru: str, en_az: int, en_cok: int) -> int | None:
        metin = self._sor(soru)
        if not metin.isdigit() or not en_az <= int(metin) <= en_cok:
            self._yaz(f"Geçersiz giriş, {en_az}-{en_cok} arası bir sayı girin.")
            return None
        return int(metin)

    def _metin_sor(self, soru: str) -> str | None:
        metin = self._sor(soru)
        if not metin:
            self._yaz("Bu alan boş bırakılamaz.")
            return None
        return metin

    def _secili_siparis(self) -> Siparis | None:
        if self._secili is None:
            self._yaz("Önce bir sipariş açın veya seçin.")
        return self._secili

    def _komut_calistir(self, komut: SiparisKomutu) -> None:
        self._terminal.calistir(komut)
        self._yaz(f"Tamam: {komut.aciklama}")

    def _hesaplayici(self, siparis: Siparis) -> FiyatHesaplayici:
        return self._hesaplayicilar.setdefault(siparis.no, FiyatHesaplayici())

    # --- Menü işlemleri ----------------------------------------------------

    def _yeni_siparis(self) -> None:
        self._yaz("Sipariş türü: 1) Masa  2) Gel-al  3) Paket servis")
        tur = self._sayi_sor("Tür: ", 1, 3)
        if tur is None:
            return
        olusturucu: SiparisOlusturucu
        if tur == 1:
            masa_no = self._sayi_sor("Masa no (1-40): ", 1, 40)
            if masa_no is None:
                return
            olusturucu, musteri = MasaOlusturucu(masa_no), f"Masa {masa_no}"
        elif tur == 2:
            ad = self._metin_sor("Müşteri adı: ")
            if ad is None:
                return
            olusturucu, musteri = GelAlOlusturucu(), ad
        else:
            ad = self._metin_sor("Müşteri adı: ")
            if ad is None:
                return
            adres = self._metin_sor("Teslimat adresi: ")
            if adres is None:
                return
            olusturucu, musteri = PaketServisOlusturucu(adres), ad

        siparis = olusturucu.yeni_siparis(musteri, self._gozlemciler)
        self._hesaplayicilar[siparis.no] = FiyatHesaplayici()
        self._secili = siparis
        self._yaz(f"#{siparis.no} numaralı {siparis.tur_adi} siparişi açıldı.")

    def _siparis_sec(self) -> None:
        aciklar = self._defter.aktif_siparisler()
        if not aciklar:
            self._yaz("Açık sipariş yok.")
            return
        self._acik_siparisler()
        no = self._sayi_sor("Sipariş no: ", 1, len(self._defter))
        if no is None:
            return
        self._secili = self._defter.bul(no)
        self._yaz(f"#{no} numaralı sipariş seçildi.")

    def _urun_ekle(self) -> None:
        siparis = self._secili_siparis()
        if siparis is None:
            return
        urunler = numarali_urunler()
        onceki_kategori = None
        for i, (kategori, urun) in enumerate(urunler, start=1):
            if kategori != onceki_kategori:
                self._yaz(f"  -- {kategori} --")
                onceki_kategori = kategori
            self._yaz(f"  {i:>2}) {urun.ad:<18}{urun.fiyat:>6g} TL")
        secim = self._sayi_sor("Ürün no: ", 1, len(urunler))
        if secim is None:
            return
        urun = urunler[secim - 1][1]
        self._komut_calistir(UrunEkleKomutu(siparis, urun.ad, urun.fiyat))

    def _urun_cikar(self) -> None:
        siparis = self._secili_siparis()
        if siparis is None:
            return
        if not siparis.urunler:
            self._yaz("Siparişte ürün yok.")
            return
        for i, urun in enumerate(siparis.urunler, start=1):
            self._yaz(f"  {i:>2}) {urun.ad} ({urun.fiyat:g} TL)")
        secim = self._sayi_sor("Çıkarılacak ürün no: ", 1, len(siparis.urunler))
        if secim is None:
            return
        self._komut_calistir(UrunCikarKomutu(siparis, siparis.urunler[secim - 1].ad))

    def _indirim_sec(self) -> None:
        siparis = self._secili_siparis()
        if siparis is None:
            return
        secenekler: list[IndirimStratejisi] = [
            IndirimYok(),
            OgrenciIndirimi(),
            KuponIndirimi(tutar=50, alt_limit=200),
            SaatlikKampanya(saat=self._saat()),
        ]
        for i, strateji in enumerate(secenekler, start=1):
            self._yaz(f"  {i}) {strateji.ad}")
        secim = self._sayi_sor("İndirim: ", 1, len(secenekler))
        if secim is None:
            return
        komut = IndirimUygulaKomutu(self._hesaplayici(siparis), secenekler[secim - 1])
        self._komut_calistir(komut)

    def _siparisi_goster(self) -> None:
        siparis = self._secili_siparis()
        if siparis is None:
            return
        hesaplayici = self._hesaplayici(siparis)
        self._yaz(f"#{siparis.no} {siparis.tur_adi} - {siparis.musteri}")
        if siparis.kurye_gerekir:
            self._yaz(f"Adres: {siparis.adres}")
        if not siparis.urunler:
            self._yaz("  (ürün yok)")
        for urun in siparis.urunler:
            self._yaz(f"  {urun.ad:<18}{urun.fiyat:>6g} TL")
        self._yaz(f"Ara toplam: {siparis.ara_toplam():g} TL")
        self._yaz(f"İndirim: {hesaplayici.strateji.ad}")
        if siparis.teslimat_ucreti:
            self._yaz(f"Teslimat ücreti: {siparis.teslimat_ucreti:g} TL")
        self._yaz(f"Ödenecek: {hesaplayici.hesapla(siparis):g} TL")
        odeme = f"alındı ({siparis.odenen_tutar:g} TL)" if siparis.odendi else "alınmadı"
        self._yaz(f"Durum: {siparis.durum_adi} | Ödeme: {odeme}")

    def _mutfaga_gonder(self) -> None:
        siparis = self._secili_siparis()
        if siparis is not None:
            self._komut_calistir(MutfagaGonderKomutu(siparis))

    def _odeme_al(self) -> None:
        siparis = self._secili_siparis()
        if siparis is None:
            return
        self._yaz("Ödeme yöntemi: 1) Kredi kartı  2) Nakit / kapıda ödeme")
        yontem = self._sayi_sor("Yöntem: ", 1, 2)
        if yontem is None:
            return
        islemci: OdemeIslemcisi
        if yontem == 1:
            islemci = KartOdemeAdaptoru(self._kart_servisi, kart_token=f"pos-{siparis.no}")
        else:
            islemci = KapidaOdemeAdaptoru(self._kasa)
        self._komut_calistir(OdemeAlKomutu(siparis, self._hesaplayici(siparis), islemci))

    def _siparisi_ilerlet(self) -> None:
        siparis = self._secili_siparis()
        if siparis is None:
            return
        # Kurye gereken sipariş önce kuryeye verilir; yoldaysa ya da kurye
        # gerekmiyorsa sıradaki adım teslimdir. Kurallara State karar verir.
        komut: SiparisKomutu
        if siparis.kurye_gerekir and siparis.durum_adi != "Yolda":
            komut = KuryeyeVerKomutu(siparis)
        else:
            komut = TeslimEtKomutu(siparis)
        self._komut_calistir(komut)

    def _iptal_et(self) -> None:
        siparis = self._secili_siparis()
        if siparis is None:
            return
        cevap = self._sor(f"#{siparis.no} iptal edilsin mi? (e/h): ").lower()
        if cevap != "e":
            self._yaz("İptal vazgeçildi.")
            return
        self._komut_calistir(SiparisIptalKomutu(siparis))

    def _geri_al(self) -> None:
        self._yaz(self._terminal.geri_al())

    def _acik_siparisler(self) -> None:
        aciklar = self._defter.aktif_siparisler()
        if not aciklar:
            self._yaz("Açık sipariş yok.")
            return
        for s in aciklar:
            self._yaz(f"  #{s.no:<3}{s.tur_adi:<13}{s.musteri:<14}{s.durum_adi}")

    def _islem_gecmisi(self) -> None:
        gecmis = self._terminal.gecmis()
        if not gecmis:
            self._yaz("Henüz işlem yapılmadı.")
            return
        for i, satir in enumerate(gecmis, start=1):
            self._yaz(f"  {i:>2}. {satir}")

    def _gun_sonu(self) -> None:
        self._yaz("")
        self._yaz("=== Gün sonu ===")
        siparisler = self._defter.tum_siparisler()
        if not siparisler:
            self._yaz("Bugün sipariş alınmadı.")
            return
        for durum, adet in self._defter.durum_ozeti().items():
            self._yaz(f"  {durum}: {adet}")
        tahsilat = sum(s.odenen_tutar or 0 for s in siparisler)
        self._yaz(f"Toplam {len(siparisler)} sipariş, tahsilat: {tahsilat:g} TL")
