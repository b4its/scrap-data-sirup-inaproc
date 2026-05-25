import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import textwrap

def load_and_clean_data(json_file):
    print(f"Memproses data dari {json_file}...")
    df = pd.read_json(json_file)
    
    # 1. Konversi Nilai ke Numerik dan Skala Miliar
    df['pagu_rp_num'] = df['pagu_rp'].str.replace('.', '', regex=False).astype(float)
    df['pagu_miliar'] = df['pagu_rp_num'] / 1_000_000_000  # Konversi ke Miliar Rupiah untuk UI yang bersih
    
    # 2. Membersihkan String
    df['sumber_dana'] = df['sumber_dana'].str.replace(',', '', regex=False).str.strip()
    
    # 3. Parsing Waktu Pemilihan untuk Analisis Time-Series
    # Mengubah "December 2025" menjadi format datetime agar bisa diurutkan secara logis
    df['waktu_datetime'] = pd.to_datetime(df['waktu_pemilihan'], format='%B %Y', errors='coerce')
    
    # 4. Injeksi Data Otoritas
    df['instansi_peminta'] = "KANTOR PUSAT DIREKTORAT JENDERAL PERBENDAHARAAN"
    df['pihak_penyetuju'] = "PPK / KPA Satker 5170"
    
    # 5. Potong teks panjang untuk label grafik
    df['nama_paket_short'] = df['nama_paket'].apply(lambda x: textwrap.shorten(str(x), width=50, placeholder="..."))
    
    return df

