# MADSC55 TV V2 — 1 NUMARALI DEĞİŞMEZ KURAL

Kullanıcının açık ve özel talimatı olmadan ana IBO playlistine **hiçbir değişiklik yapılamaz**.

Korunan dosya: `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8`

- Kanal ekleme, silme, değiştirme, yeniden adlandırma, taşıma **YASAK**.
- Kategori ekleme, silme, yeniden adlandırma, sıralama değiştirme **YASAK**.
- Favoriler, favori sıralaması, yedekler, yayın URL'leri, kanal kimlikleri ve logo URL'leri **KORUNUR**.
- EPG adresi dahil playlist başlığı ve tüm baytlar **KORUNUR**.
- Keşif, EPG ve logo otomasyonları yalnızca kendi çıktılarında çalışabilir; ana playlisti değiştiremez.
- Yeni bulunan kanallar yalnızca ayrı aday raporuna yazılabilir. Otomatik canlıya alma **YASAK**.
- Kullanıcının açık izni olmadan korunan dosyada GitHub API, Actions, bot, betik veya insan aracılığıyla yazma işlemi yapılmaz.
- Eski depoları silmek bu kuralı değiştirmez.

Bu dosya bir politika kaydıdır; GitHub dal koruması veya teknik yazma engeli yerine geçmez.

## Yeni kanal kabul kuralı

- Dünya çapında keşfedilen yeni kanalların **tek hedef kategorisi**: `📦 YEDEKLER`.
- Amaç: Kullanıcının IBO Player'da gerçekten çalışıp çalışmadıklarını denemesi.
- Kullanıcı açıkça ekleme talimatı vermedikçe **ana playlistin YEDEKLER kategorisine bile otomatik ekleme yapılmaz**. Önce ayrı aday/test listesinde sunulur.
- Kullanıcı açıkça eklenmesini istediğinde yalnızca onayladığı adaylar YEDEKLER'e eklenir; diğer kategorilere ve mevcut kayıtlara dokunulmaz.
- Test sonucu ve sonrasındaki taşıma/silme işlemleri de ayrıca kullanıcı onayı gerektirir.

## Kullanıcı talimatıyla düzenleme — 15 Kasım 2026

Bu koruma, kullanıcının **açık ve somut talimatıyla** yapılan değişiklikleri yasaklamaz. Kullanıcı kanal sıralaması, kategori sırası, kategori ekleme/silme, kanalın birden fazla kategoriye kopyalanması veya YEDEKLER'den onaylı çalışan kanalların ilgili kategorilere aktarılması talimatı verebilir. Talimat yalnızca adı geçen kanal/kategori ve istenen işlemi kapsar; genel otomatik yazma izni değildir.

Zorunlu işlem sırası: (1) kullanıcı talimatını ve kapsamını kaydet, (2) ana listenin değişiklik öncesi SHA-256 yedeğini al, (3) aynı isimli farklı akışları URL/tvg-id/logo ile ayırt et, (4) yalnız onaylanan değişikliği PR dalında yap, (5) kayıtların, diğer kategorilerin ve URL'lerin korunmasını otomatik test et, (6) GitHub koruma kontrolleri başarılı olursa PR üzerinden birleştir, (7) cihazda oynatma kabulünü ayrıca doğrula. Otomatik keşif bu yetkiyi kullanamaz.

**Teknik durum:** Mevcut güvenlik kapısı yalnız YEDEKLER içi yeniden sıralamaya izin veriyor. Kullanıcı onaylı kategori/kanal düzenlemeleri için dar kapsamlı, denetlenebilir PR onay mekanizması geliştirilip test edilene kadar bu metin tek başına teknik engeli kaldırmaz.

## Dar kapsamlı yayın sağlığı istisnası — 15 Aralık 2026

OWNER Madsc55, yanlış alarm riskini azaltmak ve bozulan yayınları silmeden korumak için GitHub App + A modelini onayladı. Bu politika tek başına teknik yazma izni değildir. İlk aşamada yayıncı kapalıdır. Ayrı incelenmiş PR ile yalnız salt okunur dry-run başlatılabilir; taşıma önerisi yayıncısı en az 14 günlük dry-run ve kesin cihaz kabulü sonrasında açık OWNER onayı olmadan etkinleştirilemez.

- Salt okunur tarama; geçmiş yalnız doğrulanmış MAIN çalıştırmalarından alınır. Artifact'lar 90 günlük geçici taşıyıcıdır; doğrulanmış, yalnız host/hash içeren geçmiş süre sonundan önce kalıcı ve bütünlüğü doğrulanabilir depoya aktarılmalıdır. Kalıcı geçmiş doğrulanana kadar aday üretimi kapalıdır. Eksik/bozuk geçmiş aday üretmez. En az üç ayrı ardışık takvim günü aynı kesin hata (HTTP 404/410, boş veya HTML manifest); OK/UNCERTAIN sıfırlar. DNS, bağlantı, 401/403/429/SSL/zaman aşımı kesin hata değildir; UNCERTAIN sayılır. Karantinadaki kaydın üç ardışık ayrı gün OK olması yalnız geri yükleme raporu üretir.
- Haftada en fazla bir PR, en fazla 10 kayıt; 10 üstünde dur. Favoriler, Favoriler 1/2, yabancı arşiv ve çalışan son alternatif korunur. Geri alma yalnız rapor.
- Yalnız `command/ibo-auto-*` dalında, mevcut komut motoru ve yetki manifesti ile ⚠️ ÇALIŞMAYANLAR hedefli taşıma önerisi. MAIN'e doğrudan yazma, otomatik merge, bypass, silme, ekleme, URL/kimlik/logo/ad değişikliği yasak. Sıra ve kategori sayaçları doğrulanır; toplam kayıt, 22 parça, EPG/XMLTV korunur.
- App yalnız bu depoya kurulur; contents/pull requests write ve zorunlu metadata read dışında izin yok. Anahtar secret olarak tutulur; log/rapor/PR içinde bulunmaz. Raporlar host-only, kayıt hash'i, hata günü, alternatif durumu ve geri alma yolu içerir; yurt dışı IP uyarısı zorunlu.
- MAIN koruması değişmez; App bypass alamaz. Sunucu tarafında MAIN yazma engeli doğrulanmadan yayıncı etkinleştirilemez. OWNER PR'ı inceler ve kendisi merge eder. Kesin İBO Player cihaz onayı tamamlanmadan hiçbir kanal silinmez veya taşınmaz.
- Günlük tarama önerisi ayrı workflow incelemesinde kesinleştirilir; haftalık değerlendirme cron'u `23 5 * * 1`. Dünya keşfi ve saatlik otomasyon kapalı kalır.
