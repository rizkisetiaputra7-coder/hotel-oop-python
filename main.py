class Kamar:
    def __init__(self, nomor, tipe, tarif):
        self.nomor = nomor
        self.tipe = tipe
        self.tarif = tarif
        self.status = "TERSEDIA"

    def set_terisi(self):
        self.status = "TERISI"

    def set_tersedia(self):
        self.status = "TERSEDIA"


class Reservasi:
    def __init__(self, id_res, nomor_kamar, nama_tamu, malam, tarif_per_malam, diskon_persen=0):
        self.id = id_res
        self.nomor_kamar = nomor_kamar
        self.nama_tamu = nama_tamu
        self.malam = malam
        self.diskon_persen = max(0, min(100, diskon_persen))
        subtotal = tarif_per_malam * malam
        self.potongan = int(subtotal * (self.diskon_persen / 100))
        self.total = subtotal - self.potongan
        self.status = "AKTIF"

    def selesaikan(self):
        self.status = "SELESAI"


class HotelSystem:
    def __init__(self):
        self.kamar_list = [
            Kamar("101", "Standar", 300000),
            Kamar("102", "Standar", 300000),
            Kamar("201", "Deluxe", 550000),
            Kamar("202", "Deluxe", 550000),
        ]
        self.reservasi_list = []
        self.next_id = 1

    def cari_kamar(self, nomor):
        for kamar in self.kamar_list:
            if kamar.nomor == nomor:
                return kamar
        return None

    def check_in(self, nomor_kamar, nama_tamu, malam, diskon_persen=0):
        kamar = self.cari_kamar(nomor_kamar)
        if kamar and kamar.status == "TERSEDIA":
            kamar.set_terisi()
            res = Reservasi(self.next_id, nomor_kamar, nama_tamu, malam, kamar.tarif, diskon_persen)
            self.reservasi_list.append(res)
            self.next_id += 1
            return True
        return False

    def check_out(self, nomor_kamar):
        kamar = self.cari_kamar(nomor_kamar)
        if kamar and kamar.status == "TERISI":
            kamar.set_tersedia()
            for res in reversed(self.reservasi_list):
                if res.nomor_kamar == nomor_kamar and res.status == "AKTIF":
                    res.selesaikan()
                    break
            return True
        return False

    def hapus_reservasi(self, id_res):
        for idx, res in enumerate(self.reservasi_list):
            if res.id == id_res:
                if res.status == "AKTIF":
                    kamar = self.cari_kamar(res.nomor_kamar)
                    if kamar:
                        kamar.set_tersedia()
                self.reservasi_list.pop(idx)
                return True
        return False

    def ringkasan(self):
        tersedia = sum(1 for k in self.kamar_list if k.status == "TERSEDIA")
        terisi = sum(1 for k in self.kamar_list if k.status == "TERISI")
        total_pendapatan = sum(r.total for r in self.reservasi_list)
        return {
            "tersedia": tersedia,
            "terisi": terisi,
            "total_reservasi": len(self.reservasi_list),
            "total_pendapatan": total_pendapatan,
        }
