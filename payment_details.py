from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException, NoSuchElementException, \
    ElementClickInterceptedException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
import time
import os
import pyautogui

# ---------- CONFIG ----------
URL = "https://uponlytech.com/uponly_demo_portal/"
WAIT_SEC = 30
# FILE_PATH = r"C:\Users\Saurabh\OneDrive\Desktop\clix img\IMG_0202.jpg"


# ---------- DEBUGGING HELPERS ----------
def debug_page_elements(driver):
    """Print all buttons and upload-related elements for debugging"""
    print("\n" + "=" * 60)
    print("🔍 DEBUGGING: Page Elements")
    print("=" * 60)

    # Find all buttons
    buttons = driver.find_elements(By.TAG_NAME, "button")
    print(f"📋 Found {len(buttons)} button elements:")
    for i, btn in enumerate(buttons):
        try:
            text = btn.text.strip()
            classes = btn.get_attribute('class')
            onclick = btn.get_attribute('onclick')
            visible = btn.is_displayed()
            enabled = btn.is_enabled()
            print(f"   {i + 1}. Text: '{text}' | Visible: {visible} | Enabled: {enabled}")
            print(f"      Classes: {classes}")
            if onclick:
                print(f"      OnClick: {onclick}")
        except Exception as e:
            print(f"   {i + 1}. Error reading button: {e}")

    # Find all elements with "upload", "document", "file" in text or attributes
    upload_keywords = ["upload", "document", "file", "browse", "choose"]
    print(f"\n📁 Elements containing upload keywords:")

    for keyword in upload_keywords:
        # Text-based search
        elements = driver.find_elements(By.XPATH,
                                        f"//*[contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'{keyword}')]")
        for elem in elements:
            try:
                tag = elem.tag_name
                text = elem.text.strip()
                classes = elem.get_attribute('class')
                print(f"   🔸 {tag.upper()}: '{text}' (keyword: {keyword})")
                print(f"      Classes: {classes}")
            except:
                pass

        # Attribute-based search
        elements = driver.find_elements(By.XPATH,
                                        f"//*[contains(translate(@class,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'{keyword}')]")
        for elem in elements:
            try:
                tag = elem.tag_name
                text = elem.text.strip()
                classes = elem.get_attribute('class')
                if text:  # Only show if it has text
                    print(f"   🔹 {tag.upper()}: '{text}' (class contains: {keyword})")
            except:
                pass


def try_all_upload_selectors(driver, wait):
    """Try multiple selectors for upload document button"""

    selectors = [
        # Original selector
        (By.XPATH, "//button[normalize-space()='Auto-Fill with Document']"),

        # Alternative text-based selectors
        (By.XPATH, "//button[contains(text(),'Auto-Fill')]"),
        (By.XPATH, "//button[contains(text(),'Document')]"),
        (By.XPATH, "//button[contains(text(),'Upload')]"),
        (By.XPATH, "//*[contains(text(),'Auto-Fill with Document')]"),

        # Class-based selectors
        (By.CSS_SELECTOR, "button[class*='upload']"),
        (By.CSS_SELECTOR, "button[class*='document']"),
        (By.CSS_SELECTOR, "button[class*='auto-fill']"),

        # More flexible XPath
        (By.XPATH, "//button[contains(.,'Auto-Fill with Document')]"),
        (By.XPATH, "//button[span[contains(text(),'Auto-Fill')]]"),
        (By.XPATH, "//button[div[contains(text(),'Auto-Fill')]]"),

        # By ID or name if they exist
        (By.ID, "auto-fill-btn"),
        (By.ID, "upload-document-btn"),
        (By.NAME, "auto-fill"),

        # Generic upload buttons
        (By.XPATH, "//input[@type='file']"),
        (By.XPATH, "//button[@type='button' and contains(text(),'Upload')]"),
    ]

    print(f"\n🔄 Trying {len(selectors)} different selectors...")

    for i, (by, selector) in enumerate(selectors):
        try:
            print(f"   {i + 1}. Trying: {by} = '{selector}'")
            element = WebDriverWait(driver, 3).until(
                EC.presence_of_element_located((by, selector))
            )

            # Check element properties
            text = element.text.strip()
            tag = element.tag_name
            visible = element.is_displayed()
            enabled = element.is_enabled()
            classes = element.get_attribute('class')

            print(f"      ✅ FOUND! Tag: {tag}, Text: '{text}', Visible: {visible}, Enabled: {enabled}")
            print(f"      Classes: {classes}")

            if visible and enabled:
                print(f"      🎯 Attempting to click...")
                try:
                    # Scroll into view
                    driver.execute_script("arguments[0].scrollIntoView({behavior:'smooth', block:'center'});", element)
                    time.sleep(1)

                    # Try clicking
                    element.click()
                    print(f"      ✅ CLICKED successfully!")
                    return True

                except Exception as click_error:
                    print(f"      ❌ Click failed: {click_error}")

                    # Try JavaScript click
                    try:
                        driver.execute_script("arguments[0].click();", element)
                        print(f"      ✅ JS CLICK successful!")
                        return True
                    except Exception as js_error:
                        print(f"      ❌ JS Click failed: {js_error}")
            else:
                print(f"      ⚠️ Element not clickable (visible: {visible}, enabled: {enabled})")

        except TimeoutException:
            print(f"      ❌ Not found")
        except Exception as e:
            print(f"      ❌ Error: {e}")

    return False


