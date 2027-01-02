#!/usr/bin/env python3
"""Uppdaterar Lundaspelen 2027 i index.html. Alla kommandon kontrollerar siffrorna innan de skriver.

status                                         visar lagens matcher, vad som saknas och tabellerna
match LAG ID --sida home|away --resultat H-B FIL   lägger in spelad match (resultat i sidans ordning, hemma-borta).
     FIL: en händelse per rad: id;period;relativeTime;typ;side;value;homeScore;awayScore;playerNr;playerName;foulType
     Utan FIL sparas bara resultatet (används om matchloggen saknas eller inte går ihop).
tabell LAG 'lag|vinster|förluster|gjorda|insläppta|poäng' ...   grupptabellen i ordning
slutspel LAG 'ÅÅÅÅ-MM-DD|TT:MM|hall|motståndare|B-slutspel, kvartsfinal|match-id'   lägger till eller ändrar slutspelsmatch
slut LAG 'Trea i gruppen, semifinal i B-slutspelet'   när laget är färdigspelat
synk                                           lägger in färdiga matcher och tabeller från grenen synk (hämtade av GitHub)
kontroll                                       öppnar alla sidor i en webbläsare om playwright finns
LAG = 1, 2 eller 3 (våra, GU14). 4 = GU13 lag 1, 5 = GU13 lag 2, 6 = BU14: bara resultat och slutspel, visas i schemat."""
import json, re, sys, os, datetime, argparse
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')
s = open(P, encoding='utf-8').read()
def rad(namn):
    i = s.index(f'const {namn} = ') + len(f'const {namn} = '); return i, s.index(';\n', i)
def las(namn): a, b = rad(namn); return json.loads(s[a:b])
C, EV, X, TID = las('CUP27'), las('CUPEV'), las('CUPX'), las('CUPTID')
def stopp(t): sys.exit('STOPP, inget sparat: ' + t)
def spara():
    global s
    for n, d in (('CUP27', C), ('CUPEV', EV), ('CUPX', X), ('CUPTID', TID)):
        a, b = rad(n); s = s[:a] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[b:]
    nu = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
    s2, k = re.subn(r'(Källa: Lundaspelens spelschema och resultat\. Uppdaterad )[^<]*', lambda m: m[1] + f"{nu.day} {'jan feb mar apr maj jun jul aug sep okt nov dec'.split()[nu.month-1]} {nu.year} kl. {nu:%H.%M}.", s)
    assert k == 1; s = s2; open(P, 'w', encoding='utf-8').write(s); print('sparat')
def rest(m): return m.split('|')
def lag(x): return (C + X)[int(x) - 1]
def grupp(l): return [rest(m) for m in l['m'] if rest(m)[5].startswith('Grupp')]
def kort(full):
    """Samma kortnamn som resten av sidan: unikt förnamn i årets lag, annars förnamn + sista efternamnets initial."""
    a, b = rad('ALL'); A = json.loads(s[a:b].replace('<\\/', '</'))
    kn = {r['namn'] for k in ('rod', 'vit', 'region') for r in A[k]['spelare_match'] if r['hogsbo']}
    p = full.split(); t = [n for n in kn if n.split()[0].lower() == p[0].lower()]
    return t[0] if len(t) == 1 else f'{p[0]} {p[-1][0].upper()}.' if len(p) > 1 else full

