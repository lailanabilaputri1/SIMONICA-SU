
import os
import psycopg2
from psycopg2.extras import execute_values

# =====================================
# 1. KONEKSI DATABASE
# =====================================

DB_CABAI_SUMUT = os.environ["DBS_CABAI_SUMUT"]
DB_CMK = os.environ["DBS_CMK"]
DB_CR = os.environ["DBS_CR"]


def get_source_data(database_url, komoditas):

    conn = psycopg2.connect(database_url)

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    kode_cabai,
                    tahun,
                    kabupaten,
                    produksi_kw,
                    harga_produsen_per_kg,
                    harga_konsumen_per_kg
                FROM public.cabai
            """)

            rows = cur.fetchall()

        return [
            (
                row[0],
                row[1],
                row[2],
                komoditas,
                row[3],
                row[4],
                row[5]
            )
            for row in rows
        ]

    finally:
        conn.close()


# =====================================
# 2. AMBIL DATA DARI KEDUA DATABASE
# =====================================

def synchronize():

    data_cmk = get_source_data(
        DB_CMK,
        "CABAI MERAH KERITING"
    )

    data_cr = get_source_data(
        DB_CR,
        "CABAI RAWIT"
    )

    all_data = data_cmk + data_cr

    print("Data CMK:", len(data_cmk))
    print("Data CR:", len(data_cr))
    print("Total data:", len(all_data))

    if len(all_data) != len(data_cmk) + len(data_cr):
        raise Exception("Jumlah data tidak sesuai")

    # =====================================
    # 3. MASUKKAN KE DATABASE PUSAT
    # =====================================

    conn = psycopg2.connect(DB_CABAI_SUMUT)

    try:
        with conn:

            with conn.cursor() as cur:

                # Hapus data lama berdasarkan kode sumber
                cur.execute("""
                    DELETE FROM public.cabai_pusat
                    WHERE kode_cabai LIKE 'CMK_%'
                       OR kode_cabai LIKE 'CR_%'
                """)

                # Masukkan data terbaru
                execute_values(
                    cur,
                    """
                    INSERT INTO public.cabai_pusat (
                        kode_cabai,
                        tahun,
                        kabupaten,
                        komoditas,
                        produksi_kw,
                        harga_produsen_per_kg,
                        harga_konsumen_per_kg
                    )
                    VALUES %s
                    """,
                    all_data
                )

        print("Sinkronisasi berhasil!")
        print("Total data masuk:", len(all_data))

    finally:
        conn.close()


if __name__ == "__main__":
    synchronize()
