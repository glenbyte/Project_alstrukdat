import sqlite3
from contextlib import closing
from pathlib import Path

FILE_DB = Path(__file__).resolve().parent / "data" / "akun.db"

AKUN_DEMO = [
    ("neo_demo", "Neo Demo", "2007-04-30", "Neo@1234"),
    ("glen_demo", "Glen Demo", "2007-05-13", "Glen#1234"),
]
_SUDAH_SIAP: set[str] = set()

MAKS_KOMENTAR = 500

def _siapkan_skema(koneksi: sqlite3.Connection, database_baru: bool) -> None:
    koneksi.execute(
        """
        CREATE TABLE IF NOT EXISTS akun (
            username      TEXT PRIMARY KEY,
            nama_asli     TEXT NOT NULL DEFAULT '',
            tanggal_lahir TEXT NOT NULL,
            password      TEXT NOT NULL,
            dibuat_pada   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    
    kolom = {baris[1] for baris in koneksi.execute("PRAGMA table_info(akun)")}
    if "nama_asli" not in kolom:
        koneksi.execute("ALTER TABLE akun ADD COLUMN nama_asli TEXT NOT NULL DEFAULT ''") 
    koneksi.execute(
        """
        CREATE TABLE IF NOT EXISTS rating (
            username    TEXT    NOT NULL,
            game_id     INTEGER NOT NULL,
            nilai       INTEGER NOT NULL CHECK (nilai BETWEEN 1 AND 5),
            diubah_pada TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (username, game_id)
        )
        """
    )
    koneksi.execute("CREATE INDEX IF NOT EXISTS idx_rating_game ON rating (game_id)")
    koneksi.execute(
        """
        CREATE TABLE IF NOT EXISTS wishlist (
            username      TEXT    NOT NULL,
            game_id       INTEGER NOT NULL,
            judul         TEXT    NOT NULL DEFAULT '-',
            genre         TEXT    NOT NULL DEFAULT '-',
            platform      TEXT    NOT NULL DEFAULT '-',
            tanggal_rilis TEXT    NOT NULL DEFAULT '-',
            thumbnail     TEXT    NOT NULL DEFAULT '',
            ditambah_pada TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (username, game_id)
        )
        """
    )
    koneksi.execute(
        """
        CREATE TABLE IF NOT EXISTS riwayat (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT NOT NULL,
            kata_kunci TEXT NOT NULL,
            genre      TEXT NOT NULL DEFAULT 'Semua',
            waktu      TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
        )
        """
    )
    koneksi.execute("CREATE INDEX IF NOT EXISTS idx_riwayat_user ON riwayat (username, id)")
    koneksi.execute(
        """
        CREATE TABLE IF NOT EXISTS komentar (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id  INTEGER NOT NULL,
            username TEXT    NOT NULL,
            isi      TEXT    NOT NULL CHECK (length(isi) BETWEEN 1 AND 500),
            waktu    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
        )
        """
    )
    koneksi.execute("CREATE INDEX IF NOT EXISTS idx_komentar_game ON komentar (game_id, id)")
    if database_baru:
        koneksi.executemany(
            "INSERT INTO akun (username, nama_asli, tanggal_lahir, password) VALUES (?, ?, ?, ?)",
            AKUN_DEMO,
        )
    koneksi.commit()

def _buka_koneksi() -> sqlite3.Connection:
    database_baru = not FILE_DB.exists()
    FILE_DB.parent.mkdir(parents=True, exist_ok=True)

    koneksi = sqlite3.connect(FILE_DB)
    jalur = str(FILE_DB)
    if database_baru or jalur not in _SUDAH_SIAP:
        _siapkan_skema(koneksi, database_baru)
        _SUDAH_SIAP.add(jalur)
    return koneksi


def cari_akun(username: str) -> dict | None:
    with closing(_buka_koneksi()) as koneksi:
        baris = koneksi.execute(
            "SELECT username, nama_asli, tanggal_lahir, password FROM akun WHERE username = ?",
            (username,),
        ).fetchone()
    if baris is None:
        return None
    return {"username": baris[0], "nama_asli": baris[1], "tanggal_lahir": baris[2], "password": baris[3]}

def tambah_akun(username: str, nama_asli: str, tanggal_lahir, password: str) -> bool:
    with closing(_buka_koneksi()) as koneksi:
        try:
            with koneksi:
                koneksi.execute(
                    "INSERT INTO akun (username, nama_asli, tanggal_lahir, password) VALUES (?, ?, ?, ?)",
                    (username, nama_asli, str(tanggal_lahir), password),
                )
            return True
        except sqlite3.IntegrityError:
            return False

def simpan_rating(username: str, game_id: int, nilai: int) -> None:
    with closing(_buka_koneksi()) as koneksi:
        with koneksi:
            koneksi.execute(
                """
                INSERT INTO rating (username, game_id, nilai) VALUES (?, ?, ?)
                ON CONFLICT (username, game_id)
                DO UPDATE SET nilai = excluded.nilai, diubah_pada = CURRENT_TIMESTAMP
                """,
                (username, int(game_id), int(nilai)),
            )
            
def hapus_rating(username: str, game_id: int) -> None:
    with closing(_buka_koneksi()) as koneksi:
        with koneksi:
            koneksi.execute(
                "DELETE FROM rating WHERE username = ? AND game_id = ?",
                (username, int(game_id)),
            )
            
def ambil_rating_milik(username: str, game_id: int) -> int | None:
    with closing(_buka_koneksi()) as koneksi:
        baris = koneksi.execute(
            "SELECT nilai FROM rating WHERE username = ? AND game_id = ?",
            (username, int(game_id)),
        ).fetchone()
    return None if baris is None else baris[0]

def hitung_rata_rating(game_id: int) -> tuple[float, int]:
    with closing(_buka_koneksi()) as koneksi:
        rata, jumlah = koneksi.execute(
            "SELECT AVG(nilai), COUNT(*) FROM rating WHERE game_id = ?",
            (int(game_id),),
        ).fetchone()
    return (round(rata, 1), jumlah) if jumlah else (0.0, 0)

def ada_di_wishlist(username: str, game_id: int) -> bool:
    with closing(_buka_koneksi()) as koneksi:
        baris = koneksi.execute(
            "SELECT 1 FROM wishlist WHERE username = ? AND game_id = ?",
            (username, int(game_id)),
        ).fetchone()
    return baris is not None

def tambah_wishlist(username: str, game: dict) -> None:
    with closing(_buka_koneksi()) as koneksi:
        with koneksi:
            koneksi.execute(
                """
                INSERT OR IGNORE INTO wishlist (username, game_id, judul, genre, platform, tanggal_rilis, thumbnail)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    username,
                    int(game["id"]),
                    game.get("title", "-"),
                    game.get("genre", "-"),
                    game.get("platform", "-"),
                    game.get("release_date", "-"),
                    game.get("thumbnail", ""),
                ),
            )

