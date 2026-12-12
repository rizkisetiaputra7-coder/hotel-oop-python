from abc import ABC, abstractmethod
import sqlite3


# 1. ABSTRACTION: Kerangka dasar semua tipe kamar
class Kamar(ABC):
    def __init__(self, nomor: str, tarif_per_malam: float, status: str = "TERSEDIA"):
        self.nomor = nomor
        self.tarif_per_malam = float(tarif_per_malam)
        self.__status = status  # 2. ENCAPSULATION: status disembunyikan

    @property
    def status(self) -> str:
        return self.__status

    def check_in_status(self) -> bool:
        if self.__status != "TERSEDIA":
            return False
        self.__status = "TERISI"
        return True

    def check_out_status(self) -> None:
        self.__status = "TERSEDIA"

    @abstractmethod
    def tipe_kamar(self) -> str:
        pass

    @abstractmethod
    def hitung_biaya(self, malam: int) -> float:  # 4. POLYMORPHISM
        pass


# 3. INHERITANCE: Mewarisi class Kamar
class KamarStandar(Kamar):
    def tipe_kamar(self) -> str:
        return "Standar"

    def hitung_biaya(self, malam: int) -> float:
        return self.tarif_per_malam * malam


class KamarDeluxe(Kamar):
    def __init__(self, nomor: str, tarif_per_malam: float, biaya_layanan: float = 50000, status: str = "TERSEDIA"):
        super().__init__(nomor, tarif_per_malam, status)
        self.biaya_layanan = float(biaya_layanan)

    def tipe_kamar(self) -> str:
        return "Deluxe"

    def hitung_biaya(self, malam: int) -> float:
        return (self.tarif_per_malam * malam) + self.biaya_layanan


class SistemHotel:
    def __init__(self, db_name: str = "hotel.db"):
        self.db_name = db_name
        self._buat_tabel()

    def _koneksi(self):
        return sqlite3.connect(self.db_name)

    def _buat_tabel(self):
        with self._koneksi() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS kamar (
                    nomor TEXT PRIMARY KEY,
                    tipe TEXT NOT NULL,
                    tarif REAL NOT NULL,
                    layanan REAL NOT NULL,
                    status TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS reservasi (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nomor TEXT NOT NULL,
                    tamu TEXT NOT NULL,
                    malam INTEGER NOT NULL,
                    total REAL NOT NULL,
                    status_sewa TEXT NOT NULL
                )
            """)
            cek = conn.execute("SELECT COUNT(*) FROM kamar").fetchone()[0]
            if cek == 0:
                data_awal = [
                    ("101", "Standar", 300000.0, 0.0, "TERSEDIA"),
                    ("102", "Standar", 300000.0, 0.0, "TERSEDIA"),
                    ("201", "Deluxe", 550000.0, 50000.0, "TERSEDIA"),
                    ("202", "Deluxe", 550000.0, 50000.0, "TERSEDIA"),
                ]
                conn.executemany("INSERT INTO kamar VALUES (?, ?, ?, ?, ?)", data_awal)
            conn.commit()

    def _ke_objek(self, row) -> Kamar:
        nomor, tipe, tarif, layanan, status = row
        if tipe == "Deluxe":
            return KamarDeluxe(nomor, tarif, layanan, status)
        return KamarStandar(nomor, tarif, status)

    def ambil_kamar(self) -> list[Kamar]:
        with self._koneksi() as conn:
            rows = conn.execute("SELECT nomor, tipe, tarif, layanan, status FROM kamar ORDER BY nomor").fetchall()
        return [self._ke_objek(r) for r in rows]

    def proses_checkin(self, nomor: str, tamu: str, malam: int) -> str:
        if malam <= 0 or not tamu.strip():
            return "Nama tamu tidak boleh kosong dan malam harus lebih dari 0."

        with self._koneksi() as conn:
            row = conn.execute("SELECT nomor, tipe, tarif, layanan, status FROM kamar WHERE nomor = ?", (nomor,)).fetchone()
            if not row:
                return "Nomor kamar tidak ditemukan."

            kamar = self._ke_objek(row)
            if not kamar.check_in_status():
                return f"Kamar {kamar.nomor} sedang {kamar.status}."

            total = kamar.hitung_biaya(malam)
            conn.execute("UPDATE kamar SET status = ? WHERE nomor = ?", (kamar.status, kamar.nomor))
            conn.execute(
                "INSERT INTO reservasi (nomor, tamu, malam, total, status_sewa) VALUES (?, ?, ?, ?, 'AKTIF')",
                (kamar.nomor, tamu.strip(), malam, total),
            )
            conn.commit()
        return f"Check-in sukses! Tamu: {tamu.strip()} | Kamar {kamar.nomor} ({kamar.tipe_kamar()}) | Total: Rp{total:,.0f}"

    def proses_checkout(self, nomor: str) -> str:
        with self._koneksi() as conn:
            row = conn.execute("SELECT nomor, tipe, tarif, layanan, status FROM kamar WHERE nomor = ?", (nomor,)).fetchone()
            if not row:
                return "Nomor kamar tidak ditemukan."

            kamar = self._ke_objek(row)
            if kamar.status != "TERISI":
                return f"Kamar {kamar.nomor} memang sedang kosong."

            kamar.check_out_status()
            conn.execute("UPDATE kamar SET status = ? WHERE nomor = ?", (kamar.status, kamar.nomor))
            conn.execute("UPDATE reservasi SET status_sewa = 'SELESAI' WHERE nomor = ? AND status_sewa = 'AKTIF'", (nomor,))
            conn.commit()
        return f"Check-out sukses! Kamar {kamar.nomor} kini TERSEDIA."

    def ambil_reservasi(self):
        with self._koneksi() as conn:
            return conn.execute("SELECT id, nomor, tamu, malam, total, status_sewa FROM reservasi ORDER BY id DESC").fetchall()


def jalankan_menu():
    hotel = SistemHotel("hotel.db")

    while True:
        print("\n=== HOTEL MANAGEMENT SYSTEM (PYTHON OOP + SQLITE) ===")
        print("1. Lihat Daftar Kamar")
        print("2. Check-In Tamu")
        print("3. Check-Out Tamu")
        print("4. Lihat Riwayat Reservasi")
        print("0. Keluar")

        pilih = input("Pilih menu: ").strip()
        if pilih == "1":
            for k in hotel.ambil_kamar():
                print(f"- Kamar {k.nomor} | {k.tipe_kamar()} | Rp{k.tarif_per_malam:,.0f}/malam | {k.status}")
        elif pilih == "2":
            nomor = input("Nomor kamar (101/102/201/202): ").strip()
            tamu = input("Nama tamu: ").strip()
            try:
                malam = int(input("Jumlah malam: ").strip())
                print(hotel.proses_checkin(nomor, tamu, malam))
            except ValueError:
                print("Jumlah malam harus angka.")
        elif pilih == "3":
            nomor = input("Nomor kamar yang check-out: ").strip()
            print(hotel.proses_checkout(nomor))
        elif pilih == "4":
            data = hotel.ambil_reservasi()
            if not data:
                print("Belum ada reservasi.")
            for r in data:
                print(f"#{r[0]} | Kamar {r[1]} | Tamu: {r[2]} | {r[3]} malam | Rp{r[4]:,.0f} | {r[5]}")
        elif pilih == "0":
            print("Selesai.")
            break
        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    jalankan_menu()
