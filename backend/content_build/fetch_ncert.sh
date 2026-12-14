#!/usr/bin/env bash
# Build-time only: download the rationalised NCERT chapter PDFs (official ncert.nic.in textbook files) used to read
# each chapter's section headings (subtopics). Never runs inside the app. Resumable; files go to $OUT (default /tmp/ncert).
# ncert.nic.in serves files in pieces, so every file is resumed until it reaches its Content-Length.
set -u
OUT="${OUT:-/tmp/ncert}"
mkdir -p "$OUT"
books="keph1:7 keph2:7 leph1:8 leph2:6 kech1:6 kech2:3 lech1:5 lech2:5 kemh1:14 lemh1:6 lemh2:7 kebo1:19 lebo1:13"
fetch_book() {
  b="$1"
  code="${b%%:*}"; n="${b##*:}"
  for k in $(seq 1 "$n"); do
    i=$(printf "%02d" "$k")
    f="$OUT/${code}${i}.pdf"; url="https://ncert.nic.in/textbook/pdf/${code}${i}.pdf"
    want=""
    for t in 1 2 3 4 5; do
      want=$(curl -skI -m 30 -A "Mozilla/5.0" "$url" | tr -d '\r' | awk -F': ' 'tolower($1)=="content-length"{print $2}' | tail -1)
      [ -n "$want" ] && break
    done
    for try in $(seq 1 12); do
      have=$(stat -c %s "$f" 2>/dev/null || echo 0)
      [ -n "$want" ] && [ "$have" = "$want" ] && break
      curl -skL -m 120 -A "Mozilla/5.0" -C - -o "$f" "$url" >/dev/null 2>&1
    done
    echo "$code$i want=$want have=$(stat -c %s "$f" 2>/dev/null || echo 0)"
  done
}
for b in $books; do fetch_book "$b" & done
wait
