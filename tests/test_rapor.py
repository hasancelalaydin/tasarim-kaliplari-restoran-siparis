import unittest

from restoran.defter import SiparisDefteri
from restoran.rapor import GunSonuRaporu
from restoran.sistem import RestoranSistemi


class GunSonuRaporuTestleri(unittest.TestCase):
    def setUp(self):
        SiparisDefteri.sifirla()
        self.sistem = RestoranSistemi(gozlemciler=[], saat=lambda: 12)

    def siparis(self, *urunler):
        no = self.sistem.gel_al_siparisi_ac("Ali")
        for ad in urunler:
            self.sistem.urun_ekle(no, ad)
        return no

    def test_kombodaki_urunler_satisa_eklenir(self):
        self.siparis("Öğrenci Menüsü", "Lahmacun")
        self.siparis("Lahmacun")
        rapor = self.sistem.gun_sonu_raporu()
        self.assertEqual(rapor.cok_satanlar(), [("Lahmacun", 3), ("Ayran", 1)])

    def test_iptal_edilen_siparis_satistan_sayilmaz(self):
        self.siparis("Pide")
        self.sistem.iptal_et(self.siparis("Künefe"))
        rapor = self.sistem.gun_sonu_raporu()
        self.assertEqual(rapor.cok_satanlar(), [("Pide", 1)])
        self.assertEqual(rapor.tur_adetleri(), {"Gel-Al": 1})
        self.assertEqual(rapor.siparis_sayisi, 2)

    def test_tahsilat_odeme_yontemine_gore_ayrilir(self):
        self.sistem.kartla_ode(self.siparis("Pide"))
        self.sistem.kartla_ode(self.siparis("Lahmacun"))
        self.sistem.nakit_ode(self.siparis("Künefe"))
        rapor = self.sistem.gun_sonu_raporu()
        self.assertEqual(rapor.tahsilatlar(), {"Kredi kartı": 240, "Nakit": 110})
        self.assertEqual(rapor.toplam_tahsilat(), 350)

    def test_odendikten_sonra_iptal_edilen_siparis_iadeye_yazilir(self):
        no = self.siparis("Pide")
        self.sistem.nakit_ode(no)
        self.sistem.iptal_et(no)
        rapor = self.sistem.gun_sonu_raporu()
        self.assertEqual(rapor.iade_edilecek(), 150)
        self.assertIn("İade edilecek: 150.00 TL", rapor.satirlar())

    def test_odenmeyen_siparisler_listelenir(self):
        self.sistem.nakit_ode(self.siparis("Pide"))
        self.siparis("Çay")
        self.siparis()  # boş siparişin ödemesi beklenmez
        rapor = self.sistem.gun_sonu_raporu()
        self.assertEqual(rapor.odenmeyen_siparisler(), [2])
        self.assertIn("Ödemesi alınmayan siparişler: #2", rapor.satirlar())

    def test_siparissiz_gunde_rapor(self):
        self.assertEqual(GunSonuRaporu([]).satirlar(), ["Bugün sipariş alınmadı."])


if __name__ == "__main__":
    unittest.main()
