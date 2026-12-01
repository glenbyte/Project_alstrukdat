import json

import pandas as pd
import requests
import streamlit as st

from auth import wajib_login

FREETOGAME_GAMES_URL = "https://www.freetogame.com/api/games"
FREETOGAME_GAME_DETAIL_URL = "https://www.freetogame.com/api/game"

# set_page_config harus menjadi perintah Streamlit pertama di halaman
st.set_page_config(
    page_title="Free To Play Game Database",
    page_icon="🎮",
    layout="wide",
)

# Wajib login dulu: jika belum login, hanya form Login/Register yang tampil
wajib_login()

OPSI_OS = ["Windows 10 / 11", "Windows 7 / 8", "Linux", "macOS"]
OPSI_CPU = [
    "Entry-Level (i3 / Ryzen 3)",
    "Mid-Range (i5 / Ryzen 5)",
    "High-End (i7 / Ryzen 7)",
]
OPSI_GENRE = ["Shooter", "MMORPG", "MOBA", "Strategy", "RPG", "Sports", "Racing", "Fighting"]

SPEK_DEFAULT = {
    "nama": "Laptop Saya",
    "os": "Windows 10 / 11",
    "cpu": "Mid-Range (i5 / Ryzen 5)",
    "ram": 8,
    "vram": 4,
    "storage": 60,
}

# ---------------------------------------------------------------------------
# Inisialisasi session_state
# ---------------------------------------------------------------------------
if "spek_pc" not in st.session_state:
    st.session_state["spek_pc"] = dict(SPEK_DEFAULT)
# None = belum login (harus sama dengan yang dipakai pages/test.py)
if "user_aktif" not in st.session_state:
    st.session_state["user_aktif"] = None
if "last_genre" not in st.session_state:
    st.session_state["last_genre"] = "Shooter"


# ---------------------------------------------------------------------------
# Fungsi bantu
# ---------------------------------------------------------------------------
@st.cache_data(ttl=300, show_spinner="Mengambil data dari FreeToGame API...")
def ambil_data_freetogame(platform: str | None = None, category: str | None = None) -> list[dict]:
    """Mengambil daftar game dari FreeToGame Public API (GET /api/games)."""
    params = {}
    if platform and platform != "All":
        params["platform"] = platform.lower()
    if category and category != "All":
        params["category"] = category.lower()

    response = requests.get(FREETOGAME_GAMES_URL, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, list) else []


def ambil_detail_game_freetogame(game_id: int) -> dict:
    """Mengambil detail satu game dari FreeToGame API (GET /api/game?id=...)."""
    response = requests.get(FREETOGAME_GAME_DETAIL_URL, params={"id": game_id}, timeout=15)
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, dict) else {}


def index_opsi(opsi: list[str], nilai: str) -> int:
    """Index nilai di dalam daftar opsi; 0 jika tidak ditemukan."""
    return opsi.index(nilai) if nilai in opsi else 0


def batasi(nilai, minimum: int, maksimum: int) -> int:
    """Memastikan nilai berada di dalam rentang widget agar tidak error."""
    try:
        return max(minimum, min(maksimum, int(nilai)))
    except (TypeError, ValueError):
        return minimum


# ---------------------------------------------------------------------------
# Tampilan
# ---------------------------------------------------------------------------
st.title("🎮 Free To Play Game Database")
st.caption("Sumber data: FreeToGame API (https://www.freetogame.com/api-doc)")

tab_beranda, tab_spek = st.tabs(["🏠 Beranda", "🖥️ Spesifikasi PC"])

