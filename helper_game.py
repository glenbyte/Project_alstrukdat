"""Fungsi bersama untuk halaman katalog dan halaman detail game.

- Mengambil data dari FreeToGame API
- Rating dari pengguna (FreeToGame API tidak menyediakan data rating)
- Pencatatan riwayat pencarian per akun
"""

import requests
import streamlit as st

API_GAMES = "https://www.freetogame.com/api/games"
API_GAME_DETAIL = "https://www.freetogame.com/api/game"


# ---------------------------------------------------------------------------
# Data dari FreeToGame API
# ---------------------------------------------------------------------------
@st.cache_data(ttl=300, show_spinner="Memuat katalog FreeToGame...")
def ambil_semua_game() -> list[dict]:
    resp = requests.get(API_GAMES, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    return data if isinstance(data, list) else []


@st.cache_data(ttl=300, show_spinner="Memuat detail game...")
def ambil_detail_game(game_id: int) -> dict:
    resp = requests.get(API_GAME_DETAIL, params={"id": game_id}, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    return data if isinstance(data, dict) else {}


# ---------------------------------------------------------------------------
# Rating dari pengguna  (disimpan di session_state: {id_game: {nama_akun: nilai}})
# ---------------------------------------------------------------------------
def rata_rating(game_id: int) -> tuple[float, int]:
    """Mengembalikan (rata-rata rating, jumlah pemberi rating). (0.0, 0) jika belum ada."""
    nilai = st.session_state.get("rating_game", {}).get(str(game_id), {})
    if not nilai:
        return 0.0, 0
    return round(sum(nilai.values()) / len(nilai), 1), len(nilai)


def rating_milik(game_id: int, user: str) -> int | None:
    return st.session_state.get("rating_game", {}).get(str(game_id), {}).get(user)


def beri_rating(game_id: int, user: str, nilai: int) -> None:
    """Satu akun hanya punya satu rating per game; memberi lagi = menimpa."""
    semua = st.session_state.setdefault("rating_game", {})
    semua.setdefault(str(game_id), {})[user] = nilai


# ---------------------------------------------------------------------------
# Riwayat pencarian  (dipakai juga oleh pages/akun_dan_riwayat.py)
# ---------------------------------------------------------------------------
def catat_riwayat(user: str, kata_kunci: str, genre: str) -> None:
    riwayat = st.session_state.setdefault("riwayat_pencarian", [])
    riwayat.append({"Nama Akun": user, "Nama Game": kata_kunci, "Genre": genre})