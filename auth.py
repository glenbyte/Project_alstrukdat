from datetime import date
import re
import streamlit as st
from database import cari_akun, tambah_akun

KEY_TETAP = []


def validasi_password(password: str) -> tuple[bool, str]:
    if len(password) < 8:
        return False, "Password harus memiliki minimal 8 karakter."
    if not re.search(r"\d", password):
        return False, "Password harus mengandung minimal 1 angka (0-9)."
    if not re.search(r"[^A-Za-z0-9]", password):
        return False, "Password harus mengandung minimal 1 simbol spesial (misalnya !@#$%^&*)."
    return True, ""


def _siapkan_data_akun() -> None:
    if "user_aktif" not in st.session_state:
        st.session_state["user_aktif"] = None


def _tampilkan_halaman_auth() -> None:
    _, tengah, _ = st.columns([1, 2, 1])
    with tengah:
        st.title("NoPayPlay")
        st.caption("Gerbang Utamamu Menuju Semesta Game Free To Play")
        st.subheader("Silakan login untuk melanjutkan")
        st.info(
            "Belum punya akun? Buka tab **Register** dulu. "
        )

        tab_login, tab_register = st.tabs(["Login", "Register"])

        with tab_login:
            with st.form("form_login"):
                username_login = st.text_input("Username")
                password_login = st.text_input("Password", type="password")
                submit_login = st.form_submit_button("Login", use_container_width=True)

                if submit_login:
                    nama = username_login.strip()
                    data_akun = cari_akun(nama) if nama else None
                    if not nama or not password_login:
                        st.error("Nama akun dan password wajib diisi.")
                    elif data_akun is None:
                        st.error(f"Username '{nama}' belum terdaftar. Silakan daftar di tab Register.")
                    elif data_akun["password"] != password_login:
                        st.error("Password yang dimasukkan salah. Silakan coba lagi.")
                    else:
                        st.session_state["user_aktif"] = nama
                        st.rerun()

        with tab_register:
            with st.form("form_register"):
                username_reg = st.text_input("Username (unik, tanpa spasi)")
                nama_asli_reg = st.text_input("Your Name (nama asli)")

                st.caption("Tanggal Ulang Tahun")
                kol_tgl, kol_bln, kol_thn = st.columns([1, 1.6, 1.2])
                nama_bulan = [
                    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
                    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
                ]
                hari_reg = kol_tgl.selectbox("Tanggal", list(range(1, 32)), label_visibility="collapsed")
                bulan_reg = kol_bln.selectbox(
                    "Bulan",
                    list(range(1, 13)),
                    format_func=lambda b: nama_bulan[b - 1],
                    label_visibility="collapsed",
                )
                daftar_tahun = list(range(date.today().year, 1949, -1))
                tahun_reg = kol_thn.selectbox(
                    "Tahun",
                    daftar_tahun,
                    index=daftar_tahun.index(2005) if 2005 in daftar_tahun else 0,
                    label_visibility="collapsed",
                )

                pass_reg = st.text_input("Password (min. 8 karakter, 1 angka, 1 simbol)", type="password")
                pass_konf = st.text_input("Konfirmasi Password", type="password")
                submit_reg = st.form_submit_button("Daftar", use_container_width=True)

                if submit_reg:
                    nama = username_reg.strip()
                    nama_asli = nama_asli_reg.strip()
                    valid_pass, pesan_pass = validasi_password(pass_reg)

                    try:
                        tgl_lahir = date(tahun_reg, bulan_reg, hari_reg)
                    except ValueError:
                        tgl_lahir = None

                    if not nama:
                        st.error("Username tidak boleh kosong.")
                    elif " " in nama:
                        st.error("Username tidak boleh mengandung spasi.")
                    elif len(nama_asli) < 2:
                        st.error("Your Name (nama asli) wajib diisi, minimal 2 karakter.")
                    elif len(nama_asli) > 50:
                        st.error("Your Name (nama asli) maksimal 50 karakter.")
                    elif tgl_lahir is None:
                        st.error("Tanggal ulang tahun tidak valid untuk bulan yang dipilih.")
                    elif cari_akun(nama) is not None:
                        st.error(f"Nama akun '{nama}' sudah digunakan. Pilih nama akun lain.")
                    elif not valid_pass:
                        st.error(f"Password tidak memenuhi ketentuan: {pesan_pass}")
                    elif pass_reg != pass_konf:
                        st.error("Konfirmasi password tidak cocok dengan password yang dimasukkan.")
                    elif not tambah_akun(nama, nama_asli, tgl_lahir, pass_reg):
                        st.error(f"Username '{nama}' sudah digunakan. Pilih username lain.")
                    else:
                        st.success(f"Registrasi berhasil untuk **{nama_asli}** (@{nama})! Silakan masuk melalui tab **Login**.")


def wajib_login() -> str:
    _siapkan_data_akun()

    user = st.session_state["user_aktif"]
    if not user:
        _tampilkan_halaman_auth()
        st.stop()

    with st.sidebar:
        if st.button("Logout", key="tombol_logout", use_container_width=True):
            for key in list(st.session_state.keys()):
                if key not in KEY_TETAP:
                    del st.session_state[key]
            st.rerun()
    return user