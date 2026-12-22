import unittest

from restoran.katalog import (
    UrunBulunamadiHatasi,
    aile_menusu,
    kombo_menuler,
    numarali_menu,
    ogrenci_menusu,
    urun_bul,
)


class KatalogTestleri(unittest.TestCase):
    def test_urun_adiyla_bulunur(self):
        self.assertEqual(urun_bul("Künefe").fiyat, 110)

    def test_menude_olmayan_urun_hata_verir(self):
        with self.assertRaises(UrunBulunamadiHatasi):
            urun_bul("Hamburger")

    def test_aile_menusu_diger_kombolardan_olusur(self):
        aile = aile_menusu()
        # (2 x 103,5 + 337,5 + 112,5) x 0,95
        self.assertEqual(aile.toplam_fiyat(), 624.15)
        self.assertEqual(len(aile.ogeler), 4)
        self.assertEqual(len(aile.icerik()), 9)

    def test_her_kombo_parcalarindan_ucuzdur(self):
        for kombo in kombo_menuler():
            with self.subTest(kombo=kombo.ad):
                tek_tek = sum(urun.fiyat for urun in kombo.icerik())
                self.assertLess(kombo.toplam_fiyat(), tek_tek)

    def test_kombolar_her_seferinde_yeni_olusturulur(self):
        ilk, ikinci = ogrenci_menusu(), ogrenci_menusu()
        ilk.ekle(urun_bul("Çay"))
        self.assertEqual(len(ikinci.icerik()), 2)

    def test_menude_kombolar_urunlerden_sonra_gelir(self):
        kategoriler = [kategori for kategori, _ in numarali_menu()]
        self.assertEqual(kategoriler[0], "Çorbalar")
        self.assertEqual(kategoriler[-4:], ["Kombo Menüler"] * 4)


if __name__ == "__main__":
    unittest.main()
