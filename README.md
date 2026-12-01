# NutriFill – Bütçe-Besin Motoru Prototipi (v0.1)

NutriFill, üniversite öğrencilerinin kampüs çevresinde bütçesine uygun ve besleyici yemeği bulmasını sağlayacak konum tabanlı bir mobil uygulamadır. Öğrenci harcamak istediği tutarı ve mesafeyi girer; uygulama ona mekânları değil, bu koşullara uyan yemekleri fiyatı ve tahmini besin değeriyle listeler.

Bu depo, uygulamanın arkasında çalışacak **Bütçe-Besin Motoru**nun ilk prototipini içerir. Mobil uygulamanın kendisi henüz geliştirilmedi; bu kod, motorun temel fikrinin uçtan uca çalıştığını göstermek ve ilk sorunları ortaya çıkarmak için yazıldı.

> **Uyarı:** Bu prototipteki besin değerleri yaklaşık genel değerlerdir; tarif gramajları ve fiyatlar temsilîdir. Sonuçlar gerçek yemekleri yansıtmaz ve tıbbi ya da beslenme önerisi değildir.

## Ne yapıyor?

Prototip üç adımı gösterir:

1. **Fiş satırı eşleştirme:** "TVK PLV" gibi kısaltılmış bir fiş satırını, kısaltma sözlüğü ve bulanık eşleştirme (`difflib`) ile kanonik bir yemeğe ("Tavuk pilav") bağlar. Benzerlik eşiğin altındaysa kullanıcıdan teyit istenir.
2. **Belirsizlik aralıklı besin tahmini:** Her yemeğin tarif şablonu, bileşenlerini gram aralıklarıyla (en az, en olası, en çok) tanımlar. Monte Carlo simülasyonu bu aralıklardan 10.000 kez örnek çeker ve sonucu tek sayı yerine aralık olarak verir: medyan (P10–P90).
3. **Risk farkında öneri sıralaması:** Fiyat da son görüldüğü tarihten bu yana geçen süreye ve gıda enflasyonuna göre bir aralık olarak modellenir. Yemekler, ortalama değere göre değil, **bütçe içinde kalma ve protein hedefini tutturma olasılığına** göre sıralanır. Karşılaştırma için ortalama "protein/TL" ile yapılan naif sıralama da gösterilir.

## Çalıştırma

Python 3.8 veya üzeri ve NumPy gerekir.

```bash
pip install numpy
python nutrifill_prototip.py
```

## Örnek çıktı

```
1) Fiş satırı eşleştirme
   TVK PLV      → Tavuk pilav  (benzerlik 1.00)
   MRCMK CRB    → Mercimek çorbası  (benzerlik 1.00)
   ET DNR DRM   → Et döner dürüm  (benzerlik 1.00)
   LHMCN        → Lahmacun  (benzerlik 1.00)
   HMBRGR MN    → Hamburger menü  (benzerlik 1.00)
   KUNEFE       → eşleşme yok → kullanıcı teyidi  (benzerlik 0.29)

2–3) Kullanıcı: bütçe 200 TL, protein hedefi ≥25 g
Yemek                   kcal (P10–P90)         protein g          fiyat TL  ort.prot/TL  P(bütçe&hedef)
Tavuk pilav              560 (506–616)        34 (28–40)     153 (151–155)        0.222            0.98
Mercimek çorbası         376 (334–418)        14 (13–16)        91 (90–91)        0.159            0.00
Et döner dürüm           536 (482–593)        31 (27–35)     198 (193–202)        0.158            0.74
Lahmacun                 349 (314–384)        19 (16–21)     113 (111–115)        0.166            0.00
Hamburger menü         1043 (962–1132)        41 (38–45)     182 (181–184)        0.225            1.00
```

## İlk bulgular

Prototipin ilk çalıştırması, sonraki sürümde çözülecek iki sorunu ortaya çıkardı:

- **Yalnızca proteine bakan sıralama hatalı sonuç veriyor.** Hamburger menü, yaklaşık 1.040 kcal olmasına rağmen birinci sıraya çıktı. Skorun enerji, doymuş yağ ve lif dengesini de içermesi gerekiyor.
- **Aralıklar gerçekçi olamayacak kadar dar.** Bileşen gramajları birbirinden bağımsız çekildiği için uç değerler birbirini dengeliyor. Gerçekte büyük bir porsiyonda tüm bileşenler birlikte artar; bu yüzden ortak bir "porsiyon çarpanı" eklenecek.

## Sınırlılıklar

- `BESIN` tablosundaki değerler 100 g başına yaklaşık genel değerlerdir; **TürKomp** (Ulusal Gıda Kompozisyon Veri Tabanı) değerleriyle değiştirilecektir.
- Tarif şablonlarındaki gram aralıkları temsilîdir ve henüz bir diyetisyen tarafından gözden geçirilmemiştir.
- Menüdeki fiyatlar ve "kaç gün önce görüldü" bilgisi örnek amaçlıdır.
- Yalnızca beş yemek ve iki besin öğesi (enerji ve protein) modellenmiştir.
- Fiş okuma (OCR) bu prototipte yoktur; eşleştirme zaten metne dönüştürülmüş fiş satırlarıyla çalışır.

## Yol haritası

- [ ] Besin değerlerini TürKomp ile değiştirmek
- [ ] Ortak porsiyon çarpanı ile bileşenler arası korelasyon
- [ ] Enerji, protein, lif ve doymuş yağı birleştiren denge puanı
- [ ] Kampüs çevresinde en sık satılan ~100 yemeklik kanonik liste ve tarif şablonları
- [ ] 5–10 mekândan alınan tarif ve gramajlarla 50–100 yemeklik referans veri seti; diyetisyen hesabına göre hata ölçümü ve yalnızca dil modeli / doğrudan TürKomp eşleştirmesiyle karşılaştırma
- [ ] Güven aralıklarının kalibrasyon testi (P10–P90 aralığının gerçek değeri ~%80 oranında kapsayıp kapsamadığı)
- [ ] Mekân tarifi ve kullanıcı porsiyon geri bildirimleriyle aralığın güncellenmesi
- [ ] Fiş fotoğraflarından OCR ile satır okuma ve fiyat anomali kontrolü

## Proje hakkında

NutriFill, İstanbul Üniversitesi Yönetim Bilişim Sistemleri Bölümü'nde Doç. Dr. Emre Akadal danışmanlığında yürütülen bir bitirme projesi olarak başladı ve bir girişime dönüştürülmesi hedefleniyor.

- Deniz Tutar – Kurucu, ürün ve mobil uygulama
- Serdar Can Balkı – Backend ve veri altyapısı

İletişim: deniztutar524@gmail.com
