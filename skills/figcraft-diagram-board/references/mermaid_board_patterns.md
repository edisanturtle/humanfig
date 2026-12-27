# Pola Mermaid Board Siap Pakai

Hanya flowchart/graph; tanpa subgraph/classDef/style/sequence/
gantt/erDiagram. Label maks 4–6 kata. Ganti label, pertahankan
struktur. Diamond keputusan: `{"Ya atau tidak?"}`.

## User Flow / Onboarding (LR)
```mermaid
flowchart LR
  A[Buka aplikasi] --> B{Sudah punya akun?}
  B -->|Ya| C[Login]
  B -->|Tidak| D[Daftar akun]
  D --> E[Verifikasi email]
  C --> F[Beranda]
  E --> F
```

## Content Production Pipeline (LR)
```mermaid
flowchart LR
  A[Brief masuk] --> B[Riset referensi]
  B --> C[Script dan storyboard]
  C --> D[Desain FigCraft]
  D --> E{Visual critic lolos?}
  E -->|Tidak| D
  E -->|Ya| F[Export handoff]
  F --> G[Publish]
```

## System Architecture (TD)
```mermaid
flowchart TD
  A[User] --> B[Web app]
  B --> C[API gateway]
  C --> D[Auth service]
  C --> E[Core service]
  E --> F[(Database)]
  E --> G[Job queue]
  G --> H[Worker]
```

## Game Core Loop (TD)
```mermaid
flowchart TD
  A[Mulai giliran] --> B[Pilih aksi]
  B --> C{Aksi valid?}
  C -->|Tidak| B
  C -->|Ya| D[Jalankan aksi]
  D --> E[Update skor]
  E --> F{Menang?}
  F -->|Tidak| A
  F -->|Ya| G[Game selesai]
```

## Business Funnel & Decision (TD)
```mermaid
flowchart TD
  A[Lihat konten] --> B[Klik profil]
  B --> C{Baca penawaran?}
  C -->|Tidak| D[Retargeting]
  D --> A
  C -->|Ya| E[Checkout]
  E --> F{Bayar berhasil?}
  F -->|Tidak| G[Follow up]
  F -->|Ya| H[Pelanggan]
```