def match(a):
    l = lag(a.lag); i = next((k for k, m in enumerate(l['m']) if rest(m)[6] == a.id), None)
    if i is None: stopp(f'match {a.id} finns inte hos {l["n"]}')
    hb = [int(x) for x in a.resultat.split('-')]; H = hb if a.sida == 'home' else hb[::-1]
    r = rest(l['m'][i]); r[4] = f'{H[0]}-{H[1]}'
    if a.fil:
        L, namn, sett = [], {}, set()
        for ln in open(a.fil, encoding='utf-8'):
            f = [x.strip() for x in ln.strip().split(';')]
            if len(f) < 5 or not f[0].isdigit() or f[0] in sett: continue
            sett.add(f[0]); f += [''] * (11 - len(f)); _, q, t, typ, side, v, hs, as_, nr, nm, ft = f[:11]
            sd = 'h' if side == a.sida else 'a'; nr = nr or 'x'
            if typ == 'MatchGoal':
                L.append((int(q), float(t), int(hs) + int(as_), sd + v + nr, (int(hs), int(as_)), sd, int(v)))
            elif 'Foul' in typ: L.append((int(q), float(t), None, sd + 'F' + nr + {'technical': 't', 'unsportsmanlike': 'u'}.get(ft, ''), None, sd, 0))
            elif 'Timeout' in typ: L.append((int(q), float(t), None, sd + 'Tx', None, sd, 0))
            else: continue
            if sd == 'h' and nr != 'x' and nm: namn[nr] = kort(nm)
        G = sorted((x for x in L if x[2] is not None), key=lambda x: x[2]); st = [0, 0]
        for g in G:   # varje mål ska följa på det förra, annars saknas händelser
            st[0 if (g[5] == 'h') == (a.sida == 'home') else 1] += g[6]
            if tuple(st) != g[4]: stopp(f'målen går inte ihop vid {g[4]}, räknat {tuple(st)}. Hämta loggen igen.')
        if st != hb: stopp(f'loggen slutar på {st}, resultatet är {hb}')
        if any(g[0] > 1 for g in L): 
            print('OBS förlängning, räknas in i halvlek 2'); L = [(min(x[0], 1),) + x[1:] for x in L]
        delar, tider, slut = [], [], (getattr(a, 'stopp', None) or '/').split('/')
        for q in (0, 1):
            res = sorted((x for x in L if x[0] == q and x[2] is not None), key=lambda x: x[2])
            for f in (x for x in sorted(L, key=lambda x: x[1]) if x[0] == q and x[2] is None):
                k = next((j for j, e in enumerate(res) if e[1] > f[1]), len(res)); res.insert(k, f)
            delar.append(' '.join(x[3] for x in res)); tider.append(' '.join(str(round(x[1] / 1000)) for x in res) + '/' + slut[q])
        EV[a.id] = ' | '.join(delar); TID[a.id] = ' | '.join(tider)
        for nr, nm in namn.items():
            if l['sp'].get(nr, nm) != nm: l['sp'][f'{nr}@{a.id}'] = nm; print('OBS nummer', nr, 'har haft olika spelare:', l['sp'][nr], nm)
            else: l['sp'][nr] = nm
        print('spelare:', namn)
    else: EV.pop(a.id, None); TID.pop(a.id, None)
    l['m'][i] = '|'.join(r); spara()

def tabell(a):
    if int(a.lag) > 3: stopp('lag 4 till 6 har ingen tabell på sidan')
    l = lag(a.lag); T = [x.split('|') for x in a.rader]
    if any(len(t) != 6 for t in T): stopp('varje rad ska ha 6 fält')
    if {t[0] for t in T} != {x.split('|')[0] for x in l['tb']}: stopp(f'lagnamnen ska vara {[x.split("|")[0] for x in l["tb"]]}')
    if sum(int(t[3]) - int(t[4]) for t in T): stopp('poängskillnaderna summerar inte till noll')
    me = next(t for t in T if t[0] == l['n']); sp = [tuple(map(int, m[4].split('-'))) for m in grupp(l) if m[4]]
    v = [sum(h > o for h, o in sp), sum(h < o for h, o in sp), sum(h for h, o in sp), sum(o for h, o in sp)]
    if v != list(map(int, me[1:5])): stopp(f'tabellen har {me[1:5]} men inlagda matcher ger {v}. Lägg in matcherna först.')
    l['tb'] = a.rader; spara()

