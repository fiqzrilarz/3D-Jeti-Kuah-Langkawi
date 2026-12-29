# 3D Jeti Kuah Langkawi

Model 1:1 Terminal Feri Penumpang Kuah, tiga pier, Jetty Point dan tapak sekeliling, bersama viewer web interaktif dan aset game.
1 unit = 1 meter. Paras laut = 0, dek jeti = +2.5 m.

## Viewer web
Laman statik di root repo: `index.html` + `app.js`. three.js 0.170 dan font ada dalam `vendor/`, jadi tiada CDN diperlukan.

Buka secara lokal (perlu server, bukan klik dua kali pada fail):

```bash
python3 -m http.server 8000
```

Kemudian buka http://localhost:8000.

GitHub Pages: Settings > Pages > Deploy from a branch > pilih branch utama dan folder `/ (root)`.

## Isi
| Folder/fail | Guna |
|---|---|
| `models/JetiKuah_LOD0.glb`, `_LOD1`, `_LOD2` | Scene penuh, texture terbenam |
| `models/JetiKuah_Collision.glb` | Mesh collision (convex) untuk seni bina dan tapak |
| `models/fbx/SM_KJ_*.fbx` | Komponen modular LOD0 + collision `UCX_` |
| `models/fbx/SM_KJ_*_LOD1.fbx`, `_LOD2.fbx` | LOD untuk komponen sama |
| `models/placement.json` | Kedudukan setiap komponen dan prop (meter, paksi Blender) |
| `models/JetiKuah.blend` | Fail Blender, texture dipek |
| `textures/` | BaseColor, Normal (OpenGL, Y+), ORM (R=AO, G=Roughness, B=Metallic) |
| `index.html`, `app.js`, `vendor/` | Viewer web |
| `source/` | Skrip penjana. `python3 build.py 0 fbx blend` (perlu `pip install bpy`) |

## Unreal
1. Import texture. Untuk Normal, tanda **Flip Green Channel** (Unreal guna format DirectX). Untuk ORM, matikan sRGB.
2. Import `SM_KJ_*.fbx` tanpa `_LOD`. Matikan **Auto Generate Collision** supaya `UCX_` digunakan.
3. Dalam Static Mesh Editor, LOD Import: pilih `_LOD1` dan `_LOD2`.
4. FBX tidak membawa sambungan texture. Material dinamakan `KJ_*`; padanan texture ada dalam `source/core.py`.
5. Pivot tiap mesh di tengah komponen. Kedudukan ada dalam `placement.json`: darab 100 untuk cm, dan songsangkan tanda Y serta yaw.

## Unity / Godot
GLB terus (Unity: glTFast). Godot 4 import GLB secara asli.

## Ketepatan
- Diukur: pelan, garis bumbung, pier, ponton, kanopi (OpenStreetMap + satelit). Anggaran ralat 1-2 m.
- Dikira dari foto 2017 dan 2025: tinggi fasad, jarak tiang 6.06 m, huruf.
- Tafsiran: dinding terminal sebelah darat, sisi selatan Jetty Point, plant bumbung, nama kedai.
- Tiada bahagian dalam bangunan. Feri, kereta dan pokok ialah prop generik.
- Paksi model diputar 14.35 darjah lawan jam dari timur-barat sebenar.

## Lesen dan atribusi
- Pelan berasaskan data © penyumbang OpenStreetMap (ODbL). Kekalkan kredit ini dalam game.
- Font papan tanda: Cabin dan Pacifico (OFL), Yellowtail (Apache 2.0).
- three.js (MIT), dalam `vendor/three`.
- Texture dijana secara prosedur. Tiada foto pihak ketiga di dalam aset.