def handle_file_upload(driver, file_path):
    """Enhanced file upload handling with multiple strategies"""
    print(f"\n🔄 Attempting file upload with multiple strategies...")

    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return False

    print(f"📁 File confirmed: {file_path}")

    # Strategy 1: Look for SVG upload icon specifically
    print("\n📤 Strategy 1: Looking for SVG upload icon...")
    try:
        # Find the specific lucide-upload SVG
        svg_upload = driver.find_element(By.XPATH, "//*[name()='svg' and contains(@class,'lucide-upload')]")
        if svg_upload.is_displayed():
            print("   🎯 Found SVG upload icon, trying to click it...")

            # Method 1: Click the SVG directly
            try:
                print("   🎯 Clicking SVG upload icon directly...")
                driver.execute_script("arguments[0].scrollIntoView({behavior:'smooth', block:'center'});", svg_upload)
                time.sleep(0.5)
                svg_upload.click()
                time.sleep(2)
                print("   ✅ SVG clicked, waiting for file dialog...")
                return handle_file_dialog_with_pyautogui(file_path)
            except Exception as e:
                print(f"   ❌ Direct SVG click failed: {e}")

            # Method 2: Click the parent label of SVG
            try:
                print("   🎯 Trying to click parent label of SVG...")
                parent_label = svg_upload.find_element(By.XPATH, "./ancestor::label[1]")
                driver.execute_script("arguments[0].scrollIntoView({behavior:'smooth', block:'center'});", parent_label)
                time.sleep(0.5)
                parent_label.click()
                time.sleep(2)
                print("   ✅ Parent label clicked, waiting for file dialog...")
                return handle_file_dialog_with_pyautogui(file_path)
            except Exception as e:
                print(f"   ❌ Parent label click failed: {e}")

            # Method 3: Use JavaScript to trigger click on parent
            try:
                print("   🎯 Using JavaScript to click parent label...")
                parent_label = svg_upload.find_element(By.XPATH, "./ancestor::label[1]")
                driver.execute_script("arguments[0].click();", parent_label)
                time.sleep(2)
                print("   ✅ JavaScript click on parent, waiting for file dialog...")
                return handle_file_dialog_with_pyautogui(file_path)
            except Exception as e:
                print(f"   ❌ JavaScript parent click failed: {e}")

    except Exception as e:
        print(f"   ❌ SVG strategy failed: {e}")

    # Strategy 2: Look for label with hidden file input (your specific case)
    print("\n📤 Strategy 2: Looking for label with hidden file input...")
    try:
        # Find the label that contains "Upload Document" and has hidden file input
        upload_label = driver.find_element(By.XPATH, "//label[contains(text(),'Upload Document')]")
        if upload_label.is_displayed():
            print("   🎯 Found 'Upload Document' label, looking for hidden file input...")

            # Find the hidden file input inside the label
            hidden_input = upload_label.find_element(By.CSS_SELECTOR, "input[type='file']")
            print(f"   📁 Found hidden file input with accept: {hidden_input.get_attribute('accept')}")

            # Method 1: Try to send keys directly to hidden input
            try:
                print("   🎯 Trying direct send_keys to hidden input...")
                hidden_input.send_keys(file_path)
                print("   ✅ Successfully sent file to hidden input!")
                time.sleep(2)
                return True
            except Exception as e:
                print(f"   ❌ Direct send_keys failed: {e}")

            # Method 2: Make input visible then send keys
            try:
                print("   🎯 Making input visible and trying send_keys...")
                driver.execute_script("""
                    arguments[0].style.display = 'block';
                    arguments[0].style.visibility = 'visible';
                    arguments[0].style.opacity = '1';
                    arguments[0].style.position = 'static';
                    arguments[0].style.width = '200px';
                    arguments[0].style.height = '30px';
                """, hidden_input)
                hidden_input.send_keys(file_path)
                print("   ✅ Successfully sent file to visible input!")
                time.sleep(2)
                return True
            except Exception as e:
                print(f"   ❌ Visible input method failed: {e}")

            # Method 3: Click label to trigger input
            try:
                print("   🎯 Clicking label to trigger file input...")
                driver.execute_script("arguments[0].scrollIntoView({behavior:'smooth', block:'center'});", upload_label)
                time.sleep(0.5)

                # Try multiple click methods
                try:
                    upload_label.click()
                except:
                    driver.execute_script("arguments[0].click();", upload_label)

                time.sleep(2)

                # Use PyAutoGUI to handle the file dialog
                print("   🤖 Using PyAutoGUI to handle file dialog...")
                return handle_file_dialog_with_pyautogui(file_path)

            except Exception as e:
                print(f"   ❌ Label click failed: {e}")

    except Exception as e:
        print(f"   ❌ Label strategy failed: {e}")

    # Strategy 3: Force trigger file input using JavaScript
    print("\n📤 Strategy 3: Force trigger file input using JavaScript...")
    try:
        # Find any file input and force trigger it
        file_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
        for i, file_input in enumerate(file_inputs):
            try:
                print(f"   🎯 Force triggering file input {i + 1} with JavaScript...")
                # Create and dispatch click event
                driver.execute_script("""
                    var input = arguments[0];
                    var event = new MouseEvent('click', {
                        view: window,
                        bubbles: true,
                        cancelable: true
                    });
                    input.dispatchEvent(event);
                """, file_input)
                time.sleep(2)
                print(f"   ✅ JavaScript event dispatched to input {i + 1}")
                return handle_file_dialog_with_pyautogui(file_path)
            except Exception as e:
                print(f"   ❌ JavaScript trigger for input {i + 1} failed: {e}")

    except Exception as e:
        print(f"   ❌ JavaScript trigger strategy failed: {e}")

    # Strategy 4: Direct file input search
    print("\n📤 Strategy 4: Looking for all file input elements...")
    file_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
    print(f"Found {len(file_inputs)} file input(s)")

    for i, file_input in enumerate(file_inputs):
        try:
            accept_attr = file_input.get_attribute('accept')
            classes = file_input.get_attribute('class')
            print(f"   📁 File input {i + 1}: accept='{accept_attr}', classes='{classes}'")

            # Try direct send_keys first
            try:
                print(f"   🎯 Trying direct send_keys to file input {i + 1}...")
                file_input.send_keys(file_path)
                print(f"   ✅ Successfully sent file to input {i + 1}")
                time.sleep(2)
                return True
            except Exception as e:
                print(f"   ❌ Direct send_keys to input {i + 1} failed: {e}")

            # Try making it visible
            try:
                print(f"   🎯 Making file input {i + 1} visible and trying send_keys...")
                driver.execute_script("""
                    arguments[0].style.display = 'block';
                    arguments[0].style.visibility = 'visible';
                    arguments[0].style.opacity = '1';
                    arguments[0].style.position = 'static';
                    arguments[0].style.width = 'auto';
                    arguments[0].style.height = 'auto';
                """, file_input)
                file_input.send_keys(file_path)
                print(f"   ✅ Successfully sent file to visible input {i + 1}")
                time.sleep(2)
                return True
            except Exception as e:
                print(f"   ❌ Visible input {i + 1} failed: {e}")

        except Exception as e:
            print(f"   ❌ File input {i + 1} processing failed: {e}")

    # Strategy 5: Click upload areas/buttons
    print("\n📤 Strategy 5: Looking for clickable upload areas...")
    upload_selectors = [
        "//label[contains(text(),'Upload Document')]",
        "//label[contains(text(),'Upload')]",
        "//*[name()='svg' and contains(@class,'lucide-upload')]/..",
        "//div[contains(@class,'upload')]",
        "//div[contains(text(),'upload')]",
        "//div[contains(text(),'drag')]",
        "//div[contains(text(),'drop')]",
        "//div[contains(text(),'browse')]",
        "//*[contains(@class,'dropzone')]",
        "//button[contains(text(),'Browse')]",
        "//button[contains(text(),'Choose')]",
    ]

    for selector in upload_selectors:
        try:
            elements = driver.find_elements(By.XPATH, selector)
            for i, element in enumerate(elements):
                if element.is_displayed():
                    print(f"   🎯 Clicking upload area: {selector} (element {i + 1})")
                    try:
                        driver.execute_script("arguments[0].scrollIntoView({behavior:'smooth', block:'center'});",
                                              element)
                        time.sleep(0.5)
                        element.click()
                        print(f"   ✅ Clicked upload area")

                        # Wait a moment for file dialog
                        time.sleep(2)

                        # Use PyAutoGUI to handle file dialog
                        return handle_file_dialog_with_pyautogui(file_path)

                    except Exception as e:
                        print(f"   ❌ Click failed: {e}")
                        continue
        except Exception as e:
            print(f"   ⚠️ Selector failed: {selector} - {e}")

    print("❌ All upload strategies failed")
    return False


