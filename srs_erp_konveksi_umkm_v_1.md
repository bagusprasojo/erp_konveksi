# Software Requirements Specification (SRS) – Teknis
## ERP Konveksi UMKM Berbasis Seri Kain, Production Tracking, Warehouse Ledger & Manufacturing Accounting

---

## 1. Tujuan
Dokumen ini menjadi **blueprint teknis** untuk perancangan database, modul, state machine, dan alur proses sistem ERP Konveksi UMKM.

Fokus utama:
- Batch kain berbasis **Seri → Kain Item**
- Produksi: **Cutting → WIP → Subkon → Barang Jadi**
- Multi gudang + **IN_TRANSIT**
- Penjualan kain & barang jadi
- Akuntansi manufaktur sederhana (FIFO / Average, closing bulanan)

---

## 2. Arsitektur Konsep Inti

```
Seri → Kain Item → Cutting Batch → Cutting Unit → Barang Jadi
                 ↘ (bisa dijual sebagai kain)
```

Semua pergerakan stok dihitung dari **Warehouse Stock Ledger**.

---

## 3. Desain Database (Entitas & Tabel)

### 3.1 Master

#### tabel: `fabric_series`
| field | type | note |
|---|---|---|
| id | uuid | PK |
| code | varchar | kode seri |
| motif | varchar | |
| supplier_id | fk | |
| purchase_date | date | |
| notes | text | |

#### tabel: `fabric_item`
| field | type | note |
|---|---|---|
| id | uuid | PK |
| series_id | fk | |
| color | varchar | |
| length_initial_m | decimal | panjang awal |
| length_remaining_m | decimal | sisa meter |
| status | enum(UTUH,PARSIAL,HABIS,TERJUAL) | |
| warehouse_id | fk | lokasi saat ini |

#### tabel: `product`
| field | type |
|---|---|
| id | uuid |
| code | varchar |
| name | varchar |
| selling_price | decimal |

#### tabel: `material`
| field | type |
|---|---|
| id | uuid |
| name | varchar |
| unit | varchar |
| price | decimal |

#### tabel: `warehouse`
| id | name | type(RAW,WIP,FG,SYSTEM) |

#### tabel: `subcontractor`
| id | name | treated as warehouse WIP |

---

### 3.2 Produksi

#### tabel: `cutting_batch`
| field | type |
|---|---|
| id | uuid |
| fabric_item_id | fk |
| cut_date | date |
| used_length_m | decimal |
| result_qty | int |
| cutting_cost_per_pcs | decimal |
| notes | text |

#### tabel: `cutting_unit`
| field | type | note |
|---|---|---|
| id | uuid | PK |
| batch_id | fk | |
| product_id | fk | bisa beda-beda per unit |
| cost_initial | decimal | nilai saat cutting |
| status | enum(READY,IN_TRANSIT,AT_SUBCON,FINISHED,DEFECT) | |
| warehouse_id | fk | lokasi |

---

### 3.3 Barang Jadi

#### tabel: `finished_good`
| field | type |
|---|---|
| id | uuid |
| cutting_unit_id | fk |
| product_id | fk |
| total_cost | decimal |
| warehouse_id | fk |
| status | enum(READY,SOLD) |

---

### 3.4 Warehouse Ledger (Jantung Stok)

#### tabel: `warehouse_stock_ledger`
| field | type |
|---|---|
| id | uuid |
| datetime | timestamp |
| warehouse_id | fk |
| item_type | enum(FABRIC,CUTTING,FG,MATERIAL) |
| item_id | uuid |
| qty_in | decimal |
| qty_out | decimal |
| ref_type | varchar |
| ref_id | uuid |

---

### 3.5 Mutasi Gudang

#### tabel: `warehouse_transfer`
| field | type |
|---|---|
| id | uuid |
| from_warehouse | fk |
| to_warehouse | fk |
| status | enum(DRAFT,SENT,RECEIVED) |
| sent_at | datetime |
| received_at | datetime |

#### tabel: `warehouse_transfer_item`
| transfer_id | item_type | item_id | qty |

---

## 4. State Machine

### 4.1 fabric_item
UTUH → PARSIAL → HABIS / TERJUAL

### 4.2 cutting_unit
READY → IN_TRANSIT → AT_SUBCON → FINISHED

### 4.3 finished_good
READY → SOLD

### 4.4 warehouse_transfer
DRAFT → SENT → RECEIVED

---

## 5. Algoritma Proses Penting

### 5.1 Saat Cutting Disimpan
1. Update `fabric_item.length_remaining_m -= used_length_m`
2. Update status kain (PARSIAL/HABIS)
3. Hitung:
```
fabric_cost = used_length_m × harga_per_meter (FIFO/AVG)
initial_cost_per_pcs = (fabric_cost + (cutting_cost_per_pcs × result_qty)) / result_qty
```
4. Generate `cutting_unit` sejumlah `result_qty`
5. Insert ledger IN ke gudang WIP

### 5.2 Kirim ke Subkon
- Buat transfer ke gudang SYSTEM
- Saat received → masuk gudang subkon

### 5.3 Terima Barang Jadi
Per cutting_unit:
```
total_cost = cost_initial + sewing_cost_per_pcs
```
Buat `finished_good` + ledger ke gudang FG

---

## 6. Perhitungan Stok

### Stok kain
SUM ledger FABRIC per gudang

### WIP
COUNT cutting_unit status READY / AT_SUBCON

### Stok barang jadi
COUNT finished_good status READY

---

## 7. Akuntansi & Closing Bulanan

Saat closing:
1. Hitung pemakaian material pendukung:
```
awal + beli - akhir
```
2. Bagi rata ke seluruh cutting_unit periode tsb
3. Update cost_initial cutting_unit
4. Finalisasi nilai WIP & FG

Metode persediaan: FIFO / Average (dipilih saat setup)

---

## 8. Modul & Hak Akses

| Modul | Role |
|---|---|
| Master | Admin |
| Pembelian kain | Admin gudang |
| Cutting | Tukang potong |
| Mutasi gudang | Admin gudang |
| Subkon | Admin gudang |
| Barang jadi | Admin gudang |
| Penjualan | Bagian toko |
| Akuntansi & closing | Keuangan |
| Laporan | Owner |

---

## 9. Laporan Wajib
- Stok kain per seri/warna/gudang
- WIP per gudang/subkon
- Stok FG per gudang
- Nilai persediaan
- HPP per produk
- Produktivitas subkon

---

## 10. Non Fungsional
- Web based
- Audit trail dari ledger
- Performa query stok berbasis ledger
- UI cutting sangat sederhana

---

## 11. Catatan Implementasi
- Tidak ada field stok di tabel barang
- Semua stok dihitung dari ledger
- IN_TRANSIT hanya 1 gudang SYSTEM
- cutting_unit dibuat otomatis oleh sistem

