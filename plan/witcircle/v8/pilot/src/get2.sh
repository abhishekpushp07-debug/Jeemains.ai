# NCERT Exemplar for the Physics and Chemistry pilot chapters: Physics XI ch 3 Motion in a Straight Line, Chemistry XI unit 4 Chemical Bonding.
for u in physics/keep303 chemistry/keep504; do
  c=$(basename $u)
  for t in 1 2 3 4 5 6; do
    curl -sk -A "Mozilla/5.0" -o $c.pdf --max-time 240 https://ncert.nic.in/pdf/publication/exemplarproblem/classXI/$u.pdf
    python3 -c "import pdfplumber; p=pdfplumber.open('$c.pdf'); t='\n'.join((x.extract_text() or '') for x in p.pages); open('$c.txt','w').write(t); print('$c', len(p.pages), len(t))" && break
    sleep 5
  done
done
echo DONE
