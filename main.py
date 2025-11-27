import json
import datetime
import os
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.pagesizes import landscape

FILE_FILM = "film_data.json"
FILE_RESERVASI = "reservasi.json"
FILE_KURSI = "status_kursi.json"
FILE_USERS = "users.json"


JUMLAH_BARIS = 5
JUMLAH_KURSI_PER_BARIS = 10
NAMA_BIOSKOP = "Bioskop TPL IPB"
console = Console()


def load_data(filename, default_data):
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        save_data(filename, default_data)
        data = default_data
    return data


def save_data(filename, data):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)


def tampilkan_denah(denah):
    console.print(
        "\n---------- [bold yellow]LAYAR BIOSKOP[/] ----------", justify="center")
    for baris in denah:
        baris_str = ""
        for kursi in baris:
            if kursi == 'X':
                baris_str += f"[on red][bold black] X  [/bold black][/on red] "
            else:
                baris_str += f"[on green][bold black]{kursi:^4}[/bold black][/on green] "
        console.print(baris_str, justify="center")
    console.print("\n[green]■[/] = Tersedia  [red]■[/] = Terisi\n")


def tampilkan_film(list_film):
    if not list_film:
        console.print("Maaf, sedang tidak ada film yang tayang.",
                      style="bold red")
        return False
    tabel_film = Table(title="[bold cyan]Daftar Film dan Jadwal Tayang[/]",
                       header_style="bold magenta",
                       border_style="green")
    tabel_film.add_column("No.", justify="center", style="cyan")
    tabel_film.add_column("Judul Film", style="white",
                          justify="center", min_width=30)
    tabel_film.add_column("Studio", style="yellow", justify="center")
    tabel_film.add_column("Jadwal Tayang", justify="center", style="cyan")
    tabel_film.add_column("Harga", justify="center", style="green")

    for i, film in enumerate(list_film):
        jadwal_str = ', '.join(film['jadwal'])
        tabel_film.add_row(
            str(i+1),
            film['judul'],
            film['studio'],
            jadwal_str,
            f"Rp {film['harga']:,}"
        )
    console.print(tabel_film)
    return True


def cetak_tiket(tiket_data):
    konten = f"""
[bold]Kode Booking : {tiket_data['kode_booking']}[/]
Nama Pemesan : {tiket_data['nama']}
Tanggal Beli : {tiket_data['tanggal_beli']}
--------------------------------------------------
Film         : {tiket_data['film']}
Studio       : {tiket_data['studio']}
Jam Tayang   : {tiket_data['jam_tayang']}
Jumlah Tiket : {tiket_data['jumlah_tiket']} tiket
Kursi        : [bold]{', '.join(tiket_data['kursi'])}[/]
--------------------------------------------------
[bold green]TOTAL HARGA    : Rp {tiket_data['total_harga']:,}[/]
"""

    panel_tiket = Panel(
        konten,
        title=f"[bold yellow]TIKET BIOSKOP - {NAMA_BIOSKOP}[/]",
        subtitle="[cyan]--- Terima kasih, selamat menonton! ---[/cyan]",
        border_style="yellow",
        padding=(1, 2)
    )
    console.print(panel_tiket)


def buat_denah_awal(baris, kursi_per_baris):
    denah = []
    for i in range(baris):
        nama_baris = chr(ord('A') + i)
        list_kursi_satu_baris = [
            f"{nama_baris}{j+1}" for j in range(kursi_per_baris)]
        denah.append(list_kursi_satu_baris)
    return denah


def pilih_film(list_film):
    while True:
        try:
            pilihan = int(console.input(
                f"[bold yellow]Pilih film (1-{len(list_film)}): [/]"))
            if 1 <= pilihan <= len(list_film):
                return list_film[pilihan-1]
            else:
                console.print("Pilihan tidak valid.", style="bold red")
        except ValueError:
            console.print("Input salah. Masukkan angka.", style="bold red")


