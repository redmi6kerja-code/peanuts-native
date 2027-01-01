# garong/apply.py — perubahan Port Garong Orange, tahap 1 (dijalankan saat build)
# Dibuat untuk fork Peanuts Native (GPL-3.0-or-later), January 2027
import pathlib, re
from PIL import Image, ImageDraw

M = pathlib.Path('app/src/main')
J = M / 'java/dev/peanuts/app'
GAME = '010035F022078000'

def sub(path, old, new):
    s = path.read_text(encoding='utf-8')
    if old not in s:
        raise SystemExit(f'Titik ubah tidak ditemukan di {path}: {old}')
    path.write_text(s.replace(old, new, 1), encoding='utf-8')

# 1. Hanya Sparking! ZERO yang tampil
sub(J / 'Game.java', 'return out;',
    f'out.removeIf(g -> !"{GAME}".equalsIgnoreCase(g.titleId));\n        return out;')

# 2. Judul di Beranda
sub(J / 'MainActivity.java',
    '"Peanuts Native", dev.peanuts.update.Shown.version(Prefs.buildId())',
    '"DB Sparking Zero", "Pembuat: Garong Orange"')

# 3. Kredit di halaman About
credit = ('DB Sparking Zero oleh Garong Orange (versi modifikasi tidak resmi, 2027). '
          'Berbasis Peanuts Native (igawa6) dan Banana Native (Wick3dPhant0m). '
          'Lisensi GPL-3.0-or-later; komponen lain tercantum di NOTICE. '
          'Source: github.com/redmi6kerja-code/peanuts-native')
sub(J / 'MainActivity.java', 'Ui.add(content, Ui.section(this, "About"), Ui.SECTION_GAP);',
    'Ui.add(content, Ui.section(this, "About"), Ui.SECTION_GAP);\n'
    '        android.widget.TextView garong = new android.widget.TextView(this);\n'
    f'        garong.setText("{credit}");\n'
    '        Ui.add(content, garong, Ui.GAP);')

# 4. Warna kuning -> oranye
for p in list((M / 'res').rglob('*.xml')) + list((M / 'java').rglob('*.java')):
    s = p.read_text(encoding='utf-8')
    n = re.sub('FFD43B', 'FF7A00', s, flags=re.I)
    if n != s:
        p.write_text(n, encoding='utf-8')

# 5. Ikon: pakai garong/icon.png kalau ada, kalau tidak lambang petir oranye
own = pathlib.Path('garong/icon.png')
if own.exists():
    icon = Image.open(own).convert('RGBA').resize((432, 432))
else:
    icon = Image.new('RGBA', (432, 432), '#FF7A00')
    d = ImageDraw.Draw(icon)
    d.ellipse((36, 36, 396, 396), fill='#140D08')
    d.polygon([(250, 70), (130, 245), (205, 245), (170, 365), (305, 180), (225, 180)], fill='#FFFFFF')
for name, px in dict(mdpi=48, hdpi=72, xhdpi=96, xxhdpi=144, xxxhdpi=192).items():
    for f in ('ic_launcher.png', 'ic_launcher_round.png'):
        icon.resize((px, px), Image.LANCZOS).save(M / f'res/mipmap-{name}' / f)
for f in (M / 'res/mipmap-anydpi-v26').glob('ic_launcher*.xml'):
    f.unlink()
print('Port Garong Orange: selesai')
