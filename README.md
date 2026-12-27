# Çakır’ın Mekanı

[English](README.en.md)

Blackjack, Avrupa ruleti ve yazı tura aynı hayali puan bakiyesini kullanır. Başlangıç bakiyesi 1.000 puandır. Gerçek para, ödeme ve para çekme yoktur.

![Hayali puanlarla rulet masası](screenshot.png)

## Hemen oyna

[cakir_casino/Cakir.html](cakir_casino/Cakir.html) dosyasını indirip tarayıcıda aç. İnternet, Python ve hesap gerekmez. Bu sürümde oyunlar JavaScript ile çalışır. Sayfayı yenilediğinde puanlar ve geçmiş sıfırlanır.

## Yerel hesap ve kalıcı geçmiş

Python 3.11 veya daha yeni bir sürümle proje klasöründen çalıştır.

```sh
python -m cakir_casino.web
```

Windows’ta gerekirse `python` yerine `py -3` kullan. Ek paket gerekmez. Tarayıcı otomatik açılmazsa terminaldeki 127.0.0.1 adresini aç. Bir takma ad ve yalnızca bu oyun için oluşturduğun bir parola ile **Kayıt ol** düğmesine bas. Sonraki açılışlarda **Giriş yap** düğmesini kullan. Sunucuyu Ctrl+C ile kapat.

Tarayıcı ve terminal aynı dizinden çalıştırıldığında aynı SQLite veritabanını kullanır. Oturumları ayrıdır. Tamamlanan turlar `.cakir_casino/` altında saklanır. Konumu `CAKIR_CASINO_HOME` ile değiştirebilirsin. Açık blackjack eli oturum sona erdiğinde kaybolur. Uygulama tek cihazda yerel kullanım içindir.

## Oyunlar

- **Blackjack** · Kart dağıt, ardından kart çek veya kal. Krupiye 17’de durur. Doğal blackjack 3:2 kazandırır.
- **Rulet** · Kırmızı veya siyah 1:1, sıfır 35:1 kazandırır.
- **Yazı tura** · Yazı veya tura seçip jetonu at. Doğru tahmin 1:1 kazandırır. Aynı ekranda üç oyunun son beş sonucunu, puan değişimini ve tur sonu bakiyesini görebilirsin.

Tarayıcıda her tur 10 puandır. Üst şeritten sesi, temayı ve dili değiştirebilirsin. Animasyonlar cihazın hareket azaltma ayarına uyar.

## Terminal ve testler

```sh
python -m pip install -e ".[dev]"
python -m cakir_casino --help
python -m pytest
```

Windows’ta terminal karakterleri bozuksa `python -X utf8 -m pytest` kullan. Testler geçici dizinlerde sentetik hesaplarla çalışır.

İlk yönetici isteğe bağlıdır. `python -m cakir_casino setup-admin` komutunu çalıştır ve istemleri izle. Yönetici varsa komut ikinci bir yönetici oluşturmaz. Yeni kurulumlarda hazır hesap yoktur. Eski veritabanları otomatik değiştirilmez. Önceki varsayılan hesabı taşımamak için yeni bir veri dizini seç.

## Lisans

Kod ve belgeler [MIT Lisansı](LICENSE) kapsamındadır. Üçüncü taraf bileşenlerin kendi lisansları geçerlidir.
