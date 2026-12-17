"""Helper CLI bersama berbasis Rich untuk tampilan terminal modern dan input aman."""

from datetime import time, timedelta
import shutil
import sys
from rich import box
from rich.console import Console
from rich.table import Table
from rich.text import Text


ASCII_BANNER = r"""                                                                                 
                                                                                                    
ooo        ooooo  o8o               o8o   .oooooo..o  o8o            oooo                        .o8  
`88.       .888'  `"'               `"'  d8P'    `Y8  `"'            `888                       "888  
 888b     d'888  oooo  ooo. .oo.   oooo  Y88bo.      oooo   .oooo.    888  oooo   .oooo.    .oooo888  
 8 Y88. .P  888  `888  `888P"Y88b  `888   `"Y8888o.  `888  `P  )88b   888 .8P'   `P  )88b  d88' `888  
 8  `888'   888   888   888   888   888       `"Y88b  888   .oP"888   888888.     .oP"888  888   888  
 8    Y     888   888   888   888   888  oo     .d8P  888  d8(  888   888 `88b.  d8(  888  888   888  
o8o        o888o o888o o888o o888o o888o 8""88888P'  o888o `Y888""8o o888o o888o `Y888""8o `Y8bod88P
                                                                                                    
                                SISTEM AKADEMIK CLI - BY KELOMPOK 01                                  
                                                                                                        
                                                                                                            """


def get_console() -> Console:
    """Mengembalikan instance Console Rich yang adaptif terhadap TTY dan capture output."""
    if sys.stdout is not None and sys.stdout.isatty():
        return Console()
    return Console(width=115, soft_wrap=True, legacy_windows=False)


def print_banner() -> None:
    """Menampilkan banner utama MINI SIAKAD di bagian paling atas terminal."""
    con = get_console()
    banner_lines = ASCII_BANNER.splitlines()
    cols = shutil.get_terminal_size(fallback=(115, 24)).columns
    padding = max(0, (cols - max(map(len, banner_lines))) // 2)
    centered_banner = "\n".join(f"{' ' * padding}{line}" for line in banner_lines)
    con.print(Text(centered_banner, style="bold cyan"))


def refresh_screen() -> None:
    """Membersihkan konten layar sebelumnya sambil mempertahankan banner di atas."""
    con = get_console()
    con.clear()
    print_banner()


def print_header(title: str, subtitle: str | None = None, border_style: str = "cyan") -> None:
    """Menampilkan header aplikasi atau modul secara minimalis tanpa garis pemisah."""
    con = get_console()
    con.print()
    con.print(Text(title, style=f"bold {border_style}"))
    if subtitle:
        con.print(Text(subtitle, style="cyan"))


def print_menu(
    title: str,
    options: list[tuple[str, str]],
    subtitle: str | None = None,
    border_style: str = "cyan",
) -> None:
    """Menampilkan daftar menu berstruktur rapi tanpa bingkai maupun garis horizontal."""
    con = get_console()
    con.print()
    con.print(Text(title, style=f"bold {border_style}"))
    if subtitle:
        con.print(Text(subtitle, style="cyan"))

    table = Table(box=None, show_header=False, padding=(0, 1), pad_edge=False)
    table.add_column("No", style="bold cyan", justify="right", no_wrap=True)
    table.add_column("Menu", style="white")
    for kode, label in options:
        style = (
            "bold yellow"
            if kode == "0"
            else ("bold red" if "Logout" in label or "Keluar" in label else "white")
        )
        table.add_row(f"[{kode}]", Text(label, style=style))

    con.print(table)


def print_info_panel(
    title: str,
    items: list[tuple[str, str]],
    border_style: str = "blue",
) -> None:
    """Menampilkan informasi key-value (seperti profil atau ringkasan) tanpa garis horizontal."""
    con = get_console()
    con.print()
    con.print(Text(title, style=f"bold {border_style}"))

    table = Table(box=None, show_header=False, padding=(0, 1), pad_edge=False)
    table.add_column("Label", style="bold cyan", no_wrap=True)
    table.add_column("Sep", style="dim", no_wrap=True)
    table.add_column("Nilai", style="white")
    for label, nilai in items:
        table.add_row(label, ":", str(nilai))

    con.print(table)


def create_table(title: str | None = None, border_style: str = "blue") -> Table:
    """Membuat Rich Table standar dengan border dan header konsisten."""
    return Table(
        title=f"[bold cyan]{title}[/bold cyan]" if title else None,
        box=box.ROUNDED,
        border_style=border_style,
        header_style="bold white on blue",
        row_styles=["none", "dim"],
        padding=(0, 1),
    )


def print_table(table: Table) -> None:
    """Mencetak Rich Table ke console dengan jarak vertikal yang rapi."""
    con = get_console()
    con.print()
    con.print(table)


def _print_status(tag: str, message: str, style: str) -> None:
    text = Text()
    text.append(f"[{tag}] ", style=style)
    text.append(str(message), style="white")
    get_console().print(text)


def print_success(message: str) -> None:
    """Menampilkan notifikasi sukses berwarna hijau."""
    _print_status("OK", message, "bold green")


def print_error(message: str, tag: str = "GAGAL") -> None:
    """Menampilkan notifikasi error berwarna merah."""
    _print_status(tag, message, "bold red")


def print_warning(message: str) -> None:
    """Menampilkan notifikasi peringatan berwarna kuning."""
    _print_status("PERINGATAN", message, "bold yellow")


def print_info(message: str) -> None:
    """Menampilkan notifikasi informasi berwarna cyan."""
    _print_status("INFO", message, "bold cyan")


def prompt_text(prompt: str) -> str:
    """Menampilkan label prompt berwarna cyan dan membaca input teks."""
    get_console().print(Text(prompt, style="cyan"), end="")
    return input()


def input_int(prompt: str) -> int:
    """Membaca input integer dan melempar ValueError jika bukan angka bulat."""
    raw = prompt_text(prompt).strip()
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"Input harus berupa angka bulat (diterima: '{raw}').") from exc


def input_float(prompt: str) -> float:
    """Membaca input angka desimal dan melempar ValueError jika tidak valid."""
    raw = prompt_text(prompt).strip().replace(",", ".")
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"Input harus berupa angka (diterima: '{raw}').") from exc


def input_optional_int(prompt: str) -> int | None:
    """Membaca input integer opsional; mengembalikan None jika kosong."""
    raw = prompt_text(prompt).strip()
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"Input harus berupa angka bulat (diterima: '{raw}').") from exc


def format_nilai_huruf(huruf: str | None) -> str:
    """Memberikan markup warna Rich yang konsisten untuk nilai huruf A-E."""
    if huruf == "A":
        return "[bold green]A[/bold green]"
    if huruf == "B":
        return "[bold cyan]B[/bold cyan]"
    if huruf == "C":
        return "[bold yellow]C[/bold yellow]"
    if huruf in ("D", "E"):
        return f"[bold red]{huruf}[/bold red]"
    return "[dim]Belum dinilai[/dim]"


def format_jam(jam_value) -> str:
    """Memformat objek TIME/timedelta MySQL menjadi HH:MM."""
    if isinstance(jam_value, timedelta):
        total_seconds = int(jam_value.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        return f"{hours:02d}:{minutes:02d}"
    if isinstance(jam_value, time):
        return jam_value.strftime("%H:%M")
    return str(jam_value)[:5]
