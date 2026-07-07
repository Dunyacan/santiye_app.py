import streamlit as st
import pandas as pd
from PIL import Image
import datetime

# Sayfa Genişlik Ayarı
st.set_page_config(layout="wide", page_title="Mobil Şantiye Kontrol Paneli")

st.title("🏗️ Bulut Tabanlı Şantiye Kontrol & Rölöve Sistemi")
st.write("Bilgisayarınız kapalıyken bile iPad'inizden şantiye bilgilerini girin ve projeleri yönetin.")

# 📋 ÜST BİLGİ FORMU (iPad'den girilecek alanlar)
st.sidebar.header("📋 Şantiye & Ziyaret Bilgileri")
santiye_adi = st.sidebar.text_input("Hangi Şantiyedesiniz?", placeholder="Örn: UCR Trakya Skoda")
ziyaret_tarihi = st.sidebar.date_input("Ziyaret Tarihi", datetime.date.today())

# 📁 PROJE YÜKLEME (iPad'deki Google Drive veya iCloud'dan seçilebilir)
st.sidebar.header("📁 Proje Dokümanı")
uploaded_file = st.sidebar.file_uploader("Bu Şantiyeye Ait PDF veya Görseli Seçin", type=["png", "jpg", "jpeg", "pdf"])

# Ana Ekran Tasarımı (İki Sütunlu)
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📸 Aktif Proje Görünümü")
    if santiye_adi:
        st.info(f"📍 Şu an incelenen: **{santiye_adi}** ({ziyaret_tarihi.strftime('%d.%m.%Y')})")
        
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption=f"{santiye_adi} - Proje Detay Planı", use_container_width=True)
    else:
        st.warning("Lütfen sol menüden şantiyenize ait PDF/Görsel dosyasını seçin.")

with col2:
    st.subheader("📏 Ölçü Karşılaştırma Tablosu")
    
    # Şantiyedeki çukur ve test cihazı standart ölçüleri
    default_data = {
        "Kontrol Noktası / Eleman": ["Çukur Uzunluğu (X)", "Çukur Genişliği (Y)", "Çukur Derinliği (Z)", "Beton Kalınlığı", "Lift Ankraj Mesafesi"],
        "Proje Ölçüsü (cm)": [238.0, 116.0, 29.0, 20.0, 540.0],
        "Saha Ölçüsü (cm)": [238.0, 116.0, 29.0, 20.0, 540.0]
    }
    
    df_init = pd.DataFrame(default_data)
    st.write("Saha Ölçüsü sütununa tıklayarak yerinde aldığınız ölçüleri girin:")
    
    # İnteraktif Veri Editörü
    edited_df = st.data_editor(
        df_init,
        column_config={
            "Kontrol Noktası / Eleman": st.column_config.TextColumn("Kontrol Elemanı", disabled=True),
            "Proje Ölçüsü (cm)": st.column_config.NumberColumn("Proje (cm)", disabled=True, format="%.1f"),
            "Saha Ölçüsü (cm)": st.column_config.NumberColumn("Saha / Rölöve (cm)", format="%.1f")
        },
        disabled=["Kontrol Noktası / Eleman", "Proje Ölçüsü (cm)"],
        num_rows="dynamic",
        use_container_width=True
    )
    
    # Fark Hesaplama
    edited_df["Sapma / Fark (cm)"] = edited_df["Saha Ölçüsü (cm)"] - edited_df["Proje Ölçüsü (cm)"]
    
    def check_status(row):
        if abs(row["Sapma / Fark (cm)"]) > 1.5:
            return "❌ Tolerans Dışı (Kritik)"
        elif abs(row["Sapma / Fark (cm)"]) > 0:
            return "⚠️ Küçük Sapma"
        else:
            return "✅ Uygun"
            
    edited_df["Durum"] = edited_df.apply(check_status, axis=1)
    
    st.subheader("📊 Analiz Sonucu")
    st.dataframe(edited_df, use_container_width=True)
    
    # Raporlama Başlığı
    file_prefix = santiye_adi.replace(" ", "_") if santiye_adi else "Santiye"
    report_name = f"{file_prefix}_{ziyaret_tarihi.strftime('%Y%m%d')}_Kontrol_Raporu.csv"

    csv = edited_df.to_csv(index=False).encode('utf-8')
    
    st.download_button(
        label="📥 Bu Şantiyenin Raporunu İndir",
        data=csv,
        file_name=report_name,
        mime='text/csv',
    )
