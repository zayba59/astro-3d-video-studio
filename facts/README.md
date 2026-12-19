# Zayba Atlas

[Render paneli](https://github.com/zayba59/astro-3d-video-studio/actions/workflows/atlas.yml) üzerinden bir çalıştırmayı açın. Özet içindeki Video arşivi listesi o anda mevcut olan son çıktıları gösterir. ZIP içinde MP4 ve SRT bulunur. Arşivler en fazla 30 gün saklanır.

## Yeni video
Run workflow ile Dağlar, Çaplar, Uzaklıklar, Yıl süreleri veya En yeni veri seçilebilir. 720 veya 1080 piksel genişlik kullanılabilir. Görüntü 9×16, 24 fps, 60 saniyedir. Yer şekilleri ve gezegenler temsili modellerdir. Kürelerin büyüklükleri ölçekli değildir. Altyazılar cümle süresine göre yaklaşık zamanlanır.

Günlük görev, main dalında episodes/YYYY-MM-DD.json oluşturur. Bu dosyayı eklemek Atlas iş akışını başlatır. Tek seferde tek dosya ekleyin. İş akışı alfabetik olarak son JSON dosyasını okur. Yeni konular için 3D sütunlar değerle orantılıdır. Örnek veri episodes/0000-planet-years.json dosyasındadır. Her satırda isim, pozitif sayı, kısa açıklama, seslendirme cümlesi ve altı haneli renk kodu yer alır. 6–10 satırı küçükten büyüğe sıralayın.

## Ses
Google Cloud projesinde Cloud Text-to-Speech API'yi etkinleştirin. Anahtarı bu API ile sınırlayıp GitHub Actions repository secret olarak GOOGLE_TTS_KEY adıyla kaydedin. Faturalandırma ve kotaları kontrol edin. Anahtar yoksa Preview sürümü yalnızca sentezlenen sesleri içerir. Anahtar eklendikten sonra eski bölümleri elle tekrar çalıştırın. Ses isteği başarısız olursa işlem hata verir. Anahtarı dosyalara veya mesajlara eklemeyin.

## Kaynaklar
- [Türkiye'deki dağlar listesi](https://tr.wikipedia.org/wiki/Türkiye%27deki_dağlar_listesi) yan zirveler dahil, Cilo ve Uludoruk tek kayıt. 3.871 metre eşitliktir. Farklı dağ tanımları ve ölçümler sıralamayı değiştirebilir.
- [NASA Planetary Fact Sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/) yaklaşık ekvator çapları, yörünge uzaklıkları ve gün sayıları.

Sosyal ağlarda paylaşım bu iş akışının dışındadır. Üretimi durdurmak için Atlas günlük bilgi videosu görevini duraklatın.
