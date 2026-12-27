"""Metin. '|' = 0,45 sn, '||' = 0,85 sn durak (altyazida gorunmez)."""
# (sahne, ses oncesi sn, ses sonrasi sn, [(ingilizce, turkce)])
SCENES = [
 ("hook", 1.3, 0.4, [("What if that ground simply wasn't there tomorrow?", "Peki yarın o zemin yerinde olmasaydı?")]),
 ("astronaut", 0.3, 0.5, [("People have walked on the Moon, and looked back from it towards home.", "İnsanlar Ay'da yürüdü ve oradan dönüp evine baktı."),
                          ("Now | take it away.", "Şimdi onu ortadan kaldırın.")]),
 ("space", 0.4, 0.5, [("In an instant, the Moon is gone.", "Ay bir anda yok oluyor."),
                      ("No explosion. No debris. || Only absence.", "Patlama yok, enkaz yok. Yalnızca yokluk."),
                      ("But Earth doesn't know yet.", "Ama Dünya henüz bilmiyor.")]),
 ("moon_ocean", 0.5, 0.8, [("For about 1.3 seconds, || nothing changes.", "Yaklaşık 1,3 saniye boyunca hiçbir şey değişmiyor."),
                           ("Then the light goes out, | and the golden path across the sea disappears.", "Sonra ışık sönüyor ve denizdeki altın yol siliniyor."),
                           ("So how dark is the night now?", "Peki gece şimdi ne kadar karanlık?")]),
 ("milkyway", 0.5, 0.6, [("Far darker. | Yet the stars remain, easier to see than before.", "Çok daha karanlık. Ama yıldızlar yerinde; artık daha kolay görünüyorlar."),
                         ("The sea, however, has noticed something else.", "Deniz ise başka bir şeyi fark etti.")]),
 ("coast", 0.4, 0.6, [("The tides don't stop.", "Gelgitler bitmiyor."),
                      ("The Sun pulls on the oceans too, about half as strongly as the Moon did.", "Güneş de denizleri çekiyor; etkisi Ay'ınkinin kabaca yarısı."),
                      ("But the water no longer rises and falls as far. || For life on the shore, that matters.", "Ama sular artık o kadar yükselip alçalmıyor. Kıyıdaki yaşam için bu önemli.")]),
 ("storm", 0.4, 0.6, [("Many creatures have built their lives around that rhythm.", "Pek çok canlı hayatını bu ritme göre kurdu."),
                      ("When it weakens, their world changes. | Some are only just hatching.", "Ritim zayıflayınca dünyaları değişiyor. Bazıları daha yumurtadan yeni çıkıyor.")]),
 ("turtles", 0.4, 0.8, [("Young sea turtles head for the brighter horizon over the ocean.", "Yavru deniz kaplumbağaları denizin daha aydınlık ufkuna yöneliyor."),
                        ("That difference may largely survive without the Moon.", "Bu fark Ay olmasa da büyük ölçüde sürebilir."),
                        ("The greater danger || is our own light.", "Asıl tehlike bizim yaktığımız ışıklar.")]),
 ("aurora", 0.4, 0.6, [("Overhead, something carries on as before.", "Yukarıda ise bir şey eskisi gibi sürüyor."),
                       ("The aurora is lit by particles from the Sun. It never needed the Moon. || Earth's balance might.", "Kutup ışıkları Güneş'ten gelen parçacıklarla oluşuyor; Ay'a hiç ihtiyaç duymadı. Dünya'nın dengesi ise duyabilir.")]),
 ("tilt", 0.6, 1.8, [("Over very long spans, Earth's tilt could wander more.", "Çok uzun sürelerde Dünya'nın eksen eğikliği daha fazla oynayabilir."),
                     ("How much? Early studies predicted wild swings. Later ones found something more limited.", "Ne kadar? İlk çalışmalar büyük sapmalar öngördü; sonrakiler daha sınırlı buldu."),
                     ("|| The question is still open.", "Soru hâlâ açık.")]),
]
# yalnizca seslendirme icin okunus duzeltmeleri (altyazi degismez)
SAY = {"1.3": "one point three", "NOAA": "Noah"}