def pilih_jadwal(film_terpilih):
    console.print(f"\nJadwal tayang untuk [bold]{film_terpilih['judul']}[/]:")
    jadwal = film_terpilih['jadwal']
    for i, jam in enumerate(jadwal):
        console.print(f"{i+1}. {jam}")
    while True:
        try:
            pilihan = int(console.input(
                f"[bold yellow]Pilih jadwal (1-{len(jadwal)}): [/]"))
            if 1 <= pilihan <= len(jadwal):
                return jadwal[pilihan-1]
            else:
                console.print("Pilihan tidak valid.", style="bold red")
        except ValueError:
            console.print("Input salah. Masukkan angka.", style="bold red")


def filter_film(list_film, keyword, kategori):
    hasil = []
    keyword = keyword.lower()

    for film in list_film:
        if kategori == 'judul':
            if keyword in film['judul'].lower():
                hasil.append(film)
        elif kategori == 'studio':
            if keyword in film['studio'].lower():
                hasil.append(film)
        elif kategori == 'jadwal':
            found = False
            for jam in film['jadwal']:
                if keyword in jam:
                    found = True
                    break
            if found:
                hasil.append(film)
    return hasil


def urutkan_film(list_film, jenis_sort):
    list_baru = list_film.copy()
    if jenis_sort == 'harga_naik':
        list_baru.sort(key=lambda x: x['harga'])
    elif jenis_sort == 'harga_turun':
        list_baru.sort(key=lambda x: x['harga'], reverse=True)
    elif jenis_sort == 'judul':
        list_baru.sort(key=lambda x: x['judul'])
    return list_baru


def buat_file_pdf(tiket_data):
    filename = f"Tiket_{tiket_data['kode_booking']}.pdf"
    width, height = 20 * cm, 7.5 * cm
    c = canvas.Canvas(filename, pagesize=(width, height))

    c.setLineWidth(2)
    c.setStrokeColorRGB(0, 0, 0)
    c.rect(0.5*cm, 0.5*cm, 19*cm, 6.5*cm)

    c.setLineWidth(1)
    c.setDash(4, 4)
    c.line(14*cm, 0.5*cm, 14*cm, 7*cm)
    c.setDash()

    c.setFont("Helvetica-Bold", 14)
    c.drawString(1*cm, 6*cm, "BIOSKOP TPL IPB")

    c.setFont("Helvetica", 8)
    c.drawString(1*cm, 5.6*cm, "Kampus IPB Cilibende, Bogor")

    c.setFont("Helvetica-Bold", 16)

    judul = tiket_data['film']
    if len(judul) > 20:
        c.setFont("Helvetica-Bold", 12)
    c.drawString(1*cm, 4.5*cm, judul)

    c.setFont("Helvetica", 10)
    c.drawString(1*cm, 3.5*cm, "STUDIO")
    c.drawString(4*cm, 3.5*cm, "DATE")
    c.drawString(7*cm, 3.5*cm, "TIME")

    c.setFont("Helvetica-Bold", 10)
    c.drawString(1*cm, 3.0*cm, tiket_data['studio'].split(' ')
                 [0] + " " + tiket_data['studio'].split(' ')[1])
    c.drawString(4*cm, 3.0*cm, tiket_data['tanggal_beli'])
    c.drawString(7*cm, 3.0*cm, tiket_data['jam_tayang'])

    c.setFont("Helvetica", 9)
    c.drawString(1*cm, 2*cm, "Booked by:")
    c.drawString(1*cm, 1.5*cm, tiket_data['nama'])

    c.setFillColorRGB(0.9, 0.9, 0.9)
    c.rect(14.5*cm, 4*cm, 4.5*cm, 2*cm, fill=1, stroke=0)
    c.setFillColorRGB(0, 0, 0)

    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(16.75*cm, 4.8*cm, str(len(tiket_data['kursi'])))

    c.setFont("Helvetica", 8)
    c.drawCentredString(16.75*cm, 4.4*cm, "TIKET")

    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(16.75*cm, 3.5*cm, "SEATS: " +
                        ", ".join(tiket_data['kursi']))

    c.setFont("Courier-Bold", 12)
    c.drawCentredString(16.75*cm, 1.5*cm, tiket_data['kode_booking'])

    c.save()

    return filename


