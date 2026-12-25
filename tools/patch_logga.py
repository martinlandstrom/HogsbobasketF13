"""Byter den lilla inbakade loggan i sidhuvudet mot vektorn logga.svg. Idempotent. Kör efter att index.html byggts om."""
import re, sys
F = sys.argv[1]; p = open(F, encoding='utf-8').read()
if 'src="logga.svg"' in p: print('redan'); sys.exit(0)
p, n = re.subn(r'src="data:image/webp;base64,[^"]+"( alt="Högsbo Basket")', r'src="logga.svg"\1', p)
assert n == 1, n
open(F, 'w', encoding='utf-8').write(p); print('ok')
