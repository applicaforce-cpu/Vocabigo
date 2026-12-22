#!/bin/bash
# StuckFlow: tüm videoları (son sürümler + arsiv/) tek bir bölünmüş zip'te toplar. Hiçbir video silinmez.
# Sıkıştırmasız (stored) ve sıralı yazıldığı için yeni videolar sona eklenir; eski parçalar değişmez.
set -e
cd "$(dirname "$0")"
rm -f zip/StuckFlow-tum-videolar.z?? zip/StuckFlow-tum-videolar.zip
find v[0-9][0-9] -name "*.mp4" -not -path "*/assets/*" -not -path "*/node_modules/*" -not -path "*/.hyperframes/*" | sort > zip/liste.txt
zip -q -0 -X -s 90m zip/StuckFlow-tum-videolar.zip -@ < zip/liste.txt
ls -la zip
