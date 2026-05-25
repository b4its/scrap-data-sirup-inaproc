import json
import time
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException, ElementNotInteractableException

def scrape_sirup_final():
    print("Inisialisasi Undetected ChromeDriver (terkunci di versi 148)...")
    
    options = uc.ChromeOptions()
    options.add_argument("--disable-notifications")
    options.add_argument("--start-maximized")
    
    driver = uc.Chrome(options=options, use_subprocess=True, version_main=148)
    wait = WebDriverWait(driver, 45) 
    
    url = "https://sirup.inaproc.id/sirup/home/penyediasatker?idSatker=5170"
    print("Membuka halaman target (Bypass Cloudflare)...")
    driver.get(url)

    # 1. LOGIKA PENANGANAN POPUP/MODAL
    try:
        close_banner = driver.find_elements(By.CSS_SELECTOR, "#fullImageModal .close")
        if close_banner:
            time.sleep(1)
            close_banner[0].click()
            print("Popup banner ditutup.")
            
        checkbox_sk = driver.find_elements(By.CSS_SELECTOR, "#actionCb")
        if checkbox_sk and checkbox_sk[0].is_displayed():
            time.sleep(1)
            driver.execute_script("arguments[0].click();", checkbox_sk[0])
            print("Checkbox syarat ketentuan dicentang.")
            
            btn_setuju = driver.find_elements(By.CSS_SELECTOR, "#actionBtn")
            if btn_setuju:
                driver.execute_script("arguments[0].click();", btn_setuju[0])
                print("Tombol Setuju diklik.")
                time.sleep(2)
    except Exception as e:
        print(f"Bypass popup terlewati/tidak ditemukan: {e}")

    # 2. LOGIKA MENUNGGU AJAX TABEL
    print("Menunggu struktur tabel 'tblLelangLama' dimuat oleh AJAX...")
    try:
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#tblLelangLama tbody tr")))
    except TimeoutException:
        print("Gagal memuat tabel setelah 45 detik.")
        driver.quit()
        return

    # 3. LOGIKA EKSTRAKSI DAN PAGINATION
    all_data = []
    page_number = 1
    has_next_page = True

    while has_next_page:
        print(f"Mengekstrak data dari halaman {page_number}...")
        
        rows = driver.find_elements(By.CSS_SELECTOR, "#tblLelangLama tbody tr")
        
        for row in rows:
            cols = row.find_elements(By.TAG_NAME, "td")
            if len(cols) >= 7:
                data = {
                    "no": cols[0].text.strip(),
                    "nama_paket": cols[1].text.strip(),
                    "pagu_rp": cols[2].text.strip(),
                    "metode_pemilihan_penyedia": cols[3].text.strip(),
                    "sumber_dana": cols[4].text.strip(),
                    "kode_rup": cols[5].text.strip(),
                    "waktu_pemilihan": cols[6].text.strip()
                }
                if data["no"].isdigit(): 
                    all_data.append(data)
        
        # Eksekusi Logika Navigasi Tingkat Lanjut
        try:
            # Cari semua elemen tombol next (DataTables biasanya membuat 2: atas dan bawah)
            next_btns = driver.find_elements(By.CSS_SELECTOR, "#tblLelangLama_next")
            
            if not next_btns:
                has_next_page = False
                break
                
            # Ambil elemen TERAKHIR (indeks -1) karena biasanya itu adalah navigasi bawah yang tampil di layar
            next_btn = next_btns[-1]
            btn_class = next_btn.get_attribute("class")
            
            if "disabled" in btn_class:
                has_next_page = False
                print("Pencarian selesai. Mencapai akhir halaman.")
            else:
                # BYPASS TOTAL: Jangan gunakan metode native Selenium .click()
                # Langsung tembak event klik menggunakan eksekusi JavaScript level DOM
                # Ini akan kebal terhadap error 'zero size', 'hidden element', atau 'intercepted'
                driver.execute_script("arguments[0].click();", next_btn)
                
                page_number += 1
                
                # Jeda wajib agar AJAX DataTables selesai mengambil dan merender data baru
                time.sleep(2.5) 
                
        except Exception as e:
            has_next_page = False
            print(f"Iterasi dihentikan karena kendala navigasi: {e}")

    print(f"\nEkstraksi selesai! Berhasil mengumpulkan total {len(all_data)} entri.")
    
    with open("rekap_sirup.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=4)
        
    print("Seluruh data telah tersimpan ke dalam 'rekap_sirup.json'")
    driver.quit()

if __name__ == "__main__":
    scrape_sirup_final()