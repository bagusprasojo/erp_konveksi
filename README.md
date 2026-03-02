# ERP Konveksi UMKM (Django)

## Jalankan
```bash
python manage.py runserver
```

## Seed Data
```bash
python manage.py seed_data
```

## Akun Default
- `admin` / `password123`
- `gudang` / `password123`
- `cutting` / `password123`
- `toko` / `password123`
- `finance` / `password123`
- `owner` / `password123`

## Alur Penerimaan Kain (Bundling)
1. Buat `Master Seri Kain`.
2. Menu `Penerimaan Kain` → buat receipt (seri, supplier, gudang, harga/m).
3. Di detail receipt, tambah bundling (5 item warna per bundling).
"# erp_konveksi" 