def registrasi_user(users_data):
    console.clear()
    console.print(Panel("[bold]REGISTRASI AKUN BARU[/]", style="bold green"))
    while True:
        username = console.input("Masukkan Username baru: ")
        if username in users_data:
            console.print("[red]Username sudah dipakai! Coba yang lain.[/]")
        elif not username:
            console.print("[red]Username tidak boleh kosong.[/]")
        else:
            break
    password = console.input("Masukkan Password: ", password=True)
    nama_lengkap = console.input("Masukkan Nama Lengkap: ")

    users_data[username] = {
        "password": password,
        "nama_lengkap": nama_lengkap,
        "riwayat_pesanan": []
    }
    save_data(FILE_USERS, users_data)
    console.print(
        f"\n[bold green]Registrasi berhasil! Silakan login, {nama_lengkap}.[/]")
    console.input("Tekan Enter...")


def login_user(users_data):
    console.clear()
    console.print(Panel("[bold]LOGIN PENGGUNA[/]", style="bold cyan"))
    username = console.input("Username: ")
    password = console.input("Password: ", password=True)
    if username in users_data and users_data[username]["password"] == password:
        console.print(f"\n[green]Login berhasil![/]")
        return username
    else:
        console.print("\n[bold red]Username atau Password salah![/]")
        console.input("Tekan Enter...")
        return None


