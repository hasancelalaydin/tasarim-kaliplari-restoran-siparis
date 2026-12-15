import unittest

from restoran.defter import SiparisBulunamadiHatasi, SiparisDefteri
from restoran.fabrika import GelAlOlusturucu, MasaOlusturucu, PaketServisOlusturucu


class SingletonTestleri(unittest.TestCase):
    def setUp(self):
        SiparisDefteri.sifirla()

    def test_her_cagrida_ayni_defter_doner(self):
        self.assertIs(SiparisDefteri.ornek(), SiparisDefteri.ornek())
        self.assertIs(SiparisDefteri(), SiparisDefteri.ornek())

    def test_numaralar_tum_turlerde_sirali_ve_tekrarsiz(self):
        paket = PaketServisOlusturucu("Adres").yeni_siparis("A")
        gel_al = GelAlOlusturucu().yeni_siparis("B")
        masa = MasaOlusturucu(4).yeni_siparis("C")
        self.assertEqual([paket.no, gel_al.no, masa.no], [1, 2, 3])

    def test_olusturulan_siparis_deftere_islenir(self):
        siparis = GelAlOlusturucu().yeni_siparis("B")
        defter = SiparisDefteri.ornek()
        self.assertEqual(len(defter), 1)
        self.assertIs(defter.bul(siparis.no), siparis)

    def test_olmayan_numara_hata_verir(self):
        with self.assertRaises(SiparisBulunamadiHatasi):
            SiparisDefteri.ornek().bul(99)

    def test_aktif_siparisler_bitenleri_icermez(self):
        teslim = GelAlOlusturucu().yeni_siparis("A")
        teslim.urun_ekle("Tost", 60)
        teslim.hazirla()
        teslim.teslim_et()
        iptal = MasaOlusturucu(2).yeni_siparis("B")
        iptal.iptal_et()
        acik = PaketServisOlusturucu("Adres").yeni_siparis("C")
        self.assertEqual(SiparisDefteri.ornek().aktif_siparisler(), [acik])

    def test_durum_ozeti(self):
        birinci = GelAlOlusturucu().yeni_siparis("A")
        birinci.urun_ekle("Tost", 60)
        birinci.hazirla()
        GelAlOlusturucu().yeni_siparis("B")
        GelAlOlusturucu().yeni_siparis("C")
        self.assertEqual(
            SiparisDefteri.ornek().durum_ozeti(), {"Hazırlanıyor": 1, "Alındı": 2}
        )

    def test_sifirlaninca_yeni_gun_birden_baslar(self):
        GelAlOlusturucu().yeni_siparis("A")
        SiparisDefteri.sifirla()
        siparis = GelAlOlusturucu().yeni_siparis("B")
        self.assertEqual(siparis.no, 1)
        self.assertEqual(len(SiparisDefteri.ornek()), 1)


if __name__ == "__main__":
    unittest.main()
