import unittest

from restoran.defter import SiparisDefteri
from restoran.durum import GecersizIslemHatasi
from restoran.fabrika import GelAlOlusturucu, PaketServisOlusturucu
from restoran.indirim import FiyatHesaplayici, OgrenciIndirimi
from restoran.komut import (
    GarsonTerminali,
    GeriAlinamazHatasi,
    IndirimUygulaKomutu,
    KuryeyeVerKomutu,
    MutfagaGonderKomutu,
    OdemeAlKomutu,
    OdemeReddedildiHatasi,
    SiparisIptalKomutu,
    TeslimEtKomutu,
    UrunCikarKomutu,
    UrunEkleKomutu,
)
from restoran.katalog import ogrenci_menusu
from restoran.menu_ogeleri import Urun
from restoran.odeme import KapidaOdemeAdaptoru, KapidaOdemeSistemi, KartOdemeAdaptoru, KartServisiApi


class CommandTestleri(unittest.TestCase):
    def setUp(self):
        SiparisDefteri.sifirla()
        self.siparis = GelAlOlusturucu().yeni_siparis("A")
        self.terminal = GarsonTerminali()

    def urun_adlari(self):
        return [u.ad for u in self.siparis.urunler]

    def test_urun_ekleme_geri_alinir(self):
        self.terminal.calistir(UrunEkleKomutu(self.siparis, Urun("Pide", 150)))
        self.terminal.calistir(UrunEkleKomutu(self.siparis, Urun("Künefe", 110)))
        self.terminal.geri_al()
        self.assertEqual(self.urun_adlari(), ["Pide"])

    def test_geri_alma_sondan_basa_dogru_ilerler(self):
        for ad in ("Çorba", "Pide", "Ayran"):
            self.terminal.calistir(UrunEkleKomutu(self.siparis, Urun(ad, 50)))
        self.terminal.geri_al()
        self.terminal.geri_al()
        self.assertEqual(self.urun_adlari(), ["Çorba"])

    def test_cikarilan_urun_geri_alininca_geri_gelir(self):
        self.terminal.calistir(UrunEkleKomutu(self.siparis, Urun("Pide", 150)))
        self.terminal.calistir(UrunCikarKomutu(self.siparis, "Pide"))
        self.assertEqual(self.urun_adlari(), [])
        self.terminal.geri_al()
        self.assertEqual(self.urun_adlari(), ["Pide"])

    def test_kombo_menu_tek_urun_gibi_eklenir_ve_cikarilir(self):
        kombo = ogrenci_menusu()
        self.terminal.calistir(UrunEkleKomutu(self.siparis, kombo))
        self.assertEqual(self.siparis.ara_toplam(), 103.5)
        self.terminal.calistir(UrunCikarKomutu(self.siparis, "Öğrenci Menüsü"))
        self.assertEqual(self.siparis.urunler, [])
        self.terminal.geri_al()
        self.assertIs(self.siparis.urunler[0], kombo)

    def test_sipariste_olmayan_urun_cikarilamaz(self):
        with self.assertRaises(GecersizIslemHatasi):
            self.terminal.calistir(UrunCikarKomutu(self.siparis, "Lahmacun"))

    def test_indirim_geri_alininca_onceki_strateji_doner(self):
        hesaplayici = FiyatHesaplayici()
        self.siparis.urun_ekle("Pide", 100)
        self.terminal.calistir(IndirimUygulaKomutu(self.siparis, hesaplayici, OgrenciIndirimi()))
        self.assertEqual(hesaplayici.hesapla(self.siparis), 85.0)
        self.terminal.geri_al()
        self.assertEqual(hesaplayici.hesapla(self.siparis), 100.0)

    def test_odenen_siparisin_indirimi_degismez(self):
        hesaplayici = FiyatHesaplayici()
        self.siparis.urun_ekle("Pide", 100)
        kasa = KapidaOdemeAdaptoru(KapidaOdemeSistemi())
        self.terminal.calistir(OdemeAlKomutu(self.siparis, hesaplayici, kasa))
        with self.assertRaises(GecersizIslemHatasi):
            self.terminal.calistir(IndirimUygulaKomutu(self.siparis, hesaplayici, OgrenciIndirimi()))
        self.assertEqual(hesaplayici.hesapla(self.siparis), 100.0)

    def test_mutfaga_gonderilince_onceki_islemler_geri_alinamaz(self):
        self.terminal.calistir(UrunEkleKomutu(self.siparis, Urun("Pide", 150)))
        self.terminal.calistir(MutfagaGonderKomutu(self.siparis))
        self.assertFalse(self.terminal.geri_alinacak_var)
        with self.assertRaises(GeriAlinamazHatasi):
            self.terminal.geri_al()
        self.assertEqual(self.siparis.durum_adi, "Hazırlanıyor")
        self.assertEqual(self.urun_adlari(), ["Pide"])

    def test_reddedilen_komut_gecmise_yazilmaz(self):
        with self.assertRaises(GecersizIslemHatasi):
            self.terminal.calistir(MutfagaGonderKomutu(self.siparis))
        self.assertEqual(self.terminal.gecmis(), [])

    def test_odeme_indirimli_tutardan_alinir(self):
        hesaplayici = FiyatHesaplayici(OgrenciIndirimi())
        sistem = KapidaOdemeSistemi()
        self.siparis.urun_ekle("Pide", 200)
        komut = OdemeAlKomutu(self.siparis, hesaplayici, KapidaOdemeAdaptoru(sistem))
        self.terminal.calistir(komut)
        self.assertEqual(komut.tutar, 170.0)
        self.assertEqual(sistem.kayitlar, [(1, 170.0)])

    def test_reddedilen_odeme_gecmise_yazilmaz(self):
        self.siparis.urun_ekle("Pide", 200)
        kart = KartOdemeAdaptoru(KartServisiApi(), kart_token="")
        with self.assertRaises(OdemeReddedildiHatasi):
            self.terminal.calistir(OdemeAlKomutu(self.siparis, FiyatHesaplayici(), kart))
        self.assertEqual(self.terminal.gecmis(), [])

    def test_ayni_siparisin_odemesi_iki_kez_alinamaz(self):
        self.siparis.urun_ekle("Pide", 150)
        kasa = KapidaOdemeAdaptoru(KapidaOdemeSistemi())
        self.terminal.calistir(OdemeAlKomutu(self.siparis, FiyatHesaplayici(), kasa))
        with self.assertRaises(GecersizIslemHatasi):
            self.terminal.calistir(OdemeAlKomutu(self.siparis, FiyatHesaplayici(), kasa))
        self.assertEqual(self.siparis.odenen_tutar, 150.0)

    def test_bos_ve_iptal_edilen_siparisin_odemesi_alinamaz(self):
        kasa = KapidaOdemeAdaptoru(KapidaOdemeSistemi())
        with self.assertRaises(GecersizIslemHatasi):
            self.terminal.calistir(OdemeAlKomutu(self.siparis, FiyatHesaplayici(), kasa))
        self.siparis.urun_ekle("Pide", 150)
        self.siparis.iptal_et()
        with self.assertRaises(GecersizIslemHatasi):
            self.terminal.calistir(OdemeAlKomutu(self.siparis, FiyatHesaplayici(), kasa))
        self.assertFalse(self.siparis.odendi)

    def test_paket_servis_kuryeye_verilir_ve_teslim_edilir(self):
        paket = PaketServisOlusturucu("Kampüs Cad. 5").yeni_siparis("C")
        self.terminal.calistir(UrunEkleKomutu(paket, Urun("Lahmacun", 90)))
        self.terminal.calistir(MutfagaGonderKomutu(paket))
        self.terminal.calistir(KuryeyeVerKomutu(paket))
        self.assertEqual(paket.durum_adi, "Yolda")
        self.terminal.calistir(TeslimEtKomutu(paket))
        self.assertEqual(paket.durum_adi, "Teslim Edildi")
        with self.assertRaises(GeriAlinamazHatasi):
            self.terminal.geri_al()

    def test_gel_al_siparisi_kuryeye_verilemez(self):
        self.siparis.urun_ekle("Tost", 60)
        self.terminal.calistir(MutfagaGonderKomutu(self.siparis))
        with self.assertRaises(GecersizIslemHatasi):
            self.terminal.calistir(KuryeyeVerKomutu(self.siparis))

    def test_iptal_geri_alinamaz(self):
        self.terminal.calistir(SiparisIptalKomutu(self.siparis))
        self.assertTrue(self.siparis.tamamlandi)
        with self.assertRaises(GeriAlinamazHatasi):
            self.terminal.geri_al()

    def test_bos_terminalde_geri_alinacak_islem_yok(self):
        with self.assertRaises(GeriAlinamazHatasi):
            self.terminal.geri_al()

    def test_islem_gecmisi_sirayla_tutulur(self):
        self.terminal.calistir(UrunEkleKomutu(self.siparis, Urun("Pide", 150)))
        self.terminal.geri_al()
        self.terminal.calistir(UrunEkleKomutu(self.siparis, Urun("Tost", 60)))
        gecmis = self.terminal.gecmis()
        self.assertEqual(len(gecmis), 3)
        self.assertIn("Pide eklendi", gecmis[0])
        self.assertTrue(gecmis[1].startswith("Geri alındı"))
        self.assertIn("Tost eklendi", gecmis[2])


if __name__ == "__main__":
    unittest.main()