def handle_file_dialog_with_pyautogui(file_path):
    """Handle Windows file dialog using PyAutoGUI"""
    try:
        print("   🤖 Using PyAutoGUI to handle file dialog...")

        # Wait for dialog to appear
        time.sleep(2)

        # Type the file path
        pyautogui.write(file_path, interval=0.05)
        time.sleep(1)

        # Press Enter to confirm
        pyautogui.press('enter')
        time.sleep(2)

        print("   ✅ File dialog handled with PyAutoGUI")
        return True

    except Exception as e:
        print(f"   ❌ PyAutoGUI file dialog handling failed: {e}")
        return False


def wait_for_upload_completion(driver, timeout=30):
    """Wait for upload to complete by checking for progress indicators or success messages"""
    print("⏳ Waiting for upload completion...")

    end_time = time.time() + timeout
    while time.time() < end_time:
        try:
            # Look for progress indicators
            progress = driver.find_elements(By.XPATH, "//*[contains(@class,'progress') or contains(text(),'%')]")
            if progress:
                print("   📊 Upload in progress...")

            # Look for success indicators
            success_indicators = driver.find_elements(By.XPATH,
                                                      "//*[contains(text(),'success') or contains(text(),'complete') or contains(text(),'uploaded')]")
            if success_indicators:
                print("   ✅ Upload appears to be complete!")
                return True

            # Look for error indicators
            error_indicators = driver.find_elements(By.XPATH,
                                                    "//*[contains(text(),'error') or contains(text(),'failed') or contains(@class,'error')]")
            if error_indicators:
                print("   ❌ Upload error detected!")
                return False

            time.sleep(1)

        except Exception as e:
            print(f"   ⚠️ Error checking upload status: {e}")
            time.sleep(1)

    print("   ⏰ Upload timeout reached")
    return False


