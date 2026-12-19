from flask import Flask, render_template, request, redirect, url_for
from main import HotelSystem

app = Flask(__name__)
hotel = HotelSystem()


@app.route("/")
def index():
    kamar_tersedia = [k for k in hotel.kamar_list if k.status == "TERSEDIA"]
    return render_template(
        "index.html",
        kamar_list=hotel.kamar_list,
        kamar_tersedia=kamar_tersedia,
        reservasi_list=hotel.reservasi_list,
        stats=hotel.ringkasan(),
    )


@app.route("/checkin", methods=["POST"])
def checkin():
    nomor_kamar = request.form.get("nomor_kamar")
    nama_tamu = request.form.get("nama_tamu", "").strip()
    malam = int(request.form.get("malam", 1) or 1)
    diskon = int(request.form.get("diskon", 0) or 0)

    if nomor_kamar and nama_tamu and malam > 0:
        hotel.check_in(nomor_kamar, nama_tamu, malam, diskon)

    return redirect(url_for("index"))


@app.route("/checkout/<nomor_kamar>", methods=["POST"])
def checkout(nomor_kamar):
    hotel.check_out(nomor_kamar)
    return redirect(url_for("index"))


@app.route("/hapus/<int:id_res>", methods=["POST"])
def hapus(id_res):
    hotel.hapus_reservasi(id_res)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
