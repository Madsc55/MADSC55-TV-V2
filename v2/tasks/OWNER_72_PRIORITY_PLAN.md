# OWNER — 72 maddelik öncelikli çalışma planı (2026-12-07, #1125 sonrası)

Bu kayıt sahibin 72 maddelik güncel listesini ve toplu PR emrini uygular. Eski kanıtlar korunur; tamamlanmış alt işler tekrar edilmez. 72 numara sabittir; yeni sayım veya sahte kapanış yoktur.

## Yürütme sırası

1. Paket 1 (1–16): kaynak kurulumu, adaptörler, hedefli sorgular, ortak keşif motoru.
2. Paket 2 (17–24): yetki, güncellik, toparlanma, resume, ortak havuz, arşiv/mükerrer koruması, otomatik ekleme ve saatlik üretim kabulü için hazırlık.
3. Paket 3 (25–32): büyük harf, isim temizliği, zorunlu Türk kanal logosu, OWNER kanal/kategori komutları ve kayıpsız geri yükleme.
4. Paket 4 (33–41): İBO sayaç/eksik/önbellek/favori, arşivler, S3 geri yükleme, 1000/2000/2500 test paketleri.
5. Paket 6 (61–66): kurulum öncesi test, güvenlik, bütünlük ve görev defteri denetimi; nihai üretim kabulü bu aşamada kapatılmaz.
6. Paket 5 (42–46): ancak sistem kurulumu tamamlandıktan sonra hedef kanal keşfi ve yetkili ekleme; mevcut aşama kilitleri korunur.
7. Paket 5 (47–60): Bölüm 1 kabulü ve ayrı açık OWNER emrinden sonra gerçek AV, dil, kalite, alternatifler, sağlık ve kanıt.
8. Paket 6 (61–66): nihai üretim kabulü, #905 ancak gerçek kanıt ile kapanır.
9. Paket 8 (72): Bölüm 1 kabulü ve açık Bölüm 2 emri sonrası yetkili YouTube relay.
10. Paket 7 (67–71): EPG/EPG amaçlı TVG-ID beklemede; ayrı OWNER emri olmadan açılmaz.

## Paket 1 ayrıntılı sıra

- 1: GitHub/Gist 6/6 sabit yayın dışı operasyon kanıtı mevcut; kapsam ve son kabul açık. Kurulum kanıtı tekrar edilmez.
- 2: GitLab açık depo, sabit revizyon, raw ve public proje Snippet kanıtları mevcut. OWNER GitHub Actions secret ekledi; #1125 manuel tanılama altyapısı MAIN'e birleşti. Yetkili genel liste ve kişisel sabit örnek kabulü henüz çalıştırılmadı. OWNER emriyle bu kabul sonraki uygun aşamaya ertelenir; sıradaki 3. maddeye geçilir. Tam kabul iddia edilmez.
- 3: Codeberg arama ve kota/erişim engeli yönetimi.
- 4: Gitea, Forgejo, Codefloe, NotABug, Disroot.
- 5: Bitbucket, SourceForge, SourceHut.
- 6: Hugging Face, GitFlic, GitVerse, Framagit, GitGud, Launchpad, Pagure.
- 7: Gitee ve Internet Archive.
- 8: GitHub Pages, GitLab Pages, Codeberg Pages, Cloudflare Pages.
- 9: Pastebin, Rentry, Dpaste.
- 10: Raw GitHub, GitHubusercontent, jsDelivr, Statically.
- 11: onaylı arama motorları ve API'leri.
- 12: resmi YouTube kaynak altyapısı.
- 13: resmi TV sitelerinin bağlantı sorunları.
- 14: hedefli IPTV/M3U/M3U8 kaynak siteleri.
- 15: IPTV-ORG, Free-TV/IPTV, Legal-IPTV, SphinxRoot.
- 16: ortak keşif motoru.

## Uygulama

Aynı sonuca hizmet eden açık PR’ların yalnızca güncel, kapsam içi değişiklikleri ortak dala alınır ve tek PR üzerinde birlikte test edilir. Önceki PR ancak değişikliğinin yeni PR’da eksiksiz karşılandığı doğrulandıktan sonra kapatılır. Sayı hedefi, ilgisiz veya kilitli işleri pakete katma gerekçesi değildir.

Aynı paket içindeki bağımsız eksikler ortak dalda toplanır; tek toplu PR hedeflenir. İki zorunlu kontrol aynı head üzerinde PASS vermeden merge yok. MAIN üzerindeki merge sonrası kontroller de doğrulanır. Erişim engeli kanıtla kaydedilir; kısıt aşılmaz. Geçici engeller diğer bağımsız kurulum işlerini durdurmaz. Eski durum kayıtları tarihsel kanıt olarak kalır; bu plan sıralama açısından güncel OWNER emridir.

Kanal araması ve medya istekleri kurulum tamamlanmadan başlatılmaz. Yalnız Türk/Türkî/diaspora Türkçe kapsam; genel IPTV sorgusu yok, hedefli Türk IPTV/TR IPTV/IPTV TR/Türkiye M3U/M3U8 sorguları korunur. Yabancı/radyo/şifreli/DRM hariç. Tek ana playlist, YEDEKLER sonu, Türk kanalı logosu zorunlu. Mevcut otomasyon korunur; yeni zamanlanmış otomasyon yok. Bölüm 2 kilidi korunur. Kurulum, bağlantı kabulü ve yayın kabulü ayrı kaydedilir.


## OWNER — 8 Aralık 2026 sistem öncelikli yeni çalışma sırası

2026-12-08 OWNER: önce sistem kurulumu; kanal taşıma, günlük YEDEKLER düzenleme, gerçek kanal araması ve medya testleri durur. Bölüm 2 ayrı açık emir olmadan başlamaz. EPG ve EPG amaçlı TVG-ID iptal. Mevcut playlist ve arşivler değişmez. 89 çalışma kalemi eski 72/60/63/34 numaralarının yerine yeni bir yürütme kırılımıdır, tarihsel kimlikler ve kanıtlar korunur; tamamlanan alt işler tekrarlanmaz. Kaynakların tam canlı kanal kabulü ikinci bölümde; kurulumda nötr kaynak bağlantısı, fixture ve offline test. Mevcut ortak URL'li kayıtlar silinmez; yeni keşifte normalize edilmiş aynı URL yasak. Farklı path/query korunur, fragment yok sayılır. Arşivlerin doğrulanmış tüm URL indeksleri olmadan ekleme yok. Yalnız yetkili açık Türk/Türkî/diaspora TV; radyo/yabancı/DRM yok. İki zorunlu kapı aynı head PASS olmadan merge yok. Yeni cron yok. #905 yalnız gerçek nihai kabul ile kapanır.

Açık işlerin güncel 89 kalemlik listesi: [OWNER_SYSTEM_FIRST_PLAN_20261208.md](OWNER_SYSTEM_FIRST_PLAN_20261208.md). Önce 1–62, sonra ayrı açık emirle 63–89. Bu yalnız plan kaydıdır; yeni teknik kabul veya kanal değişikliği değildir.
