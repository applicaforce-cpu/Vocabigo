# StuckFlow: tüm videolar tek zip'te

- Arşiv 90 MB'lık parçalara bölünmüş tek bir zip: `StuckFlow-tum-videolar.z01`, … ve `StuckFlow-tum-videolar.zip`.
- Açmak için **tüm parçaları aynı klasöre indir** ve `.zip` dosyasını aç (Windows: 7-Zip; Mac: The Unarchiver ya da Keka).
- Komut satırı: `zip -s 0 StuckFlow-tum-videolar.zip --out tek.zip && unzip tek.zip`
- İçinde her videonun yalnızca **en güncel hâli** var (`vNN/StuckFlow vNN.mp4`). Eski sürümler zip'e girmez ama silinmez; `vNN/arsiv/` klasörlerinde durur. `liste.txt` içeriği gösterir.
- Hiçbir video silinmez. Her yeni videodan sonra `../zip-guncelle.sh` çalıştırılır ve yeni video zip'e eklenir.
