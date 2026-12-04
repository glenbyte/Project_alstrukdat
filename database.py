import sqlite3
from contextlib import closing
from pathlib import Path

FILE_DB = Path(__file__).resolve().parent / "data" / "akun.db"

AKUN_DEMO = [
    ("neo_demo", "2007-04-30", "Neo@1234"),
    ("glen_demo", "2007-05-13", "Glen#1234"),
]

def _buka_koneksi() -> sqlite3.Connection:
    database_baru = not FILE_DB.exists()
    FILE_DB.parent.mkdir(parents=True, exist_ok=True)

    koneksi = sqlite3.connect(FILE_DB)
    koneksi.execute(
    )
    if database_baru:
        koneksi.executemany(
            "INSERT INTO akun (username, tanggal_lahir, password) VALUES (?, ?, ?)",
            AKUN_DEMO,
        )
    koneksi.commit()
    return koneksi

def cari_akun(username: str) -> dict | None:
    with closing(_buka_koneksi()) as koneksi:
        baris = koneksi.execute(
            "SELECT username, tanggal_lahir, password FROM akun WHERE username = ?",
            (username,),
        ).fetchone()
    if baris is None:
        return None
    return {"username": baris[0], "tanggal_lahir": baris[1], "password": baris[2]}

def tambah_akun(username: str, tanggal_lahir, password: str) -> bool:
    with closing(_buka_koneksi()) as koneksi:
        try:
            with koneksi:  # otomatis commit jika berhasil, rollback jika gagal
                koneksi.execute(
                    "INSERT INTO akun (username, tanggal_lahir, password) VALUES (?, ?, ?)",
                    (username, str(tanggal_lahir), password),
                )
            return True
        except sqlite3.IntegrityError:
            return False