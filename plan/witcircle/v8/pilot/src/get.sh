# NCERT Exemplar (Biology XI) for the pilot: 05 Morphology of Flowering Plants, 17 Breathing and Exchange of Gases, 23 answers.
for c in keep405 keep417 keep423; do
  for t in 1 2 3 4 5 6; do
    curl -sk -A "Mozilla/5.0" -o $c.pdf --max-time 240 https://ncert.nic.in/pdf/publication/exemplarproblem/classXI/biology/$c.pdf
    python3 -c "import pdfplumber; p=pdfplumber.open('$c.pdf'); t='\n'.join((x.extract_text() or '') for x in p.pages); open('$c.txt','w').write(t); print('$c', len(p.pages), len(t))" && break
    sleep 5
  done
done
echo DONE
