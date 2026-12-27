---
name: figcraft-diagram-board
description: "Diagramming FigCraft Board via mermaid_to_board: flowchart user flow, pipeline, arsitektur sistem, game core loop, funnel/decision tree jadi shape+connector editable. Board-first file.newBoard, hanya sintaks flowchart/graph, label singkat, polish screenshot. Gunakan untuk flowchart/journey/architecture di FigCraft."
version: "1.0.0"
---

# FigCraft Diagram Board — flowchart editable, bukan gambar mati

Pasangan: `brand-kit-figcraft` (warna/tipografi node),
`figcraft-visual-critic` (screenshot QA). Pola siap pakai:
`references/mermaid_board_patterns.md`.

## Workflow wajib

1. **Board-first:** pastikan dokumen aktif adalah Board.
   Command terverifikasi 0.21.0: `file.newBoard {name?}`,
   `board.shape/connector/sticky/table/mermaid` dll. via
   `list_commands` filter `board` — cek ulang, jangan tebak.
   `mermaid_to_board` di dokumen design error; buat board dulu.
2. **Tulis Mermaid flowchart saja:** `flowchart TD|TB|BT|LR|RL`
   atau `graph`. Node jadi shape editable, connector mengikuti
   shape saat digeser.
3. **Kompatibilitas keras — hindari:** `sequenceDiagram`,
   `gantt`, `erDiagram`, `subgraph`, `classDef`/`class`,
   `style` inline. Semuanya ditolak/berisiko di mermaid_to_board.
4. **Label 4–6 kata** per node; detail panjang taruh di sticky/
   catatan terpisah, bukan di shape.
5. **Pengelompokan** (swimlane/phase): shape/section container
   terpisah di belakang diagram setelah penempatan, atau pecah
   beberapa diagram ringkas berdampingan. Jangan paksa subgraph.
6. **Polish + QA:** `set_properties` warna/tipografi node selaras
   brand aktif, lalu `screenshot`: label tidak terpotong, garis
   tidak silang membingungkan, arah baca jelas 5 detik.
   Perbaiki maks 3 putaran ala visual-critic.
