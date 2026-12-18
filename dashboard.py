
import streamlit as st
import pandas as pd
import serial
import re
import os
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# ==================================
# 1. PENGATURAN DASHBOARD
# ==================================

st.set_page_config(
    page_title="Monitoring Kelembapan Bayam",
    page_icon="🌱",
    layout="wide"
)

PORT = "COM5"  # Sesuaikan dengan COM Arduino
BAUD = 9600

FILE_DATA = "riwayat_sensor.csv"

# ==================================
# 2. MEMBUAT FILE PENYIMPANAN
# ==================================

kolom = [
    "Waktu",
    "ADC",
    "Kelembapan",
    "Kondisi"
]

if not os.path.exists(FILE_DATA):
    pd.DataFrame(columns=kolom).to_csv(
        FILE_DATA, index=False
    )

# ==================================
# 3. KONEKSI ARDUINO
# ==================================

@st.cache_resource
def koneksi_arduino():
    return serial.Serial(
        PORT,
        BAUD,
        timeout=0.5
    )

# ==================================
# 4. MEMBACA DATA SENSOR
# ==================================

def baca_sensor(arduino):
    hasil = []

    while arduino.in_waiting:
        data = arduino.readline().decode(
            "utf-8", errors="ignore"
        ).strip()

        if not data:
            continue

        # Membaca format ADC:738 | 32% | Lembap
        adc_match = re.search(
            r"ADC\s*:\s*(\d+)", data,
            re.IGNORECASE
        )

        persen_match = re.search(
            r"(\d+)\s*%", data
        )

        kondisi_match = re.search(
            r"\|\s*\d+\s*%\s*\|\s*(.+)$",
            data
        )

        # Mendukung format ADC:738 saja
        if adc_match:
            adc = int(adc_match.group(1))
        elif re.fullmatch(r"\d+", data):
            adc = int(data)
        else:
            continue

        if persen_match:
            kelembapan = int(persen_match.group(1))
        else:
            kelembapan = None

        if kondisi_match:
            kondisi = kondisi_match.group(1).strip()
        else:
            kondisi = "Belum dikalibrasi"

        hasil.append({
            "Waktu": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "ADC": adc,
            "Kelembapan": kelembapan,
            "Kondisi": kondisi
        })

    return hasil

# ==================================
# 5. TAMPILAN DASHBOARD
# ==================================

st.title("🌱 MONITORING KELEMBAPAN TANAH")
st.subheader(
    "Sistem Monitoring Tanaman Bayam"
)

st.caption(
    "Arduino Uno | Python | Streamlit"
)

st.divider()

# Refresh otomatis setiap 1 detik
st_autorefresh(
    interval=1000,
    key="refresh"
)

try:
    arduino = koneksi_arduino()

    data_baru = baca_sensor(arduino)

    # Simpan data baru secara otomatis
    if data_baru:
        df_baru = pd.DataFrame(data_baru)

        df_baru.to_csv(
            FILE_DATA,
            mode="a",
            header=False,
            index=False
        )

    # Membaca kembali seluruh riwayat
    df = pd.read_csv(FILE_DATA)

    if not df.empty:

        terbaru = df.iloc[-1]

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Nilai ADC",
                int(terbaru["ADC"])
            )

        with col2:
            if pd.notna(terbaru["Kelembapan"]):
                st.metric(
                    "Kelembapan Tanah",
                    f'{int(terbaru["Kelembapan"])}%'
                )
            else:
                st.metric(
                    "Kelembapan Tanah",
                    "Belum dikalibrasi"
                )

        with col3:
            st.metric(
                "Kondisi Tanah",
                str(terbaru["Kondisi"])
            )

        st.success("Arduino berhasil terhubung!")

        # Grafik
        st.subheader("📈 Grafik Pembacaan Sensor")

        df["Waktu"] = pd.to_datetime(df["Waktu"])

        grafik = df.set_index("Waktu")

        st.line_chart(
            grafik[["ADC"]]
        )

        # Grafik kelembapan jika tersedia
        if grafik["Kelembapan"].notna().any():
            st.subheader("Grafik Kelembapan (%)")

            st.line_chart(
                grafik[["Kelembapan"]]
            )

        # Tabel riwayat
        st.subheader("📋 Riwayat Pengukuran")

        st.dataframe(
            df.tail(20).iloc[::-1],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "Menunggu data pertama dari Arduino..."
        )

except serial.SerialException as e:
    st.error("Arduino belum dapat dihubungkan.")
    st.write("Periksa kabel USB dan nomor COM.")
    st.caption(str(e))

except Exception as e:
    st.error("Terjadi kesalahan.")
    st.caption(str(e))

st.divider()

st.caption(
    "Dashboard Monitoring Kelembapan Tanah "
    "Tanaman Bayam | Arduino Uno"
)
