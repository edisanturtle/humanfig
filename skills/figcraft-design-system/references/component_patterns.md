# Component Patterns — figcraft-design-system

## Prinsip

Pengulangan = component + instance. State/ukuran = variant satu set.
Perbedaan isi = component property (teks, ikon, visibilitas slot).
Jangan duplikasi layer untuk salinan; jangan komponenkan hal yang
hanya muncul sekali dan tidak akan berubah.

## Pola baku

- **Button** `Button/Primary|Secondary|Ghost/Default|Hover|Disabled`:
  auto-layout horizontal, padding `12 20` (h ≥1.5× v), gap 8,
  sizing hug, radius token, label style, ikon slot opsional.
  Target sentuh ≥44pt (mobile). Disabled tetap terbaca, bukan opacity
  membunuh kontras.
- **Badge/Pill** `Badge/Status/Success|Warning|Error|Neutral`:
  hug, padding `4 10`, radius full, label/caption, warna status
  semantic + teks (jangan warna saja sebagai pembeda).
- **Card** `Card/Post/4x5`, `Card/List/Default`: auto-layout vertical,
  padding space/4–6, gap space/3–4, media slot fill rasio terkunci,
  teks fill wrap, footer slot. Uji teks panjang worst-case.
- **Input** `Input/Text/Default|Focus|Error|Disabled`: label di atas,
  field fill, border subtle → focus ring style, pesan error teks +
  ikon, tinggi ≥44.
- **Header/Footer template**: auto-layout horizontal spaceBetween,
  logo slot (LOGO ≠ TEXT: logo path/asli, bukan teks font mirip),
  nav/CTA hug, safe-area dari canvas preset.
- **Avatar/Icon**: fixed, rasio 1:1, ikon vektor satu keluarga stroke
  grammar; optical centering ikon asimetris 1–3px.

## Variant & property discipline

Properti hanya yang berubah nyata. Variant axis secukupnya
(state × ukuran × tone); ledakan kombinasi = pecah komponen atau
pakai property boolean/slot. Nama variant `Property=value` konsisten
antar komponen (`State=Hover`, `Size=Large`). Default variant =
yang paling sering dipakai.

## Auto-layout & constraints di komponen

Wrapper auto-layout dulu, anak `parent` eksplisit. Teks: lebar tetap/
fill + tinggi hug + wrap. `sizingH/V`: hug untuk pill/button/badge,
fill untuk teks/kontainer, fixed artboard/ikon/avatar. Constraints
tahan resize: pin tepi yang bermakna, stretch hanya yang memang
meregang. Bangun hierarki Frame → Auto-Layout → Children dalam satu
`batch` (satu undo step, rollback bila gagal).

## Uji komponen sebelum selesai

1. Resize sempit + lebar: tidak overflow/clipping/tabrak.
2. Teks terpanjang realistis + teks kosong: layout tidak runtuh.
3. Mode Light + Dark (atau Brand-Alt): kontras lolos.
4. Instance override teks/ikon lewat properti bekerja.
5. Screenshot komponen di `01-Components` diperiksa visual-critic.

## Anti-pattern

Komponen kembar beda nama; hex lepas di dalam komponen; koordinat
manual untuk daftar/header/footer; variant untuk perbedaan isi;
teks instance diedit karakter langsung; logo diketik ulang sebagai
teks; ikon raster/emoji struktural; shadow arah acak.
