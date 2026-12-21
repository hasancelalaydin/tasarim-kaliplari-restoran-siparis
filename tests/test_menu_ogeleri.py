import unittest

from restoran.menu_ogeleri import GecersizKomboHatasi, KomboMenu, MenuOgesi, Urun


class CompositeTestleri(unittest.TestCase):
    def setUp(self):
        self.lahmacun = Urun("Lahmacun", 90)
        self.ayran = Urun("Ayran", 25)
        self.kunefe = Urun("Künefe", 110)
        # Öğrenci Menüsü: Lahmacun + Ayran, %10 kombo indirimi
        self.ogrenci = KomboMenu("Öğrenci Menüsü", indirim_orani=0.10)
        self.ogrenci.ekle(self.lahmacun).ekle(self.ayran)

    def test_tek_urun_kendi_fiyatini_ve_kendini_verir(self):
        self.assertEqual(self.lahmacun.toplam_fiyat(), 90)
        self.assertEqual(self.lahmacun.icerik(), [self.lahmacun])
        self.assertEqual(self.lahmacun.satirlar(), ["Lahmacun - 90 TL"])

    def test_kombo_fiyati_parcalardan_indirimle_hesaplanir(self):
        self.assertEqual(self.ogrenci.parcalarin_toplami(), 115)
        self.assertEqual(self.ogrenci.toplam_fiyat(), 103.5)

    def test_kombo_icine_kombo_konabilir(self):
        aile = KomboMenu("Aile Menüsü", indirim_orani=0.05)
        aile.ekle(self.ogrenci).ekle(self.ogrenci).ekle(self.kunefe)
        # (103,5 + 103,5 + 110) x 0,95
        self.assertEqual(aile.toplam_fiyat(), 301.15)
        self.assertEqual(
            [u.ad for u in aile.icerik()],
            ["Lahmacun", "Ayran", "Lahmacun", "Ayran", "Künefe"],
        )

    def test_urun_ve_kombo_ayni_sekilde_kullanilir(self):
        sepet: list[MenuOgesi] = [self.kunefe, self.ogrenci]
        self.assertEqual(sum(oge.toplam_fiyat() for oge in sepet), 213.5)
        self.assertEqual(sum(len(oge.icerik()) for oge in sepet), 3)

    def test_indirimsiz_kombo_parcalarin_toplamidir(self):
        tatli_cay = KomboMenu("Tatlı + Çay").ekle(self.kunefe).ekle(Urun("Çay", 15))
        self.assertEqual(tatli_cay.toplam_fiyat(), 125)

    def test_kombo_kendini_iceremez(self):
        with self.assertRaises(GecersizKomboHatasi):
            self.ogrenci.ekle(self.ogrenci)

    def test_ust_menu_alt_menunun_icine_eklenemez(self):
        aile = KomboMenu("Aile Menüsü").ekle(self.ogrenci)
        with self.assertRaises(GecersizKomboHatasi):
            self.ogrenci.ekle(aile)
        self.assertEqual(len(self.ogrenci.ogeler), 2)

    def test_kombodan_oge_cikarilir(self):
        self.ogrenci.cikar(self.ayran)
        self.assertEqual(self.ogrenci.icerik(), [self.lahmacun])
        with self.assertRaises(GecersizKomboHatasi):
            self.ogrenci.cikar(self.kunefe)

    def test_satirlar_agac_gibi_girintili_yazilir(self):
        aile = KomboMenu("Aile Menüsü").ekle(self.ogrenci).ekle(self.kunefe)
        self.assertEqual(
            aile.satirlar(),
            [
                "Aile Menüsü - 213.5 TL (3 ürün)",
                "  Öğrenci Menüsü - 103.5 TL (2 ürün, %10 kombo indirimi)",
                "    Lahmacun - 90 TL",
                "    Ayran - 25 TL",
                "  Künefe - 110 TL",
            ],
        )

    def test_gecersiz_indirim_orani_kabul_edilmez(self):
        with self.assertRaises(ValueError):
            KomboMenu("Bedava Menü", indirim_orani=1)
        with self.assertRaises(ValueError):
            KomboMenu("Zamlı Menü", indirim_orani=-0.1)


if __name__ == "__main__":
    unittest.main()
