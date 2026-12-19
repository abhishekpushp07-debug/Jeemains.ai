B=https://web.archive.org/web
get() { f=$(basename $1); [ -s $f ] && return; curl -sL -m 120 -o $f "$B/2021id_/http://ncert.nic.in/pdf/publication/sciencelaboratorymanuals/$1"; if ! file -b $f | grep -q PDF; then rm -f $f; curl -sL -m 120 -o $f "$B/2021id_/https://ncert.nic.in/pdf/publication/sciencelaboratorymanuals/$1"; fi; file -b $f | grep -q PDF && pdftotext -layout $f ${f%.pdf}.txt 2>/dev/null; sleep 2; }
for n in $(seq -w 1 14); do get classXI/physics/kelm1$n.pdf; done
for n in $(seq -w 1 17); do get classXII/physics/lelm3$n.pdf; done
for n in $(seq -w 1 8); do get classXI/chemistry/kelm20$n.pdf; done
for n in $(seq -w 1 12); do get classXII/chemistry/lelm1$n.pdf; done