def slutspel(a):
    l = lag(a.lag); r = a.rad.split('|')
    if len(r) != 6 or not re.fullmatch(r'2027-01-0[45]', r[0]) or not re.fullmatch(r'\d\d:\d\d', r[1]) or not re.match(r'[ABC]-slutspel, (åttondelsfinal|kvartsfinal|semifinal|final)$', r[4]): stopp('fel format')
    i = next((k for k, m in enumerate(l['m']) if rest(m)[6] == r[5]), None); res = rest(l['m'][i])[4] if i is not None else ''
    ny = '|'.join([r[0], r[1], r[2], r[3], res, r[4], r[5]])
    if i is None: l['m'].append(ny)
    elif l['m'][i] == ny: return print('oförändrat')
    else: l['m'][i] = ny
    l['m'].sort(); spara()

def slut(a): lag(a.lag)['slut'] = a.text; spara()

def status(a):
    for k, l in enumerate(C, 1):
        print(f"\nLAG {k} {l['n']} {l['g']}" + (f" SLUT: {l['slut']}" if l.get('slut') else ''))
        for m in l['m']:
            r = rest(m); print('  ', r[0], r[1], r[6], r[5], 'mot', r[3], '=', r[4] or 'EJ INLAGD', '' if not r[4] else 'med spelare' if r[6] in EV else 'SAKNAR SPELARE')
        print('   tabell:', l['tb'])
    for k, l in enumerate(X, 4):
        print(f"\nLAG {k} {l['k']} {l['n']} {l['g']} (bara i schemat)" + (f" SLUT: {l['slut']}" if l.get('slut') else ''))
        for m in l['m']: r = rest(m); print('  ', r[0], r[1], r[6], r[5], 'mot', r[3], '=', r[4] or 'EJ INLAGD')

def synk(a):
    import subprocess, tempfile
    def visa(f):
        r = subprocess.run(['git', 'show', 'origin/synk:' + f], capture_output=True, text=True, cwd=os.path.dirname(P)); return json.loads(r.stdout) if r.returncode == 0 else {}
    subprocess.run(['git', 'fetch', '-q', 'origin', 'synk'], cwd=os.path.dirname(P), check=True)
    ma, ti = visa('matcher-2027.json'), visa('lundaspelen-2027.json')
    def kor(*x): r = subprocess.run([sys.executable, os.path.abspath(__file__), *x], capture_output=True, text=True); print('  ', x[0], *x[1:3], '->', (r.stdout + r.stderr).strip()[-300:]); return r.returncode == 0
    IDS = ['88053272', '88053276', '89853298', '88053264', '88053268', '88053260']
    for k, l in enumerate(C + X, 1):
        T = ti.get('lag', {}).get(IDS[k - 1], {}); sidan = {rest(m)[6]: rest(m) for m in l['m']}
        for m in T.get('m', []):
            r = sidan.get(m['id'])
            if not r:
                if 'slutspel' in m['steg']: print(f"SLUTSPEL lag {k}: slutspel {k} '{m['d']}|{m['t']}|{m['hall']}|{m['mot']}|{m['steg']}|{m['id']}'")
                else: print(f"NY GRUPPMATCH lag {k}, lägg in i CUP27/CUPX: {m}")
            elif r[:3] != [m['d'], m['t'], m['hall']]: print(f"FLYTTAD lag {k} {m['id']}: {r[:3]} -> {m['d']} {m['t']} {m['hall']}")
            x = ma.get(m['id'])
            if not r or not x or not x['klar'] or not x['res']: continue
            if r[4] and m['id'] in EV and m['id'] in TID: continue
            bas = ['match', str(k), m['id']]; fl = ['--sida', x['sida'], '--resultat', x['res']]; ok = False
            if x['rader']:
                with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8') as f: f.write('\n'.join(x['rader']))
                ok = kor(*bas, f.name, *fl, '--stopp', '/'.join(str(z) for z in x.get('stopp', ['', ''])))
            if not ok and not r[4]: kor(*bas, *fl)
        for i, r in sidan.items():
            if T.get('m') and not r[4] and i not in {m['id'] for m in T['m']}: print(f"BORTTAGEN lag {k}, ta bort ur CUP27/CUPX: {r}")
        if k <= 3 and T.get('tb'):
            kanda = [x.split('|')[0] for x in l['tb']]; rader = []
            for x in T['tb']:
                n, v = x.split('|', 1); rader.append((n if n in kanda else next((z for z in kanda if n.startswith(z + ' ')), n)) + '|' + v)
            if any(x.split('|', 1)[1] != '0|0|0|0|0' for x in rader) and rader != l['tb']: kor('tabell', str(k), *rader)

