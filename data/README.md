# data

Local storage for a store's own catalog gallery. A persisted volume, not part of the Docker
image; its contents are specific to each install (each warung) and are not committed to git.

## Contents

```
catalog/
  vectors.npy   embedding for each onboarded product, one row per product
  meta.json     product names, index-aligned with vectors.npy
```

Both files are created automatically by `backend/app/catalog.py` the first time a product
is registered through `POST /onboard`. This folder is empty on first clone, that's expected.

## Resetting the catalog

Delete the contents of `data/catalog/` (not the folder itself), then restart the backend.
The catalog starts empty again, and every product needs to be re-registered through the
"Daftarkan Produk Baru" tab in the frontend.

Deliberately simple implementation: a numpy array plus JSON metadata, no external vector
database, per the MVP scope constraints in `CLAUDE.md`.
