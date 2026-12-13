# Türk kanalı adlandırma standardı

Mevcut ve yeni Türk kanallarında gösterim adı, doğrulanmış yayıncı adı ile ölçülen çözünürlük etiketinden oluşur. Yayıncı adı Türkçe büyük harfle yazılır. Örneğin `i → İ` ve `ı → I`. Kalite etiketi adın sonunda bir kez yer alır. Örnekler: `STAR TV FULL HD`, `ATV SD`, `STAR HD`.

Etiket aynı yayın adresi ve aynı program için FFmpeg ile başarıyla çözülen video örneğinin ölçülen yüksekliğine dayanır. Depodaki `v2/package2_sample_review.py` kabulünde iki bağımsız örneğin düşük ölçümü esas alınır.

| Ölçülen video yüksekliği | Etiket |
| --- | --- |
| 2160 satır ve üzeri | 4K |
| 1080–2159 satır | FULL HD |
| 720–1079 satır | HD |
| 720 satırın altı | SD |

Yayın adı, URL, katalog veya HLS bildirimindeki çözünürlük tek başına ölçüm kanıtı sayılmaz. Ölçüm eksikse etiket ataması bekler. Kanalın resmî adındaki marka öğeleri korunur. Üretim playlistine ad yazımı mevcut yetkili OWNER işleminden geçer.
