"""Örnek senaryo: kalıpların birlikte çalıştığı bir restoran günü.

Çalıştırma: python main.py
"""

from restoran.bildirim import KuryeBildirimi, MusteriBildirimi, MutfakEkrani
from restoran.defter import SiparisDefteri
from restoran.durum import GecersizIslemHatasi
from restoran.fabrika import GelAlOlusturucu, MasaOlusturucu, PaketServisOlusturucu
from restoran.fis import fis_satirlari
from restoran.indirim import FiyatHesaplayici, KuponIndirimi, OgrenciIndirimi, SaatlikKampanya
from restoran.katalog import aile_menusu, urun_bul
from restoran.komut import (
    GarsonTerminali,
    GeriAlinamazHatasi,
    IndirimUygulaKomutu,
    MutfagaGonderKomutu,
    OdemeAlKomutu,
    UrunEkleKomutu,
)
from restoran.odeme import KapidaOdemeAdaptoru, KapidaOdemeSistemi, KartOdemeAdaptoru, KartServisiApi
from restoran.sistem import RestoranSistemi


def baslik(metin: str) -> None:
    print(f"\n=== {metin} ===")


def main() -> None:
    gozlemciler = [MusteriBildirimi(), MutfakEkrani(), KuryeBildirimi()]
    hesaplayici = FiyatHesaplayici()

    # 1) Paket servis: Factory Method + State + Observer + Strategy + Adapter
    baslik("Paket servis siparişi (öğrenci indirimi, kartla ödeme)")
    paket = PaketServisOlusturucu("Kampüs Cad. No:5").yeni_siparis("Ayşe", gozlemciler)
    paket.urun_ekle("Lahmacun", 90)
    paket.urun_ekle("Ayran", 25)
    hesaplayici.strateji_degistir(OgrenciIndirimi())
    odeme = OdemeAlKomutu(paket, hesaplayici, KartOdemeAdaptoru(KartServisiApi(), kart_token="tok_ayse"))
    odeme.calistir()
    print(f"Ara toplam: {paket.ara_toplam()} TL, ödenen: {odeme.tutar} TL ({paket.odeme_yontemi})")
    paket.hazirla()
    paket.yola_cikar()
    try:
        paket.iptal_et()
    except GecersizIslemHatasi as hata:
        print(f"Hata: {hata}")
    paket.teslim_et()

    # 2) Gel-al: kurye gerekmez, kapıda (kasada) ödeme
    baslik("Gel-al siparişi (saatlik kampanya, kasada ödeme)")
    gel_al = GelAlOlusturucu().yeni_siparis("Mehmet", gozlemciler)
    gel_al.urun_ekle("Köfte Ekmek", 120)
    hesaplayici.strateji_degistir(SaatlikKampanya(saat=15))
    odeme = OdemeAlKomutu(gel_al, hesaplayici, KapidaOdemeAdaptoru(KapidaOdemeSistemi()))
    odeme.calistir()
    print(f"Ara toplam: {gel_al.ara_toplam()} TL, ödenen: {odeme.tutar} TL ({gel_al.odeme_yontemi})")
    gel_al.hazirla()
    gel_al.teslim_et()

    # 3) Masa siparişi: kupon, sonra iptal
    baslik("Masa siparişi (kupon) ve iptal")
    masa = MasaOlusturucu(masa_no=7).yeni_siparis("Masa 7", gozlemciler)
    masa.urun_ekle("Pide", 150)
    masa.urun_ekle("Künefe", 110)
    hesaplayici.strateji_degistir(KuponIndirimi(tutar=50, alt_limit=200))
    print(f"Ara toplam: {masa.ara_toplam()} TL, ödenecek: {hesaplayici.hesapla(masa)} TL")
    masa.hazirla()
    masa.iptal_et()

    # 4) Garson terminali: her işlem bir komut, son işlemler geri alınabilir (Command)
    baslik("Garson terminali (geri alma)")
    terminal = GarsonTerminali()
    masa12 = MasaOlusturucu(masa_no=12).yeni_siparis("Masa 12", gozlemciler)
    masa12_hesap = FiyatHesaplayici()
    terminal.calistir(UrunEkleKomutu(masa12, urun_bul("Mercimek Çorbası")))
    terminal.calistir(UrunEkleKomutu(masa12, urun_bul("Adana Kebap")))
    terminal.calistir(UrunEkleKomutu(masa12, urun_bul("Kola")))
    print(terminal.geri_al())  # müşteri kolayı istemedi
    terminal.calistir(IndirimUygulaKomutu(masa12, masa12_hesap, OgrenciIndirimi()))
    terminal.calistir(MutfagaGonderKomutu(masa12))
    try:
        terminal.geri_al()
    except GeriAlinamazHatasi as hata:
        print(f"Hata: {hata}")
    terminal.calistir(OdemeAlKomutu(masa12, masa12_hesap, KapidaOdemeAdaptoru(KapidaOdemeSistemi())))
    print("İşlem geçmişi:")
    for satir in terminal.gecmis():
        print(f"  - {satir}")

    # 5) Kombo menü: kombo ile tek ürün siparişe aynı şekilde eklenir (Composite)
    baslik("Kombo menü siparişi ve fiş")
    ev = PaketServisOlusturucu("Gül Sok. No:12").yeni_siparis("Zeynep", gozlemciler)
    ev.oge_ekle(aile_menusu())
    ev.oge_ekle(urun_bul("Sütlaç"))
    for satir in fis_satirlari(ev, FiyatHesaplayici()):
        print(satir)
    ev.hazirla()

    # 6) Aynı işler tek bir sınıf üzerinden, alt sistem sınıfları bilinmeden (Facade)
    baslik("Restoran sistemi ile sipariş")
    sistem = RestoranSistemi(gozlemciler)
    no = sistem.gel_al_siparisi_ac("Burak")
    print(sistem.urun_ekle(no, "Kebap Menüsü"))
    print(sistem.urun_ekle(no, "Çay"))
    print(sistem.indirim_uygula(no, "Öğrenci indirimi (%15)"))
    print(sistem.mutfaga_gonder(no))
    print(sistem.kartla_ode(no))
    print(sistem.teslim_et(no))

    # 7) Gün sonu: bütün siparişler tek defterde (Singleton)
    baslik("Gün sonu: sipariş defteri")
    defter = SiparisDefteri.ornek()
    for siparis in defter.tum_siparisler():
        print(f"#{siparis.no}  {siparis.tur_adi:<13}{siparis.musteri:<8}{siparis.durum_adi}")
    print(f"Toplam {len(defter)} sipariş, açık sipariş: {len(defter.aktif_siparisler())}")

    baslik("Gün sonu raporu")
    for satir in sistem.gun_sonu_raporu().satirlar():
        print(satir)


if __name__ == "__main__":
    main()
