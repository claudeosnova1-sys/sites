#!/bin/sh
# Полная сборка: макет одним файлом и папка сайта для хостинга
cd "$(dirname "$0")" && python3 build.py && NODE_PATH=$(npm root -g) node static.js && python3 site.py && NODE_PATH=$(npm root -g) node prerender.js
