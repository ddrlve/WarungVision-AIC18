# docs

Dokumentasi metodologi dan berkas rujukan kompetisi AIC COMPFEST 18.

## Isi

```
METODOLOGI.md              strategi dataset, alur pengembangan model, alur integrasi ke kode
[AIC] AI Innovation Challenge.pdf   rulebook kompetisi
Laporan_Timnya Olip - Lisa Olivia.pdf   laporan tim
Proposal_AIC_COMPFEST.docx  proposal awal
```

`METODOLOGI.md` adalah rujukan utama untuk memahami kenapa pipeline WarungVision berbentuk
Detection + Embedding Retrieval (bukan classifier tertutup), dataset apa yang dipakai di tiap
tahap (SKU-110K untuk deteksi, RPC untuk embedding), dan bagaimana model hasil training di
Kaggle diintegrasikan ke layanan backend/frontend. Baca berkas ini sebelum mengubah arsitektur
inti di `backend/app/`.