def generate_comprehensive_stats(df):
    sns.set_theme(style="whitegrid", palette="tab10")
    output_dir = "visualisasi_statistik_sirup"
    os.makedirs(output_dir, exist_ok=True)
    print(f"Menyimpan hasil render ke folder '{output_dir}'...")

    # =========================================================
    # 1. HISTOGRAM & KDE: Distribusi Pagu Anggaran
    # Menunjukkan sebaran nilai paket (apakah condong ke paket kecil atau besar)
    # =========================================================
    plt.figure(figsize=(10, 6))
    sns.histplot(data=df, x='pagu_miliar', bins=30, kde=True, color='#2ab7ca')
    plt.title('Distribusi Nilai Pagu Anggaran', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Nilai Pagu (Miliar Rupiah)', fontsize=12)
    plt.ylabel('Frekuensi (Jumlah Paket)', fontsize=12)
    plt.tight_layout()
    plt.savefig(f"{output_dir}/1_Histogram_Distribusi_Pagu.png", dpi=300)
    plt.close()

    # =========================================================
    # 2. BOXPLOT: Statistika Deskriptif per Metode Pemilihan
    # Menampilkan Median, Kuartil, dan Outlier (Pencilan) nilai paket
    # =========================================================
    plt.figure(figsize=(12, 6))
    sns.boxplot(data=df, x='pagu_miliar', y='metode_pemilihan_penyedia', palette="Set2")
    plt.title('Sebaran dan Pencilan (Outlier) Pagu per Metode Pemilihan', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Nilai Pagu (Miliar Rupiah)', fontsize=12)
    plt.ylabel('Metode Pemilihan', fontsize=12)
    plt.tight_layout()
    plt.savefig(f"{output_dir}/2_Boxplot_Statistika_Metode.png", dpi=300)
    plt.close()

    # =========================================================
    # 3. TIME SERIES (LINE CHART): Tren Waktu Pelaksanaan Pengadaan
    # =========================================================
    plt.figure(figsize=(12, 6))
    tren_waktu = df.groupby('waktu_datetime')['pagu_miliar'].sum().reset_index()
    tren_waktu = tren_waktu.sort_values('waktu_datetime')
    
    if not tren_waktu.empty:
        # Format label bulan-tahun
        tren_waktu['label_waktu'] = tren_waktu['waktu_datetime'].dt.strftime('%b %Y')
        
        plt.plot(tren_waktu['label_waktu'], tren_waktu['pagu_miliar'], marker='o', linestyle='-', color='#fe4a90', linewidth=2, markersize=8)
        plt.fill_between(tren_waktu['label_waktu'], tren_waktu['pagu_miliar'], color='#fe4a90', alpha=0.1)
        plt.title('Tren Total Pagu Anggaran Berdasarkan Waktu Pemilihan', fontsize=14, fontweight='bold', pad=15)
        plt.xlabel('Bulan Pemilihan', fontsize=12)
        plt.ylabel('Total Pagu (Miliar Rupiah)', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='x', linestyle='--', alpha=0.5)
        plt.tight_layout()
        plt.savefig(f"{output_dir}/3_Tren_Waktu_Pengadaan.png", dpi=300)
    plt.close()

    # =========================================================
    # 4. DONUT CHART: Komposisi Metode Pemilihan (By Jumlah Paket)
    # =========================================================
    plt.figure(figsize=(8, 8))
    metode_counts = df['metode_pemilihan_penyedia'].value_counts()
    
    wedges, texts, autotexts = plt.pie(metode_counts, labels=metode_counts.index, autopct='%1.1f%%', 
                                       startangle=140, colors=sns.color_palette("pastel"), 
                                       wedgeprops=dict(width=0.4, edgecolor='w'))
    
    plt.setp(autotexts, size=10, weight="bold")
    plt.title('Komposisi Metode Pemilihan Penyedia', fontsize=14, fontweight='bold', pad=15)
    plt.savefig(f"{output_dir}/4_Donut_Komposisi_Metode.png", dpi=300)
    plt.close()

    # =========================================================
    # 5. REVISI BAR CHART: Top 20 Paket Terbesar (Desain Clean/UI Fix)
    # =========================================================
    plt.figure(figsize=(14, 10))
    df_sorted = df.sort_values(by='pagu_miliar', ascending=False).reset_index(drop=True)
    top20_df = df_sorted.head(20)
    
    # errorbar=None menghilangkan garis hitam mengganggu pada bar chart
    ax = sns.barplot(data=top20_df, x='pagu_miliar', y='nama_paket_short', palette="mako", errorbar=None)
    
    plt.title('Top 20 Paket Pengadaan Terbesar (Skala Miliar)', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Nilai Pagu (Miliar Rupiah)', fontsize=12, fontweight='bold')
    plt.ylabel('Nama Paket', fontsize=12, fontweight='bold')
    
    # Label nilai langsung di ujung tiap bar
    for p in ax.patches:
        width = p.get_width()
        plt.text(width + (width * 0.01), p.get_y() + p.get_height()/2. + 0.1, 
                 f"{width:,.1f} M", ha="left", va="center", fontsize=10, color='#333333')

    # Posisi Text Box Otoritas yang tidak menabrak baris grafik (dipindah ke area kosong)
    info_text = (
        f"INFORMASI OTORITAS:\n"
        f"----------------------\n"
        f"Instansi: {df['instansi_peminta'].iloc[0]}\n"
        f"Penyetuju: {df['pihak_penyetuju'].iloc[0]}"
    )
    props = dict(boxstyle='round,pad=0.8', facecolor='#f8f9fa', alpha=0.9, edgecolor='#dee2e6')
    ax.text(0.98, 0.02, info_text, transform=ax.transAxes, fontsize=11,
            verticalalignment='bottom', horizontalalignment='right', bbox=props)

    plt.tight_layout()
    plt.savefig(f"{output_dir}/5_Top20_Paket_Terbesar_Fixed.png", dpi=300)
    plt.close()

    # Export seluruh data ke Excel/CSV untuk reporting
    df.drop(columns=['waktu_datetime', 'nama_paket_short']).to_excel(f"{output_dir}/Laporan_Lengkap_SiRUP.xlsx", index=False)
    print("Selesai! Seluruh visualisasi statistika dan raw data Excel telah di-generate.")

if __name__ == "__main__":
    file_json = "rekap_sirup.json"
    if os.path.exists(file_json):
        dataframe = load_and_clean_data(file_json)
        generate_comprehensive_stats(dataframe)
    else:
        print(f"Error: File '{file_json}' tidak ditemukan.")