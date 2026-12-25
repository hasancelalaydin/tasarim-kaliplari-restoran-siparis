"""Konsol menüsü: restoran sistemini garson gözünden kullanmak için.

Menü yalnızca RestoranSistemi ile konuşur (Facade). Siparişin nasıl
oluşturulduğunu, indirimin nasıl hesaplandığını ya da ödemenin hangi servisle
alındığını bilmez; seçili siparişin numarasını tutar ve isteği sisteme iletir.
Giriş ve çıkış fonksiyonları dışarıdan verilebildiği için menü testlerde de
gerçek klavye olmadan çalıştırılabilir.
"""

from __future__ import annotations

from typing import Callable, Sequence

from restoran.hatalar import RestoranHatasi
from restoran.sistem import RestoranSistemi, SiparisBilgisi

ISLEM_ADLARI = [
    ("1", "Yeni sipariş aç"),
    ("2", "Sipariş seç"),
    ("3", "Ürün ekle"),
    ("4", "Ürün çıkar"),
    ("5", "İndirim seç"),
    ("6", "Sipariş fişini göster"),
    ("7", "Mutfağa gönder"),
    ("8", "Ödeme al"),
    ("9", "Siparişi ilerlet (kuryeye ver / teslim et)"),
    ("10", "Siparişi iptal et"),
    ("11", "Son işlemi geri al"),
    ("12", "Açık siparişler"),
    ("13", "İşlem geçmişi"),
    ("14", "Gün sonu raporu"),
    ("0", "Çıkış"),
]


class _CikisIstegi(Exception):
    """Giriş kapandı (Ctrl+Z / Ctrl+D); menüden düzgünce çıkılır."""


