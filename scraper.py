from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import random
import csv

# ---------- Human typing helper ----------
def human_typing(element, text, delay_range=(0.1, 0.3)):
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(*delay_range))

# ---------- Chrome setup ----------
chrome_options = Options()
chrome_options.add_experimental_option("detach", True)  # Keep browser open
driver = webdriver.Chrome(options=chrome_options)
wait = WebDriverWait(driver, 30)

# ------------------ STEP 1: Login to Microsoft ------------------
driver.get("https://login.live.com/")

# Enter email
email_box = wait.until(EC.presence_of_element_located((By.ID, "i0116")))
human_typing(email_box, "rajairsam75@gmail.com")  # replace with your test account
email_box.send_keys(Keys.RETURN)
time.sleep(random.uniform(2, 4))

# Enter password
password_box = wait.until(EC.presence_of_element_located((By.ID, "i0118")))
human_typing(password_box, "YourPasswordHere")  # replace with your test account password
password_box.send_keys(Keys.RETURN)
time.sleep(random.uniform(2, 4))

# Handle "Stay signed in?" popup
try:
    stay_popup = wait.until(EC.element_to_be_clickable((By.ID, "idBtn_Back")))
    stay_popup.click()
    print("Clicked 'No' on Stay signed in popup.")
except:
    print("No Stay signed in popup appeared.")

# Give user time for 2FA manually if required
print("If 2FA/OTP appears, enter it manually in the browser. Waiting 15 seconds...")
time.sleep(15)

# ------------------ STEP 2: Navigate to Bing Chat ------------------
driver.get("https://www.bing.com/chat")
chat_box = wait.until(EC.presence_of_element_located((By.ID, "userInput")))
print("Bing Chat loaded successfully!")

# ------------------ STEP 3: Prepare queries ------------------
dummy_queries = [
    "Hello Copilot, testing automation 1.",
    "Please give me a summary of Python.",
    "What is Selenium used for?",
    "Explain ETL in simple terms.",
    "List the top 5 programming languages in 2025.",
    "Give a short summary of AI chatbots.",
    "Explain the difference between list and dictionary in Python.",
    "What are some best practices for web scraping?",
    "How can I automate data collection with Python?",
    "Explain rate limiting and why it's important in web scraping."
]

# ------------------ STEP 4: Prepare CSV ------------------
csv_file = "bing_chat_responses.csv"
with open(csv_file, mode="w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Query", "Response"])

    # ------------------ STEP 5: Send queries and capture responses ------------------
    for query in dummy_queries:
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
            )[-1]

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

        writer.writerow([query, response_text])
        print(f"Response captured: {response_text[:50]}...")

        # Randomized rate-limit before next query
        time.sleep(random.uniform(10, 20))

print("All queries sent and responses saved to CSV.")
