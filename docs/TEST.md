# Test Dokümanı

Testler Python'un standart `unittest` modülüyle yazılmıştır; ek kurulum gerekmez.

## Çalıştırma

Proje klasöründe:

```bash
python -m unittest discover -s tests -v
```

Beklenen sonuç: `Ran 103 tests ... OK`

Tek bir dosyayı çalıştırmak için, örneğin: `python -m unittest discover -s tests -p test_durum.py -v`

## Test Kapsamı

| Dosya | Kalıp | Test sayısı | Kontrol edilenler |
| --- | --- | --- | --- |
| `tests/test_fabrika.py` | Factory Method | 4 | Her oluşturucu kendi sipariş türünü üretir; paket servis adres ve teslimat ücreti taşır; gel-al ve masa kurye gerektirmez; oluşturucu gözlemcileri siparişe bağlar. |
| `tests/test_durum.py` | State | 7 | Paket servisin tam akışı; gel-al siparişin yola çıkmadan teslimi; kuryesiz teslim, yoldaki siparişin iptali ve hazırlanan siparişe ürün eklenmesinin reddedilmesi; boş siparişin hazırlanamaması; iptal edilen siparişin ilerleyememesi. |
| `tests/test_odeme.py` | Adapter | 5 | Adaptörlerin ortak arayüzü uygulaması; başarılı kart ödemesi; kart bilgisi yoksa red; kapıda ödemede kayıt açılması; sıfır tutarın reddi. |
| `tests/test_indirim.py` | Strategy | 6 | İndirimsiz, öğrenci, kupon ve saatlik kampanya hesapları; stratejinin çalışma anında değişmesi; teslimat ücretinin indirimden sonra eklenmesi. |
| `tests/test_bildirim.py` | Observer | 4 | Her durum değişikliğinde müşteri, mutfak ve kuryeye bildirim gitmesi; kuryenin gel-al siparişini dinlememesi; çıkarılan gözlemcinin bildirim almaması; mutfağın kombo menünün içindeki ürünleri adetleriyle görmesi. |
| `tests/test_defter.py` | Singleton | 7 | Her çağrıda aynı defterin dönmesi; numaraların tüm sipariş türlerinde sıralı ve tekrarsız verilmesi; oluşturulan siparişin deftere işlenmesi; olmayan numarada hata; açık sipariş listesine teslim ve iptal edilenlerin girmemesi; durum özeti; yeni günde numaranın 1'den başlaması. |
| `tests/test_komut.py` | Command | 18 | Ürün eklemenin ve çıkarmanın geri alınması; geri almanın sondan başa ilerlemesi; siparişte olmayan ürünün çıkarılamaması; indirim geri alınınca önceki stratejinin dönmesi; ödenen siparişin indiriminin değişmemesi; mutfağa gönderme, teslim ve iptalden sonra geri alınamaması; reddedilen komutun ve reddedilen ödemenin geçmişe yazılmaması; ödemenin indirimli tutardan alınması; aynı siparişin iki kez, boş ya da iptal edilmiş siparişin hiç ödenememesi; paket servisin kuryeye verilip teslim edilmesi; gel-al siparişinin kuryeye verilememesi; kombo menünün tek ürün gibi eklenip çıkarılması; boş terminalde geri alma; işlem geçmişinin sırası. |
| `tests/test_menu_ogeleri.py` | Composite | 10 | Tek ürünün kendi fiyatını ve kendini vermesi; kombo fiyatının parçalardan kombo indirimiyle hesaplanması; kombo içine kombo konması ve içeriğin tek ürünlere açılması; ürün ve kombonun aynı şekilde kullanılması; indirimsiz kombo; kombonun kendini ya da üst menüsünü içerememesi; kombodan öğe çıkarma; satırların ağaç gibi girintili yazılması; geçersiz indirim oranı. |
| `tests/test_katalog.py` | Composite | 6 | Ürünün adıyla bulunması; menüde olmayan üründe hata; Aile Menüsü'nün diğer kombolardan oluşması ve fiyatı; her kombonun parçalarından ucuz olması; komboların her seferinde yeni oluşturulması; menüde komboların ürünlerden sonra gelmesi. |
| `tests/test_fis.py` | Composite + Strategy | 5 | Kombonun fişte içindekilerle görünmesi; indirim ve teslimatın ayrı satırlarda yazılması; kuponun ara toplamdan fazla düşülmemesi; ödenen siparişte ödenen tutar; boş sipariş. |
| `tests/test_sistem.py` | Facade | 11 | Paket siparişinin tek sınıf üzerinden baştan sona yürütülmesi; siparişlerin ortak deftere yazılması; kombo ve tek ürünün adıyla eklenmesi; geri alma; siparişin türüne göre sıradaki adımın seçilmesi; kapanan siparişin listede kalıp açık sayılmaması; her siparişin indiriminin ayrı olması; listelenen her indirimin seçilebilmesi; ödemeden sonra indirimin değişmemesi; bütün hataların ortak türden olması; mutfak bildirimi. |
| `tests/test_rapor.py` | Gün sonu raporu (Composite + Facade) | 6 | Kombodaki ürünlerin satışa eklenmesi; iptal edilen siparişin satıştan sayılmaması; tahsilatın ödeme yöntemine göre ayrılması; ödendikten sonra iptal edilen siparişin iadeye yazılması; ödenmeyen siparişler; siparişsiz gün. |
| `tests/test_konsol.py` | Konsol menüsü (Facade Client) | 14 | Menüden masa siparişi açılıp ürün eklenmesi, geri alınması, mutfağa gönderilmesi ve ödenmesi; paket servisin indirimli ödenip kuryeye verilmesi ve teslimi; saatlik kampanya; geçersiz seçimlerde programın durmaması; sipariş seçilmeden ürün eklenememesi; boş siparişin mutfağa gönderilememesi; kombo menünün seçilmesi; ödemeden sonra ürün ve indirimin değiştirilememesi; açık siparişler arasında seçim; iptal onayı; teslim edilmiş ama ödenmemiş siparişin sonradan ödenmesi; listeden ürün çıkarma; gün sonu raporunun menüden görülmesi; giriş kapanınca gün sonu raporuyla çıkış. Menü klavye yerine verilen girdilerle çalıştırılır. |

## Örnek Hesaplar

| Sipariş | Strateji | Ara toplam | Ödenecek |
| --- | --- | --- | --- |
| Pide 150 + Künefe 110 (gel-al) | İndirim yok | 260 TL | 260 TL |
| Aynı sipariş | Öğrenci (%15) | 260 TL | 221 TL |
| Aynı sipariş | Kupon 50 TL (200 TL üstü) | 260 TL | 210 TL |
| Aynı sipariş | Saatlik kampanya (%20, saat 15) | 260 TL | 208 TL |
| Aile Menüsü (gel-al) | Kombo indirimi (%5) | 657 TL | 624,15 TL |
| Lahmacun 90 + Ayran 25 (paket) | Öğrenci (%15) + 30 TL teslimat | 115 TL | 127,75 TL |
