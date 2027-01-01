# garong/apply.py — DBSZ Kucing Orange (dijalankan saat build)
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
    '"DBSZ Garong Beta", "Pembuat: Kucing Orange"')

# 3. Kredit di halaman About
credit = ('DBSZ Garong Beta oleh Kucing Orange (versi modifikasi tidak resmi, 2027). '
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
p.write_text(p.read_text(encoding='utf-8').replace('Peanuts Native', 'DBSZ Garong Beta'), encoding='utf-8')

# 9. Beranda (layar pembuka): kartu, tombol 3D, kontras tinggi
HOME = r'''package dev.peanuts.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.LayerDrawable;
import android.graphics.drawable.StateListDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.*;
import dev.peanuts.touch.Pnc;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.List;

/** DBSZ Garong Beta: Beranda. GPL-3.0-or-later, January 2027. */
public class GarongHome extends Activity {
    static final String ID = "010035F022078000";
    static final int WHITE = 0xFFFFFFFF, INK = 0xFF1A0E00, YELLOW = 0xFFFFD23F;
    private int tab = 0;   // 0 Beranda, 1 Game / Save, 2 Pengaturan
    /* tiap warna: atas, bawah, sisi (ketebalan 3D) */
    static final int[] ORANGE = {0xFFFFA726, 0xFFF4511E, 0xFF8E2A00};
    static final int[] BLUE = {0xFF2F80FF, 0xFF1546C0, 0xFF08215F};
    static final int[] GREEN = {0xFF1FBF5B, 0xFF0C7D37, 0xFF04401B};
    static final int[] PURPLE = {0xFF9B51E0, 0xFF5E24A8, 0xFF2E0F57};
    static final int[] RED = {0xFFFF4B4B, 0xFFC40F0F, 0xFF640000};
    static final int[] GOLD = {0xFFFFEB70, 0xFFFFB300, 0xFF9A6500};
    static final int[] SLATE = {0xFF3A4468, 0xFF232B47, 0xFF0C1020};

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        SharedPreferences p = Prefs.of(this);
        if (!p.getBoolean("garong_defaults", false)) {
            Prefs.gameWindow(this, ID, "640x360");
            Prefs.fpsCap(this, ID, Integer.valueOf(30));
            p.edit().putBoolean("garong_defaults", true).apply();
        }
        if (!p.getBoolean("garong_skin", false)) installSkin();
    }

    /** Pasang DBSZ_SS.pnc bawaan sekali saja; sesudah itu pilihan pemain tidak ditimpa. */
    private void installSkin() {
        new Thread(() -> {
            try (InputStream in = getAssets().open("garong/DBSZ_SS.pnc")) {
                ByteArrayOutputStream out = new ByteArrayOutputStream();
                byte[] buf = new byte[65536];
                for (int n; (n = in.read(buf)) > 0; ) out.write(buf, 0, n);
                List<Pnc.Input> files = new ArrayList<>();
                files.add(new Pnc.Input("DBSZ_SS.pnc", out.toByteArray()));
                String why = TouchPage.keep(this, Pnc.read(files, "", 0f, 0f), TouchColors.layout(this), null);
                if (why == null) Prefs.of(this).edit().putBoolean("garong_skin", true).apply();
                else android.util.Log.w("garong", "skin: " + why);
            } catch (Exception e) {
                android.util.Log.w("garong", "skin bawaan tidak terpasang: " + e);
            }
        }, "garong-skin").start();
    }

    @Override protected void onResume() { super.onResume(); draw(); }

    private int dp(int v) { return (int) (v * getResources().getDisplayMetrics().density); }

    private TextView text(String s, int size, int color) {
        TextView t = new TextView(this);
        t.setText(s); t.setTextSize(size); t.setTextColor(color);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        return t;
    }

    private GradientDrawable shape(int top, int bottom, int stroke) {
        GradientDrawable g = new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, new int[]{top, bottom});
        g.setCornerRadius(dp(10));
        if (stroke != 0) g.setStroke(dp(2), stroke);
        return g;
    }

    /** Muka tombol di atas "sisi" yang lebih gelap; ditekan = muka turun. */
    private StateListDrawable solid(int[] c, int stroke) {
        LayerDrawable up = new LayerDrawable(new android.graphics.drawable.Drawable[]{shape(c[2], c[2], 0), shape(c[0], c[1], stroke)});
        up.setLayerInset(1, 0, 0, 0, dp(5));
        LayerDrawable down = new LayerDrawable(new android.graphics.drawable.Drawable[]{shape(c[2], c[2], 0), shape(c[1], c[1], stroke)});
        down.setLayerInset(1, 0, dp(3), 0, dp(2));
        StateListDrawable s = new StateListDrawable();
        s.addState(new int[]{android.R.attr.state_pressed}, down);
        s.addState(new int[]{}, up);
        return s;
    }

    /** on = terpilih: emas, huruf gelap, bingkai putih. */
    private TextView button(LinearLayout in, String s, int[] color, boolean on, Runnable r) {
        TextView t = text(s, 14, on ? INK : WHITE);
        if (!on) t.setShadowLayer(dp(2), 0, dp(1), 0xCC000000);
        t.setGravity(Gravity.CENTER);
        t.setBackground(solid(on ? GOLD : color, on ? WHITE : 0));
        t.setPadding(dp(8), dp(10), dp(8), dp(15));
        t.setClickable(true);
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
        p.setMargins(dp(5), 0, dp(5), 0);
        in.addView(s, p);
        return c;
    }

    /** Kartu berjudul berisi satu baris pilihan. */
    private LinearLayout card(LinearLayout in, String label) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setBackground(shape(0xFF18213D, 0xFF111830, 0xFF3D4C80));
        c.setPadding(dp(8), dp(6), dp(8), dp(6));
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, -2);
        p.setMargins(0, dp(4), 0, dp(4));
        in.addView(c, p);
        c.addView(text(label, 12, YELLOW));
        LinearLayout r = new LinearLayout(this);
        c.addView(r);
        return r;
    }

    private void main(String what) {
        Intent i = new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP);
        if (what != null) i.putExtra("garong", what);
        startActivity(i);
    }

    private void draw() {
        LinearLayout root = new LinearLayout(this);
        root.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR, new int[]{0xFF0B1026, 0xFF05060F, 0xFF2A0E02}));
        root.setPadding(dp(12), dp(10), dp(12), dp(10));

        LinearLayout nav = column(root, 2.2f);
        button(nav, "BERANDA", ORANGE, tab == 0, () -> { tab = 0; draw(); });
        button(nav, "GAME / SAVE", GREEN, tab == 1, () -> { tab = 1; draw(); });
        button(nav, "PENGATURAN", BLUE, tab == 2, () -> { tab = 2; draw(); });
        button(nav, "TENTANG", SLATE, false, () -> new AlertDialog.Builder(this).setTitle("Tentang")
                .setMessage("DBSZ Garong Beta, port oleh Kucing Orange (tidak resmi, 2027).\n\nBerbasis Peanuts Native (igawa6) dan Banana Native (Wick3dPhant0m).\n\nGPL-3.0-or-later; lihat NOTICE.\nSource: github.com/redmi6kerja-code/peanuts-native")
                .setPositiveButton("OK", null).show());

        LinearLayout mid = column(root, 5);
        TextView title = text("DBSZ GARONG BETA", 26, ORANGE[0]);
        title.setTypeface(Typeface.DEFAULT, Typeface.BOLD_ITALIC);
        title.setShadowLayer(1, dp(2), dp(3), RED[2]);
        mid.addView(title);
        mid.addView(text("Pembuat: Kucing Orange", 12, WHITE));

        if (tab == 0) {
        String win = Prefs.gameWindow(this, ID);
        LinearLayout res = card(mid, "RESOLUSI");
        String[][] sizes = {{"360p", "640x360"}, {"480p", "854x480"}, {"720p", "1280x720"}, {"1080p", "1920x1080"}};
        for (String[] s : sizes) button(res, s[0], SLATE, s[1].equals(win), () -> { Prefs.gameWindow(this, ID, s[1]); draw(); });
        int cap = Prefs.of(this).getInt(Prefs.gameKey("fps_cap", ID), 0);
        LinearLayout fps = card(mid, "BATAS FPS");
        for (int f : new int[]{30, 60}) button(fps, f + " FPS", SLATE, cap == f, () -> { Prefs.fpsCap(this, ID, Integer.valueOf(f)); draw(); });
        String key = Prefs.gameKey("fg_choice", ID);
        int fg = Prefs.of(this).getInt(key, 0);
        LinearLayout gen = card(mid, "FRAME GEN");
        button(gen, "MATI", SLATE, fg == 0, () -> { Prefs.of(this).edit().putInt(key, 0).apply(); draw(); });
        button(gen, "ZeroFG", SLATE, fg == 1, () -> { Prefs.of(this).edit().putInt(key, 1).apply(); draw(); });
        } else if (tab == 1) {
            LinearLayout a = card(mid, "GAME");
            button(a, "TAMBAH GAME", GREEN, false, () -> main("add"));
            button(a, "FOLDER BUILD", GREEN, false, () -> main("build"));
            LinearLayout b = card(mid, "SAVE DATA");
            button(b, "BACKUP SAVE", BLUE, false, () -> main("save_backup"));
            button(b, "PULIHKAN / IMPOR", BLUE, false, () -> main("save_restore"));
            LinearLayout c = card(mid, "SHADER");
            button(c, "IMPOR SHADER", PURPLE, false, () -> main("import"));
            button(c, "EKSPOR SHADER", PURPLE, false, () -> main("export"));
        } else {
            LinearLayout a = card(mid, "KONTROL");
            button(a, "TOMBOL LAYAR", PURPLE, false, () -> startActivity(new Intent(this, TouchPage.class)));
            LinearLayout b = card(mid, "GRAFIS");
            button(b, "DRIVER GPU / IMPOR", GREEN, false, () -> startActivity(new Intent(this, dev.peanuts.ui.DriverActivity.class)));
            LinearLayout c = card(mid, "IZIN");
            button(c, "IZINKAN AKSES FILE", BLUE, false, () -> startActivity(new Intent(android.provider.Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                    android.net.Uri.parse("package:" + getPackageName()))));
        }

        LinearLayout side = column(root, 3);
        TextView play = button(side, "\u25B6 MAIN", RED, false, () -> main("play"));
        play.setTextSize(30);
        play.setPadding(0, dp(22), 0, dp(27));
        button(side, "LOAD PROD.KEYS", BLUE, false, () -> main("keys"));
        button(side, "LOAD FIRMWARE", BLUE, false, () -> main("firmware"));
        button(side, "DRIVER GPU / IMPOR", GREEN, false, () -> startActivity(new Intent(this, dev.peanuts.ui.DriverActivity.class)));
        button(side, "TOMBOL LAYAR", PURPLE, false, () -> startActivity(new Intent(this, TouchPage.class)));

        setContentView(root);
    }
}
'''
(J / 'GarongHome.java').write_text(HOME, encoding='utf-8')

sub(J / 'MainActivity.java', 'String game = i.getStringExtra("game");',
    'String garong = i.getStringExtra("garong");\n'
    '        if (garong != null) {\n'
    '            i.removeExtra("garong");\n'
    '            if (garong.equals("add")) addGame();\n'
    '            else if (garong.equals("build")) dev.peanuts.ui.LibrarySettings.addBuildFolder(this);\n'
    '            else if (garong.equals("keys")) dev.peanuts.ui.LibrarySettings.pickFile(this, dev.peanuts.ui.LibrarySettings.REQ_KEYS, "Pilih prod.keys");\n'
    '            else if (garong.equals("firmware")) dev.peanuts.ui.LibrarySettings.pickFirmwareSource(this);\n'
    '            else if (games.isEmpty()) { if (garong.equals("play")) addGame(); else error("Tambahkan game dulu lewat Game / Save."); }\n'
    '            else { Game g = games.get(0);\n'
    '                if (garong.equals("play")) launch(g);\n'
    '                else if (garong.equals("save_backup")) SaveUi.backup(this, g);\n'
    '                else if (garong.equals("save_restore")) SaveUi.restoreList(this, g);\n'
    '                else if (garong.equals("import")) PackUi.importPick(this, g);\n'
    '                else PackUi.exportPick(this, g); }\n'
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

# 11. Aplikasi terpisah: ID, nama, dan tulisan versi sendiri
G = pathlib.Path('app/build.gradle')
sub(G, "def nxAppId = providers.gradleProperty('nxAppId').getOrElse(nxApp)", "def nxAppId = 'dbszgarong'")
sub(G, "resValue 'string', 'app_name', nxApp ? nxLabel : 'Peanuts Native test'", "resValue 'string', 'app_name', 'DBSZ Garong Beta'")
sub(G, 'def nxPeanutsId = nxApp ==', "def nxPeanutsId = true ? 'DBSZ Garong Beta' : nxApp ==")

# 12. Gambar kacang diganti ikon, termasuk layar saat game dibuka
for root_dir in ('app/src/main/res', 'app/src/peanuts/res'):
    for name in ('ic_peanut.xml', 'ic_peanut_happy.xml'):
        (pathlib.Path(root_dir) / 'drawable' / name).unlink(missing_ok=True)
nodpi = M / 'res/drawable-nodpi'
nodpi.mkdir(exist_ok=True)
for name in ('ic_peanut.png', 'ic_peanut_happy.png'):
    icon.save(nodpi / name)
sub(UI / 'PrepareCover.java', 'art.draw(c, crackT, swing, deg, 255);',
    'android.graphics.drawable.Drawable logo = getContext().getDrawable(R.mipmap.ic_launcher);\n'
    '            logo.setBounds(0, 0, 108, 108);\n            logo.draw(c);')

# 13. Tombol layar bawaan (kalau garong/DBSZ_SS.pnc ada)
skin = pathlib.Path('garong/DBSZ_SS.pnc')
if skin.exists():
    (M / 'assets/garong').mkdir(parents=True, exist_ok=True)
    (M / 'assets/garong/DBSZ_SS.pnc').write_bytes(skin.read_bytes())
else:
    print('PERINGATAN: garong/DBSZ_SS.pnc tidak ada, tombol bawaan tidak disertakan')

# 14. Menu Peanuts (daftar game dan Settings) diganti layar sendiri
import re as _re
MA = J / 'MainActivity.java'
HOMEPAGE = '''private void buildHome(LinearLayout content) {
        overlayRow = null;
        gameBox = null;
        TextView t = new TextView(this);
        t.setText("DBSZ GARONG BETA\\nPembuat: Kucing Orange");
        t.setTextSize(22); t.setTextColor(0xFFFFA726); t.setGravity(Gravity.CENTER);
        t.setTypeface(android.graphics.Typeface.DEFAULT, android.graphics.Typeface.BOLD_ITALIC);
        content.addView(t);
        TextView back = new TextView(this);
        back.setText("KEMBALI KE BERANDA");
        back.setTextSize(18); back.setTextColor(0xFFFFFFFF); back.setGravity(Gravity.CENTER);
        back.setPadding(dp(16), dp(16), dp(16), dp(16));
        android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
        bg.setColor(0xFFF4511E); bg.setCornerRadius(dp(10)); bg.setStroke(dp(2), 0xFFFFFFFF);
        back.setBackground(bg);
        back.setOnClickListener(v -> finish());
        Ui.add(content, back, 16);
        Ondevice.attach(this, content, content.getChildCount());
        fixGap(content, Ui.GAP);
        refresh();
    }

    '''
txt = MA.read_text(encoding='utf-8')
txt, n = _re.subn(r'private void buildHome\(LinearLayout content\) \{.*?(?=/\*\* The Ondevice card is added)', lambda m: HOMEPAGE, txt, count=1, flags=_re.S)
if n != 1:
    raise SystemExit('buildHome tidak ditemukan')
txt = txt.replace('gameSettings(g);\n                        dev.peanuts.ui.DriverActivity', 'dev.peanuts.ui.DriverActivity')
MA.write_text(txt, encoding='utf-8')
sub(MA, 'private void page(boolean settings) {', 'private void page(boolean settings) {\n        if (settings) { finish(); return; }')
sub(LS, 'static void addBuildFolder(Activity a) {', 'public static void addBuildFolder(Activity a) {')

# 15. Semua gambar kacang yang digambar kode -> ikon
PA = UI / 'PeanutArt.java'
sub(PA, 'final class PeanutArt {', 'public final class PeanutArt {\n    public static android.graphics.Bitmap logo;')
sub(PA, 'float shellDrop, float dropTop, float dropBottom) {',
    'float shellDrop, float dropTop, float dropBottom) {\n'
    '        if (logo != null) {\n'
    '            Paint p = new Paint(Paint.FILTER_BITMAP_FLAG);\n'
    '            p.setAlpha(Math.max(0, Math.min(255, alpha)));\n'
    '            if (shellDrop < 1) c.drawBitmap(logo, null, new android.graphics.RectF(19, 20, 89, 90), p);\n'
    '            return;\n'
    '        }')
sub(J / 'NxApp.java', 'super.onCreate();', 'super.onCreate();\n        dev.peanuts.ui.PeanutArt.logo = android.graphics.BitmapFactory.decodeResource(getResources(), R.mipmap.ic_launcher);')

# 16. Menu di dalam game
STAR = ('<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">\n'
        '    <path android:fillColor="#FFFFFFFF" android:pathData="M12,2L14.9,8.6L22,9.3L16.6,14L18.2,21L12,17.3L5.8,21L7.4,14L2,9.3L9.1,8.6Z"/>\n</vector>\n')
for f in pathlib.Path('app/src').rglob('pi*_peanut*.xml'):
    f.write_text(STAR, encoding='utf-8')
sub(J / 'InGamePeanuts.java', 'static final String TAB = "Peanuts";', 'static final String TAB = "DBSZ";')
IG = M / 'java/dev/peanuts/ingame'
sub(IG / 'Rail.java', 'case "Peanuts": return "peanut";', 'case "DBSZ": return "peanut";')
sub(IG / 'SessionCard.java', '"Peanuts Native"', '"DBSZ Garong Beta"')
sub(IG / 'PeanutsTab.java', 'Pictures, Peanuts.', 'Pictures.')

# 17. Lewati layar sambutan bawaan
SP = UI / 'SetupPage.java'
txt = SP.read_text(encoding='utf-8')
txt, n = _re.subn(r'(static boolean needed\([^)]*\) \{)', r'\1\n        if (true) return false;', txt)
if n < 1:
    raise SystemExit('SetupPage.needed tidak ditemukan')
SP.write_text(txt, encoding='utf-8')

# 18. Nama file APK
sub(G, 'rename { nxRelease ?', 'rename { true ? "DBSZ-Garong-Beta.apk" : nxRelease ?')

print('DBSZ Garong Beta: selesai')

# 19. Tampilan baru (6 bahasa, video, latar, skala layar), resolusi, hemat RAM
PR = J / 'Prefs.java'
sub(PR, '"960x540", "848x480"},', '"960x540", "848x480", "640x360"},')
sub(PR, '"Phone 480p (848x480)"},', '"Phone 480p (848x480)", "Phone 360p (640x360)"},')
sub(PR, '"540p", "480p"};', '"540p", "480p", "360p"};')
sub(pathlib.Path('games/010035F022078000/game.tsv'), 'ue_texture_pool\t1000', 'ue_texture_pool\t600')

(M / 'assets/garong').mkdir(parents=True, exist_ok=True)
for n in ('bg.jpg', 'video.mp4'):
    if pathlib.Path('garong', n).exists():
        (M / 'assets/garong' / n).write_bytes(pathlib.Path('garong', n).read_bytes())

UIJ = r'''// kata: en, id, es, pt, ar, th
    static final String[][] W = {
        {"HOME","BERANDA","INICIO","INÍCIO","الرئيسية","หน้าแรก"},
        {"GAME / SAVE","GAME / SAVE","JUEGO / PARTIDA","JOGO / SAVE","اللعبة / الحفظ","เกม / เซฟ"},
        {"SETTINGS","PENGATURAN","AJUSTES","CONFIGURAÇÕES","الإعدادات","ตั้งค่า"},
        {"ABOUT","TENTANG","ACERCA DE","SOBRE","حول","เกี่ยวกับ"},
        {"RESOLUTION","RESOLUSI","RESOLUCIÓN","RESOLUÇÃO","الدقة","ความละเอียด"},
        {"FPS LIMIT","BATAS FPS","LÍMITE FPS","LIMITE FPS","حد الإطارات","จำกัด FPS"},
        {"PLAY","MAIN","JUGAR","JOGAR","العب","เล่น"},
        {"ADD GAME","TAMBAH GAME","AÑADIR JUEGO","ADICIONAR JOGO","إضافة لعبة","เพิ่มเกม"},
        {"BUILD FOLDER","FOLDER BUILD","CARPETA BUILD","PASTA BUILD","مجلد البناء","โฟลเดอร์ Build"},
        {"BACK UP SAVE","BACKUP SAVE","COPIAR PARTIDA","BACKUP DO SAVE","نسخ الحفظ","สำรองเซฟ"},
        {"RESTORE SAVE","PULIHKAN SAVE","RESTAURAR PARTIDA","RESTAURAR SAVE","استعادة الحفظ","กู้คืนเซฟ"},
        {"IMPORT SHADER","IMPOR SHADER","IMPORTAR SHADER","IMPORTAR SHADER","استيراد الشيدر","นำเข้าเชดเดอร์"},
        {"EXPORT SHADER","EKSPOR SHADER","EXPORTAR SHADER","EXPORTAR SHADER","تصدير الشيدر","ส่งออกเชดเดอร์"},
        {"TOUCH BUTTONS","TOMBOL LAYAR","BOTONES TÁCTILES","BOTÕES NA TELA","أزرار اللمس","ปุ่มบนจอ"},
        {"GPU DRIVER","DRIVER GPU","DRIVER GPU","DRIVER GPU","تعريف GPU","ไดรเวอร์ GPU"},
        {"FILE ACCESS","AKSES FILE","ACCESO A ARCHIVOS","ACESSO A ARQUIVOS","الوصول للملفات","สิทธิ์ไฟล์"},
        {"SOUND","SUARA","SONIDO","SOM","الصوت","เสียง"},
        {"OFF","MATI","NO","DESLIGADO","إيقاف","ปิด"}};
    static final String[] FLAGS = {"🇬🇧 EN","🇮🇩 ID","🇪🇸 ES","🇧🇷 BR","🇸🇦 AR","🇹🇭 TH"};
    private android.media.MediaPlayer mp;
    private int videoAt;

    private String t(int i) { return W[i][Prefs.of(this).getInt("garong_lang", 0)]; }

    private void stopVideo() {
        if (mp == null) return;
        videoAt = mp.getCurrentPosition();
        mp.release();
        mp = null;
    }

    @Override protected void onPause() { stopVideo(); super.onPause(); }

    private void volume() {
        float v = Prefs.of(this).getBoolean("garong_sound", false) ? 1f : 0f;
        if (mp != null) mp.setVolume(v, v);
    }

    private void video(LinearLayout in) {
        try { getAssets().openFd("garong/video.mp4").close(); } catch (java.io.IOException e) { return; }
        android.view.TextureView tv = new android.view.TextureView(this);
        tv.setSurfaceTextureListener(new android.view.TextureView.SurfaceTextureListener() {
            public void onSurfaceTextureAvailable(android.graphics.SurfaceTexture s, int w, int h) {
                stopVideo();
                try (android.content.res.AssetFileDescriptor f = getAssets().openFd("garong/video.mp4")) {
                    mp = new android.media.MediaPlayer();
                    mp.setDataSource(f.getFileDescriptor(), f.getStartOffset(), f.getLength());
                    mp.setSurface(new android.view.Surface(s));
                    mp.setLooping(true);
                    mp.setOnPreparedListener(p -> { volume(); p.seekTo(videoAt); p.start(); });
                    mp.prepareAsync();
                } catch (java.io.IOException e) { android.util.Log.w("garong", "video: " + e); }
            }
            public void onSurfaceTextureSizeChanged(android.graphics.SurfaceTexture s, int w, int h) {}
            public boolean onSurfaceTextureDestroyed(android.graphics.SurfaceTexture s) { stopVideo(); return true; }
            public void onSurfaceTextureUpdated(android.graphics.SurfaceTexture s) {}
        });
        in.addView(tv, new LinearLayout.LayoutParams(-1, dp(124)));
        boolean on = Prefs.of(this).getBoolean("garong_sound", false);
        button(in, (on ? "🔊 " : "🔇 ") + t(16), SLATE, on, () -> { Prefs.of(this).edit().putBoolean("garong_sound", !on).apply(); draw(); });
    }

    private void draw() {
        stopVideo();
        if (!Prefs.of(this).getBoolean("garong_first", false)) {   // awal yang ringan untuk G99 / RAM 6 GB
            Prefs.gameWindow(this, ID, "640x360");
            Prefs.fpsCap(this, ID, Integer.valueOf(30));
            Prefs.of(this).edit().putBoolean("garong_first", true).apply();
        }
        LinearLayout root = new LinearLayout(this);
        root.setPadding(dp(10), dp(8), dp(10), dp(8));

        LinearLayout nav = column(root, 2.2f);
        button(nav, t(0), ORANGE, tab == 0, () -> { tab = 0; draw(); });
        button(nav, t(1), SLATE, tab == 1, () -> { tab = 1; draw(); });
        button(nav, t(2), SLATE, tab == 2, () -> { tab = 2; draw(); });
        button(nav, t(3), SLATE, false, () -> new AlertDialog.Builder(this).setTitle(t(3))
                .setMessage("DBSZ Garong Beta - Garong Orange (unofficial, 2027).\n\nPeanuts Native (igawa6), Banana Native (Wick3dPhant0m).\nGPL-3.0-or-later; NOTICE.\ngithub.com/redmi6kerja-code/peanuts-native")
                .setPositiveButton("OK", null).show());

        LinearLayout mid = column(root, 5);
        TextView title = text("DBSZ BETA", 30, ORANGE[0]);
        title.setTypeface(Typeface.DEFAULT, Typeface.BOLD_ITALIC);
        title.setShadowLayer(1, dp(2), dp(3), RED[2]);
        mid.addView(title);
        mid.addView(text("Garong Orange", 12, WHITE));
        if (tab == 0) {
            String win = Prefs.gameWindow(this, ID);
            LinearLayout res = card(mid, t(4));
            String[][] sizes = {{"360p", "640x360"}, {"480p", "848x480"}, {"720p", "1280x720"}, {"1080p", "1920x1080"}};
            for (String[] s : sizes) button(res, s[0], SLATE, s[1].equals(win), () -> { Prefs.gameWindow(this, ID, s[1]); draw(); });
            int cap = Prefs.of(this).getInt(Prefs.gameKey("fps_cap", ID), 0);
            LinearLayout fps = card(mid, t(5));
            for (int f : new int[]{30, 60}) button(fps, f + " FPS", SLATE, cap == f, () -> { Prefs.fpsCap(this, ID, Integer.valueOf(f)); draw(); });
            String key = Prefs.gameKey("fg_choice", ID);
            int fg = Prefs.of(this).getInt(key, 0);
            LinearLayout gen = card(mid, "FRAME GEN (≤120)");
            button(gen, t(17), SLATE, fg == 0, () -> { Prefs.of(this).edit().putInt(key, 0).apply(); draw(); });
            button(gen, "ZeroFG", SLATE, fg == 1, () -> { Prefs.of(this).edit().putInt(key, 1).apply(); draw(); });
        } else if (tab == 1) {
            String[] act = {"add", "build", "save_backup", "save_restore", "import", "export"};
            for (int i = 0; i < act.length; i++) { String a = act[i]; button(mid, t(7 + i), SLATE, false, () -> main(a)); }
        } else {
            button(mid, t(13), SLATE, false, () -> startActivity(new Intent(this, TouchPage.class)));
            button(mid, t(14), SLATE, false, () -> startActivity(new Intent(this, dev.peanuts.ui.DriverActivity.class)));
            button(mid, t(15), SLATE, false, () -> startActivity(new Intent(android.provider.Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                    android.net.Uri.parse("package:" + getPackageName()))));
            button(mid, "LOAD PROD.KEYS", SLATE, false, () -> main("keys"));
            button(mid, "LOAD FIRMWARE", SLATE, false, () -> main("firmware"));
        }

        LinearLayout side = column(root, 3.4f);
        LinearLayout lang = null;
        for (int i = 0; i < FLAGS.length; i++) {
            if (i % 3 == 0) { lang = new LinearLayout(this); side.addView(lang); }
            int n = i;
            button(lang, FLAGS[i], SLATE, Prefs.of(this).getInt("garong_lang", 0) == i, () -> { Prefs.of(this).edit().putInt("garong_lang", n).apply(); draw(); });
        }
        TextView play = button(side, "▶ " + t(6), ORANGE, false, () -> main("play"));
        play.setTextSize(28);
        video(side);

        // satu rancangan 820x400 yang diperkecil/diperbesar mengikuti layar, jadi tidak terpotong
        android.widget.FrameLayout outer = new android.widget.FrameLayout(this);
        outer.setFitsSystemWindows(true);
        outer.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR, new int[]{0xFF0B2A6B, 0xFF071030, 0xFFB34700}));
        try (java.io.InputStream in = getAssets().open("garong/bg.jpg")) {
            android.widget.ImageView bg = new android.widget.ImageView(this);
            bg.setImageBitmap(android.graphics.BitmapFactory.decodeStream(in));
            bg.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
            outer.addView(bg, new android.widget.FrameLayout.LayoutParams(-1, -1));
        } catch (java.io.IOException e) { }
        outer.addView(root, new android.widget.FrameLayout.LayoutParams(dp(820), dp(400), Gravity.CENTER));
        outer.addOnLayoutChangeListener((v, l, top, r, b, ol, ot, or, ob) -> {
            float k = Math.min((r - l - v.getPaddingLeft() - v.getPaddingRight()) / (float) dp(820),
                    (b - top - v.getPaddingTop() - v.getPaddingBottom()) / (float) dp(400));
            root.setScaleX(k);
            root.setScaleY(k);
        });
        setContentView(outer);
    }'''
H = J / 'GarongHome.java'
src = H.read_text(encoding='utf-8')
src, n = re.subn(r'private void draw\(\) \{.*?setContentView\(root\);\s*\}', lambda m: UIJ, src, count=1, flags=re.S)
if n != 1:
    raise SystemExit('draw() tidak ditemukan')
H.write_text(src, encoding='utf-8')
print('Tampilan baru: selesai')

# ===== 20. Kucing Orange: bahasa ikut HP, resolusi, preset, loading, impor save =====
def every(path, old, new):
    s = path.read_text(encoding='utf-8')
    if old not in s:
        raise SystemExit(f'Titik ubah tidak ditemukan di {path}: {old}')
    path.write_text(s.replace(old, new), encoding='utf-8')

TEXT = r'''package dev.peanuts.app;

import android.content.Context;
import java.util.Arrays;
import java.util.Locale;

/** Teks launcher: mengikuti bahasa HP, kecuali pemain memilih sendiri. */
public final class KucingText {
    // en, id, es, pt, ar, th
    private static final String[][] W = {
        {"HOME","BERANDA","INICIO","INÍCIO","الرئيسية","หน้าแรก"},
        {"GAME / SAVE","GAME / SAVE","JUEGO / PARTIDA","JOGO / SAVE","اللعبة / الحفظ","เกม / เซฟ"},
        {"SETTINGS","PENGATURAN","AJUSTES","CONFIGURAÇÕES","الإعدادات","ตั้งค่า"},
        {"ABOUT","TENTANG","ACERCA DE","SOBRE","حول","เกี่ยวกับ"},
        {"RESOLUTION","RESOLUSI","RESOLUCIÓN","RESOLUÇÃO","الدقة","ความละเอียด"},
        {"FPS LIMIT","BATAS FPS","LÍMITE FPS","LIMITE FPS","حد الإطارات","จำกัด FPS"},
        {"PLAY","MAIN","JUGAR","JOGAR","العب","เล่น"},
        {"ADD GAME","TAMBAH GAME","AÑADIR JUEGO","ADICIONAR JOGO","إضافة لعبة","เพิ่มเกม"},
        {"BUILD FOLDER","FOLDER BUILD","CARPETA BUILD","PASTA BUILD","مجلد البناء","โฟลเดอร์ Build"},
        {"BACK UP SAVE","BACKUP SAVE","COPIAR PARTIDA","BACKUP DO SAVE","نسخ الحفظ","สำรองเซฟ"},
        {"IMPORT SAVE","IMPOR SAVE","IMPORTAR PARTIDA","IMPORTAR SAVE","استيراد الحفظ","นำเข้าเซฟ"},
        {"IMPORT SHADER","IMPOR SHADER","IMPORTAR SHADER","IMPORTAR SHADER","استيراد الشيدر","นำเข้าเชดเดอร์"},
        {"EXPORT SHADER","EKSPOR SHADER","EXPORTAR SHADER","EXPORTAR SHADER","تصدير الشيدر","ส่งออกเชดเดอร์"},
        {"TOUCH BUTTONS","TOMBOL LAYAR","BOTONES TÁCTILES","BOTÕES NA TELA","أزرار اللمس","ปุ่มบนจอ"},
        {"GPU DRIVER","DRIVER GPU","DRIVER GPU","DRIVER GPU","تعريف GPU","ไดรเวอร์ GPU"},
        {"FILE ACCESS","AKSES FILE","ACCESO A ARCHIVOS","ACESSO A ARQUIVOS","الوصول للملفات","สิทธิ์ไฟล์"},
        {"SOUND","SUARA","SONIDO","SOM","الصوت","เสียง"},
        {"OFF","MATI","NO","DESLIGADO","إيقاف","ปิด"},
        // 18
        {"RECOMMENDED SETTINGS","SETELAN REKOMENDASI","AJUSTES RECOMENDADOS","CONFIGURAÇÃO RECOMENDADA","الإعدادات الموصى بها","ค่าที่แนะนำ"},
        {"FPS INFO","INFO FPS","INFO FPS","INFO FPS","معلومات FPS","ข้อมูล FPS"},
        {"Add game: your files are…","Tambah game: file kamu berupa…","Añadir juego: tus archivos son…","Adicionar jogo: seus arquivos são…","إضافة لعبة: ملفاتك…","เพิ่มเกม: ไฟล์ของคุณคือ…"},
        {"A folder (with base/, and updates/ if any)","Folder (berisi base/, dan updates/ jika ada)","Una carpeta (con base/ y updates/ si hay)","Uma pasta (com base/ e updates/ se houver)","مجلد (فيه base/ و updates/ إن وجد)","โฟลเดอร์ (มี base/ และ updates/ ถ้ามี)"},
        {"A .nup or .nsp file","File .nup atau .nsp","Un archivo .nup o .nsp","Um arquivo .nup ou .nsp","ملف .nup أو .nsp","ไฟล์ .nup หรือ .nsp"},
        {"Cancel","Batal","Cancelar","Cancelar","إلغاء","ยกเลิก"},
        {"Pick the game folder","Pilih folder game","Elige la carpeta del juego","Escolha a pasta do jogo","اختر مجلد اللعبة","เลือกโฟลเดอร์เกม"},
        {"Preparing shaders","Menyiapkan shader","Preparando shaders","Preparando shaders","جارٍ تجهيز الشيدر","กำลังเตรียมเชดเดอร์"},
        {"Only once per graphics driver. After that the game starts right away.","Hanya sekali untuk tiap driver grafis. Sesudahnya game langsung mulai.","Solo una vez por controlador gráfico. Después el juego empieza enseguida.","Só uma vez por driver gráfico. Depois o jogo começa na hora.","مرة واحدة لكل تعريف رسومي، ثم تبدأ اللعبة مباشرة.","ทำครั้งเดียวต่อไดรเวอร์ หลังจากนั้นเกมเริ่มได้ทันที"},
        {"Play now","Main sekarang","Jugar ya","Jogar agora","العب الآن","เล่นเลย"},
        {"Close","Tutup","Cerrar","Fechar","إغلاق","ปิด"},
        {"Finishing this shader, then the game starts","Menyelesaikan shader ini, lalu game mulai","Terminando este shader y empieza el juego","Terminando este shader e o jogo começa","إنهاء هذا الشيدر ثم تبدأ اللعبة","ทำเชดเดอร์นี้ให้เสร็จแล้วเริ่มเกม"},
        {"GAME DEFAULT","ASLI GAME","DEL JUEGO","DO JOGO","افتراضي اللعبة","ค่าเดิมของเกม"},
        {"BACK TO HOME","KEMBALI KE BERANDA","VOLVER AL INICIO","VOLTAR AO INÍCIO","العودة للرئيسية","กลับหน้าแรก"}};

    static int lang(Context c) {
        int v = Prefs.of(c).getInt("garong_lang", -1);
        if (v >= 0) return v;
        String l = Locale.getDefault().getLanguage();
        int i = Arrays.asList("en", "in", "es", "pt", "ar", "th").indexOf(l);
        return l.equals("id") ? 1 : Math.max(i, 0);
    }

    public static String t(Context c, int i) { return W[i][lang(c)]; }
}
'''
(J / 'KucingText.java').write_text(TEXT, encoding='utf-8')

H = J / 'GarongHome.java'
s = H.read_text(encoding='utf-8')
s, n = re.subn(r'// kata: en, id, es, pt, ar, th\s*static final String\[\]\[\] W = \{.*?\};\n(?=\s*static final String\[\] FLAGS)', '', s, count=1, flags=re.S)
if n != 1:
    raise SystemExit('Tabel kata tidak ditemukan')
s, n = re.subn(r'\s*if \(!p\.getBoolean\("garong_defaults", false\)\) \{.*?\n        \}', '', s, count=1, flags=re.S)
if n != 1:
    raise SystemExit('Bawaan lama tidak ditemukan')
H.write_text(s, encoding='utf-8')

sub(H, 'private String t(int i) { return W[i][Prefs.of(this).getInt("garong_lang", 0)]; }',
       'private String t(int i) { return KucingText.t(this, i); }')
sub(H, 'Prefs.of(this).getInt("garong_lang", 0) == i', 'KucingText.lang(this) == i')
sub(H, '"save_restore", "import", "export"', '"save_import", "import", "export"')
sub(H, '''        if (!Prefs.of(this).getBoolean("garong_first", false)) {   // awal yang ringan untuk G99 / RAM 6 GB
            Prefs.gameWindow(this, ID, "640x360");
            Prefs.fpsCap(this, ID, Integer.valueOf(30));
            Prefs.of(this).edit().putBoolean("garong_first", true).apply();
        }''', '''        if (!Prefs.of(this).getBoolean("garong_first", false)) {
            recommend();
            Prefs.of(this).edit().putBoolean("garong_first", true).apply();
        }''')

s = H.read_text(encoding='utf-8')
CARDS = '''            int res = Prefs.of(this).getInt("garong_res", 0);
            LinearLayout rc = card(mid, t(4));
            String[] sizes = {"360p", "480p", "720p", "1080p"};
            for (int i = 0; i < sizes.length; i++) { int n = i; button(rc, sizes[i], SLATE, res == i, () -> { Prefs.of(this).edit().putInt("garong_res", n).apply(); draw(); }); }
            int cap = Prefs.of(this).getInt(Prefs.gameKey("fps_cap", ID), 60);
            LinearLayout fps = card(mid, t(5));
            button(fps, "60 FPS", SLATE, cap == 60, () -> { Prefs.fpsCap(this, ID, Integer.valueOf(60)); draw(); });
            button(fps, t(30), SLATE, cap == 0, () -> { Prefs.fpsCap(this, ID, Integer.valueOf(0)); draw(); });
            String key = Prefs.gameKey("fg_choice", ID);
            int fg = Prefs.of(this).getInt(key, 0);
            LinearLayout gen = card(mid, "FRAME GEN");
            button(gen, t(17), SLATE, fg == 0, () -> { Prefs.of(this).edit().putInt(key, 0).apply(); draw(); });
            button(gen, "ZeroFG", SLATE, fg == 1, () -> { Prefs.of(this).edit().putInt(key, 1).apply(); draw(); });
            button(mid, t(18), ORANGE, false, () -> { recommend(); draw(); });
            mid.addView(text(chip(), 10, WHITE));
        } else if (tab == 1) {'''
s, n = re.subn(r'            String win = Prefs\.gameWindow\(this, ID\);.*?\} else if \(tab == 1\) \{', lambda m: CARDS, s, count=1, flags=re.S)
if n != 1:
    raise SystemExit('Kartu Beranda tidak ditemukan')
H.write_text(s, encoding='utf-8')

sub(H, 'button(mid, "LOAD FIRMWARE", SLATE, false, () -> main("firmware"));',
       'button(mid, "LOAD FIRMWARE", SLATE, false, () -> main("firmware"));\n'
       '            boolean hud = Prefs.overlay(this);\n'
       '            button(mid, t(19), SLATE, hud, () -> { Prefs.overlay(this, !hud); draw(); });')

LOGIC = '''    private String chip() {
        android.app.ActivityManager.MemoryInfo m = new android.app.ActivityManager.MemoryInfo();
        ((android.app.ActivityManager) getSystemService(ACTIVITY_SERVICE)).getMemoryInfo(m);
        return android.os.Build.SOC_MANUFACTURER + " " + android.os.Build.SOC_MODEL + " · RAM " + Math.round(m.totalMem / 1073741824.0) + " GB";
    }

    /** Perkiraan dari chip dan RAM: 0 = 360p, 1 = 480p, 2 = 720p. Selalu 60 FPS, frame gen mati (agar HP tidak cepat panas). */
    private void recommend() {
        android.app.ActivityManager.MemoryInfo m = new android.app.ActivityManager.MemoryInfo();
        ((android.app.ActivityManager) getSystemService(ACTIVITY_SERVICE)).getMemoryInfo(m);
        double ram = m.totalMem / 1073741824.0;
        String soc = (android.os.Build.SOC_MANUFACTURER + " " + android.os.Build.SOC_MODEL).toUpperCase(java.util.Locale.ROOT);
        boolean unisoc = soc.contains("UNISOC") || soc.contains("SPREADTRUM");
        boolean high = soc.matches(".*(SM8[4-9][0-9][0-9]|MT689[5-9]|MT69[89][0-9]).*");
        int res = unisoc || ram < 6.5 ? 0 : high && ram >= 9.5 ? 2 : 1;
        Prefs.of(this).edit().putInt("garong_res", res).putInt(Prefs.gameKey("fg_choice", ID), 0).apply();
        Prefs.fpsCap(this, ID, Integer.valueOf(60));
        Prefs.stretch(this, ID, true);
        Prefs.overlay(this, false);   // kotak info menutupi tombol R, ZR, X
    }

    /** Dipanggil GameActivity: resolusi pilihan menjadi DM_OPMODE dan DM_RES_SCALE. */
    static void env(android.content.Context c, String id, List<String> env) {
        if (!ID.equalsIgnoreCase(id)) return;
        int r = Prefs.of(c).getInt("garong_res", 0);
        for (int i = env.size() - 1; i >= 0; i--)
            if (env.get(i).startsWith("DM_RES_SCALE=") || env.get(i).startsWith("DM_OPMODE=")) env.remove(i);
        env.add("DM_OPMODE=" + (r == 3 ? 1 : 0));   // 1 docked (1080p), 0 handheld (720p)
        if (r == 0) env.add("DM_RES_SCALE=0.5");
        if (r == 1) env.add("DM_RES_SCALE=0.6667");
    }

    private void draw() {'''
sub(H, '    private void draw() {', LOGIC)
sub(MA, 'else if (garong.equals("save_restore")) SaveUi.restoreList(this, g);',
        'else if (garong.equals("save_import")) SaveUi.importPick(this, g);')
sub(MA, 'back.setText("KEMBALI KE BERANDA");', 'back.setText(KucingText.t(this, 31));')
every(MA, '.setTitle("Add game: your dump is…")', '.setTitle(KucingText.t(this, 20))')
sub(MA, '{"A folder (with base/, and updates/ if any)", "A .nup file, or an NSP Box .nsp file"}',
        '{KucingText.t(this, 21), KucingText.t(this, 22)}')
sub(MA, '.setNegativeButton("Cancel", null).show();\n    }\n\n    /**\n     * Add game without',
        '.setNegativeButton(KucingText.t(this, 23), null).show();\n    }\n\n    /**\n     * Add game without')
sub(MA, 'pickFolder(PICK_GAME, "Pick your dump folder (with base/, and updates/ if any)");', 'pickFolder(PICK_GAME, KucingText.t(this, 24));')

sub(J / 'GameActivity.java', 'ResScale.env(this, id, env);', 'ResScale.env(this, id, env); GarongHome.env(this, id, env);   //')

# Skala resolusi mesin: satuan per-12 supaya 480p (2/3) bisa
R = pathlib.Path('engine/gfx/vk_android')
VH = R / 'vka_resscale.h'
sub(VH, 'enum { VKRS_ONE = 4 };', 'enum { VKRS_ONE = 12 };')
sub(VH, 'uint32_t q = (uint32_t)(v * 4.0 + 0.5); double d = v * 4.0 - q;', 'uint32_t q = (uint32_t)(v * 12.0 + 0.5); double d = v * 12.0 - q;')
sub(VH, '(q == 2 || q == 3 || q == 5 || q == 6 || q == 8)', '(q == 6 || q == 8 || q == 9 || q == 15 || q == 18 || q == 24)')
sub(VH, '(uint64_t)v * q >> 2;', '(uint64_t)v * q / 12;')
sub(VH, 'return p >= 0 ? p >> 2 : -((-p + 3) >> 2);', 'return p >= 0 ? p / 12 : -((-p + 11) / 12);')
sub(VH, 'return bytes * q * q / 16;', 'return bytes * q * q / 144;')
I = R / 'vka_resscale.inc'
every(I, 'vka_rs_q / 4.0', 'vka_rs_q / 12.0')
every(I, 'q / 4.0, e, q', 'q / 12.0, e, q')
every(I, '%u/4 of the size', '%u/12 of the size')
every(I, 'by * 16.0 /', 'by * 144.0 /')
D = R / 'vka_draw.c'
sub(D, 'R.rsf = rs ? vka_rs_q / 4.0f : 1.0f;', 'R.rsf = rs ? vka_rs_q / 12.0f : 1.0f;')
sub(D, 'float f = vka_rs_q / 4.0f,', 'float f = vka_rs_q / 12.0f,')

# Layar loading shader: tema aura; gambar sendiri: garong/loading.jpg
own_bg = pathlib.Path('garong/loading.jpg')
if own_bg.exists():
    (M / 'assets/garong/loading.jpg').write_bytes(own_bg.read_bytes())
AURA = r'''package dev.peanuts.ui;

import android.content.Context;
import android.graphics.*;
import android.view.View;

/** Latar loading: sinar aura dan percikan energi, atau assets/garong/loading.jpg bila ada. */
final class KucingAura extends View {
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private Bitmap art;

    KucingAura(Context c) {
        super(c);
        try (java.io.InputStream in = c.getAssets().open("garong/loading.jpg")) { art = BitmapFactory.decodeStream(in); }
        catch (java.io.IOException e) { art = null; }
    }

    @Override protected void onDraw(Canvas c) {
        float w = getWidth(), h = getHeight(), cx = w / 2, cy = h * 0.34f, far = (float) Math.hypot(w, h);
        if (art != null) {
            float k = Math.max(w / art.getWidth(), h / art.getHeight());
            c.drawBitmap(art, null, new RectF(cx - art.getWidth() * k / 2, h / 2 - art.getHeight() * k / 2, cx + art.getWidth() * k / 2, h / 2 + art.getHeight() * k / 2), null);
            c.drawColor(0x99000000);
            return;
        }
        p.setShader(new RadialGradient(cx, cy, far * 0.75f, new int[]{0xFFFF9F1C, 0xFFD84A05, 0xFF12307A, 0xFF050A22}, new float[]{0f, 0.22f, 0.58f, 1f}, Shader.TileMode.CLAMP));
        c.drawRect(0, 0, w, h, p);
        p.setShader(null);
        p.setColor(0x22FFE27A);
        Path ray = new Path();
        for (int i = 0; i < 36; i++) {
            double a = i * Math.PI / 18, b = a + 0.035 + (i % 3) * 0.015;
            ray.reset();
            ray.moveTo(cx, cy);
            ray.lineTo(cx + far * (float) Math.cos(a), cy + far * (float) Math.sin(a));
            ray.lineTo(cx + far * (float) Math.cos(b), cy + far * (float) Math.sin(b));
            ray.close();
            c.drawPath(ray, p);
        }
        p.setColor(0xB3FFF3B0);
        for (int i = 0; i < 70; i++) c.drawCircle((i * 97 % 101) / 101f * w, (i * 61 % 89) / 89f * h, 1.5f + i % 4, p);
        p.setShader(new LinearGradient(0, h * 0.45f, 0, h, 0x00000000, 0xCC000000, Shader.TileMode.CLAMP));
        c.drawRect(0, h * 0.45f, w, h, p);
        p.setShader(null);
    }
}
'''
(UI / 'KucingAura.java').write_text(AURA, encoding='utf-8')
PC = UI / 'PrepareCover.java'
T = 'dev.peanuts.app.KucingText.t(a, %d)'
sub(PC, 'back.setRunning(true);', 'back.setRunning(true);\n        addView(new KucingAura(a), new LayoutParams(-1, -1));')
sub(PC, 'PUi.text(a, "Preparing shaders", 15,', 'PUi.text(a, ' + T % 25 + ', 15,')
sub(PC, 'count.setGravity(Gravity.CENTER);', 'count.setGravity(Gravity.CENTER);\n        bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xFFFFB300));')
sub(PC, 'PUi.small(a, "This happens once for each graphics driver. After that the game starts right away.");', 'PUi.small(a, ' + T % 26 + ');\n        once.setTextColor(0xFFFFFFFF);')
sub(PC, 'driver == null ? "For the system\'s graphics driver" : "For the graphics driver " + driver', 'driver == null ? "GPU: system" : "GPU: " + driver')
sub(PC, '"Play anyway", "Play anyway: start the game now and prepare the rest next time"', (T % 27) + ', ' + (T % 27))
sub(PC, '"Close", "Close: leave the game. Shaders prepared up to the last half minute are kept"', (T % 28) + ', ' + (T % 28))
sub(PC, 'count.setText("Finishing the shader in progress, then the game starts");', 'count.setText(' + T % 29 + ');')
sub(PC, 'PUi.joined("Preparing shaders",', 'PUi.joined(dev.peanuts.app.KucingText.t(getContext(), 25),')

# ===== 21. Semua nama "Garong" menjadi "Kucing Orange" (folder garong/ di repo tetap) =====
NAMES = [('DBSZ Garong Beta oleh Kucing Orange', 'DBSZ Kucing Orange oleh Kucing Orange'),
         ('DBSZ Garong Beta', 'DBSZ Kucing Orange'), ('DBSZ GARONG BETA', 'DBSZ KUCING ORANGE'),
         ('DBSZ-Garong-Beta', 'DBSZ-Kucing-Orange'), ('dbszgarong', 'dbszkucingorange'),
         ('Garong Orange', 'Kucing Orange'), ('DBSZ BETA', 'DBSZ'), ('GarongHome', 'KucingHome'),
         ('garong', 'kucing'), ('Garong', 'Kucing Orange')]
files = [G, MF] + list((M / 'java').rglob('*.java')) + list((M / 'res').rglob('*.xml'))
for p in files:
    s = p.read_text(encoding='utf-8')
    n = s
    for a, b in NAMES:
        n = n.replace(a, b)
    if n != s:
        p.write_text(n, encoding='utf-8')
(J / 'GarongHome.java').rename(J / 'KucingHome.java')
(M / 'assets/garong').rename(M / 'assets/kucing')
print('DBSZ Kucing Orange: selesai')
