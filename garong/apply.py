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
# 6. Sembunyikan juga judul lain dari hasil pindai folder
UI = M / 'java/dev/peanuts/ui'
sub(UI / 'Library.java', 'out.add(new Row(null, null, t));\n        return out;',
    f'out.add(new Row(null, null, t));\n        out.removeIf(r -> !"{GAME}".equalsIgnoreCase(r.id()));\n        return out;')

# 7. Hilangkan wajah kacang: logo, latar, animasi sambutan
sub(J / 'Ui.java', 'v.setImageDrawable(new android.graphics.drawable.InsetDrawable(c.getDrawable(R.drawable.ic_peanut_happy), -0.16f));',
    'v.setImageDrawable(c.getDrawable(R.mipmap.ic_launcher));')
sub(J / 'Ui.java', 'g.setColor(0xFF1E5B3A);', 'g.setColor(0);')
sub(J / 'PeanutBackgroundView.java', 'if (dev.peanuts.ui.Backdrop.draw(this, canvas)) return;',
    'if (dev.peanuts.ui.Backdrop.draw(this, canvas)) return;\n        if (canvas != null) return;')
sub(UI / 'SetupPeanut.java', 'art.draw(c, crackT, swing, deg, 255, shellDrop, dropTop, dropBottom);',
    'android.graphics.drawable.Drawable logo = getContext().getDrawable(dev.peanuts.app.R.mipmap.ic_launcher);\n'
    '        logo.setBounds(0, 0, 108, 108);\n        logo.draw(c);')

# 8. Nama di layar sambutan
p = UI / 'SetupPage.java'
p.write_text(p.read_text(encoding='utf-8').replace('Peanuts Native', 'DB Sparking Zero'), encoding='utf-8')

# 9. Beranda Port Garong (layar pembuka baru)
HOME = r'''package dev.peanuts.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.*;

/** Port Garong Orange: Beranda. GPL-3.0-or-later, January 2027. */
public class GarongHome extends Activity {
    static final String ID = "010035F022078000";
    static final int ORANGE = 0xFFFF7A00, DARK = 0xFF140D08, PANEL = 0xFF211710, TEXT = 0xFFF3E3D3;

    @Override protected void onResume() { super.onResume(); draw(); }

    private int dp(int v) { return (int) (v * getResources().getDisplayMetrics().density); }

    private TextView text(String s, int size, int color) {
        TextView t = new TextView(this);
        t.setText(s); t.setTextSize(size); t.setTextColor(color);
        return t;
    }

    private TextView button(LinearLayout in, String s, boolean on, Runnable r) {
        TextView t = text(s, 14, on ? DARK : TEXT);
        t.setGravity(Gravity.CENTER);
        t.setPadding(dp(10), dp(11), dp(10), dp(11));
        GradientDrawable g = new GradientDrawable();
        g.setColor(on ? ORANGE : PANEL); g.setCornerRadius(dp(5)); g.setStroke(dp(1), ORANGE);
        t.setBackground(g);
        t.setOnClickListener(v -> r.run());
        boolean row = in.getOrientation() == LinearLayout.HORIZONTAL;
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(row ? 0 : -1, -2, row ? 1 : 0);
        p.setMargins(dp(3), dp(3), dp(3), dp(3));
        in.addView(t, p);
        return t;
    }

    private LinearLayout column(LinearLayout in, float weight) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        ScrollView s = new ScrollView(this);
        s.addView(c);
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, -1, weight);
        p.setMargins(dp(6), 0, dp(6), 0);
        in.addView(s, p);
        return c;
    }

    private LinearLayout row(LinearLayout in, String label) {
        in.addView(text(label, 11, ORANGE));
        LinearLayout r = new LinearLayout(this);
        in.addView(r);
        return r;
    }

    private void main(String what) {
        Intent i = new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP);
        if (what != null) i.putExtra("garong", what);
        startActivity(i);
    }

    private void draw() {
        LinearLayout root = new LinearLayout(this);
        root.setBackgroundColor(DARK);
        root.setPadding(dp(16), dp(12), dp(16), dp(12));

        LinearLayout nav = column(root, 2);
        button(nav, "BERANDA", true, this::draw);
        button(nav, "PENGATURAN", false, () -> main("settings"));
        button(nav, "GAME / SAVE", false, () -> main(null));
        button(nav, "SHADER (EKSPOR)", false, () -> main("export"));
        button(nav, "TENTANG", false, () -> new AlertDialog.Builder(this).setTitle("Tentang")
                .setMessage("DB Sparking Zero, port oleh Garong Orange (tidak resmi, 2027).\n\nBerbasis Peanuts Native (igawa6) dan Banana Native (Wick3dPhant0m). Tampilan terinspirasi QuinaPort.\n\nGPL-3.0-or-later; lihat NOTICE.\nSource: github.com/redmi6kerja-code/peanuts-native")
                .setPositiveButton("OK", null).show());

        LinearLayout mid = column(root, 5);
        mid.addView(text("DB SPARKING ZERO", 26, ORANGE));
        mid.addView(text("Pembuat: Garong Orange", 12, TEXT));
        String win = Prefs.gameWindow(this, ID);
        LinearLayout res = row(mid, "RESOLUSI");
        String[][] sizes = {{"360p", "640x360"}, {"480p", "854x480"}, {"720p", "1280x720"}, {"1080p", "1920x1080"}};
        for (String[] s : sizes) button(res, s[0], s[1].equals(win), () -> { Prefs.gameWindow(this, ID, s[1]); draw(); });
        int cap = Prefs.of(this).getInt(Prefs.gameKey("fps_cap", ID), 0);
        LinearLayout fps = row(mid, "BATAS FPS");
        for (int f : new int[]{30, 60}) button(fps, f + " FPS", cap == f, () -> { Prefs.fpsCap(this, ID, Integer.valueOf(f)); draw(); });
        String key = Prefs.gameKey("fg_choice", ID);
        int fg = Prefs.of(this).getInt(key, 0);
        LinearLayout gen = row(mid, "FRAME GEN");
        button(gen, "MATI", fg == 0, () -> { Prefs.of(this).edit().putInt(key, 0).apply(); draw(); });
        button(gen, "ZeroFG", fg == 1, () -> { Prefs.of(this).edit().putInt(key, 1).apply(); draw(); });

        LinearLayout side = column(root, 3);
        TextView play = button(side, "MAIN", true, () -> main("play"));
        play.setTextSize(30);
        play.setPadding(0, dp(28), 0, dp(28));
        button(side, "LOAD PROD.KEYS", false, () -> main("keys"));
        button(side, "LOAD FIRMWARE", false, () -> main("firmware"));
        button(side, "DRIVER GPU / IMPOR", false, () -> startActivity(new Intent(this, dev.peanuts.ui.DriverActivity.class)));
        button(side, "TOMBOL LAYAR", false, () -> main("settings"));

        setContentView(root);
    }
}
'''
(J / 'GarongHome.java').write_text(HOME, encoding='utf-8')

