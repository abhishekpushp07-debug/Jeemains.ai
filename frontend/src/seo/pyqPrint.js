// SEO Phase 1 · pocket 11 (7 Dec 2026): "Save as PDF" of a PYQ paper after the free sign-in. The browser's own print-to-PDF of the
// paper's public questions, maths already drawn; nothing is made on the server. Only #pyq-print prints (seo.css @media print).
import {printOf} from './pyqMarkup';

export async function printPaper(paper) {
  document.getElementById('pyq-print')?.remove();
  const box = document.createElement('div');
  box.id = 'pyq-print';
  box.className = 'pyq-print';
  box.setAttribute('data-testid', 'pyq-print');
  box.innerHTML = printOf(paper);
  document.body.appendChild(box);
  const pictures = [...box.querySelectorAll('img')].map(i => (i.decode ? i.decode().catch(() => null) : null));
  await Promise.race([Promise.all(pictures), new Promise(r => setTimeout(r, 4000))]);
  document.body.classList.add('pyq-printing');
  const done = () => {
    document.body.classList.remove('pyq-printing');
    box.remove();
    window.removeEventListener('afterprint', done);
  };
  window.addEventListener('afterprint', done);
  window.print();
}
