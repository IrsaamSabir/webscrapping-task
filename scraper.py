from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import random
import csv

def human_typing(element, text, delay_range=(0.1, 0.3)):
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(*delay_range))

chrome_options = Options()
chrome_options.add_experimental_option("detach", True)  
driver = webdriver.Chrome(options=chrome_options)
wait = WebDriverWait(driver, 30)

#login
driver.get("https://login.live.com/")

# Enter Email
email_box = wait.until(EC.presence_of_element_located((By.ID, "usernameEntry")))
human_typing(email_box, "mprediator350@gmail.com")  # replace with your test account
time.sleep(random.uniform(1, 2))
email_box.send_keys(Keys.RETURN)

# Handle "Send code" if present
try:
    send_code_btn = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, '//button[@data-testid="primaryButton" and text()="Send code"]')
        )
    )
    time.sleep(random.uniform(2, 4))
    send_code_btn.click()
    print("Send code clicked. Enter OTP manually in browser.")
except:
    print("No 'Send code' step this time.")

# handle stay signed in page
while True:
    try:
        stay_popup = WebDriverWait(driver, 2).until(
            EC.element_to_be_clickable(
                (By.XPATH, '//button[@data-testid="primaryButton" or @data-testid="secondaryButton"]')
            )
        )
        try:
            yes_btn = driver.find_element(By.XPATH, '//button[@data-testid="primaryButton" and text()="Yes"]')
            yes_btn.click()
            print("Clicked 'Yes' on Stay signed in popup.")
        except:
            try:
                no_btn = driver.find_element(By.XPATH, '//button[@data-testid="secondaryButton" and text()="No"]')
                no_btn.click()
                print("Clicked 'No' on Stay signed in popup.")
            except:
                print("Stay signed in popup appeared but buttons not found.")
        break
    except:
        try:
            # Check if profile icon appears to confirm login
            profile_icon = driver.find_element(By.XPATH, '//a[contains(@aria-label,"Account") or contains(@href,"profile")]')
            print("Login confirmed via profile icon.")
            break
        except:
            time.sleep(1)

# goes to bingchat after login
driver.get("https://www.bing.com/chat")
chat_box = wait.until(EC.presence_of_element_located((By.ID, "userInput")))
print("Bing Chat loaded successfully!")

# queries handling logic
dummy_queries = [
    "Hello Copilot, testing automation 1.",
    "Please give me a summary of Python.",
    "What is Selenium used for?",
    "Explain ETL in simple terms."
]

#Prepare CSV 
csv_file = "bing_chat_responses.csv"
with open(csv_file, mode="w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Query", "Response"])

#send queries and capture responses

    for query in dummy_queries:
        # Focus on chat box
        chat_box = wait.until(EC.presence_of_element_located((By.ID, "userInput")))
        human_typing(chat_box, query, delay_range=(0.15, 0.35))
        time.sleep(random.uniform(1, 2))
        chat_box.send_keys(Keys.RETURN)
        print(f"Query sent: {query}")

        # Wait for the last response to finish streaming
        response_text = ""
        try:
            last_response = WebDriverWait(driver, 60).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div[data-testid='conversation-response']"))
            )[-1]  # get last response element

            # Wait until response stops changing
            stable_count = 0
            prev_text = ""
            while stable_count < 2:
                current_text = last_response.text
                if current_text == prev_text:
                    stable_count += 1
                else:
                    stable_count = 0
                    prev_text = current_text
                time.sleep(1)
            response_text = last_response.text
        except:
            response_text = "[Response not found or took too long]"

        # Write query & response to CSV
        writer.writerow([query, response_text])
        print(f"Response captured: {response_text[:50]}...")

        # Randomized rate-limit before next query
        time.sleep(random.uniform(10, 20))

print("All queries sent and responses saved to CSV.")
