for p in classXI/physics/kelm102 classXI/physics/kelm107 classXI/physics/kelm109 classXI/physics/kelm114 classXI/chemistry/kelm202 classXII/physics/lelm302 classXII/physics/lelm312 classXII/physics/lelm315 classXII/physics/lelm316 classXII/physics/lelm317; do
  f=$(basename $p)
  ts=$(curl -s -m 60 "https://web.archive.org/cdx/search/cdx?url=ncert.nic.in/pdf/publication/sciencelaboratorymanuals/$p.pdf&output=txt&fl=timestamp&filter=statuscode:200&filter=mimetype:application/pdf" | head -3 | tr '\n' ' ')
  for t in $ts; do curl -sL -m 120 -o $f.pdf "https://web.archive.org/web/${t}id_/https://ncert.nic.in/pdf/publication/sciencelaboratorymanuals/$p.pdf"; file -b $f.pdf | grep -q PDF && break; curl -sL -m 120 -o $f.pdf "https://web.archive.org/web/${t}id_/http://ncert.nic.in/pdf/publication/sciencelaboratorymanuals/$p.pdf"; file -b $f.pdf | grep -q PDF && break; sleep 3; done
  file -b $f.pdf | grep -q PDF && pdftotext -layout $f.pdf $f.txt && echo "$f ok" || echo "$f MISSING ($ts)"; sleep 4
done