sub(J / 'MainActivity.java', 'String game = i.getStringExtra("game");',
    'String garong = i.getStringExtra("garong");\n'
    '        if (garong != null) {\n'
    '            i.removeExtra("garong");\n'
    '            if (garong.equals("settings")) page(true);\n'
    '            else if (garong.equals("keys")) dev.peanuts.ui.LibrarySettings.pickFile(this, dev.peanuts.ui.LibrarySettings.REQ_KEYS, "Pilih prod.keys");\n'
    '            else if (garong.equals("firmware")) dev.peanuts.ui.LibrarySettings.pickFirmwareSource(this);\n'
    '            else for (Game g : games) { if (garong.equals("play")) launch(g); else PackUi.exportPick(this, g); break; }\n'
    '            return;\n'
    '        }\n'
    '        String game = i.getStringExtra("game");')

MF = M / 'AndroidManifest.xml'
launcher = re.compile(r'\s*<intent-filter>\s*<action android:name="android.intent.action.MAIN" />\s*<category android:name="android.intent.category.LAUNCHER" />\s*</intent-filter>')
s = MF.read_text(encoding='utf-8')
s, n = launcher.subn('', s, count=1)
if n != 1:
    raise SystemExit('Filter LAUNCHER tidak ditemukan')
MF.write_text(s.replace('</application>',
    '    <activity android:name=".GarongHome" android:exported="true" android:screenOrientation="sensorLandscape" android:theme="@android:style/Theme.Material.NoActionBar.Fullscreen">\n'
    '            <intent-filter>\n'
    '                <action android:name="android.intent.action.MAIN" />\n'
    '                <category android:name="android.intent.category.LAUNCHER" />\n'
    '            </intent-filter>\n'
    '        </activity>\n'
    '    </application>'), encoding='utf-8')

# 10. Buka akses pemilih key dan firmware untuk Beranda
LS = UI / 'LibrarySettings.java'
sub(LS, 'static final int REQ_KEYS', 'public static final int REQ_KEYS')
sub(LS, 'static void pickFile(Activity a, int request, String title) {', 'public static void pickFile(Activity a, int request, String title) {')
sub(LS, 'static void pickFirmwareSource(Activity a) {', 'public static void pickFirmwareSource(Activity a) {')

print('Port Garong Orange: selesai')
