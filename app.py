import os
from flask import Flask, render_template, request
from main import SistemHotel

app = Flask(__name__)

# Di Vercel filesystem hanya writable di /tmp; di lokal pakai folder proyek
db_path = "/tmp/hotel.db" if os.environ.get("VERCEL") else "hotel.db"
hotel = SistemHotel(db_path)


@app.route("/", methods=["GET"])
def beranda(pesan=""):
    return render_template(
        "index.html",
        kamar_list=hotel.ambil_kamar(),
        riwayat=hotel.ambil_reservasi(),
        pesan=pesan,
    )


@app.route("/checkin", methods=["POST"])
def checkin():
    nomor = request.form.get("nomor", "").strip()
    tamu = request.form.get("tamu", "").strip()
    try:
        malam = int(request.form.get("malam", "1"))
    except ValueError:
        return beranda("Jumlah malam harus berupa angka.")

    hasil = hotel.proses_checkin(nomor, tamu, malam)
    return beranda(hasil)


@app.route("/checkout", methods=["POST"])
def checkout():
    nomor = request.form.get("nomor", "").strip()
    hasil = hotel.proses_checkout(nomor)
    return beranda(hasil)


if __name__ == "__main__":
    app.run(debug=True)
