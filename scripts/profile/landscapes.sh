#!/bin/sh
# Renders the desert landscapes into public/bg (about a minute).
set -e
cd "$(dirname "$0")"; mkdir -p public/bg
node dune.cjs hero2:dawn:2538:3030:1.1:0.03:11.2 hero2-front:dawn:3384:4040:1.1:0.03:11.2:-.95:7 hero-ph:dawn:1020:2460:1.1:0.03:48.9 hero2-ph-front:dawn:2040:4920:1.1:0.03:48.9:-.95:7
node dune.cjs calliq:noon:1692:1040:0.9:-0.02:2.2 ist:sea:1692:1080:0.9:-0.02:5.5 contact:dusk2:1692:920:0.9:0.2:14.3 contact-ph:dusk2:1020:1200:0.9:0.17:14.3
node dune.cjs klaros:gold:1020:810:1.0:-0.03:12.9 aviation:plum:1020:810:0.5:-0.03:4.6 gco:indigo:1020:810:0.6:-0.03:11.2 halla:dusk:1020:810:0.6:-0.03:7.1 medluxe:ivory:1020:810:0.7:-0.03:9.8
python3 soften.py public/bg
