# SVG Çevirici

**Türkçe** | [English](README.en.md)

Resimleri sade, düz renkli ve gerçek vektör SVG dosyasına çeviren ücretsiz Windows programı.

PNG, JPG, WebP ve BMP açar. Yakın tonlu bölgeleri birleştirdiği için on binlerce küçük parça yerine az sayıda, düzenlemesi kolay şekil üretir. Çevirme işlemi kendi bilgisayarında yapılır, program internete bağlanmaz.

![Programın ekran görüntüsü](gorseller/ekran.png)

## Özellikler

- Öncesi ve sonrası yan yana, fare tekerleğiyle yakınlaştırma
- Hazır ayarlar: Çizgi Roman, Detaylı, Çok Sade, Logo
- **Yüzü Koru:** Kutu çizdiğin yer detaylı kalır, gerisi sadeleşir
- Sadelik, renk sayısı, leke ve kenar temizleme ayarları
- Türkçe ve İngilizce: sağ üstteki düğmeyle değişir
- Son kullandığın ayarları hatırlar

## Kurulum

1. PowerShell'i aç, Python'u kur. Zaten kuruluysa bu adımı atla:

   ```
   winget install -e --id Python.Python.3.13
   ```

2. PowerShell'i kapatıp yeniden aç, gerekli araçları kur:

   ```
   py -m pip install vtracer==1.0.0 pillow numpy opencv-python-headless
   ```

3. Bu sayfada yeşil **Code** düğmesine, sonra **Download ZIP**'e bas. ZIP'i bir klasöre çıkar.
4. `SVG_Cevirici.pyw` dosyasına çift tıkla.

## Kullanım

1. **Resim Seç** ile resmini aç.
2. Bir hazır ayar seç ya da kaydıraçları kendin ayarla.
3. Yüz gibi detaylı kalmasını istediğin bir yer varsa **Yüzü Koru**'ya bas, soldaki resimde üstüne kutu çiz.
4. **Çevir**'e bas, sonucu beğenince **SVG Kaydet** de.

## Bilmen gerekenler

- İlk çevirme bir dakikayı bulabilir. Ayar değiştirip tekrar çevirmek genelde birkaç saniye sürer.
- Pencere kısa süre "Yanıt vermiyor" diyebilir, kapatma.
- En iyi sonuç çizgi roman, logo ve düz renkli çizimlerde çıkar. Fotoğraflarda sonuç zayıf olabilir.
- Şeffaf arka plan şimdilik beyaz olur.
- Uzun kenarı 1024 pikselden büyük resimler işlenirken bu boya küçültülür.

## Yol haritası

Sırada ne olduğunu [YOL_HARITASI.md](YOL_HARITASI.md) dosyasında, sürümlerde neyin değiştiğini [DEGISIKLIKLER.md](DEGISIKLIKLER.md) dosyasında görebilirsin. Plan arasında Adobe Illustrator bağlantısı da var.

## Hata ve öneri

Üstteki **Issues** sekmesinden yazabilirsin. Hata bildirirken ekran görüntüsünü ve kullandığın ayarları eklersen çözmek kolaylaşır.

## Lisans ve teşekkür

Kod [MIT lisansı](LICENSE) ile açık kaynaktır: kullanabilir, değiştirebilir ve paylaşabilirsin.

Program şu açık kaynak araçları kullanır: [VTracer](https://github.com/visioncortex/vtracer), [OpenCV](https://opencv.org), [NumPy](https://numpy.org), [Pillow](https://python-pillow.org).

Kod, yapay zeka (Claude) yardımıyla yazıldı.
