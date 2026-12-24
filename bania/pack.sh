#!/bin/sh
# Складывает готовый сайт и настройки в архив: ./pack.sh /куда/bania-site.zip
cd "$(dirname "$0")" && T=$(mktemp -d) && cp -r dist "$T/site" && cp server/config.example.php "$T/bania-config.php" && cp server/УСТАНОВКА.md "$T/" && (cd "$T" && zip -qr out.zip site bania-config.php УСТАНОВКА.md) && cp "$T/out.zip" "$1" && ls -la "$1"