def kontroll(a):
    try: from playwright.sync_api import sync_playwright
    except ImportError: return print('playwright saknas, hoppar över')
    with sync_playwright() as p:
        try: b = p.chromium.launch()
        except Exception: b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
        g = b.new_page(viewport={'width': 390, 'height': 844}); er = []; g.on('pageerror', lambda e: er.append(str(e)))
        g.goto('file://' + os.path.abspath(P) + '#lundaspelen-2027', wait_until='domcontentloaded')
        for k, l in enumerate(C + X, 1):
            for u in ([f'2027-{k}'] if k <= 3 else []) + [f'2027-{k}-{rest(m)[6]}' for m in l['m']]:
                g.evaluate(f"location.hash='lundaspelen-{u}'"); g.wait_for_timeout(150)
                if len(g.inner_text('#cupt')) < 100 or g.evaluate('document.documentElement.scrollWidth') > 390: er.append('fel på ' + u)
                if u.count('-') == 2 and (g.evaluate('location.hash') != '#lundaspelen-' + u or g.locator('.cupnav').count() != 1 or (rest(next(m for m in l['m'] if rest(m)[6] == u.split('-')[2]))[6] in EV and not g.locator('#tl li').count())): er.append('matchsidan saknas: ' + u)
        g.evaluate("location.hash='lundaspelen-schema'"); g.wait_for_timeout(200)
        for v in g.evaluate("[...document.querySelectorAll('[data-sch]')].map(b=>b.dataset.sch)"):
            g.click(f'[data-sch="{v}"]')
            if g.locator('.schd').count() != 4 or g.locator('.schr').count() < 4 or g.evaluate('document.documentElement.scrollWidth') > 390: er.append('fel i schemat, val ' + v)
            if g.locator('div.schr:not(.mo)').count(): er.append('matcher utan länk i schemat, val ' + v)
        for d in ('2027-01-02', '2027-01-03', '2027-01-04', '2027-01-05'):
            g.click(f'[data-schd="{d}"]')
            if g.locator('.schd').count() != 1: er.append('fel i schemat, dag ' + d)
        g.click('[data-schd=""]')
        g.evaluate("location.hash='lundaspelen-karta'"); g.wait_for_timeout(600)
        if g.locator('.knal').count() != 17 or 'Hallen finns inte' in g.inner_text('#karinfo') or g.evaluate('document.documentElement.scrollWidth') > 390: er.append('fel på kartan (ny hall? lägg till den i HALLAR)')
        g.evaluate("location.hash='alla-sasong'"); g.wait_for_timeout(200)
        if not g.is_visible('#lead'): er.append('säsongssidan visas inte')
    if er: sys.exit('FEL: ' + '; '.join(er))
    print('alla sidor ok')

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sb = ap.add_subparsers(required=True)
def kmd(f, *arg):
    q = sb.add_parser(f.__name__); q.set_defaults(f=f)
    for x, kw in arg: q.add_argument(x, **kw)
kmd(status); kmd(kontroll); kmd(synk)
kmd(match, ('lag', {}), ('id', {}), ('fil', {'nargs': '?'}), ('--sida', {'choices': ['home', 'away'], 'required': True}), ('--resultat', {'required': True}), ('--stopp', {}))
kmd(tabell, ('lag', {}), ('rader', {'nargs': '+'})); kmd(slutspel, ('lag', {}), ('rad', {})); kmd(slut, ('lag', {}), ('text', {}))
a = ap.parse_args(); a.f(a)