# ============================ TAB BERANDA ==================================
with tab_beranda:
    user = st.session_state["user_aktif"]
    st.info(
        f"Selamat datang, **{user}** | "
        f"Perangkat: **{st.session_state['spek_pc']['nama']}**. "
        "Gunakan menu halaman di sidebar kiri untuk membuka halaman lainnya."
    )

    try:
        games = ambil_data_freetogame()
        df_games = pd.DataFrame(games)
    except requests.RequestException as exc:
        st.error(f"Gagal terhubung ke FreeToGame API: {exc}")
        df_games = pd.DataFrame()

    # Ringkasan metrik
    col1, col2, col3, col4 = st.columns(4)
    if not df_games.empty:
        col1.metric("Total Game (API)", f"{len(df_games):,}")
        col2.metric("Jumlah Genre Unik", f"{df_games['genre'].nunique()}" if "genre" in df_games else "-")
        col3.metric("Platform Tersedia", f"{df_games['platform'].nunique()}" if "platform" in df_games else "-")
    else:
        col1.metric("Total Game (API)", "0")
        col2.metric("Jumlah Genre Unik", "-")
        col3.metric("Platform Tersedia", "-")

    st.divider()

    # Game serupa berdasarkan genre terakhir dicari
    genre_pilihan = st.selectbox(
        "Genre game yang ingin dilihat:",
        options=OPSI_GENRE,
        index=index_opsi(OPSI_GENRE, st.session_state["last_genre"]),
    )
    st.session_state["last_genre"] = genre_pilihan
    col4.metric("Genre Terakhir Dicari", genre_pilihan)

    st.subheader(f"Game Serupa — Genre: {genre_pilihan}")

    if not df_games.empty and "genre" in df_games.columns:
        serupa = df_games[df_games["genre"].astype(str).str.lower() == genre_pilihan.lower()].head(6)
        if serupa.empty:
            st.warning(f"Tidak ada game dengan genre '{genre_pilihan}' pada data saat ini.")
        else:
            cols = st.columns(3)
            for idx, (_, row) in enumerate(serupa.iterrows()):
                with cols[idx % 3]:
                    if row.get("thumbnail"):
                        st.image(row["thumbnail"], use_container_width=True)
                    st.markdown(f"**{row.get('title', 'Tanpa Judul')}**")
                    st.caption(
                        f"{row.get('genre', '-')} • {row.get('platform', '-')} • "
                        f"Rilis: {row.get('release_date', '-')}"
                    )
                    st.write(row.get("short_description", ""))

# ======================== TAB SPESIFIKASI PC ===============================
with tab_spek:
    st.subheader("Spesifikasi PC / Laptop")
    st.write("Masukkan spesifikasi PC atau laptop kamu di bawah ini.")

    file_json = st.file_uploader("Upload profil spek (.json) jika sudah ada", type=["json"])
    if file_json is not None:
        if st.button("Muat File JSON"):
            try:
                data = json.load(file_json)
            except ValueError:
                st.error("File bukan JSON yang valid.")
            else:
                if isinstance(data, dict):
                    # Gabungkan dengan default supaya key yang hilang tidak membuat error
                    st.session_state["spek_pc"] = {**SPEK_DEFAULT, **data}
                    st.success("Profil dari file JSON berhasil dimuat.")
                else:
                    st.error("Format JSON salah: isi file harus berupa objek (key-value).")

    spek = st.session_state["spek_pc"]

    nama = st.text_input("Nama Perangkat", value=str(spek["nama"]))
    os_pilihan = st.selectbox("Sistem Operasi", OPSI_OS, index=index_opsi(OPSI_OS, spek["os"]))
    cpu_pilihan = st.selectbox("Prosesor (CPU)", OPSI_CPU, index=index_opsi(OPSI_CPU, spek["cpu"]))
    ram = st.slider("RAM (GB)", 2, 64, batasi(spek["ram"], 2, 64), step=2)
    vram = st.number_input("VRAM GPU (GB)", 0, 24, batasi(spek["vram"], 0, 24), step=1)
    storage = st.number_input("Sisa Storage (GB)", 5, 2000, batasi(spek["storage"], 5, 2000), step=5)

    if st.button("Simpan Spesifikasi"):
        if nama.strip() == "":
            st.error("Nama perangkat tidak boleh kosong.")
        else:
            st.session_state["spek_pc"] = {
                "nama": nama.strip(),
                "os": os_pilihan,
                "cpu": cpu_pilihan,
                "ram": ram,
                "vram": vram,
                "storage": storage,
            }
            st.success("Spesifikasi berhasil disimpan.")

    spek_aktif = st.session_state["spek_pc"]
    st.subheader("Ringkasan Spek Aktif")
    st.write("Perangkat:", spek_aktif["nama"])
    st.write("OS:", spek_aktif["os"])
    st.write("CPU:", spek_aktif["cpu"])
    m1, m2, m3 = st.columns(3)
    m1.metric("RAM", f"{spek_aktif['ram']} GB")
    m2.metric("VRAM GPU", f"{spek_aktif['vram']} GB")
    m3.metric("Sisa Storage", f"{spek_aktif['storage']} GB")

    hasil_json = json.dumps(spek_aktif, indent=2, ensure_ascii=False)
    st.download_button(
        "Download Profil JSON",
        hasil_json,
        file_name="profil_spek.json",
        mime="application/json",
    )

    if st.button("Lanjut ke Katalog Game"):
        # Nama file harus persis sama (huruf kecil) dengan file di folder pages/
        st.switch_page("pages/katalog_dan_kompabilitas.py")