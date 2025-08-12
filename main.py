from selenium import webdriver
from selenium.webdriver.common.by import By
import slugify
import string
import time
import secrets
import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Credentials(BaseSettings):
    base_url: str
    username_web: str
    password: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding='utf-8'
    )

settings = Credentials()

BASE_URL = settings.base_url
USER_NAME = settings.username_web
PASSWORD = settings.password

def generate_password():
    alphabet = string.ascii_letters + string.digits + string.punctuation
    password = ''.join(secrets.choice(alphabet) for i in range(12))
    return password

def generate_slug(fullname: str):
    parts = fullname.split(" ")
    username = parts[0] + parts[1][0] + parts[2][0]
    return slugify.slugify(username)

def get_default_chrome_options():
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--ignore-certificate-errors")
    options.add_argument("--headless=new") 
    options.add_experimental_option("prefs",{
        "safebrowsing.enabled": True,
        "download.default_directory": os.getcwd()+r'\vpn_profiles',
    })
    return options

def auth():
    options = get_default_chrome_options()
    options.page_load_strategy = 'normal'
    driver = webdriver.Chrome(options=options)
    driver.get(f"{BASE_URL}")
    user = driver.find_element(By.ID,"usernamefld")
    password = driver.find_element(By.ID,"passwordfld")
    enter = driver.find_element(By.CLASS_NAME, "btn-success")
    user.send_keys(USER_NAME)
    password.send_keys(PASSWORD)
    enter.click()
    return driver

def automation(fullname: str):
    user_pass = generate_password()
    user_name = generate_slug(fullname)
    driver = auth()
    time.sleep(5)
    driver.get(f"{BASE_URL}system_usermanager.php?act=new")
    driver.find_element(By.ID,"usernamefld").send_keys(user_name)
    driver.find_element(By.ID,"passwordfld1").send_keys(user_pass)
    driver.find_element(By.ID,"passwordfld2").send_keys(user_pass)
    driver.find_element(By.ID,"descr").send_keys(fullname)
    driver.find_element(By.ID,"showcert").click()
    driver.find_element(By.ID,"name").send_keys(fullname)
    driver.find_element(By.ID,"save").click()
    time.sleep(3)
    download_configuration(user_name,driver)
    print(f"""
        Login: {user_name}
        Pass: {user_pass}
        """)

def download_configuration(username: str,driver):
    driver.get(f"{BASE_URL}"+"vpn_openvpn_export.php")
    time.sleep(5)
    row = driver.find_element(By.XPATH, f"//tr[td[@class='listlr' and text()='{username}']]")
    link = row.find_element(By.XPATH, ".//a[contains(@href, 'download_begin')]")
    href = link.get_attribute('href')  
    import re
    match = re.search(r'download_begin\(".*?",\s*(\d+),\s*-1\)', href)
    user_id = int(match.group(1))
    if user_id:
        script = f'download_begin("inst-Win10", {user_id}, -1);'
        driver.execute_script(script)
        time.sleep(10)
    else:
        print("User ID not found")


def main():
    automation(input("Full name: "))

if __name__ == "__main__":
    main()
