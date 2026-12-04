import requests
import streamlit as st
from database import ambil_rating_milik, hitung_rata_rating, simpan_rating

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
    return hitung_rata_rating(game_id)  


def rating_milik(game_id: int, user: str) -> int | None:
    return ambil_rating_milik(user, game_id)  


def beri_rating(game_id: int, user: str, nilai: int) -> None:
    simpan_rating(user, game_id, nilai)  

def catat_riwayat(user: str, kata_kunci: str, genre: str) -> None:
    riwayat = st.session_state.setdefault("riwayat_pencarian", [])
    riwayat.append({"Nama Akun": user, "Nama Game": kata_kunci, "Genre": genre})