def main():
    list_film_tersedia = load_data(FILE_FILM, [])
    semua_reservasi = load_data(FILE_RESERVASI, [])
    status_semua_kursi = load_data(FILE_KURSI, {})
    users_data = load_data(FILE_USERS, {})

    current_user_id = None

    while True:
        if current_user_id is None:
            console.clear()
            console.print(
                Panel(f"[bold blue]SELAMAT DATANG DI {NAMA_BIOSKOP}[/]"))
            console.print("1. Login")
            console.print("2. Registrasi Akun Baru")
            console.print("3. Keluar Aplikasi")

            pilihan_auth = console.input("\n[bold]Pilih menu (1-3): [/]")

            if pilihan_auth == '1':
                current_user_id = login_user(users_data)
            elif pilihan_auth == '2':
                registrasi_user(users_data)
            elif pilihan_auth == '3':
                console.print("[bold blue]Sampai Jumpa![/]")
                break
            else:
                console.print("[red]Pilihan tidak valid.[/]")
        else:
            current_user_data = users_data[current_user_id]
            nama_user_login = current_user_data['nama_lengkap']

            console.print()
            menu_text = Text(
                f"\nHalo, {nama_user_login}!\n", justify="center", style="bold cyan")
            menu_text.append("Menu Utama:\n\n", style="white")
            menu_text.append("1. Pesan Tiket\n")
            menu_text.append("2. Lihat Jadwal Film\n")
            menu_text.append("3. Riwayat Pemesanan Tiket Saya\n")
            menu_text.append("4. Logout\n")

            console.print(Panel(menu_text,
                                title="[bold green]=== MENU UTAMA ===[/]",
                                subtitle=f"[bold green]{NAMA_BIOSKOP}[/]",
                                width=60))

            pilihan = console.input("[bold]Pilih menu (1-4): [/]")

            if pilihan == '1':
                console.clear()
                if not tampilkan_film(list_film_tersedia):
                    continue
                film_terpilih = pilih_film(list_film_tersedia)
                jadwal_terpilih = pilih_jadwal(film_terpilih)
                show_id = f"{film_terpilih['id']}_{jadwal_terpilih}"
                denah_show_ini = status_semua_kursi.get(
                    show_id, buat_denah_awal(JUMLAH_BARIS, JUMLAH_KURSI_PER_BARIS))

                total_kursi_kosong = 0
                for baris in denah_show_ini:
                    for kursi in baris:
                        if kursi != 'X':
                            total_kursi_kosong += 1
                if total_kursi_kosong == 0:
                    console.clear()
                    console.print(
                        Panel("[bold red]SOLD OUT![/]", border_style="red"))
                    console.input("Enter...")
                    continue

                nama_pemesan = nama_user_login

                while True:
                    try:
                        jumlah_pesan = int(console.input(
                            "[bold]Berapa kursi yang ingin dipesan? [/]"))
                        if jumlah_pesan <= 0:
                            console.print("Harus > 0", style="red")
                            continue
                        else:
                            break
                    except ValueError:
                        console.print("Input angka!", style="red")

                tampilkan_denah(denah_show_ini)

                kursi_terpilih = []
                for i in range(jumlah_pesan):
                    while True:
                        kode_kursi = console.input(
                            f"- Masukkan kode kursi ke-{i+1}: ").upper()
                        if not (len(kode_kursi) > 1 and 'A' <= kode_kursi[0] < chr(ord('A') + JUMLAH_BARIS) and kode_kursi[1:].isdigit()):
                            console.print("Format salah", style="red")
                            continue
                        r, c = ord(kode_kursi[0]) - \
                            ord('A'), int(kode_kursi[1:]) - 1
                        if not (0 <= c < JUMLAH_KURSI_PER_BARIS):
                            console.print("Kursi tidak valid", style="red")
                            continue
                        if denah_show_ini[r][c] == 'X' or kode_kursi in kursi_terpilih:
                            console.print("Kursi tidak tersedia", style="red")
                            continue
                        kursi_terpilih.append(kode_kursi)
                        break

                harga_total = len(kursi_terpilih) * film_terpilih['harga']

                console.print(f"Total: Rp {harga_total:,}")

                if console.input("Pesan? (y/n): ").lower() == 'y':
                    kode_booking_baru = f"BOOK-{current_user_id}-{len(current_user_data['riwayat_pesanan'])+1:03d}"
                    data_booking_baru = {
                        'kode_booking': kode_booking_baru,
                        'nama': nama_pemesan,
                        'film': film_terpilih['judul'],
                        'studio': film_terpilih['studio'],
                        'tanggal_beli': datetime.date.today().isoformat(),
                        'jam_tayang': jadwal_terpilih,
                        'kursi': sorted(kursi_terpilih),
                        'jumlah_tiket': len(kursi_terpilih),
                        'total_harga': harga_total
                    }

                    for k in kursi_terpilih:
                        denah_show_ini[ord(k[0])-ord('A')][int(k[1:])-1] = 'X'
                    status_semua_kursi[show_id] = denah_show_ini
                    save_data(FILE_KURSI, status_semua_kursi)

                    semua_reservasi.append(data_booking_baru)
                    save_data(FILE_RESERVASI, semua_reservasi)

                    users_data[current_user_id]['riwayat_pesanan'].append(
                        data_booking_baru)
                    save_data(FILE_USERS, users_data)

                    console.print(f"\nPemesanan berhasil!", style="bold green")
                    cetak_tiket(data_booking_baru)

                    console.print("\n[yellow]Mencetak PDF...[/]")
                    buat_file_pdf(data_booking_baru)
                    console.print("[green]PDF Selesai.[/]")

                else:
                    console.print("Batal.", style="yellow")
                console.input("Enter kembali...")

            elif pilihan == '2':
                film_ditampilkan = list_film_tersedia.copy()
                while True:
                    console.clear()
                    tampilkan_film(film_ditampilkan)

                    console.print(
                        "\n[bold yellow]Opsi Tampilan:[/]", justify="left")
                    console.print("1. Cari Film", justify="left")
                    console.print("2. Urutkan Film", justify="left")
                    console.print("3. Reset (Tampilkan Semua)", justify="left")
                    console.print("4. Kembali ke Menu Utama", justify="left")

                    sub_pilihan = console.input(
                        "\n[bold]Pilih opsi (1-4): [/]")

                    if sub_pilihan == '1':
                        console.print(
                            "\nCari berdasarkan: 1. Judul  2. Studio  3. Jam Tayang")
                        jenis_cari = console.input("Pilih kategori (1-3): ")
                        kata_kunci = console.input(
                            "Masukkan kata kunci pencarian: ")

                        kategori_map = {'1': 'judul',
                                        '2': 'studio', '3': 'jadwal'}

                        if jenis_cari in kategori_map:
                            film_ditampilkan = filter_film(
                                list_film_tersedia, kata_kunci, kategori_map[jenis_cari])
                            if not film_ditampilkan:
                                console.print(
                                    "[bold red]Tidak ada film yang cocok![/]")
                                console.input("Tekan Enter...")
                                film_ditampilkan = list_film_tersedia.copy()
                        else:
                            console.print("[red]Kategori salah.[/]")
                            console.input("Tekan Enter...")

                    elif sub_pilihan == '2':
                        console.print("\nUrutkan berdasarkan:")
                        console.print("1. Harga Termurah")
                        console.print("2. Harga Termahal")
                        console.print("3. Judul (A-Z)")
                        jenis_sort = console.input("Pilih (1-3): ")

                        if jenis_sort == '1':
                            film_ditampilkan = urutkan_film(
                                film_ditampilkan, 'harga_naik')
                        elif jenis_sort == '2':
                            film_ditampilkan = urutkan_film(
                                film_ditampilkan, 'harga_turun')
                        elif jenis_sort == '3':
                            film_ditampilkan = urutkan_film(
                                film_ditampilkan, 'judul')
                        else:
                            console.print("[red]Pilihan salah.[/]")
                            console.input("Tekan Enter...")

                    elif sub_pilihan == '3':
                        film_ditampilkan = list_film_tersedia.copy()
                        console.print("[green]Tampilan di-reset.[/]")

                    elif sub_pilihan == '4':
                        break

                    else:
                        console.print("[red]Input tidak valid.[/]")

            elif pilihan == '3':
                while True:
                    console.clear()
                    riwayat_saya = users_data[current_user_id]['riwayat_pesanan']

                    tabel_laporan = Table(title=f"[bold cyan]Riwayat Pemesanan Tiket {nama_user_login}[/]",
                                          header_style="bold magenta", border_style="blue")
                    tabel_laporan.add_column("Kode")
                    tabel_laporan.add_column("Film")
                    tabel_laporan.add_column("Jadwal")
                    tabel_laporan.add_column("Kursi")

                    if not riwayat_saya:
                        console.print(
                            "Anda belum memiliki riwayat pemesanan.", style="yellow")
                        console.input("\nTekan Enter untuk kembali...")
                        break
                    else:
                        for tiket in riwayat_saya:
                            tabel_laporan.add_row(
                                tiket['kode_booking'], tiket['film'],
                                tiket['jam_tayang'], ', '.join(tiket['kursi'])
                            )
                        console.print(tabel_laporan)

                        console.print("\n[bold]Opsi:[/]")
                        console.print("1. Kembali ke Menu Utama")
                        console.print("2. [red]Hapus Semua Riwayat Saya[/]")

                        opsi_histori = console.input("[bold]Pilih (1/2): [/]")

                        if opsi_histori == '1':
                            break

                        elif opsi_histori == '2':
                            konfirmasi = console.input(
                                "[bold red]Yakin ingin menghapus semua riwayat? (y/n): [/]").lower()
                            if konfirmasi == 'y':
                                users_data[current_user_id]['riwayat_pesanan'] = []
                                save_data(FILE_USERS, users_data)
                                console.print(
                                    "[green]Riwayat berhasil dihapus![/]")
                                console.input("Tekan Enter...")
                            else:
                                console.print("Penghapusan dibatalkan.")

            elif pilihan == '4':
                current_user_id = None
                console.print("[bold yellow]Anda berhasil Logout.[/]")


if __name__ == "__main__":
    main()