def hapus_wishlist(username: str, game_id: int) -> None:
    with closing(_buka_koneksi()) as koneksi:
        with koneksi:
            koneksi.execute(
                "DELETE FROM wishlist WHERE username = ? AND game_id = ?",
                (username, int(game_id)),
            )

def ambil_wishlist(username: str) -> list[dict]:
    with closing(_buka_koneksi()) as koneksi:
        baris = koneksi.execute(
            """
            SELECT game_id, judul, genre, platform, tanggal_rilis, thumbnail
            FROM wishlist WHERE username = ? ORDER BY ditambah_pada, rowid
            """,
            (username,),
        ).fetchall()
    return [
        {"id": b[0], "judul": b[1], "genre": b[2], "platform": b[3], "tanggal_rilis": b[4], "thumbnail": b[5]}
        for b in baris
    ]
def tambah_riwayat(username: str, kata_kunci: str, genre: str) -> None:
    with closing(_buka_koneksi()) as koneksi:
        with koneksi:
            koneksi.execute(
                "INSERT INTO riwayat (username, kata_kunci, genre) VALUES (?, ?, ?)",
                (username, kata_kunci, genre),
            )
            
def ambil_riwayat(username: str, batas: int = 100) -> list[dict]:
    with closing(_buka_koneksi()) as koneksi:
        baris = koneksi.execute(
            "SELECT waktu, kata_kunci, genre FROM riwayat WHERE username = ? ORDER BY id DESC LIMIT ?",
            (username, int(batas)),
        ).fetchall()
    return [{"Waktu": b[0], "Kata Kunci": b[1], "Genre": b[2]} for b in baris]

def tambah_komentar(username: str, game_id: int, isi: str) -> bool:
    isi = isi.strip()
    if not isi or len(isi) > MAKS_KOMENTAR:
        return False
    with closing(_buka_koneksi()) as koneksi:
        with koneksi:
            koneksi.execute(
                "INSERT INTO komentar (game_id, username, isi) VALUES (?, ?, ?)",
                (int(game_id), username, isi),
            )
    return True

def ambil_komentar(game_id: int, batas: int = 50) -> list[dict]:
    with closing(_buka_koneksi()) as koneksi:
        baris = koneksi.execute(
            """
            SELECT k.id, k.username, COALESCE(NULLIF(a.nama_asli, ''), k.username), k.isi, k.waktu
            FROM komentar k LEFT JOIN akun a ON a.username = k.username
            WHERE k.game_id = ?
            ORDER BY k.id DESC LIMIT ?
            """,
            (int(game_id), int(batas)),
        ).fetchall()
    return [{"id": b[0], "username": b[1], "nama": b[2], "isi": b[3], "waktu": b[4]} for b in baris]

def hitung_komentar(game_id: int) -> int:
    with closing(_buka_koneksi()) as koneksi:
        return koneksi.execute(
            "SELECT COUNT(*) FROM komentar WHERE game_id = ?", (int(game_id),)
        ).fetchone()[0]

def hapus_komentar(komentar_id: int, username: str) -> bool:
    with closing(_buka_koneksi()) as koneksi:
        with koneksi:
            hasil = koneksi.execute(
                "DELETE FROM komentar WHERE id = ? AND username = ?",
                (int(komentar_id), username),
            )
    return hasil.rowcount > 0