# ---------- HELPERS ----------
def wait_for_navigation(driver, old_url, old_handles, timeout=WAIT_SEC):
    """Wait until URL changes OR a new tab opens. Switch to new tab if one appears."""
    end = time.time() + timeout
    while time.time() < end:
        try:
            # New tab?
            handles = driver.window_handles
            if len(handles) > len(old_handles):
                new_handle = list(set(handles) - set(old_handles))[0]
                driver.switch_to.window(new_handle)
                return True
            # URL change?
            if driver.current_url != old_url:
                return True
        except StaleElementReferenceException:
            return True
        time.sleep(0.2)
    return False


def find_insurance_element(driver, wait):
    """Try several reliable locators, including inside iframes."""
    locators = [
        (By.XPATH, "//a[@href='/insurance-types' and normalize-space(text())='Insurance']"),
        (By.XPATH, "//a[@href='/insurance-types']"),
        (By.LINK_TEXT, "Insurance"),
        (By.PARTIAL_LINK_TEXT, "Insur")
    ]

    # Try in main DOM first
    for by, sel in locators:
        try:
            return wait.until(EC.presence_of_element_located((by, sel)))
        except TimeoutException:
            pass

    # If not found, search inside iframes
    iframes = driver.find_elements(By.TAG_NAME, "iframe")
    for idx, frame in enumerate(iframes):
        try:
            driver.switch_to.frame(frame)
            for by, sel in locators:
                try:
                    el = WebDriverWait(driver, 3).until(EC.presence_of_element_located((by, sel)))
                    return el
                except TimeoutException:
                    continue
        finally:
            driver.switch_to.default_content()

    raise NoSuchElementException("Insurance link not found in DOM or iframes")


def scroll_into_view_and_js_click(driver, el):
    """Scroll element into view and click it"""
    driver.execute_script("window.scrollTo(0, 0);")
    driver.execute_script("arguments[0].scrollIntoView({behavior:'instant', block:'center'});", el)
    time.sleep(0.5)
    try:
        ActionChains(driver).move_to_element(el).pause(0.1).click().perform()
    except Exception:
        driver.execute_script("arguments[0].click();", el)


def wait_page_ready(driver, timeout=WAIT_SEC):
    """Wait for page to be completely loaded"""
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )


# ---------- MAIN SCRIPT ----------
# Setup Chrome driver
driver = webdriver.Chrome()
driver.get(URL)
driver.maximize_window()
wait = WebDriverWait(driver, WAIT_SEC)

