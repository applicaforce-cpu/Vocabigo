#!/bin/bash
# StuckFlow: her videonun EN GÜNCEL hâlini (vNN/StuckFlow vNN.mp4, ardından seri 3: kNN/StuckFlow kNN.mp4) tek bir bölünmüş zip'te toplar. Hiçbir video silinmez.
# Sıkıştırmasız (stored) ve sıralı yazıldığı için yeni videolar sona eklenir; eski parçalar değişmez.
set -e
cd "$(dirname "$0")"
rm -f zip/StuckFlow-tum-videolar.z?? zip/StuckFlow-tum-videolar.zip
{ ls v[0-9][0-9]/"StuckFlow v"[0-9][0-9].mp4 | sort; ls k[0-9][0-9]/"StuckFlow k"[0-9][0-9].mp4 2>/dev/null | sort; } > zip/liste.txt
zip -q -0 -X -s 90m zip/StuckFlow-tum-videolar.zip -@ < zip/liste.txt
ls -la zip
