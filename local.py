pip install selenium
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# --- CẤU HÌNH ---
FILE_LINKS = 'links.txt'  # Tên file chứa link
XPATH_TARGET = '/html/body/div[1]/div/c-wiz/div[5]/c-wiz/c-wiz/div/div[3]/span/div/div/div[1]/div[2]/a/div'
DOWNLOAD_FOLDER = os.path.join(os.getcwd(), "downloads") # Tạo thư mục downloads ngay tại nơi chạy code

# Tạo thư mục download nếu chưa có
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

# Cấu hình Chrome
chrome_options = Options()
prefs = {
    "download.default_directory": DOWNLOAD_FOLDER,
    "download.prompt_for_download": False, # Tự động tải không hỏi nơi lưu
    "download.directory_upgrade": True,
    "safebrowsing.enabled": True
}
chrome_options.add_experimental_option("prefs", prefs)

# Khởi tạo trình duyệt
driver = webdriver.Chrome(options=chrome_options)
wait = WebDriverWait(driver, 20) # Thời gian chờ tối đa cho element là 20 giây

def wait_for_downloads(folder_path):
    """
    Hàm chờ cho đến khi không còn file .crdownload (file tạm của Chrome)
    trong thư mục download.
    """
    print("Đang đợi tải xuống hoàn tất...")
    time.sleep(2) # Đợi 1 chút để bắt đầu tải
    while True:
        files = os.listdir(folder_path)
        # Kiểm tra xem có file nào đang tải (đuôi .crdownload) không
        downloading = any(f.endswith('.crdownload') for f in files)
        if not downloading:
            # Nếu không có file đang tải, kiểm tra xem số lượng file có ổn định không (tránh trường hợp chưa kịp bắt đầu tải)
            time.sleep(1) 
            break
        time.sleep(1)
    print("Đã tải xong hoặc không có file nào đang tải.")

try:
    # Đọc file links.txt
    with open(FILE_LINKS, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]

    print(f"Tìm thấy {len(urls)} links. Bắt đầu xử lý...")

    for index, url in enumerate(urls):
        print(f"\n--- Đang xử lý link {index + 1}: {url} ---")
        
        try:
            # 1. Mở link
            driver.get(url)
            
            # 2. Click vào XPath được chỉ định
            # Chờ cho đến khi phần tử xuất hiện và có thể click được
            element = wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_TARGET)))
            element.click()
            print("Đã click vào phần tử theo XPath.")
            
            # Đợi một chút sau khi click để giao diện cập nhật (nếu cần)
            time.sleep(1)

            # 3. Nhấn Shift + D
            actions = ActionChains(driver)
            actions.key_down(Keys.SHIFT).send_keys('d').key_up(Keys.SHIFT).perform()
            print("Đã nhấn tổ hợp phím Shift + D.")

            # 4. Đợi download xong
            wait_for_downloads(DOWNLOAD_FOLDER)

        except Exception as e:
            print(f"Gặp lỗi tại link này: {e}")
            # Tùy chọn: Chụp màn hình lỗi
            # driver.save_screenshot(f'error_link_{index}.png')
            continue # Bỏ qua lỗi và chạy link tiếp theo

finally:
    print("\nHoàn thành tất cả các link. Đóng trình duyệt.")
    driver.quit()
