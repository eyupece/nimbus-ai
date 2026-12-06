# Çalışma kuralları

Nimbus'ta kod ya da donanım değiştirirken uyulan üç kural. Kim değiştirirse değiştirsin (insan ya da yapay zekâ ajanı)
aynısı geçerli.

## 1. Kimlik açık olsun: kart, ortam, sürüm

- "ESP32" yazmak yetmez. Kart, modül, PlatformIO ortamı, çekirdek ve kütüphane sürümleri
  [`donanim/KART.md`](donanim/KART.md)'de yazılı; değişiklik oradan başlar.
- Sürümler sabittir: `platformio.ini` içinde `@x.y.z`, `requirements.txt` içinde `==`. Test bunu kontrol eder.
- Sürüm yükseltmek ayrı bir iştir: tek paket değişir, testler + `./n esp32-yukle --sadece-derle` + kısa konuşma
  denenir, KART.md güncellenir, ayrı commit atılır.

## 2. Uydurma yok: pin ve donanım bilgisi kaynaklı

- Bir pin, voltaj ya da modül davranışı ancak **kaynağıyla** (datasheet, kartın resmi kılavuzu, ürün sayfası ya da
  multimetre ölçümü) KART.md'ye yazıldıktan sonra koda girer.
- Emin olunmayan bilgi 🔲 ile işaretlenir ve kart gelince doğrulanır; tahmin "doğru" diye yazılmaz.
- `tests/test_pinler.py`: koddaki pinler KART.md tablosuyla ve BAGLANTI.md ile aynı mı, yasak pin (açılış, USB,
  PSRAM, UART0) kullanılmış mı diye bakar. Pin değiştiren üç dosyayı birlikte değiştirir.

## 3. Hata çıkınca: sadece bozuk yeri düzelt

1. **Önce durum:** değişiklikten önce `./n test` yeşil olmalı. Değilse önce o düzeltilir, yeni işe başlanmaz.
2. **Hatayı yakala:** mümkünse hatayı tekrarlayan küçük bir test yaz (önce kırmızı).
3. **En küçük düzeltme:** sadece hatanın olduğu fonksiyona dokun. Çalışan kısımda "madem buradayım" temizliği,
   yeniden adlandırma ya da yeniden düzenleme yapılmaz; gerekiyorsa ayrı iş, ayrı commit.
4. **Tekrar dene:** tüm testler + ilgiliyse `./n esp32-yukle --sadece-derle` ve senaryolar.
5. **Ayrı commit:** bir commit = bir düzeltme. Bozulursa sadece o geri alınır (`git revert <commit>`).
6. **Donanımda da aynı:** BAGLANTI.md'de bir adım biter, ✅ kontrolü geçer, sonra sonraki adım. Bir şey bozulursa
   son eklenen kablo/parça sökülür; çalışan kısma dokunulmaz.

Çalışır durumdaki her önemli nokta etiketlenir (`git tag faz2-calisan-ses` gibi); en kötü durumda oraya dönülür.
