"""Tkinter-based graphical interface for the hotel booking application."""

from __future__ import annotations

import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from tkcalendar import Calendar

from src.bootstrap import create_sample_booking_service
from src.models.guest import Guest, LoyaltyTier
from src.services.booking_service import BookingService
from src.utils.exceptions import InvalidDateRangeError, RoomNotAvailableError, RoomNotFoundError
from src.utils.currency import format_rupiah

DATE_INPUT_FORMAT = "%Y-%m-%d"


def parse_date(value: str) -> datetime.date:
    """Parse a date string using the application format."""

    return datetime.strptime(value, DATE_INPUT_FORMAT).date()


class HotelBookingApp:
    """Encapsulates Tkinter widgets and event handlers for the booking workflow."""

    def __init__(self, root: tk.Tk, service: BookingService) -> None:
        self.root = root
        self.service = service
        self.root.title("Aplikasi Booking Hotel - GUI")
        self.root.geometry("960x600")

        self._loyalty_display_map = {
            "Basic": LoyaltyTier.BASIC,
            "Silver": LoyaltyTier.SILVER,
            "Gold": LoyaltyTier.GOLD,
            "Platinum": LoyaltyTier.PLATINUM,
        }

        # Pembuatan widget dipisah agar struktur konstruksi UI tetap teratur
        self._build_widgets()
        self.refresh_rooms()
        self.refresh_bookings()

    def _build_widgets(self) -> None:
        """Compose notebook tabs for different activities."""

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True)

        self.rooms_tab = ttk.Frame(notebook, padding=10)
        self.search_tab = ttk.Frame(notebook, padding=10)
        self.booking_tab = ttk.Frame(notebook, padding=10)
        self.management_tab = ttk.Frame(notebook, padding=10)

        notebook.add(self.rooms_tab, text="Daftar Kamar")
        notebook.add(self.search_tab, text="Cari Ketersediaan")
        notebook.add(self.booking_tab, text="Booking Baru")
        notebook.add(self.management_tab, text="Kelola Booking")

        self._build_rooms_tab()
        self._build_search_tab()
        self._build_booking_tab()
        self._build_management_tab()

    def _build_rooms_tab(self) -> None:
        # Treeview utama menampilkan ringkasan kamar termasuk fasilitas
        self.rooms_tree = ttk.Treeview(
            self.rooms_tab,
            columns=("room", "category", "capacity", "rate", "amenities"),
            show="headings",
            height=15,
        )
        # Treeview utama untuk menampilkan seluruh kamar yang tersedia di hotel
        self.rooms_tree.heading("room", text="ID Kamar")
        self.rooms_tree.heading("category", text="Kategori")
        self.rooms_tree.heading("capacity", text="Kapasitas")
        self.rooms_tree.heading("rate", text="Tarif per Malam")
        self.rooms_tree.heading("amenities", text="Fasilitas")
        self.rooms_tree.column("amenities", width=360)
        self.rooms_tree.pack(fill=tk.BOTH, expand=True)

        ttk.Button(self.rooms_tab, text="Refresh", command=self.refresh_rooms).pack(pady=8)

    def _build_search_tab(self) -> None:
        form = ttk.LabelFrame(self.search_tab, text="Parameter Pencarian", padding=10)
        form.pack(fill=tk.X)

        # Input pencarian mengandalkan kalender untuk mencegah format tanggal yang salah
        ttk.Label(form, text="Kapasitas minimal").grid(row=0, column=0, sticky=tk.W)
        self.search_capacity = ttk.Entry(form)
        self.search_capacity.grid(row=0, column=1, sticky=tk.W, padx=6, pady=4)

        ttk.Label(form, text=f"Check-in ({DATE_INPUT_FORMAT})").grid(row=1, column=0, sticky=tk.W)
        self.search_check_in_var = tk.StringVar()
        self.search_check_in_entry = ttk.Entry(
            form,
            textvariable=self.search_check_in_var,
            width=18,
            state="readonly",
        )
        self.search_check_in_entry.grid(row=1, column=1, sticky=tk.W, padx=6, pady=4)
        ttk.Button(
            form,
            text="Pilih",
            command=lambda: self._open_calendar(self.search_check_in_var, "Pilih Tanggal Check-in"),
        ).grid(row=1, column=2, padx=4, pady=4, sticky=tk.W)

        ttk.Label(form, text=f"Check-out ({DATE_INPUT_FORMAT})").grid(row=2, column=0, sticky=tk.W)
        self.search_check_out_var = tk.StringVar()
        self.search_check_out_entry = ttk.Entry(
            form,
            textvariable=self.search_check_out_var,
            width=18,
            state="readonly",
        )
        self.search_check_out_entry.grid(row=2, column=1, sticky=tk.W, padx=6, pady=4)
        ttk.Button(
            form,
            text="Pilih",
            command=lambda: self._open_calendar(self.search_check_out_var, "Pilih Tanggal Check-out"),
        ).grid(row=2, column=2, padx=4, pady=4, sticky=tk.W)

        ttk.Button(form, text="Cari", command=self.handle_search_availability).grid(
            row=3, column=0, columnspan=2, pady=6
        )

        results_frame = ttk.LabelFrame(self.search_tab, text="Kamar Tersedia", padding=10)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=12)

        self.search_tree = ttk.Treeview(
            results_frame,
            columns=("room", "category", "capacity", "rate"),
            show="headings",
            height=12,
        )
        for name, label, width in (
            ("room", "ID", 100),
            ("category", "Kategori", 120),
            ("capacity", "Kapasitas", 80),
            ("rate", "Tarif", 100),
        ):
            self.search_tree.heading(name, text=label)
            self.search_tree.column(name, width=width)
        self.search_tree.pack(fill=tk.BOTH, expand=True)

    def _build_booking_tab(self) -> None:
        form = ttk.LabelFrame(self.booking_tab, text="Data Booking", padding=10)
        form.pack(fill=tk.X)

        # Form booking lengkap agar data tamu, kamar, serta tanggal konsisten dengan pipeline layanan
        ttk.Label(form, text="Nama Tamu").grid(row=0, column=0, sticky=tk.W)
        self.guest_name = ttk.Entry(form, width=40)
        self.guest_name.grid(row=0, column=1, padx=8, pady=4, sticky=tk.W)

        ttk.Label(form, text="Email").grid(row=1, column=0, sticky=tk.W)
        self.guest_email = ttk.Entry(form, width=40)
        self.guest_email.grid(row=1, column=1, padx=8, pady=4, sticky=tk.W)

        ttk.Label(form, text="Nomor Telepon").grid(row=2, column=0, sticky=tk.W)
        self.guest_phone = ttk.Entry(form, width=40)
        self.guest_phone.grid(row=2, column=1, padx=8, pady=4, sticky=tk.W)

        ttk.Label(form, text="Loyalty Tier").grid(row=3, column=0, sticky=tk.W)
        self.guest_tier = ttk.Combobox(form, values=list(self._loyalty_display_map.keys()), state="readonly")
        self.guest_tier.current(0)
        self.guest_tier.grid(row=3, column=1, padx=8, pady=4, sticky=tk.W)

        ttk.Label(form, text="ID Kamar").grid(row=4, column=0, sticky=tk.W)
        self.room_id_entry = ttk.Combobox(form, values=[], state="readonly")
        self.room_id_entry.grid(row=4, column=1, padx=8, pady=4, sticky=tk.W)

        ttk.Label(form, text=f"Check-in ({DATE_INPUT_FORMAT})").grid(row=5, column=0, sticky=tk.W)
        self.booking_check_in_var = tk.StringVar()
        self.booking_check_in_entry = ttk.Entry(
            form,
            width=18,
            textvariable=self.booking_check_in_var,
            state="readonly",
        )
        self.booking_check_in_entry.grid(row=5, column=1, padx=8, pady=4, sticky=tk.W)
        ttk.Button(
            form,
            text="Pilih",
            command=lambda: self._open_calendar(self.booking_check_in_var, "Pilih Tanggal Check-in"),
        ).grid(row=5, column=2, padx=4, pady=4, sticky=tk.W)

        ttk.Label(form, text=f"Check-out ({DATE_INPUT_FORMAT})").grid(row=6, column=0, sticky=tk.W)
        self.booking_check_out_var = tk.StringVar()
        self.booking_check_out_entry = ttk.Entry(
            form,
            width=18,
            textvariable=self.booking_check_out_var,
            state="readonly",
        )
        self.booking_check_out_entry.grid(row=6, column=1, padx=8, pady=4, sticky=tk.W)
        ttk.Button(
            form,
            text="Pilih",
            command=lambda: self._open_calendar(self.booking_check_out_var, "Pilih Tanggal Check-out"),
        ).grid(row=6, column=2, padx=4, pady=4, sticky=tk.W)

        self.include_breakfast_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(form, text="Termasuk sarapan", variable=self.include_breakfast_var).grid(
            row=7, column=1, sticky=tk.W, padx=8, pady=4
        )

        ttk.Button(form, text="Buat Booking", command=self.handle_create_booking).grid(
            row=8, column=0, columnspan=2, pady=10
        )

    def _build_management_tab(self) -> None:
        self.booking_tree = ttk.Treeview(
            self.management_tab,
            columns=("id", "guest", "room", "check_in", "check_out", "status", "outstanding", "action"),
            show="headings",
            height=15,
        )
        # Tabel management menampilkan status booking beserta aksi checkout langsung
        headers = {
            "id": ("ID Booking", 160),
            "guest": ("Tamu", 150),
            "room": ("Kamar", 80),
            "check_in": ("Check-in", 100),
            "check_out": ("Check-out", 100),
            "status": ("Status", 90),
            "outstanding": ("Sisa Tagihan", 120),
            "action": ("Aksi", 80),
        }
        for key, (label, width) in headers.items():
            self.booking_tree.heading(key, text=label)
            self.booking_tree.column(key, width=width)
        self.booking_tree.pack(fill=tk.BOTH, expand=True)
        self.booking_tree.bind("<ButtonRelease-1>", self._on_booking_tree_click)

        ttk.Button(self.management_tab, text="Refresh", command=self.refresh_bookings).pack(pady=8)

    def refresh_rooms(self) -> None:
        """Reload the rooms list for both tree view and combobox selection."""

        rooms = list(self.service.list_rooms())
        self.room_id_entry["values"] = [room.room_id for room in rooms]
        if rooms:
            self.room_id_entry.current(0)

        for row in self.rooms_tree.get_children():
            self.rooms_tree.delete(row)
        for room in rooms:
            self.rooms_tree.insert(
                "",
                tk.END,
                values=(
                    room.room_id,
                    room.category,
                    room.capacity,
                    format_rupiah(room.nightly_rate()),
                    ", ".join(room.amenities) if room.amenities else "-",
                ),
            )

    def refresh_bookings(self) -> None:
        bookings = list(self.service.list_bookings())
        for row in self.booking_tree.get_children():
            self.booking_tree.delete(row)
        for booking in bookings:
            self.booking_tree.insert(
                "",
                tk.END,
                values=(
                    booking.booking_id,
                    booking.guest.full_name,
                    booking.room.room_id,
                    booking.check_in,
                    booking.check_out,
                    booking.status.value,
                    format_rupiah(booking.outstanding_balance),
                    "CHECKOUT",
                ),
            )

    def handle_search_availability(self) -> None:
        try:
            capacity = int(self.search_capacity.get())
            check_in = parse_date(self.search_check_in_var.get())
            check_out = parse_date(self.search_check_out_var.get())
            rooms = self.service.search_available_rooms(capacity, check_in, check_out)
        except (ValueError, InvalidDateRangeError) as exc:
            messagebox.showerror("Kesalahan Input", str(exc))
            return

        for row in self.search_tree.get_children():
            self.search_tree.delete(row)
        for room in rooms:
            self.search_tree.insert(
                "",
                tk.END,
                values=(room.room_id, room.category, room.capacity, format_rupiah(room.nightly_rate())),
            )

    def handle_create_booking(self) -> None:
        guest = Guest(
            full_name=self.guest_name.get(),
            email=self.guest_email.get(),
            phone=self.guest_phone.get(),
            loyalty_tier=self._loyalty_display_map[self.guest_tier.get()],
        )
        room_id = self.room_id_entry.get()
        try:
            check_in = parse_date(self.booking_check_in_var.get())
            check_out = parse_date(self.booking_check_out_var.get())
            include_breakfast = self.include_breakfast_var.get()
            booking = self.service.create_booking(
                guest=guest,
                room_id=room_id,
                check_in=check_in,
                check_out=check_out,
                include_breakfast=include_breakfast,
            )
        except RoomNotFoundError as exc:
            messagebox.showerror("Kamar Tidak Ditemukan", str(exc))
            return
        except RoomNotAvailableError as exc:
            messagebox.showwarning("Kamar Tidak Tersedia", str(exc))
            return
        except (ValueError, InvalidDateRangeError) as exc:
            messagebox.showerror("Kesalahan Input", str(exc))
            return

        messagebox.showinfo(
            "Booking Berhasil",
            (
                f"ID Booking: {booking.booking_id}\n"
                f"Total Biaya: {format_rupiah(booking.total_amount)}\n"
                "Silakan catat ID booking untuk pembayaran."
            ),
        )
        self.refresh_bookings()
        self._clear_booking_form()

    def _on_booking_tree_click(self, event: tk.Event) -> None:
        # Identifikasi klik pada kolom aksi sehingga checkout bisa dipicu langsung dari tabel
        region = self.booking_tree.identify("region", event.x, event.y)
        if region != "cell":
            return
        column_id = self.booking_tree.identify_column(event.x)
        if not column_id:
            return
        index = int(column_id.replace("#", "")) - 1
        columns = self.booking_tree["columns"]
        if index < 0 or index >= len(columns):
            return
        if columns[index] != "action":
            return
        item_id = self.booking_tree.identify_row(event.y)
        if not item_id:
            return
        values = self.booking_tree.item(item_id).get("values", [])
        if not values:
            return
        booking_id = values[0]
        self.handle_checkout(booking_id)

    def handle_checkout(self, booking_id: str) -> None:
        try:
            booking = self.service.get_booking(booking_id)
        except KeyError as exc:
            messagebox.showerror("Booking Tidak Ditemukan", str(exc))
            return

        outstanding = booking.outstanding_balance
        if outstanding <= 0:
            messagebox.showinfo("Informasi", "Booking ini tidak memiliki tagihan tersisa.")
            return

        try:
            updated = self.service.record_payment(booking_id, outstanding)
        except ValueError as exc:
            messagebox.showerror("Kesalahan Input", str(exc))
            return

        messagebox.showinfo(
            "Checkout Berhasil",
            f"Checkout berhasil. Status: {updated.status.value}\nSisa tagihan: {format_rupiah(updated.outstanding_balance)}",
        )
        self.refresh_bookings()

    def _open_calendar(self, target_var: tk.StringVar, title: str) -> None:
        current_value = target_var.get()
        default_date = datetime.today().date()
        if current_value:
            try:
                default_date = parse_date(current_value)
            except ValueError:
                pass

        # Kalender pop-up memastikan pemilihan tanggal seragam dan menghindari input manual yang keliru
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        calendar = Calendar(
            dialog,
            selectmode="day",
            date_pattern="yyyy-mm-dd",
            year=default_date.year,
            month=default_date.month,
            day=default_date.day,
        )
        calendar.pack(padx=12, pady=12)

        def confirm_selection() -> None:
            target_var.set(calendar.get_date())
            dialog.destroy()

        ttk.Button(dialog, text="Pilih", command=confirm_selection).pack(pady=(0, 12))

    def _clear_booking_form(self) -> None:
        self.guest_name.delete(0, tk.END)
        self.guest_email.delete(0, tk.END)
        self.guest_phone.delete(0, tk.END)
        self.guest_tier.current(0)
        if self.room_id_entry["values"]:
            self.room_id_entry.current(0)
        self.booking_check_in_var.set("")
        self.booking_check_out_var.set("")
        self.include_breakfast_var.set(False)


def launch_app() -> None:
    """Create a root window and start the UI loop."""

    root = tk.Tk()
    service = create_sample_booking_service()
    HotelBookingApp(root, service)
    root.mainloop()


if __name__ == "__main__":
    launch_app()
