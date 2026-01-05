"""
Final Form Filler - Clean implementation based on exact field mapping.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import time
import os

from config import get_student_info, PDF_TEMPLATE_PATH
from date_calculator import calculate_outing_dates
from pdf_editor import update_pdf_dates

def initialize_brave():
    """Initialize Brave browser."""
    chrome_options = Options()
    
    brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    if os.path.exists(brave_path):
        chrome_options.binary_location = brave_path
    
    automation_profile = os.path.join(os.getcwd(), "brave_automation_profile")
    os.makedirs(automation_profile, exist_ok=True)
    chrome_options.add_argument(f"user-data-dir={automation_profile}")
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--start-maximized')
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.implicitly_wait(10)
    return driver

def main(form_url=None, pdf_path=None, dates=None):
    """
    Main form filler function.
    
    Args:
        form_url: Microsoft Forms URL (extracted from Gmail by main.py)
        pdf_path: Path to the generated PDF (optional, will generate if not provided)
        dates: Pre-calculated dates dict (optional, will calculate if not provided)
    """
    print("="*60)
    print("Final Form Filler")
    print("="*60)
    
    driver = None
    try:
        # 1. Load config
        print("\n1. Loading configuration...")
        student_info = get_student_info()
        print(f"✓ Student: {student_info['name']}")
        
        # 2. Calculate dates (if not provided)
        if dates is None:
            print("\n2. Calculating dates...")
            dates = calculate_outing_dates()
        print(f"✓ Departure: {dates['departure']}")
        print(f"✓ Return: {dates['return']}")
        
        # 3. Generate PDF (if not provided)
        if pdf_path is None:
            print("\n3. Generating PDF...")
            pdf_path = update_pdf_dates(PDF_TEMPLATE_PATH, dates)
        pdf_abs_path = os.path.abspath(pdf_path)
        print(f"✓ PDF: {pdf_path}")
        
        # 4. Open browser
        print("\n4. Opening Brave...")
        driver = initialize_brave()
        
        # 5. Navigate to form
        if form_url is None:
            print("\n⚠ No form URL provided!")
            print("Please run 'python main.py' to extract URL from Gmail automatically.")
            print("Or enter the form URL manually:")
            form_url = input("Form URL: ").strip()
            if not form_url:
                print("✗ No URL provided. Exiting.")
                return
        
        print("\n5. Navigating to form...")
        driver.get(form_url)
        time.sleep(5)
        
        if "login" in driver.current_url.lower():
            print("\n⚠ Please sign in, then press Enter...")
            input()
            time.sleep(2)
        
        print("\n6. Filling form...")
        
        # Get ALL inputs at once
        all_inputs = driver.find_elements(By.TAG_NAME, "input")
        print(f"   Total inputs found: {len(all_inputs)}")
        
        # Helper to fill by absolute index
        def fill_by_index(idx, value, desc):
            try:
                if idx < len(all_inputs):
                    inp = all_inputs[idx]
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", inp)
                    time.sleep(0.3)
                    inp.click()
                    time.sleep(0.2)
                    inp.clear()
                    time.sleep(0.2)
                    inp.send_keys(value)
                    print(f"   ✓ {desc}: {value}")
                    time.sleep(0.3)
                    return True
            except Exception as e:
                print(f"   ✗ {desc} failed: {e}")
            return False
        
        # Fill text fields by absolute index
        fill_by_index(0, student_info['name'], "Name (Input 1)")
        fill_by_index(1, student_info['roll_number'], "Roll Number (Input 2)")
        
        # Radio buttons
        print("\n7. Selecting radio buttons...")
        
        # School: Input 4 (index 3) - School of Technology
        try:
            driver.execute_script("arguments[0].click();", all_inputs[3])
            print("   ✓ School: School of Technology")
            time.sleep(0.3)
        except: pass
        
        # Academic Session: Input 17 (index 16) - 2024-2028
        try:
            driver.execute_script("arguments[0].click();", all_inputs[16])
            print("   ✓ Academic Session: 2024-2028")
            time.sleep(0.3)
        except: pass
        
        # Programme: Input 29 (index 28) - B.Tech
        try:
            driver.execute_script("arguments[0].click();", all_inputs[28])
            print("   ✓ Programme: B.Tech")
            time.sleep(0.3)
        except: pass
        
        # Continue with text fields
        fill_by_index(30, student_info['specialization'], "Specialization (Input 31)")
        fill_by_index(31, student_info['purpose'], "Reasons (Input 32)")
        
        # Dates - Use specific date picker selector
        print("\n8. Filling dates...")
        from selenium.webdriver.common.keys import Keys
        
        def format_date(date_str):
            parts = date_str.split()
            day = parts[0].replace('st', '').replace('nd', '').replace('rd', '').replace('th', '')
            month_name = parts[1].rstrip(',')
            year = parts[2]
            month_map = {
                'January': '1', 'February': '2', 'March': '3', 'April': '4',
                'May': '5', 'June': '6', 'July': '7', 'August': '8',
                'September': '9', 'October': '10', 'November': '11', 'December': '12'
            }
            return f"{month_map.get(month_name, '1')}/{day}/{year}"
        
        # Find date pickers by their specific attributes
        try:
            date_pickers = driver.find_elements(By.CSS_SELECTOR, "input[aria-label='Date picker']")
            print(f"   Found {len(date_pickers)} date pickers")
            
            if len(date_pickers) > 0:
                # Leave Start Date
                departure_date = format_date(dates['departure'])
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", date_pickers[0])
                time.sleep(0.5)
                date_pickers[0].click()
                time.sleep(0.3)
                # Clear existing value
                date_pickers[0].send_keys(Keys.CONTROL + "a")
                time.sleep(0.2)
                date_pickers[0].send_keys(Keys.DELETE)
                time.sleep(0.2)
                # Type the date
                date_pickers[0].send_keys(departure_date)
                time.sleep(0.3)
                # Press Tab to confirm
                date_pickers[0].send_keys(Keys.TAB)
                print(f"   ✓ Leave Start Date: {departure_date}")
                time.sleep(0.5)
            
            if len(date_pickers) > 1:
                # Leave End Date
                return_date = format_date(dates['return'])
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", date_pickers[1])
                time.sleep(0.5)
                date_pickers[1].click()
                time.sleep(0.3)
                # Clear existing value
                date_pickers[1].send_keys(Keys.CONTROL + "a")
                time.sleep(0.2)
                date_pickers[1].send_keys(Keys.DELETE)
                time.sleep(0.2)
                # Type the date
                date_pickers[1].send_keys(return_date)
                time.sleep(0.3)
                # Press Tab to confirm
                date_pickers[1].send_keys(Keys.TAB)
                print(f"   ✓ Leave End Date: {return_date}")
                time.sleep(0.5)
                
        except Exception as e:
            print(f"   ✗ Date filling failed: {e}")
            import traceback
            traceback.print_exc()
        
        # Email and contact fields
        fill_by_index(34, student_info['email'], "Student Email (Input 35)")
        fill_by_index(35, student_info['mobile'], "Student Contact (Input 36)")
        fill_by_index(36, student_info['father_email'], "Parent Email (Input 37)")
        fill_by_index(37, student_info['father_mobile'], "Parent Contact (Input 38)")
        
        # File upload
        print("\n9. Uploading PDF...")
        try:
            file_input = all_inputs[38]  # Input 39
            file_input.send_keys(pdf_abs_path)
            print(f"   ✓ PDF uploaded")
            time.sleep(2)
        except Exception as e:
            print(f"   ✗ Upload failed: {e}")
        
        # Submit
        print("\n10. Submitting...")
        try:
            submit_btn = driver.find_element(By.XPATH, "//button[text()='Submit']")
            submit_btn.click()
            print("   ✓ Form submitted!")
            time.sleep(3)
        except Exception as e:
            print(f"   ✗ Submit failed: {e}")
        
        print("\n" + "="*60)
        print("✓ COMPLETE!")
        print("="*60)
        print("\nPress Enter to close...")
        input()
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        print("\nPress Enter to close...")
        input()
    finally:
        if driver:
            driver.quit()
            print("✓ Browser closed")

if __name__ == "__main__":
    main()
