"""Split K. M. Ganguli's Mahabharata (18 books) into one file per section.
usage: python3 split_text.py <KMGanguli dir> <out dir>  -> out/<book>/<NNN>.txt + index.csv"""
import os, re, sys, csv
src, out = sys.argv[1], sys.argv[2]
rows = []
for b in range(1, 19):
    txt = open(f'{src}/{b:02d}.txt', encoding='utf-8', errors='replace').read()
    parts = re.split(r'\n(?=SECTION [IVXLCDM]+\b)', txt)
    if len(parts) < 3: parts = re.split(r'\n(?=\d{1,3}\n\n)', txt)  # books 8-11,16-18 use bare numbers
    os.makedirs(f'{out}/{b:02d}', exist_ok=True)
    n = 0
    for p in parts[1:]:
        n += 1
        open(f'{out}/{b:02d}/{n:03d}.txt', 'w').write(p.strip() + '\n')
        rows.append((b, n, p.split('\n', 1)[0].strip(), len(p.split())))
csv.writer(open(f'{out}/index.csv', 'w')).writerows([('book', 'n', 'heading', 'words')] + rows)
for b in range(1, 19):
    r = [x for x in rows if x[0] == b]; print(b, len(r), sum(x[3] for x in r))
