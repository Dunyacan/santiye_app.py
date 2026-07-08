import streamlit as st
import pandas as pd
import datetime
import streamlit.components.v1 as components

# Sayfa Konfigürasyonu
st.set_page_config(layout="wide", page_title="Beissbarth Fren & Süspansiyon Test Saha Raporu", page_icon="🏢")

# Yazıcı Dostu CSS Düzenlemesi
st.markdown("""
<style>
    .report-title { font-size: 26px !important; font-weight: bold; color: #2c3e50; margin-bottom: 2px; }
    .section-sub { color: #555; font-size: 13px; margin-bottom: 15px; }
    @media print {
        .stSidebar, .stButton, header, footer { display: none !important; }
        .main .block-container { padding: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="report-title">🏢 Saha Kontrol Raporu</div>', unsafe_allow_html=True)
st.markdown('<div class="section-sub">📋 Cihaz: Beissbarth Fren Test VAS 6360 PC & Süspansiyon Test SA 640</div>', unsafe_allow_html=True)

# -------------------------------------------------------------------------
# SOL PANEL: BAĞIMSIZ 4 DUVAR PARAMETRE GRUPLARI
# -------------------------------------------------------------------------
st.sidebar.header("📁 Şantiye ve Proje Tanımlama")
proje_adi = st.sidebar.text_input("Şantiye Adı / Servis Grubu", value="UCR Trakya Skoda")
rapor_tarihi = st.sidebar.date_input("Raporlama Tarihi", datetime.date.today())

st.sidebar.markdown("---")
st.sidebar.subheader("📐 Ön ve Arka Uzun Kenarlar (Proje: 238 cm)")
st.sidebar.caption("🚗 Giriş Yönü (Ön) ve Karşı Duvar (Arka) Aksları")
ust_uzunluk_on = st.sidebar.number_input("Ön Giriş Kenarı - ÜST (cm)", min_value=100.0, max_value=400.0, value=238.0, step=0.5)
taban_uzunluk_on = st.sidebar.number_input("Ön Giriş Kenarı - DİP (cm)", min_value=100.0, max_value=400.0, value=238.0, step=0.5)
ust_uzunluk_arka = st.sidebar.number_input("Arka Duvar Kenarı - ÜST (cm)", min_value=100.0, max_value=400.0, value=238.0, step=0.5)
taban_uzunluk_arka = st.sidebar.number_input("Arka Duvar Kenarı - DİP (cm)", min_value=100.0, max_value=400.0, value=238.0, step=0.5)

st.sidebar.markdown("---")
st.sidebar.subheader("📐 Sol ve Sağ Kısa Kenarlar (Proje: 116 cm)")
st.sidebar.caption("↔️ Sol ve Sağ Yan Duvar Aksları")
ust_genislik_sol = st.sidebar.number_input("Sol Yan Duvar - ÜST (cm)", min_value=50.0, max_value=200.0, value=116.0, step=0.5)
taban_genislik_sol = st.sidebar.number_input("Sol Yan Duvar - DİP (cm)", min_value=50.0, max_value=200.0, value=116.0, step=0.5)
ust_genislik_sag = st.sidebar.number_input("Sağ Yan Duvar - ÜST (cm)", min_value=50.0, max_value=200.0, value=116.0, step=0.5)
taban_genislik_sag = st.sidebar.number_input("Sağ Yan Duvar - DİP (cm)", min_value=50.0, max_value=200.0, value=116.0, step=0.5)

st.sidebar.markdown("---")
st.sidebar.subheader("📉 Derinlik (Proje Standartı: 29 cm)")
saha_derinlik = st.sidebar.number_input("Çukur Derinliği (cm)", min_value=10.0, max_value=100.0, value=29.0, step=0.5)

# -------------------------------------------------------------------------
# ASİMETRİK HATA VE TOLERANS (±1 CM) KONTROLLERİ
# -------------------------------------------------------------------------
hata_on = True if (abs(ust_uzunluk_on - 238.0) > 1.0 or abs(taban_uzunluk_on - 238.0) > 1.0) else False
hata_arka = True if (abs(ust_uzunluk_arka - 238.0) > 1.0 or abs(taban_uzunluk_arka - 238.0) > 1.0) else False
hata_sol = True if (abs(ust_genislik_sol - 116.0) > 1.0 or abs(taban_genislik_sol - 116.0) > 1.0) else False
hata_sag = True if (abs(ust_genislik_sag - 116.0) > 1.0 or abs(taban_genislik_sag - 116.0) > 1.0) else False
kritik_kot_hatasi = True if abs(saha_derinlik - 29.0) > 1.0 else False

# Herhangi bir tolerans içi hafif sapma var mı? (Sarı uyarı tetikleyici)
tolerans_ici_herhangi = False
for saha, proje in [(ust_uzunluk_on, 238), (taban_uzunluk_on, 238), (ust_uzunluk_arka, 238), (taban_uzunluk_arka, 238),
                    (ust_genislik_sol, 116), (taban_genislik_sol, 116), (ust_genislik_sag, 116), (taban_genislik_sag, 116), (saha_derinlik, 29)]:
    if 0.0 < abs(saha - proje) <= 1.0:
        tolerans_ici_herhangi = True

# -------------------------------------------------------------------------
# ANA GÖRÜNTÜLEME EKRANI DÜZENİ
# -------------------------------------------------------------------------
c1, c2 = st.columns([1.3, 1])

with c1:
    st.subheader("📦 Ölçülen 3D Görüntü Çıktısı")
    st.caption("🚗 **Oryantasyon:** Alt sarı ok aracın giriş (Ön) yönünü gösterir. Tam karşı duvar Arka taraftır.")

    # 3D MOTOR KODU (4 DUVAR BAĞIMSIZ GEOMETRİ SİSTEMİ)
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
        <style> body {{ margin: 0; overflow: hidden; background-color: #1a1a1a; }} canvas {{ width: 100%; height: 530px; }} </style>
    </head>
    <body>
        <div id="canvas-container"></div>
        <script>
            const scene = new THREE.Scene(); scene.background = new THREE.Color(0x1a1a1a);
            const camera = new THREE.PerspectiveCamera(45, window.innerWidth / 530, 0.1, 1000); camera.position.set(0, 2.3, 3.4);
            const renderer = new THREE.WebGLRenderer({{ antialias: true, powerPreference: "high-performance" }});
            renderer.setSize(window.innerWidth, 530); document.getElementById('canvas-container').appendChild(renderer.domElement);
            const controls = new THREE.OrbitControls(camera, renderer.domElement); controls.enableDamping = true; controls.dampingFactor = 0.05;

            scene.add(new THREE.AmbientLight(0xffffff, 0.7));
            const dirLight = new THREE.DirectionalLight(0xffffff, 0.8); dirLight.position.set(0, 8, 4); scene.add(dirLight);

            const epoksiMat = new THREE.MeshStandardMaterial({{ color: 0x7A8B99, roughness: 0.2 }}); 
            const celikMat = new THREE.MeshStandardMaterial({{ color: 0x201A15, roughness: 0.3, metalness: 0.85 }}); 
            const pvc70Mat = new THREE.MeshStandardMaterial({{ color: 0x2c3e50, roughness: 0.3 }}); 
            const okMat = new THREE.MeshBasicMaterial({{ color: 0xf1c40f, side: THREE.DoubleSide }}); 

            const normalMat = new THREE.MeshStandardMaterial({{ color: 0x6e6e6e, roughness: 0.85, side: THREE.DoubleSide }});
            const hataliMat = new THREE.MeshStandardMaterial({{ color: 0xd63031, roughness: 0.6, side: THREE.DoubleSide }});

            // Metrik Dönüşümler (Ön, Arka, Sol, Sağ, Derinlik)
            const uL_on = {ust_uzunluk_on}/100, dL_on = {taban_uzunluk_on}/100;
            const uL_ar = {ust_uzunluk_arka}/100, dL_ar = {taban_uzunluk_arka}/100;
            const uW_sol = {ust_genislik_sol}/100, dW_sol = {taban_genislik_sol}/100;
            const uW_sag = {ust_genislik_sag}/100, dW_sag = {taban_genislik_sag}/100;
            const dH = {saha_derinlik}/100;

            const t_indices = [0, 1, 2,  0, 2, 3];

            // 1. TABAN (Yalnızca kot hatasında kırmızı olur)
            const tabanGeo = new THREE.BufferGeometry();
            const t_verts = new Float32Array([
                -dL_on/2, -dH,  dW_sol/2,   // Ön Sol Dip
                 dL_on/2, -dH,  dW_sag/2,   // Ön Sağ Dip
                 dL_ar/2, -dH, -dW_sag/2,   // Arka Sağ Dip
                -dL_ar/2, -dH, -dW_sol/2    // Arka Sol Dip
            ]);
            tabanGeo.setAttribute('position', new THREE.BufferAttribute(t_verts, 3));
            tabanGeo.setIndex(t_indices); tabanGeo.computeVertexNormals();
            scene.add(new THREE.Mesh(tabanGeo, {1 if kritik_kot_hatasi else 0} ? hataliMat : normalMat));

            // 2. ÖN GİRİŞ DUVARI
            const onGeo = new THREE.BufferGeometry();
            const on_verts = new Float32Array([
                -uL_on/2,   0,  uW_sol/2,
                 uL_on/2,   0,  uW_sag/2,
                 dL_on/2, -dH,  dW_sag/2,
                -dL_on/2, -dH,  dW_sol/2
            ]);
            onGeo.setAttribute('position', new THREE.BufferAttribute(on_verts, 3));
            onGeo.setIndex(t_indices); onGeo.computeVertexNormals();
            scene.add(new THREE.Mesh(onGeo, {1 if hata_on else 0} ? hataliMat : normalMat));

            // 3. ARKA DUVAR
            const arGeo = new THREE.BufferGeometry();
            const ar_verts = new Float32Array([
                 uL_ar/2,   0, -uW_sag/2,
                -uL_ar/2,   0, -uW_sol/2,
                -dL_ar/2, -dH, -dW_sol/2,
                 dL_ar/2, -dH, -dW_sag/2
            ]);
            arGeo.setAttribute('position', new THREE.BufferAttribute(ar_verts, 3));
            arGeo.setIndex(t_indices); arGeo.computeVertexNormals();
            scene.add(new THREE.Mesh(arGeo, {1 if hata_arka else 0} ? hataliMat : normalMat));

            // 4. SOL YAN DUVAR
            const solGeo = new THREE.BufferGeometry();
            const sol_verts = new Float32Array([
                -uL_ar/2,   0, -uW_sol/2,
                -uL_on/2,   0,  uW_sol/2,
                -dL_on/2, -dH,  dW_sol/2,
                -dL_ar/2, -dH, -dW_sol/2
            ]);
            solGeo.setAttribute('position', new THREE.BufferAttribute(sol_verts, 3));
            solGeo.setIndex(t_indices); solGeo.computeVertexNormals();
            scene.add(new THREE.Mesh(solGeo, {1 if hata_sol else 0} ? hataliMat : normalMat));

            // 5. SAĞ YAN DUVAR
            const sagGeo = new THREE.BufferGeometry();
            const sag_verts = new Float32Array([
                 uL_on/2,   0,  uW_sag/2,
                 uL_ar/2,   0, -uW_sag/2,
                 dL_ar/2, -dH, -dW_sag/2,
                 dL_on/2, -dH,  dW_sag/2
            ]);
            sagGeo.setAttribute('position', new THREE.BufferAttribute(sag_verts, 3));
            sagGeo.setIndex(t_indices); sagGeo.computeVertexNormals();
            scene.add(new THREE.Mesh(sagGeo, {1 if hata_sag else 0} ? hataliMat : normalMat));

            // Atölye Çevre Epoksisi (Dengeli Ortalama)
            const avgL = (uL_on+uL_ar)/2, avgW = (uW_sol+uW_sag)/2;
            const zSol = new THREE.Mesh(new THREE.BoxGeometry(2, 0.02, 5), epoksiMat); zSol.position.set(-avgL/2 - 1, -0.01, 0); scene.add(zSol);
            const zSag = new THREE.Mesh(new THREE.BoxGeometry(2, 0.02, 5), epoksiMat); zSag.position.set(avgL/2 + 1, -0.01, 0); scene.add(zSag);
            const zOn = new THREE.Mesh(new THREE.BoxGeometry(avgL, 0.02, 2), epoksiMat); zOn.position.set(0, -0.01, avgW/2 + 1); scene.add(zOn);
            const zAr = new THREE.Mesh(new THREE.BoxGeometry(avgL, 0.02, 2), epoksiMat); zAr.position.set(0, -0.01, -avgW/2 - 1); scene.add(zAr);

            // Giriş Oku
            const okShape = new THREE.Shape(); okShape.moveTo(0, 0); okShape.lineTo(-0.13, -0.25); okShape.lineTo(-0.05, -0.25); okShape.lineTo(-0.05, -0.5); okShape.lineTo(0.05, -0.5); okShape.lineTo(0.05, -0.25); okShape.lineTo(0.13, -0.25); okShape.closePath();
            const okMesh = new THREE.Mesh(new THREE.ShapeGeometry(okShape), okMat); okMesh.rotation.x = -Math.PI / 2; okMesh.position.set(0, 0.012, avgW/2 + 0.2); scene.add(okMesh);

            // Ø70 Hat
            const pvc70 = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.25, 32), pvc70Mat); pvc70.rotation.x = Math.PI / 2;
            pvc70.position.set(0, -dH + 0.055, -avgW/2 - 0.05); scene.add(pvc70);

            function animate() {{ requestAnimationFrame(animate); controls.update(); renderer.render(scene, camera); }}
            animate();
        </script>
    </body>
    </html>
    """
    components.html(html_code, height=540, scrolling=False)

with c2:
    # -------------------------------------------------------------------------
    # SAĞ PANEL: RAPORLAMA VE ASİMETRİK KIYASLAMA TABLOSU
    # -------------------------------------------------------------------------
    st.subheader("📊 Proje Ölçü Kıyaslama")
    st.write(f"🏭 **İstasyon:** {proje_adi} | 🗓️ **Tarih:** {rapor_tarihi.strftime('%d.%m.%Y')}")
    
    def durum_kontrol(saha, proje):
        sapma = saha - proje
        if abs(sapma) == 0: return "Kusursuz Uygun"
        elif abs(sapma) <= 1.0: return f"Tolerans İçi ({sapma:+.1f} cm)"
        else: return f"Revize Gerekli ({sapma:+.1f} cm)"

    report_data = {
        "Yapısal Aks Detayları": [
            "Ön Giriş Kenarı - ÜST", "Ön Giriş Kenarı - DİP",
            "Arka Duvar Kenarı - ÜST", "Arka Duvar Kenarı - DİP",
            "Sol Yan Duvar - ÜST", "Sol Yan Duvar - DİP",
            "Sağ Yan Duvar - ÜST", "Sağ Yan Duvar - DİP",
            "Çukur Net Derinliği"
        ],
        "Proje": ["238.0 cm", "238.0 cm", "238.0 cm", "238.0 cm", "116.0 cm", "116.0 cm", "116.0 cm", "116.0 cm", "29.0 cm"],
        "Saha": [
            f"{ust_uzunluk_on} cm", f"{taban_uzunluk_on} cm", f"{ust_uzunluk_arka} cm", f"{taban_uzunluk_arka} cm",
            f"{ust_genislik_sol} cm", f"{taban_genislik_sol} cm", f"{ust_genislik_sag} cm", f"{taban_genislik_sag} cm", f"{saha_derinlik} cm"
        ],
        "Değerlendirme": [
            durum_kontrol(ust_uzunluk_on, 238.0), durum_kontrol(taban_uzunluk_on, 238.0),
            durum_kontrol(ust_uzunluk_arka, 238.0), durum_kontrol(taban_uzunluk_arka, 238.0),
            durum_kontrol(ust_genislik_sol, 116.0), durum_kontrol(taban_genislik_sol, 116.0),
            durum_kontrol(ust_genislik_sag, 116.0), durum_kontrol(taban_genislik_sag, 116.0),
            durum_kontrol(saha_derinlik, 29.0)
        ]
    }
    st.dataframe(pd.DataFrame(report_data), use_container_width=True, hide_index=True)
    
    st.markdown("### 🛠️ Yapılması Gereken Revize İşler")
    
    kirim_notu = ""
    if kritik_kot_hatasi:
        kirim_notu += f"* 📐 **Kot Düzeltme:** Taban derinliği net -29 cm seviyesine getirilmelidir.\n"
    if abs(ust_uzunluk_on - 238.0) > 1.0 or abs(taban_uzunluk_on - 238.0) > 1.0:
        kirim_notu += f"* 🚗 **Ön Giriş Aksı:** Giriş kenarı yüzeyinde kırım veya düzleme işlemi gerekmektedir.\n"
    if abs(ust_uzunluk_arka - 238.0) > 1.0 or abs(taban_uzunluk_arka - 238.0) > 1.0:
        kirim_notu += f"* 🎯 **Arka Duvar Aksı:** Boru hattının bulunduğu karşı duvarda hizalama kırımı önerilir.\n"
    if abs(ust_genislik_sol - 116.0) > 1.0 or abs(taban_genislik_sol - 116.0) > 1.0:
        kirim_notu += f"* ↔️ **Sol Yan Duvar:** Havuzun sol iç yüzeyinde genişletme yapılması gerekmektedir.\n"
    if abs(ust_genislik_sag - 116.0) > 1.0 or abs(taban_genislik_sag - 116.0) > 1.0:
        kirim_notu += f"* ↔️ **Sağ Yan Duvar:** Havuzun sağ iç köşelerinde düzleştirme işlemi gerekebilir.\n"

    if kirim_notu:
        st.info(kirim_notu)
    elif tolerans_ici_herhangi:
        st.warning("⚠️ **Tolerans Notu:** Ölçüler teknik limit sınırındadır (±1 cm içinde). Büyük bir kırıma gerek olmamakla birlikte ince düzeltmeler yapılabilir.")
    else:
        st.success("🟢 Harika! Tüm asimetrik saha ölçümleri proje standartları ile tam uyumludur.")
        
    # YAPICI VE YUMUŞAK UYARI NOTU MANTIĞI
    if kritik_kot_hatasi:
        st.error("📝 **Uyarı Notu:** Çukur kotu revize edildikten sonra çukur terazide ve zemini düz olması gerekmektedir.")
    elif tolerans_ici_herhangi or (hata_on or hata_arka or hata_sol or hata_sag):
        st.warning("📝 **Uyarı Notu:** Montaj konforu açısından, her hatalı ölçüm sonrasında çukur terazide ve düz olmalıdır.")

    # PDF MOTORU BUTTON
    st.markdown("---")
    js_print = """
    <script> function printReport() { window.print(); } </script>
    <button onclick="printReport()" style="width: 100%; background-color: #2ecc71; color: white; padding: 12px; border: none; border-radius: 5px; font-weight: bold; cursor: pointer;">
        📄 Şantiye Raporunu PDF / Yazıcıya Gönder
    </button>
    """
    components.html(js_print, height=50)
