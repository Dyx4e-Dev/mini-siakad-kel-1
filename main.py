"""Titik masuk utama aplikasi CLI Mini SIAKAD."""

from siakad import SIAKAD


def main():
    app = SIAKAD()
    app.jalankan()


if __name__ == "__main__":
    main()
