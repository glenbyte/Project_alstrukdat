import re
import streamlit as st

# Data yang tetap disimpan saat logout (sisanya dihapus)
KEY_TETAP = ["akun_pengguna", "riwayat_pencarian", "rating_game"]


def validasi_password(password: str) -> tuple[bool, str]:
    """Syarat password: min. 8 karakter, 1 angka, dan 1 simbol spesial."""
    if len(password) < 8:
        return False, "Password harus memiliki minimal 8 karakter."
    if not re.search(r"\d", password):
        return False, "Password harus mengandung minimal 1 angka (0-9)."
    if not re.search(r"[^A-Za-z0-9]", password):
        return False, "Password harus mengandung minimal 1 simbol spesial (misalnya !@#$%^&*)."
    return True, ""


def _siapkan_data_akun() -> None:
    """Membuat data akun sementara di session_state jika belum ada."""
    if "akun_pengguna" not in st.session_state:
        st.session_state["akun_pengguna"] = {
            "neo_demo": {"tanggal_lahir": "2006-05-12", "password": "Neo@1234"},
            "glen_demo": {"tanggal_lahir": "2006-08-21", "password": "Glen#1234"},
        }
    if "user_aktif" not in st.session_state:
        st.session_state["user_aktif"] = None


def _tampilkan_halaman_auth() -> None:
    _, tengah, _ = st.columns([1, 2, 1])
    with tengah:
        st.title("🎮 Free To Play Game Database")
        st.subheader("Silakan login untuk melanjutkan")
        st.info(
            "Belum punya akun? Buka tab **Register** dulu. "
            "Akun demo: `neo_demo` / `Neo@1234` atau `glen_demo` / `Glen#1234`."
        )

        tab_login, tab_register = st.tabs(["Login", "Register"])
        akun = st.session_state["akun_pengguna"]

        # --- Login ---
        with tab_login:
            with st.form("form_login"):
                username_login = st.text_input("Nama Akun")
                password_login = st.text_input("Password", type="password")
                submit_login = st.form_submit_button("Login", use_container_width=True)

                if submit_login:
                    nama = username_login.strip()
                    if not nama or not password_login:
                        st.error("Nama akun dan password wajib diisi.")
                    elif nama not in akun:
                        st.error(f"Nama akun '{nama}' belum terdaftar. Silakan daftar di tab Register.")
                    elif akun[nama]["password"] != password_login:
                        st.error("Password yang dimasukkan salah. Silakan coba lagi.")
                    else:
                        st.session_state["user_aktif"] = nama
                        st.rerun()

        # --- Register ---
        with tab_register:
            with st.form("form_register"):
                username_reg = st.text_input("Nama Akun Unik")
                tgl_lahir = st.date_input("Tanggal Ulang Tahun")
                pass_reg = st.text_input("Password (min. 8 karakter, 1 angka, 1 simbol)", type="password")
                pass_konf = st.text_input("Konfirmasi Password", type="password")
                submit_reg = st.form_submit_button("Daftar", use_container_width=True)

                if submit_reg:
                    nama = username_reg.strip()
                    valid_pass, pesan_pass = validasi_password(pass_reg)

                    if not nama:
                        st.error("Nama akun tidak boleh kosong.")
                    elif " " in nama:
                        st.error("Nama akun tidak boleh mengandung spasi.")
                    elif nama in akun:
                        st.error(f"Nama akun '{nama}' sudah digunakan. Pilih nama akun lain.")
                    elif not valid_pass:
                        st.error(f"Password tidak memenuhi ketentuan: {pesan_pass}")
                    elif pass_reg != pass_konf:
                        st.error("Konfirmasi password tidak cocok dengan password yang dimasukkan.")
                    else:
                        akun[nama] = {"tanggal_lahir": str(tgl_lahir), "password": pass_reg}
                        st.success(f"Registrasi berhasil untuk akun **{nama}**! Silakan masuk melalui tab **Login**.")


def wajib_login() -> str:
    """Penjaga halaman: panggil di awal setiap halaman, setelah st.set_page_config.

    - Belum login: tampilkan form login/register lalu hentikan halaman (st.stop).
    - Sudah login: tampilkan info akun + tombol Logout di sidebar, kembalikan nama akun.
    """
    _siapkan_data_akun()

    user = st.session_state["user_aktif"]
    if not user:
        _tampilkan_halaman_auth()
        st.stop()

    with st.sidebar:
        st.success(f"Login sebagai **{user}**")
        if st.button("Logout", key="tombol_logout", use_container_width=True):
            # Hapus data sesi akun ini, tapi biarkan daftar akun tetap ada
            for key in list(st.session_state.keys()):
                if key not in KEY_TETAP:
                    del st.session_state[key]
            st.rerun()
    return user