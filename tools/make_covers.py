#!/usr/bin/env python3
"""Draws the sample covers used by the demo (original typographic designs, free to reuse with the project).
Every title is a public-domain work. Run: python3 tools/make_covers.py"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
OUT = os.path.join(RACINE, 'demo', 'covers')
os.makedirs(OUT, exist_ok=True)
F = '/usr/share/fonts/truetype/google-fonts/ofl/'
FONTS = {
    'crimson': F + 'crimsontext/CrimsonText-SemiBold.ttf', 'crimson-i': F + 'crimsontext/CrimsonText-Italic.ttf',
    'cardo': F + 'cardo/Cardo-Regular.ttf', 'cardo-i': F + 'cardo/Cardo-Italic.ttf', 'cardo-b': F + 'cardo/Cardo-Bold.ttf',
    'anton': F + 'anton/Anton-Regular.ttf', 'archivo': F + 'archivoblack/ArchivoBlack-Regular.ttf',
    'bitter': F + 'bitter/Bitter[wght].ttf', 'gelasio': F + 'gelasio/Gelasio[wght].ttf', 'gelasio-i': F + 'gelasio/Gelasio-Italic[wght].ttf',
}
W, H, S = 360, 540, 2   # drawn at 2x, then reduced (smoother edges)

def font(nom, taille, poids=None):
    f = ImageFont.truetype(FONTS[nom], int(taille * S))
    if '[wght]' in FONTS[nom]:
        try: f.set_variation_by_axes([poids or 500])
        except Exception: pass
    return f

def texte(d, xy, t, f, fill, ancre='la', espace=0):
    if not espace:
        d.text((xy[0] * S, xy[1] * S), t, font=f, fill=fill, anchor=ancre); return
    # letter-spaced text, centred on x
    larg = sum(d.textlength(c, font=f) for c in t) + espace * S * (len(t) - 1)
    x = xy[0] * S - larg / 2 if ancre[0] == 'm' else xy[0] * S
    for c in t:
        d.text((x, xy[1] * S), c, font=f, fill=fill, anchor='l' + ancre[1]); x += d.textlength(c, font=f) + espace * S

def lignes(d, x, y, mots, f, fill, interligne, ancre='la'):
    for i, l in enumerate(mots):
        texte(d, (x, y + i * interligne), l, f, fill, ancre)

def grain(im, force=10):
    import random
    random.seed(len(im.tobytes()) % 9973)
    n = Image.effect_noise((im.width, im.height), force).convert('L')
    return Image.blend(im, Image.merge('RGB', (n, n, n)), .035)

LIVRES = [
    # id, title lines, author, year, shelf, pages, bg, ink, design, summary
    ('crime', ['Crime', 'and', 'Punishment'], 'Fyodor Dostoevsky', '1866', 'novels', 671, '#5c1616', '#f3e9dc', 'fissure',
     'A poor student talks himself into a murder he believes is justified, then spends the rest of the book unable to live with it.'),
    ('cristo', ['The Count', 'of Monte', 'Cristo'], 'Alexandre Dumas', '1844', 'novels', 1276, '#14233f', '#e9d9a8', 'lune',
     'Betrayed on his wedding day and buried in a fortress, a sailor returns years later with a fortune and a very long memory.'),
    ('moby', ['MOBY', 'DICK'], 'Herman Melville', '1851', 'novels', 635, '#0f3c46', '#eef3f1', 'vagues',
     'A whaling captain chases the white whale that took his leg, and drags his whole crew into the obsession.'),
    ('dorian', ['The Picture', 'of Dorian', 'Gray'], 'Oscar Wilde', '1890', 'novels', 254, '#3f2645', '#e8cf8f', 'cadre',
     'A young man stays beautiful while his portrait, hidden in the attic, ages and rots with every sin.'),
    ('hayy', ['Hayy', 'ibn Yaqzan'], 'Ibn Tufayl', '12th c.', 'wisdom', 160, '#c8a368', '#2a1d10', 'ile',
     'A child raised alone on an island reasons his way, step by step, from what he sees to what he cannot see.'),
    ('muqaddimah', ['The', 'Muqaddimah'], 'Ibn Khaldun', '1377', 'wisdom', 512, '#7d4527', '#f5e6d0', 'etoile',
     'A historian stops to ask why dynasties rise and fall, and writes one of the first studies of how societies work.'),
    ('kalila', ['Kalila', 'and Dimna'], "Ibn al-Muqaffa'", '8th c.', 'wisdom', 300, '#22492f', '#eadfb8', 'deux',
     'Two jackals at a lion\'s court trade fables about friendship, ambition and betrayal, one story nested inside another.'),
    ('meditations', ['MEDITA-', 'TIONS'], 'Marcus Aurelius', '2nd c.', 'wisdom', 254, '#6b675f', '#f1eee8', 'trait',
     'An emperor\'s private notebook: short reminders to himself about duty, anger, death and doing the next right thing.'),
    ('leaves', ['Leaves', 'of Grass'], 'Walt Whitman', '1855', 'poetry', 456, '#525d27', '#f2efd9', 'herbe',
     'Long, open lines that try to hold everything at once: bodies, cities, work, the dead and the living.'),
    ('fleurs', ['Les Fleurs', 'du mal'], 'Charles Baudelaire', '1857', 'poetry', 288, '#151316', '#e9e2d6', 'fleur',
     'Poems of Paris, boredom and beauty found in ugly places, written by someone who could not stop looking.'),
    ('rubaiyat', ['The', 'Rubáiyát'], 'Omar Khayyam', '1859 tr.', 'poetry', 112, '#2a2a5c', '#e7cf86', 'cercles',
     'Four-line poems on how short life is and how little we know, translated into English by Edward FitzGerald.'),
    ('gitanjali', ['Gitanjali'], 'Rabindranath Tagore', '1910', 'poetry', 104, '#d0861c', '#2b1806', 'petales',
     'Song offerings: quiet prose poems addressed to a presence the poet keeps looking for in ordinary things.'),
]
POLICE = {'crime': ('crimson', 52, 54), 'cristo': ('cardo', 46, 50), 'moby': ('anton', 96, 92), 'dorian': ('gelasio-i', 42, 46),
          'hayy': ('cardo-b', 58, 58), 'muqaddimah': ('crimson', 50, 52), 'kalila': ('cardo-i', 54, 56), 'meditations': ('archivo', 48, 54),
          'leaves': ('bitter', 52, 56), 'fleurs': ('gelasio', 46, 50), 'rubaiyat': ('cardo', 52, 54), 'gitanjali': ('crimson-i', 56, 56)}

def dessine(lv):
    lid, titre, auteur, annee, rayon, pages, fond, encre, motif, resume = lv
    im = Image.new('RGB', (W * S, H * S), fond); d = ImageDraw.Draw(im)
    a = Image.new('RGBA', im.size, (0, 0, 0, 0)); da = ImageDraw.Draw(a)
    e = encre
    def rgba(hexa, al):
        h = hexa.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (al,)
    if motif == 'fissure':
        pts = [(230, 0), (214, 120), (238, 200), (205, 300), (226, 380), (198, 540)]
        da.line([(x * S, y * S) for x, y in pts], fill=rgba(e, 150), width=3 * S)
    elif motif == 'lune':
        da.ellipse([(150 * S, 280 * S), (290 * S, 420 * S)], fill=rgba(e, 230))
        da.ellipse([(174 * S, 266 * S), (314 * S, 406 * S)], fill=rgba(fond, 255))
    elif motif == 'vagues':
        for k in range(7):
            y = 330 + k * 26
            da.arc([(-60 * S, (y - 40) * S), (420 * S, (y + 40) * S)], 200, 340, fill=rgba(e, 70 + k * 18), width=3 * S)
    elif motif == 'cadre':
        da.rectangle([(40 * S, 40 * S), (320 * S, 500 * S)], outline=rgba(e, 200), width=3 * S)
        da.rectangle([(52 * S, 52 * S), (308 * S, 488 * S)], outline=rgba(e, 90), width=1 * S)
    elif motif == 'ile':
        da.ellipse([(80 * S, 300 * S), (280 * S, 460 * S)], fill=rgba('#2a1d10', 40))
        da.ellipse([(140 * S, 250 * S), (220 * S, 330 * S)], fill=rgba('#f6e7c6', 200))
        for k in range(4):
            da.arc([((60 - k * 30) * S, (380 - k * 8) * S), ((300 + k * 30) * S, (470 + k * 8) * S)], 0, 180, fill=rgba('#2a1d10', 90), width=2 * S)
    elif motif == 'etoile':
        cx, cy, r = 180, 365, 92
        for k in range(8):
            ang = k * math.pi / 4
            pts = [(cx + r * math.cos(ang + j * math.pi / 2) , cy + r * math.sin(ang + j * math.pi / 2)) for j in range(4)]
            da.polygon([(x * S, y * S) for x, y in pts], outline=rgba(e, 150), width=2 * S)
        da.ellipse([((cx - 26) * S, (cy - 26) * S), ((cx + 26) * S, (cy + 26) * S)], outline=rgba(e, 220), width=2 * S)
    elif motif == 'deux':
        da.ellipse([(95 * S, 330 * S), (175 * S, 410 * S)], outline=rgba(e, 220), width=3 * S)
        da.ellipse([(185 * S, 330 * S), (265 * S, 410 * S)], fill=rgba(e, 200))
        da.line([(60 * S, 440 * S), (300 * S, 440 * S)], fill=rgba(e, 120), width=2 * S)
    elif motif == 'trait':
        da.rectangle([(40 * S, 300 * S), (320 * S, 306 * S)], fill=rgba(e, 230))
    elif motif == 'herbe':
        import random
        random.seed(7)
        for k in range(60):
            x = 20 + k * 5.4; h = 90 + random.random() * 150
            da.line([(x * S, 540 * S), ((x + random.uniform(-14, 14)) * S, (540 - h) * S)], fill=rgba(e, 60 + int(random.random() * 120)), width=2 * S)
    elif motif == 'fleur':
        cx, cy = 180, 370
        for k in range(6):
            ang = k * math.pi / 3
            x, y = cx + 34 * math.cos(ang), cy + 34 * math.sin(ang)
            da.ellipse([((x - 30) * S, (y - 30) * S), ((x + 30) * S, (y + 30) * S)], fill=rgba('#c0182b', 150))
        da.ellipse([((cx - 16) * S, (cy - 16) * S), ((cx + 16) * S, (cy + 16) * S)], fill=rgba('#151316', 255))
    elif motif == 'cercles':
        for k in range(6):
            r = 20 + k * 22
            da.ellipse([((180 - r) * S, (380 - r) * S), ((180 + r) * S, (380 + r) * S)], outline=rgba(e, 230 - k * 30), width=2 * S)
    elif motif == 'petales':
        cx, cy = 180, 400
        for k in range(9):
            ang = math.pi + k * math.pi / 8
            x, y = cx + 70 * math.cos(ang), cy + 70 * math.sin(ang)
            da.line([(cx * S, cy * S), (x * S, y * S)], fill=rgba('#2b1806', 150), width=2 * S)
            da.ellipse([((x - 9) * S, (y - 9) * S), ((x + 9) * S, (y + 9) * S)], fill=rgba('#2b1806', 170))
    im = Image.alpha_composite(im.convert('RGBA'), a).convert('RGB'); d = ImageDraw.Draw(im)
    nf, taille, inter = POLICE[lid]
    f = font(nf, taille)
    y0 = 52 if motif not in ('cadre',) else 78
    centre = motif in ('cadre', 'cercles', 'petales', 'etoile', 'deux', 'ile', 'fleur')
    if centre:
        lignes(d, 180, y0, titre, f, e, inter, 'ma')
        texte(d, (180, 500 if motif != 'cadre' else 452), auteur.upper(), font('bitter', 14, 600), e, 'ms', espace=2.4)
    else:
        lignes(d, 36, y0, titre, f, e, inter, 'la')
        texte(d, (36, 500), auteur.upper(), font('bitter', 14, 600), e, 'ls', espace=2.4)
    im = grain(im).resize((W, H), Image.LANCZOS)
    im.save(os.path.join(OUT, lid + '.webp'), quality=86, method=6)
    return {'id': lid, 'title': ' '.join(titre).replace('- ', '').replace('MEDITA- TIONS', 'Meditations').title() if lid in ('moby', 'meditations') else ' '.join(titre),
            'author': auteur, 'year': annee, 'shelf': rayon, 'pages': pages, 'cover': 'demo/covers/' + lid + '.webp', 'color': fond, 'summary': resume}

livres = [dessine(l) for l in LIVRES]
for l in livres:
    if l['id'] == 'meditations': l['title'] = 'Meditations'
    if l['id'] == 'moby': l['title'] = 'Moby-Dick'
data = {'shelves': [{'id': 'novels', 'label': 'Novels'}, {'id': 'wisdom', 'label': 'Old wisdom'}, {'id': 'poetry', 'label': 'Poetry'}], 'books': livres}
json.dump(data, open(os.path.join(RACINE, 'demo', 'books.json'), 'w'), ensure_ascii=False, indent=2)
print(len(livres), 'covers ->', OUT)
