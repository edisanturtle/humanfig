# Canvas Presets & Safe Area — figcraft-layout-engine

| Format | Ukuran | Margin/safe area | Catatan |
|---|---|---|---|
| IG Feed 4:5 | 1080×1350 | 64–80 semua sisi | format sosial default; judul di zona atas-tengah |
| IG Square 1:1 | 1080×1080 | 64 | padatkan sekunder, jangan shrink semua |
| Story/Reels 9:16 | 1080×1920 | atas 250, bawah 250–300, samping 64 | UI platform (profil, caption, CTA) menutup tepi; wajah/teks di tengah aman |
| Slide/YT Thumbnail 16:9 | 1920×1080 | 80–120 | teks besar sedikit kata; cek thumbnail 64/32px |
| Web Desktop Hero | 1440×900 | kontainer 1200, 12 kol, gutter 24 | margin luar (1440-1200)/2=120 |
| Mobile App | 390×844 | samping 16–20, bottom safe 34, status bar atas | target sentuh ≥44pt |
| Print A4 | 2480×3508 @300dpi | margin aman ≥150px (~13mm), bleed 3mm=35px | catat bleed; teks jauh dari trim |
| Print A3 | 3508×4961 @300dpi | idem proporsional | idem |

Aturan: elemen penting tidak di safe-area terlarang; background/
tekstur full-bleed boleh. Guide safe-area hanya di Drafts/template,
disembunyikan/dihapus dari Final. Rasio teks dihitung dari lebar
kanvas format tujuan saat reflow. Carousel: konsistensi margin,
posisi logo/footer, dan ritme antar slide; slide pertama hook,
terakhir CTA — tetap satu sistem.
