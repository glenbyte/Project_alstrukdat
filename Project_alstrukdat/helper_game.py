import requests
import streamlit as st

API_GAMES = "https://www.freetogame.com/api/games"
API_GAME_DETAIL = "https://www.freetogame.com/api/game"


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


def rata_rating(game_id: int) -> tuple[float, int]:
    """Mengembalikan (rata-rata rating, jumlah pemberi rating). (0.0, 0) jika belum ada."""
    nilai = st.session_state.get("rating_game", {}).get(str(game_id), {})
    if not nilai:
        return 0.0, 0
    return round(sum(nilai.values()) / len(nilai), 1), len(nilai)


def rating_milik(game_id: int, user: str) -> int | None:
    return st.session_state.get("rating_game", {}).get(str(game_id), {}).get(user)


def beri_rating(game_id: int, user: str, nilai: int) -> None:
    semua = st.session_state.setdefault("rating_game", {})
    semua.setdefault(str(game_id), {})[user] = nilai


def hapus_rating(game_id: int, user: str) -> None:
    semua = st.session_state.get("rating_game", {})
    data_game = semua.get(str(game_id))
    if isinstance(data_game, dict) and user in data_game:
        del data_game[user]
        if not data_game:
            del semua[str(game_id)]


def rating_efektif(game: dict) -> tuple[float, int, str]:
    """Mengambil rating dari data API jika tersedia; jika tidak, pakai rating pengguna."""
    for kunci in ("rating", "score", "user_rating"):
        mentah = game.get(kunci)
        if mentah is not None and str(mentah).strip() != "":
            try:
                nilai_num = float(mentah)
                if nilai_num > 0:
                    if nilai_num > 10:
                        nilai_num = (nilai_num / 100.0) * 5.0
                    elif nilai_num > 5:
                        nilai_num = (nilai_num / 10.0) * 5.0
                    return round(min(5.0, nilai_num), 1), 1, "API"
            except (TypeError, ValueError):
                pass

    nilai_usr, jumlah_usr = rata_rating(game["id"])
    if jumlah_usr > 0:
        return nilai_usr, jumlah_usr, "Pengguna"
    return 0.0, 0, "Belum ada"


def catat_riwayat(user: str, kata_kunci: str, genre: str) -> None:
    riwayat = st.session_state.setdefault("riwayat_pencarian", [])
    riwayat.append({"Nama Akun": user, "Nama Game": kata_kunci, "Genre": genre})