# [Facade] Client
class KonsolMenusu:
    def __init__(
        self,
        sistem: RestoranSistemi,
        giris: Callable[[str], str] = input,
        cikis: Callable[[str], None] = print,
    ) -> None:
        self._sistem = sistem
        self._giris = giris
        self._yaz = cikis
        self._secili_no: int | None = None
        self._genel_islemler: dict[str, Callable[[], None]] = {
            "1": self._yeni_siparis,
            "2": self._siparis_sec,
            "11": self._geri_al,
            "12": self._acik_siparisler,
            "13": self._islem_gecmisi,
            "14": self._gun_sonu_raporu,
        }
        # Bu işlemler seçili siparişin numarasıyla çağrılır.
        self._siparis_islemleri: dict[str, Callable[[int], None]] = {
            "3": self._urun_ekle,
            "4": self._urun_cikar,
            "5": self._indirim_sec,
            "6": self._fisi_goster,
            "7": self._mutfaga_gonder,
            "8": self._odeme_al,
            "9": self._siparisi_ilerlet,
            "10": self._iptal_et,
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
                self._islemi_yap(secim)
            except _CikisIstegi:
                break
            except RestoranHatasi as hata:
                self._yaz(f"Hata: {hata}")
        self._yaz("")
        self._gun_sonu_raporu()

    def _islemi_yap(self, secim: str) -> None:
        if secim in self._genel_islemler:
            self._genel_islemler[secim]()
        elif secim not in self._siparis_islemleri:
            self._yaz("Geçersiz seçim.")
        elif self._secili_no is None:
            self._yaz("Önce bir sipariş açın veya seçin.")
        else:
            self._siparis_islemleri[secim](self._secili_no)

    def _menuyu_yaz(self) -> None:
        self._yaz("")
        if self._secili_no is None:
            self._yaz("Seçili sipariş: yok")
        else:
            s = self._sistem.siparis_bilgisi(self._secili_no)
            self._yaz(f"Seçili sipariş: #{s.no} {s.tur} - {s.musteri} ({s.durum})")
        for kod, ad in ISLEM_ADLARI:
            self._yaz(f"{kod:>3}) {ad}")

    # --- Giriş ve çıkış yardımcıları ---------------------------------------

    def _sor(self, soru: str) -> str:
        try:
            return self._giris(soru).strip()
        except EOFError:
            raise _CikisIstegi from None

    def _sayi_sor(self, soru: str, en_az: int, en_cok: int) -> int | None:
        metin = self._sor(soru)
        if not metin.isdecimal() or not en_az <= int(metin) <= en_cok:
            self._yaz(f"Geçersiz giriş, {en_az}-{en_cok} arası bir sayı girin.")
            return None
        return int(metin)

    def _metin_sor(self, soru: str) -> str | None:
        metin = self._sor(soru)
        if not metin:
            self._yaz("Bu alan boş bırakılamaz.")
            return None
        return metin

    def _listeden_sec(self, soru: str, satirlar: Sequence[str]) -> int | None:
        """Satırları numaralandırıp yazar, seçilenin sırasını (0'dan başlar) döner."""
        for i, satir in enumerate(satirlar, start=1):
            self._yaz(f"  {i:>2}) {satir}")
        secim = self._sayi_sor(soru, 1, len(satirlar))
        return None if secim is None else secim - 1

    def _siparisleri_yaz(self, siparisler: Sequence[SiparisBilgisi]) -> None:
        for s in siparisler:
            odeme = "ödendi" if s.odendi else ""
            self._yaz(f"  #{s.no:<3}{s.tur:<13}{s.musteri:<14}{s.durum:<15}{odeme}".rstrip())

    def _tamam(self, aciklama: str) -> None:
        self._yaz(f"Tamam: {aciklama}")

    # --- Genel işlemler ----------------------------------------------------

    def _yeni_siparis(self) -> None:
        self._yaz("Sipariş türü: 1) Masa  2) Gel-al  3) Paket servis")
        tur = self._sayi_sor("Tür: ", 1, 3)
        if tur is None:
            return
        no = self._masa_ac() if tur == 1 else self._musteri_siparisi_ac(paket=tur == 3)
        if no is None:
            return
        self._secili_no = no
        self._yaz(f"#{no} numaralı {self._sistem.siparis_bilgisi(no).tur} siparişi açıldı.")

    def _masa_ac(self) -> int | None:
        masa_no = self._sayi_sor("Masa no (1-40): ", 1, 40)
        return None if masa_no is None else self._sistem.masa_siparisi_ac(masa_no)

    def _musteri_siparisi_ac(self, paket: bool) -> int | None:
        ad = self._metin_sor("Müşteri adı: ")
        if ad is None:
            return None
        if not paket:
            return self._sistem.gel_al_siparisi_ac(ad)
        adres = self._metin_sor("Teslimat adresi: ")
        return None if adres is None else self._sistem.paket_siparisi_ac(ad, adres)

    def _siparis_sec(self) -> None:
        # Teslim edilip henüz ödenmemiş sipariş de seçilebilsin diye yalnızca
        # açık olanlar değil, günün bütün siparişleri listelenir.
        siparisler = self._sistem.siparisler()
        if not siparisler:
            self._yaz("Henüz sipariş açılmadı.")
            return
        self._siparisleri_yaz(siparisler)
        no = self._sayi_sor("Sipariş no: ", 1, siparisler[-1].no)
        if no is None:
            return
        self._secili_no = self._sistem.siparis_bilgisi(no).no
        self._yaz(f"#{no} numaralı sipariş seçildi.")

    def _geri_al(self) -> None:
        self._yaz(self._sistem.geri_al())

    def _acik_siparisler(self) -> None:
        aciklar = self._sistem.acik_siparisler()
        if not aciklar:
            self._yaz("Açık sipariş yok.")
            return
        self._siparisleri_yaz(aciklar)

    def _islem_gecmisi(self) -> None:
        gecmis = self._sistem.islem_gecmisi()
        if not gecmis:
            self._yaz("Henüz işlem yapılmadı.")
            return
        for i, satir in enumerate(gecmis, start=1):
            self._yaz(f"  {i:>2}. {satir}")

    def _gun_sonu_raporu(self) -> None:
        self._yaz("=== Gün sonu ===")
        for satir in self._sistem.gun_sonu_raporu().satirlar():
            self._yaz(satir)

    # --- Seçili siparişin işlemleri ----------------------------------------

    def _urun_ekle(self, no: int) -> None:
        menu = self._sistem.menu()
        onceki_kategori = None
        for i, (kategori, oge) in enumerate(menu, start=1):
            if kategori != onceki_kategori:
                self._yaz(f"  -- {kategori} --")
                onceki_kategori = kategori
            satir = f"  {i:>2}) {oge.ad:<18}{oge.toplam_fiyat():>8g} TL"
            icerik = oge.icerik()
            if len(icerik) > 1:
                satir += f"  ({', '.join(urun.ad for urun in icerik)})"
            self._yaz(satir)
        secim = self._sayi_sor("Ürün no: ", 1, len(menu))
        if secim is not None:
            self._tamam(self._sistem.urun_ekle(no, menu[secim - 1][1].ad))

    def _urun_cikar(self, no: int) -> None:
        ogeler = self._sistem.siparis_bilgisi(no).ogeler
        if not ogeler:
            self._yaz("Siparişte ürün yok.")
            return
        secim = self._listeden_sec(
            "Çıkarılacak ürün no: ", [f"{ad} ({fiyat:g} TL)" for ad, fiyat in ogeler]
        )
        if secim is not None:
            self._tamam(self._sistem.urun_cikar(no, ogeler[secim][0]))

    def _indirim_sec(self, no: int) -> None:
        indirimler = self._sistem.indirimler()
        secim = self._listeden_sec("İndirim: ", indirimler)
        if secim is not None:
            self._tamam(self._sistem.indirim_uygula(no, indirimler[secim]))

    def _fisi_goster(self, no: int) -> None:
        for satir in self._sistem.fis(no):
            self._yaz(satir)
        self._yaz(f"Durum: {self._sistem.siparis_bilgisi(no).durum}")

    def _mutfaga_gonder(self, no: int) -> None:
        self._tamam(self._sistem.mutfaga_gonder(no))

    def _odeme_al(self, no: int) -> None:
        self._yaz("Ödeme yöntemi: 1) Kredi kartı  2) Nakit / kapıda ödeme")
        yontem = self._sayi_sor("Yöntem: ", 1, 2)
        if yontem == 1:
            self._tamam(self._sistem.kartla_ode(no))
        elif yontem == 2:
            self._tamam(self._sistem.nakit_ode(no))

    def _siparisi_ilerlet(self, no: int) -> None:
        self._tamam(self._sistem.ilerlet(no))

    def _iptal_et(self, no: int) -> None:
        cevap = self._sor(f"#{no} iptal edilsin mi? (e/h): ").lower()
        if cevap != "e":
            self._yaz("İptal vazgeçildi.")
            return
        self._tamam(self._sistem.iptal_et(no))
