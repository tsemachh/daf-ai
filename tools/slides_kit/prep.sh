#!/bin/bash
# usage: prep.sh <staged pdf> <slug><daf>
W=${SL:-/home/claude/sl}; d=$W/$2; mkdir -p $d && cp "$1" $d/deck.pdf && pdftoppm -r 80 -png $d/deck.pdf $d/s && (cd $d && pdfimages -png deck.pdf i) && echo $2 $(ls $d/s-*.png | wc -l) "$(pdftotext -l 1 $d/deck.pdf - | head -2 | tr '\n' ' ')"
