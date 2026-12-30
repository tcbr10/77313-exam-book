"""Generate parts/90-appendix.tex: index of all exam questions -> recipes / full examples, + errata box."""
import re, glob, os, collections
ROOT = os.path.dirname(os.path.abspath(__file__))
ID = re.compile(r'(20[0-2]\d)([AB])-Q(\d)')
full = collections.defaultdict(list)    # qid -> [example numbers]
recs = collections.defaultdict(list)    # qid -> [recipe numbers]
for f in sorted(glob.glob(os.path.join(ROOT, 'parts', '[1-8]*.tex'))):
    rec, k = None, 0
    for line in open(f, encoding='utf8'):
        m = re.search(r'\\recipe\{(\d+)\}', line)
        if m: rec, k = m.group(1), 0
        if rec is None: continue
        ex = re.search(r'\\begin\{rexample\}\{(.*)', line)
        if ex:
            k += 1
            for q in ID.finditer(ex.group(1)):
                qid = f'{q.group(1)}{q.group(2)}-Q{q.group(3)}'
                if f'{rec}.{k}' not in full[qid]: full[qid].append(f'{rec}.{k}')
        for q in ID.finditer(line):
            qid = f'{q.group(1)}{q.group(2)}-Q{q.group(3)}'
            if rec not in recs[qid]: recs[qid].append(rec)
# the complete list of questions from the catalogs
allq = set(recs)
for f in glob.glob(os.path.join(ROOT, 'catalog', '*.md')):
    for line in open(f, encoding='utf8'):
        m = re.match(r'### (20[0-2]\d)([AB])-Q(\d)', line)
        if m: allq.add(f'{m.group(1)}{m.group(2)}-Q{m.group(3)}')
exams = collections.defaultdict(list)
for q in allq: exams[q.split('-')[0]].append(q)
order = sorted(exams, key=lambda e: (-int(e[:4]), e[4]))
ASSAF = {'2023', '2024', '2025'}
out = [r'\clearpage\section{נספח: אינדקס מבחני 2007–2025 ותיקוני טעויות}\markboth{נספח}{}',
       r'לכל שאלת מבחן: המתכונים שבהם היא מופיעה, והדוגמה שבה היא \textbf{פתורה במלואה} (אם יש). שאלה בלי דוגמה מלאה מופיעה בטבלת ״מבחנים נוספים״ של המתכון, עם התשובה הסופית. מבחני אסף מסומנים $\star$.',
       r'\par\medskip{\small\renewcommand{\arraystretch}{1.1}']
cells = []
for e in order:
    y, mo = e[:4], ('א׳' if e[4] == 'A' else 'ב׳')
    star = r' $\star$' if y in ASSAF else ''
    rows = []
    for q in sorted(exams[e], key=lambda s: int(s[-1])):
        r = ', '.join(rf'\rrefs{{{x}}}' for x in recs.get(q, [])) or '—'
        fx = ', '.join(rf'\hyperref[ex:{x}]{{{x}}} \,(עמ׳ \pageref{{ex:{x}}})' for x in full.get(q, [])) or '—'
        rows.append(rf'{q[-1]} & {r} & {fx}\\\hline')
    cells.append(r'\begin{minipage}[t]{0.485\linewidth}\textbf{' + f'{y} מועד {mo}' + star + r'}\par\vspace{1pt}'
                 r'\begin{tabular}{|c|p{0.36\linewidth}|p{0.42\linewidth}|}\hline'
                 r'\thead{ש׳} & \thead{מתכונים} & \thead{דוגמה מלאה}\\\hline' + '\n' + '\n'.join(rows) +
                 r'\end{tabular}\end{minipage}')
for i in range(0, len(cells), 2):
    out.append(cells[i] + (r'\hfill ' + cells[i + 1] if i + 1 < len(cells) else '') + r'\par\medskip')
out.append('}')
out.append(open(os.path.join(ROOT, 'errata.tex'), encoding='utf8').read())
open(os.path.join(ROOT, 'parts', '90-appendix.tex'), 'w', encoding='utf8').write('\n'.join(out) + '\n')
missing = sorted(q for q in allq if not recs.get(q))
print(len(allq), 'questions;', sum(1 for q in allq if full.get(q)), 'with full example; not referenced anywhere:', ' '.join(missing))
