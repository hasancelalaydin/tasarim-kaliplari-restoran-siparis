import unittest

from restoran.defter import SiparisDefteri
from restoran.fabrika import GelAlOlusturucu, PaketServisOlusturucu
from restoran.fis import fis_satirlari
from restoran.indirim import FiyatHesaplayici, KuponIndirimi, OgrenciIndirimi
from restoran.katalog import ogrenci_menusu, urun_bul


class FisTestleri(unittest.TestCase):
    def setUp(self):
        SiparisDefteri.sifirla()

    def tutar(self, satirlar, baslik):
        """Verilen başlıkla başlayan hesap satırındaki tutarı döner."""
        for satir in satirlar:
            if satir.startswith(baslik):
                return float(satir.split()[-2])
        self.fail(f"Fişte '{baslik}' satırı yok.")

    def test_kombo_fiste_icindekilerle_gorunur(self):
        siparis = GelAlOlusturucu().yeni_siparis("Ali")
        siparis.oge_ekle(ogrenci_menusu())
        satirlar = fis_satirlari(siparis, FiyatHesaplayici())
        sira = satirlar.index("Öğrenci Menüsü - 103.5 TL (2 ürün, %10 kombo indirimi)")
        self.assertEqual(satirlar[sira + 1:sira + 3], ["  Lahmacun - 90 TL", "  Ayran - 25 TL"])

    def test_indirim_ve_teslimat_ayri_satirlarda(self):
        siparis = PaketServisOlusturucu("Kampüs Cad. 5").yeni_siparis("Ayşe")
        siparis.oge_ekle(urun_bul("Lahmacun"))
        siparis.oge_ekle(urun_bul("Ayran"))
        satirlar = fis_satirlari(siparis, FiyatHesaplayici(OgrenciIndirimi()))
        self.assertIn("Adres: Kampüs Cad. 5", satirlar)
        self.assertEqual(self.tutar(satirlar, "Ara toplam"), 115.0)
        self.assertEqual(self.tutar(satirlar, "Öğrenci indirimi"), -17.25)
        self.assertEqual(self.tutar(satirlar, "Teslimat ücreti"), 30.0)
        self.assertEqual(self.tutar(satirlar, "Ödenecek"), 127.75)

    def test_kupon_ara_toplamdan_fazla_dusulmez(self):
        siparis = GelAlOlusturucu().yeni_siparis("Ali")
        siparis.oge_ekle(urun_bul("Çay"))
        satirlar = fis_satirlari(siparis, FiyatHesaplayici(KuponIndirimi(tutar=50)))
        self.assertEqual(self.tutar(satirlar, "Kupon"), -15.0)
        self.assertEqual(self.tutar(satirlar, "Ödenecek"), 0.0)

    def test_odenen_siparisin_fisinde_odenen_tutar_yazar(self):
        siparis = GelAlOlusturucu().yeni_siparis("Ali")
        siparis.oge_ekle(urun_bul("Pide"))
        siparis.odenen_tutar = 150.0
        satirlar = fis_satirlari(siparis, FiyatHesaplayici())
        self.assertEqual(self.tutar(satirlar, "Ödendi"), 150.0)
        self.assertFalse(any(s.startswith("Ödenecek") for s in satirlar))

    def test_bos_siparis_belirtilir(self):
        siparis = GelAlOlusturucu().yeni_siparis("Ali")
        self.assertIn("(ürün yok)", fis_satirlari(siparis, FiyatHesaplayici()))


if __name__ == "__main__":
    unittest.main()
