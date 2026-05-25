import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def load_and_clean(file_path):
    print(f"[*] Memuat data dari '{file_path}'...")
    df = pd.read_json(file_path)
    
    # Cleaning: Konversi format Rupiah ke tipe data float
    df['pagu_rp_num'] = df['pagu_rp'].str.replace('.', '', regex=False).astype(float)
    df['sumber_dana'] = df['sumber_dana'].str.replace(',', '', regex=False).str.strip()
    
    # Skala Miliar untuk visualisasi
    df['pagu_miliar'] = df['pagu_rp_num'] / 1_000_000_000
    
    return df

def tampilkan_seluruh_data(df):
    print("\n" + "="*100)
    print(" 📄 KESELURUHAN DATA PENGADAAN (SiRUP)")
    print("="*100)
    
    # Copy dataframe agar modifikasi tampilan tidak merusak data asli
    df_display = df.copy()
    
    # Memotong teks (truncate) pada 'nama_paket' agar rapi di terminal seperti UI/UX tabel yang baik
    df_display['nama_paket'] = df_display['nama_paket'].apply(lambda x: str(x)[:55] + '...' if len(str(x)) > 55 else x)
    
    # Memilih kolom yang relevan untuk ditampilkan di terminal
    kolom_tampil = ['no', 'nama_paket', 'pagu_rp', 'metode_pemilihan_penyedia', 'waktu_pemilihan']
    df_display = df_display[kolom_tampil]
    
    # Memaksa pandas untuk merender seluruh baris tanpa dipotong (ellipsis)
    with pd.option_context('display.max_rows', None, 
                           'display.max_columns', None, 
                           'display.width', 1000, 
                           'display.colheader_justify', 'left'):
        print(df_display.to_string(index=False))
        
    print("="*100)
    
    # Export ke CSV untuk kebutuhan Database/Excel
    output_csv = "keseluruhan_data_sirup.csv"
    df.to_csv(output_csv, index=False, sep=';')
    print(f"[*] Seluruh data juga telah diekspor ke file : '{output_csv}'")

def hitung_statistika(df):
    print("\n" + "="*50)
    print(" 📊 RINGKASAN STATISTIKA DESKRIPTIF PENGADAAN")
    print("="*50)
    
    total = df['pagu_rp_num'].sum()
    mean = df['pagu_rp_num'].mean()
    median = df['pagu_rp_num'].median()
    modus_list = df['pagu_rp_num'].mode().tolist()
    std_dev = df['pagu_rp_num'].std()
    min_val = df['pagu_rp_num'].min()
    max_val = df['pagu_rp_num'].max()
    jumlah_paket = len(df)

    print(f"Total Paket Pengadaan  : {jumlah_paket} Entri")
    print(f"Total Pagu Keseluruhan : Rp {total:,.0f}")
    print(f"Rata-rata (Mean)       : Rp {mean:,.0f}")
    print(f"Nilai Tengah (Median)  : Rp {median:,.0f}")
    
    str_modus = ", ".join([f"Rp {x:,.0f}" for x in modus_list])
    print(f"Modus (Sering Muncul)  : {str_modus}")
    
    print(f"Standar Deviasi        : Rp {std_dev:,.0f}")
    print(f"Nilai Minimum          : Rp {min_val:,.0f}")
    print(f"Nilai Maksimum         : Rp {max_val:,.0f}")
    print("="*50)

def analisis_dan_filter(df):
    print("\n" + "="*50)
    print(" 🔎 HASIL FILTERING & KELOMPOK DATA")
    print("="*50)
    
    # 1. Agregasi Total Pagu berdasarkan Metode Pemilihan
    print("\n[Total Pagu Berdasarkan Metode Pemilihan Penyedia]")
    grouped_metode = df.groupby('metode_pemilihan_penyedia')['pagu_rp_num'].agg(['count', 'sum']).reset_index()
    grouped_metode = grouped_metode.sort_values(by='sum', ascending=False)
    
    for _, row in grouped_metode.iterrows():
        print(f"- {row['metode_pemilihan_penyedia']:<20} : {row['count']} Paket | Rp {row['sum']:,.0f}")
        
    # 2. Filter: 3 Paket Pengadaan dengan Nilai Terendah (Minimum)
    print("\n[3 Paket dengan Pagu Terkecil]")
    terkecil = df.sort_values(by='pagu_rp_num', ascending=True).head(3)
    for i, (_, row) in enumerate(terkecil.iterrows(), 1):
        print(f"{i}. {str(row['nama_paket'])[:60]}... (Rp {row['pagu_rp_num']:,.0f})")

def visualisasi_eda(df):
    print("\n[*] Men-generate visualisasi EDA...")
    sns.set_theme(style="darkgrid", palette="pastel")
    output_dir = "hasil_eda"
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Grafik Distribusi (Histogram + KDE) dengan Log Scale
    plt.figure(figsize=(10, 6))
    df_plot = df[df['pagu_rp_num'] > 0]
    
    ax1 = sns.histplot(df_plot['pagu_rp_num'], bins=30, kde=True, log_scale=True, color="blue")
    plt.title('Distribusi Nilai Pagu Anggaran (Log Scale)', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Nilai Pagu (Rupiah - Skala Logaritmik)', fontsize=12)
    plt.ylabel('Frekuensi', fontsize=12)
    plt.tight_layout()
    plt.savefig(f"{output_dir}/EDA_1_Distribusi_Log_Scale.png", dpi=300)
    plt.close()
    
    # 2. Boxplot (Melihat outlier secara numerik antar metode)
    plt.figure(figsize=(12, 6))
    ax2 = sns.boxplot(data=df, x='pagu_miliar', y='metode_pemilihan_penyedia', palette="Set2")
    plt.title('Identifikasi Outlier (Pencilan) Pagu Anggaran per Metode', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Nilai Pagu (Miliar Rupiah)', fontsize=12)
    plt.ylabel('Metode Pemilihan', fontsize=12)
    plt.tight_layout()
    plt.savefig(f"{output_dir}/EDA_2_Boxplot_Outlier.png", dpi=300)
    plt.close()
    
    print(f"[*] Visualisasi berhasil disimpan di folder '{output_dir}'.")

if __name__ == "__main__":
    file_path = "rekap_sirup.json"
    
    if os.path.exists(file_path):
        df = load_and_clean(file_path)
        
        # Panggilan fungsi baru untuk menampilkan seluruh data
        tampilkan_seluruh_data(df)
        
        hitung_statistika(df)
        analisis_dan_filter(df)
        visualisasi_eda(df)
    else:
        print(f"[!] File {file_path} tidak ditemukan. Pastikan nama file sudah benar.")