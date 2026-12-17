"""Sistem Kasir Sederhana (Terminal) - versi Android (Kivy).
Konsep: algoritma, percabangan, perulangan, array (list)."""
from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.resources import resource_find
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

MONO = resource_find("data/fonts/RobotoMono-Regular.ttf")
if MONO:
    LabelBase.register(name="Mono", fn_regular=MONO)
FONT = "Mono" if MONO else "Roboto"


def rp(n):
    return "Rp" + f"{int(n):,}".replace(",", ".")


class Kasir:
    """Logika program (state machine), terpisah dari tampilan."""

    def __init__(self, tulis):
        self.tulis = tulis
        self.keranjang = []          # array: [nama, harga, qty]
        self.state = "MENU"
        self.tmp = {}
        self.menu()

    def menu(self):
        self.state = "MENU"
        self.tulis(
            "\n=== SISTEM KASIR SEDERHANA (TERMINAL) ===\n"
            "1. Tambah Item (Nama, Harga, Qty)\n"
            "2. Tampilkan Daftar Belanja & Total\n"
            "3. Proses Pembayaran & Cetak Struk\n"
            "4. Keluar\n"
            "Pilih menu [1-4]: "
        )

    def total(self):
        t = 0
        for _, harga, qty in self.keranjang:   # perulangan
            t += harga * qty
        return t

    def daftar(self):
        s = "No | Item".ljust(18) + "| Qty | Harga".ljust(14) + "| Subtotal\n"
        for i, (nama, harga, qty) in enumerate(self.keranjang, 1):
            s += f"{i} | {nama[:12]}".ljust(18) + f"| {qty}".ljust(6) \
                 + f"| {rp(harga)}".ljust(12) + f"| {rp(harga * qty)}\n"
        s += f"Total Bayar: {rp(self.total())}\n"
        return s

    def proses(self, teks):
        teks = teks.strip()
        self.tulis(teks + "\n")
        st = self.state

        if st == "MENU":                                   # percabangan
            if teks == "1":
                self.state = "NAMA"
                self.tulis("Nama item: ")
            elif teks == "2":
                if not self.keranjang:
                    self.tulis("Daftar belanja masih kosong.\n")
                else:
                    self.tulis(self.daftar())
                self.menu()
            elif teks == "3":
                if not self.keranjang:
                    self.tulis("Belum ada item untuk dibayar.\n")
                    self.menu()
                else:
                    self.tulis(self.daftar())
                    self.state = "BAYAR"
                    self.tulis("Uang diterima: Rp")
            elif teks == "4":
                self.tulis("Terima kasih. Program selesai.\n")
                App.get_running_app().stop()
            else:
                self.tulis("Pilihan tidak valid! Masukkan angka 1-4.\n")
                self.menu()

        elif st == "NAMA":
            if not teks:
                self.tulis("Nama tidak boleh kosong.\nNama item: ")
                return
            self.tmp = {"nama": teks}
            self.state = "HARGA"
            self.tulis("Harga (Rp): ")

        elif st == "HARGA":
            if not teks.isdigit() or int(teks) <= 0:
                self.tulis("Harga harus angka > 0.\nHarga (Rp): ")
                return
            self.tmp["harga"] = int(teks)
            self.state = "QTY"
            self.tulis("Qty: ")

        elif st == "QTY":
            if not teks.isdigit() or int(teks) <= 0:
                self.tulis("Qty harus angka > 0.\nQty: ")
                return
            self.keranjang.append([self.tmp["nama"], self.tmp["harga"], int(teks)])
            self.tulis(f"Item '{self.tmp['nama']}' ditambahkan.\n")
            self.menu()

        elif st == "BAYAR":
            if not teks.isdigit():
                self.tulis("Masukkan angka saja.\nUang diterima: Rp")
                return
            bayar, tot = int(teks), self.total()
            if bayar < tot:
                self.tulis(f"Uang kurang {rp(tot - bayar)}.\nUang diterima: Rp")
                return
            self.tulis("\n===== STRUK PEMBAYARAN =====\n" + self.daftar()
                       + f"Bayar    : {rp(bayar)}\nKembalian: {rp(bayar - tot)}\n"
                       "============================\n")
            self.keranjang = []                    # reset array
            self.menu()


class KasirApp(App):
    title = "Kasir Terminal"

    def build(self):
        root = BoxLayout(orientation="vertical", padding=6, spacing=6)
        self.scroll = ScrollView(bar_width=6)
        self.out = Label(text="", font_name=FONT, font_size="14sp",
                         size_hint_y=None, halign="left", valign="top",
                         color=(0.2, 1, 0.4, 1))
        self.out.bind(width=lambda w, v: setattr(w, "text_size", (v, None)),
                      texture_size=lambda w, v: setattr(w, "height", v[1]))
        self.scroll.add_widget(self.out)
        root.add_widget(self.scroll)

        bar = BoxLayout(size_hint_y=None, height="48dp", spacing=6)
        self.inp = TextInput(multiline=False, font_name=FONT, font_size="16sp",
                             write_tab=False)
        self.inp.bind(on_text_validate=self.kirim)
        btn = Button(text="Enter", size_hint_x=0.25)
        btn.bind(on_release=self.kirim)
        bar.add_widget(self.inp)
        bar.add_widget(btn)
        root.add_widget(bar)

        self.kasir = Kasir(self.tulis)
        Clock.schedule_once(lambda dt: setattr(self.inp, "focus", True), 0.3)
        return root

    def tulis(self, s):
        self.out.text += s
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.05)

    def kirim(self, *_):
        teks, self.inp.text = self.inp.text, ""
        self.kasir.proses(teks)
        Clock.schedule_once(lambda dt: setattr(self.inp, "focus", True), 0.1)


if __name__ == "__main__":
    KasirApp().run()