try:
    # STEP 1: Click 'UPONLY Insurance'
    print("🔍 Looking for 'UPONLY Insurance' card...")
    card = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//h3[text()='UPONLY Insurance']/ancestor::div[contains(@class,'cursor-pointer')]")
    ))
    driver.execute_script("arguments[0].scrollIntoView({behavior:'instant', block:'center'});", card)
    time.sleep(0.5)
    card.click()
    print("✅ Clicked on 'UPONLY Insurance' card")

    # STEP 2: Click 'Select'
    print("🔍 Looking for 'Select' button...")
    select_button = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//button[.//span[text()='Select']]")
    ))
    old_url = driver.current_url
    old_handles = driver.window_handles
    driver.execute_script("arguments[0].scrollIntoView({behavior:'instant', block:'center'});", select_button)
    time.sleep(0.5)
    select_button.click()
    print("✅ Clicked on 'Select'")

    # STEP 3: Wait for navigation
    if wait_for_navigation(driver, old_url, old_handles, timeout=WAIT_SEC):
        print(f"✅ Navigation detected -> Now at: {driver.current_url}")
    else:
        print("⚠️ No URL/tab change detected. Continuing on current page.")
    wait_page_ready(driver)
    time.sleep(2)

    # STEP 4: Click 'Insurance'
    print("🔍 Looking for 'Insurance' link...")
    driver.execute_script("window.scrollTo(0, 0);")
    insurance_link = find_insurance_element(driver, wait)
    scroll_into_view_and_js_click(driver, insurance_link)
    print("✅ Clicked on 'Insurance' link")

    # Verify navigation to insurance-types page
    try:
        WebDriverWait(driver, 10).until(lambda d: "/insurance-types" in d.current_url)
        print(f"✅ Successfully navigated to: {driver.current_url}")
    except TimeoutException:
        print(f"ℹ️ Current URL: {driver.current_url}")

    # STEP 5: Click 'Motor Insurance'
    print("🔍 Looking for 'Motor Insurance' button...")
    motor_btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//button[.//h3[text()='Motor Insurance']]")
    ))
    driver.execute_script("arguments[0].scrollIntoView({behavior:'smooth', block:'center'});", motor_btn)
    time.sleep(0.5)
    motor_btn.click()
    print("✅ Clicked on 'Motor Insurance' button")

    # Wait for motor insurance page to load
    time.sleep(3)

    # STEP 6: DEBUG - Analyze the page before looking for upload button
    print("🔍 Current URL after Motor Insurance click:", driver.current_url)
    debug_page_elements(driver)

    # Wait for the input box to be present
    name_input = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Enter your full name']"))
    )

    # Clear existing text (Rahul Sharma) and enter new name
    name_input.clear()
    name_input.send_keys("Saurabh")

    print("✅ Name changed to 'Saurabh'")

    # Locate the date input field
    dob_input = driver.find_element(By.XPATH, "//input[@type='date']")

    # Clear any existing value properly
    dob_input.send_keys(Keys.CONTROL, "a")  # Select all
    dob_input.send_keys(Keys.BACKSPACE)  # Delete

    # Enter new DOB (must be in YYYY-MM-DD format for HTML5 date inputs)
    dob_input.send_keys("09-02-1997")

    # Press TAB to shift focus (so the change is committed)
    dob_input.send_keys(Keys.TAB)

    print("✅ Date of Birth set to 09-02-1997 and locked in place!")

    # Variable for email (you can change this anytime or fetch from CSV/Excel)
    new_email = "dokhalesaurabh7370@gmail.com"

    # Wait until the email input is clickable
    email_input = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//input[@type='email']"))
    )

    # Clear the prefilled email
    email_input.clear()

    # Enter the new email from variable
    email_input.send_keys(new_email)

    print(f"✅ Email updated successfully → {new_email}")

    # Locate the phone number input field
    phone_input = driver.find_element(By.XPATH, "//input[@type='tel']")

    # Clear the existing value
    phone_input.send_keys(Keys.CONTROL, "a")  # Select all text
    phone_input.send_keys(Keys.BACKSPACE)  # Delete it

    # Enter the new number
    phone_input.send_keys("9284631945")

    print("✅ Phone number updated successfully!")

    # Locate the document number input field
    doc_input = driver.find_element(By.XPATH, "//input[@placeholder='Enter document number']")

    # Clear the prefilled value
    doc_input.send_keys(Keys.CONTROL, "a")  # Select all text
    doc_input.send_keys(Keys.BACKSPACE)  # Delete it

    # Enter the new document number
    doc_input.send_keys("9866 7900 7000")

    # Locate the address input field
    address_input = driver.find_element(By.XPATH, "//input[@placeholder='Enter your full address']")

    # Clear the prefilled value
    address_input.send_keys(Keys.CONTROL, "a")  # Select all text
    address_input.send_keys(Keys.BACKSPACE)  # Delete it

    # Enter the new address
    address_input.send_keys("Geetanjali society MIDC Colony, Near PRIA SCHOOL, Mohopada Rasayani")

    print("✅ Address updated successfully!")

    # Locate the pincode input field
    pincode_input = driver.find_element(By.XPATH, "//input[@placeholder='Enter 6-digit pincode']")

    # Clear the existing value
    pincode_input.send_keys(Keys.CONTROL, "a")  # Select all text
    pincode_input.send_keys(Keys.BACKSPACE)  # Delete it

    # Enter new pincode
    pincode_input.send_keys("410222")

    print("✅ Pincode updated successfully!")

    # --- Scroll down 10% of the page ---
    driver.execute_script("window.scrollBy(0, document.body.scrollHeight * 0.1);")
    time.sleep(1)

    # --- Move out of the field (press TAB) ---
    pincode_input.send_keys(Keys.TAB)

    print("⬇️ Scrolled 10% down and moved out of pincode field.")

    # --- Move out of the field (press TAB once to shift focus) ---
    pincode_input.send_keys(Keys.TAB)

    # --- Press TAB 3 more times ---
    body = driver.find_element(By.TAG_NAME, "body")
    for _ in range(3):
        body.send_keys(Keys.TAB)
        time.sleep(0.5)  # small delay so it behaves like a user

    print("⬇️ Scrolled 10% down, moved out of pincode, and pressed TAB 3 times.")

    # ✅ Wait until the "Next" button is clickable
    next_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Next')]"))
    )

    # ✅ Click the button
    next_button.click()
    print("👉 Successfully clicked on the Next button!")

    # Wait until the vehicle number input is present and visible
    vehicle_input = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.XPATH, "//input[@placeholder='e.g. MH02AB1234']"))
    )

    # Click to focus
    vehicle_input.click()
    time.sleep(0.3)  # short pause after clicking

    # Clear any existing text
    vehicle_input.send_keys(Keys.CONTROL, "a")
    vehicle_input.send_keys(Keys.BACKSPACE)
    time.sleep(0.2)

    # Enter vehicle number slowly
    vehicle_number = "MH46AU7370"
    for char in vehicle_number:
        vehicle_input.send_keys(char)
        time.sleep(0.2)  # mimic typing speed

    print("✅ Vehicle number MH46AU7370 entered successfully!")

    # Wait until the input is visible after clicking Next
    vehicle_input = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.XPATH, "//input[@placeholder='e.g. MHXXXXXXXX123456']"))
    )

    # Click to focus
    vehicle_input.click()
    time.sleep(0.3)

    # Clear any existing value
    vehicle_input.send_keys(Keys.CONTROL, "a")
    vehicle_input.send_keys(Keys.BACKSPACE)
    time.sleep(0.2)

    # Enter the vehicle number slowly
    vehicle_number = "2H2XA59BWDY987665"
    for char in vehicle_number:
        vehicle_input.send_keys(char)
        time.sleep(0.15)  # slow typing to avoid race conditions

    print("✅ Vehicle number 2H2XA59BWDY987665 entered successfully!")

    # --- Press TAB 3 times ---
    body = driver.find_element(By.TAG_NAME, "body")
    for _ in range(3):
        body.send_keys(Keys.TAB)
        time.sleep(0.3)  # small delay to mimic human action

    print("⬆️ Pressed TAB 3 times")

    # --- Now select Make from dropdown ---
    make_dropdown = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//select[contains(@class,'w-full') and contains(@class,'text-sm')]"))
    )

    # Wait for dropdown
    make_dropdown = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//select[contains(@class,'w-full') and contains(@class,'text-sm')]"))
    )

    # Create Select object
    select_make = Select(make_dropdown)
    select_make.select_by_visible_text("Maruti Suzuki")

    # Fire change event via JavaScript to ensure value sticks
    driver.execute_script("arguments[0].dispatchEvent(new Event('change'))", make_dropdown)

    # # Move focus away to close dropdown
    # make_dropdown.send_keys(Keys.TAB)  # Or ESC

    print("✅ 'Maruti Suzuki' selected and value retained")

    # Wait until the Model dropdown is present
    model_dropdown = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH,
                                        "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div[1]/div[1]/div[2]/div/select"))
    )

    # Use JavaScript to click it (bypasses overlays)
    driver.execute_script("arguments[0].click();", model_dropdown)

    # Create Select object
    select_model = Select(model_dropdown)

    # Select 'Ertiga'
    select_model.select_by_visible_text("Ertiga")

    # Fire change event so page registers the selection
    driver.execute_script("arguments[0].dispatchEvent(new Event('change'))", model_dropdown)

    print("✅ 'Ertiga' selected successfully via JS click")

    # Wait until the input field is visible
    year_input = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.XPATH, "//input[@type='number' and @placeholder='YYYY']"))
    )

    # Clear any existing value (optional)
    year_input.clear()

    # Enter 2011
    year_input.send_keys("2011")

    print("✅ Year 2011 entered successfully")

    # Wait until the engine number input field is visible
    engine_input = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.XPATH, "//input[@placeholder='Enter engine number']"))
    )

    # Clear any existing value
    engine_input.clear()

    # Enter the engine number
    engine_input.send_keys("1HGCM12345A654321")

    # Optionally, press TAB to move out of the field
    engine_input.send_keys(Keys.TAB)

    print("✅ Engine number '1HGCM12345A654321' entered successfully")

    # Wait until the fuel type dropdown is visible
    fuel_dropdown = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.XPATH,
                                          "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div[1]/div[1]/div[5]/div/select"))
    )

    # Create a Select object
    select_fuel = Select(fuel_dropdown)

    # Select "Petrol" by visible text
    select_fuel.select_by_visible_text("Petrol")

    print("✅ 'Petrol' selected successfully in fuel type dropdown")

    # Locate the dropdown using XPath
    dropdown = driver.find_element(By.XPATH,
                                   "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div[1]/div[1]/div[6]/div/select")

    # Wrap it in Select class
    select = Select(dropdown)

    # Select by visible text
    select.select_by_visible_text("Sedan")

    # Locate the date input field
    date_input = driver.find_element(By.XPATH, "//input[@type='date']")

    # Send the date in YYYY-MM-DD format
    date_input.send_keys("11-08-2011")

    # Locate the input field using XPath
    date_input = driver.find_element(By.XPATH,
                                     "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div[1]/div[2]/div[2]/input")

    # Enter the date in YYYY-MM-DD format
    date_input.send_keys("11-06-2027")

    # Locate any element that currently has focus or you want to start from
    element = driver.find_element(By.XPATH, "//input[@type='text']")  # Replace with your element

    # Press TAB once to move focus to the next element
    element.send_keys(Keys.TAB)

    # Locate the dropdown using XPath
    dropdown = driver.find_element(By.XPATH,
                                   "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div[1]/div[3]/div[1]/div/select")

    # Wrap it in Select class
    select = Select(dropdown)

    # Select by visible text
    select.select_by_visible_text("2")

    # Locate the dropdown using XPath
    dropdown = driver.find_element(By.XPATH,
                                   "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div[1]/div[3]/div[2]/div/select")

    # Wrap it in Select class
    select = Select(dropdown)

    # Select by visible text
    select.select_by_visible_text("30%")

    # Scroll 2% down the page
    driver.execute_script("window.scrollBy(0, window.innerHeight * 1.2);")

    button = driver.find_element(By.XPATH, "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[2]/button[2]")
    driver.execute_script("arguments[0].click();", button)

    # Wait for the <p> to be visible
    wait = WebDriverWait(driver, 10)
    p_elem = wait.until(
        EC.presence_of_element_located((By.XPATH,
                                        "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div/div[3]/div/div[1]/div[2]/p"))
    )

    # First, try normal page scroll
    driver.execute_script("window.scrollBy(0, 200);")

    # If that doesn't work, target the main scrollable container
    scrollable_div = driver.find_element(By.XPATH, "/html/body/div/div/div[2]/main")
    driver.execute_script("arguments[0].scrollTop = arguments[0].scrollTop + 200;", scrollable_div)

    try:
        # Try normal click
        p_elem.click()
    except:
        # Fallback: JavaScript click
        driver.execute_script("arguments[0].click();", p_elem)

    xpath_p = "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div/div[4]/div/div[1]/div[2]/p"

    wait = WebDriverWait(driver, 10)

    # Wait for the <p> to be present
    p_elem = wait.until(EC.presence_of_element_located((By.XPATH, xpath_p)))

    # Scroll it into the center of viewport
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", p_elem)

    try:
        # Try normal Selenium click
        wait.until(EC.element_to_be_clickable((By.XPATH, xpath_p))).click()
    except:
        # If that fails, try clicking via JavaScript
        driver.execute_script("arguments[0].click();", p_elem)

    # XPath of the <p> you want to click
    xpath_p = "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div/div[5]/div/div[1]/div[2]/p"

    wait = WebDriverWait(driver, 10)

    # Wait until the element exists
    p_elem = wait.until(EC.presence_of_element_located((By.XPATH, xpath_p)))

    # Scroll so the element comes in the CENTER of your screen
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", p_elem)

    # Try normal click
    try:
        wait.until(EC.element_to_be_clickable((By.XPATH, xpath_p))).click()
    except:
        # Fallback: force click with JavaScript
        driver.execute_script("arguments[0].click();", p_elem)

    xpath_p = "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div/div[5]/div/div[1]/div[2]/p"

    wait = WebDriverWait(driver, 10)

    # Wait until the <p> exists
    p_elem = wait.until(EC.presence_of_element_located((By.XPATH, xpath_p)))

    # Scroll it into the center of the screen
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", p_elem)

    xpath_p = "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div/div[6]/div/div[1]/div[2]/p"

    wait = WebDriverWait(driver, 10)

    # Wait until the <p> exists
    p_elem = wait.until(EC.presence_of_element_located((By.XPATH, xpath_p)))

    # Scroll it into the center of the screen
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", p_elem)

    xpath_p = "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div/div[6]/div/div[1]/div[2]/p"

    wait = WebDriverWait(driver, 10)

    # Wait for element to be present
    p_elem = wait.until(EC.presence_of_element_located((By.XPATH, xpath_p)))

    # Scroll into view (center of screen)
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", p_elem)

    # Try to click
    try:
        wait.until(EC.element_to_be_clickable((By.XPATH, xpath_p))).click()
        print("✅ Clicked with Selenium")
    except:
        driver.execute_script("arguments[0].click();", p_elem)
        print("⚡ Clicked using JavaScript fallback")

    xpath_h5 = "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[1]/div/div[3]/div/div[7]/div/div[1]/div[2]/h5"

    wait = WebDriverWait(driver, 10)

    # Wait until the element is present
    h5_elem = wait.until(EC.presence_of_element_located((By.XPATH, xpath_h5)))

    # Scroll it into view (center of screen)
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", h5_elem)

    # Try normal click first, then JS click if needed
    try:
        wait.until(EC.element_to_be_clickable((By.XPATH, xpath_h5))).click()
        print("✅ Clicked with Selenium")
    except:
        driver.execute_script("arguments[0].click();", h5_elem)
        print("⚡ Clicked using JavaScript fallback")

    # Scroll to 90% of the page height
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.6);")

    xpath_btn = "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/div/div[2]/button[2]"

    wait = WebDriverWait(driver, 10)

    # Wait until the button is clickable
    btn = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_btn)))

    # Scroll into view (center of screen)
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)

    # Try normal click first, fallback to JS click
    try:
        btn.click()
        print("✅ Clicked with Selenium")
    except:
        driver.execute_script("arguments[0].click();", btn)
        print("⚡ Clicked using JavaScript fallback")

    xpath_btn = "/html/body/div/div/div[2]/main/div/div/div[2]/div[2]/div/div/div[2]/div[2]/button[1]"

    wait = WebDriverWait(driver, 10)

    # Wait until button is clickable
    btn = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_btn)))

    # Scroll into view (center of screen)
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)

    # Try normal click first, fallback to JS click
    try:
        btn.click()
        print("✅ Clicked with Selenium")
    except:
        driver.execute_script("arguments[0].click();", btn)
        print("⚡ Clicked using JavaScript fallback")

    xpath_span = "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/form/div[1]/div[2]/div/span"

    wait = WebDriverWait(driver, 10)

    # Wait until the element is visible and clickable
    span_elem = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_span)))

    # Scroll into view (center)
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", span_elem)

    # Try normal click, else JS click
    try:
        span_elem.click()
        print("✅ Clicked with Selenium")
    except:
        driver.execute_script("arguments[0].click();", span_elem)
        print("⚡ Clicked using JavaScript fallback")
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC

    xpath_div = "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/form/div[3]/label/div"

    wait = WebDriverWait(driver, 10)

    # Wait until the element is clickable
    div_elem = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_div)))

    # Scroll into view (center of screen)
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", div_elem)

    # Click (normal first, JS fallback if needed)
    try:
        div_elem.click()
        print("✅ Clicked successfully")
    except:
        driver.execute_script("arguments[0].click();", div_elem)
        print("⚡ Clicked using JavaScript fallback")

    # Scroll to 80% of the page
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.4);")

    xpath_btn = "/html/body/div/div/div[2]/main/div/div/div[2]/div[1]/form/button"

    wait = WebDriverWait(driver, 10)

    # Wait until the button is clickable
    btn_elem = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_btn)))

    # Scroll into view (center screen)
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn_elem)

    # Try normal click, fallback to JS click if needed
    try:
        btn_elem.click()
        print("✅ Button clicked successfully")
    except:
        driver.execute_script("arguments[0].click();", btn_elem)
        print("⚡ Clicked button using JavaScript fallback")

    xpath_btn = "/html/body/div/div/div[2]/main/div/div[2]/div[3]/div/div[3]/button[1]"

    wait = WebDriverWait(driver, 10)

    # Wait until button is clickable
    btn_elem = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_btn)))

    # Scroll into view (center screen)
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn_elem)

    # Try clicking
    try:
        btn_elem.click()
        print("✅ Button clicked successfully")
    except:
        driver.execute_script("arguments[0].click();", btn_elem)
        print("⚡ Clicked button using JavaScript fallback")

    XPATH = "/html/body/div/div/div[2]/main/div/div[2]/div[6]/a[1]"
    wait = WebDriverWait(driver, 20)

    for attempt in range(2):  # retry once if DOM refreshes
        try:
            el = wait.until(EC.presence_of_element_located((By.XPATH, XPATH)))
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
            el = wait.until(EC.element_to_be_clickable((By.XPATH, XPATH)))
            try:
                el.click()
            except (ElementClickInterceptedException, TimeoutException):
                # fallback: JS click if something overlays the element
                driver.execute_script("arguments[0].click();", el)
            print("✅ Clicked target link.")
            break
        except StaleElementReferenceException:
            if attempt == 1:
                raise
            # loop will retry once
    # Scroll to the very top of the page
    driver.execute_script("window.scrollTo(0, 0);")

finally:
    # Keep browser open for inspection
    print("\n" + "=" * 60)
    print("✅ Script execution completed!")
    print("🔍 Browser will remain open for inspection.")
    print("💡 Check the console output above for debugging information.")
    print("=" * 60)
    input("Press Enter to close the browser...")
    driver.quit()