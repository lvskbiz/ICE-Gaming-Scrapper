import time
import random
import csv

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


url = "https://www.icegaming.com/exhibitor-list?&filters.product-categories=Blockchain" \
"%20%26%20metaverse&filters.product-categories=Casino&filters.product-categories=Esports&filters.product-categories=Non" \
"%20gaming&filters.product-categories=Poker&filters.product-categories=Sports%20Betting&filters.product-categories=Payments&filters.product-categories=Platform" \
"%20(product)&searchgroup=210A7902-exhibitors"


# Set up Chrome options with anti-detection measures
options = Options()

# Headless mode (uncomment to enable)
options.add_argument("--headless=new")  # Use new headless mode for better compatibility

# Basic anti-detection arguments
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option('useAutomationExtension', False)

# Set a realistic user agent for macOS
options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# Additional stealth options
options.add_argument("--disable-extensions")
options.add_argument("--disable-plugins-discovery")
options.add_argument("--disable-web-security")
options.add_argument("--allow-running-insecure-content")

# Headless-specific options (if using headless mode)
options.add_argument("--disable-gpu")
options.add_argument("--window-size=1920,1080")  # Set realistic window size

service = Service(executable_path=ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=options)

# Execute script to remove webdriver property
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

# Additional anti-detection scripts
driver.execute_script("""
    Object.defineProperty(navigator, 'languages', {
        get: () => ['en-US', 'en']
    });
""")

driver.execute_script("""
    Object.defineProperty(navigator, 'plugins', {
        get: () => [1, 2, 3, 4, 5]
    });
""")

'''
Operations block
'''
try:
    # List to store all scraped data
    all_exhibitors = []
    page_number = 1
    
    # Infinite loop - will stop when no exhibitors found
    while True:
        # Build URL with page number
        if page_number == 1:
            page_url = url
        else:
            page_url = f"{url}&page={page_number}"
        
        print(f"\n{'='*60}")
        print(f"📄 SCRAPING PAGE {page_number}")
        print(f"{'='*60}")
        print(f"URL: {page_url}\n")
        
        # Load page
        driver.get(page_url)
        print("Loading page...")
        time.sleep(5)
        
        # Scroll to load all content on current page
        print("Scrolling to load content...")
        page_height = driver.execute_script("return document.body.scrollHeight")
        scroll_position = 0
        
        while scroll_position < page_height:
            scroll_step = random.randint(500, 1000)
            scroll_position += scroll_step
            driver.execute_script(f"window.scrollTo(0, {scroll_position});")
            time.sleep(random.uniform(0.3, 0.8))
            page_height = driver.execute_script("return document.body.scrollHeight")
        
        time.sleep(2)
        
        # Find all exhibitor blocks on current page
        exhibitor_blocks = driver.find_elements(By.XPATH, "//div[contains(@class, 'm-exhibitors-list__items__item__wrapper')]")
        total_blocks = len(exhibitor_blocks)
        print(f"Found {total_blocks} exhibitors on page {page_number}\n")
        
        # Process each exhibitor block on current page
        for index in range(total_blocks):
            try:
                # Re-fetch blocks to avoid stale element reference
                exhibitor_blocks = driver.find_elements(By.XPATH, "//div[contains(@class, 'm-exhibitors-list__items__item__wrapper')]")
                
                if index >= len(exhibitor_blocks):
                    print(f"⚠ Block {index+1} not available, skipping...")
                    continue
                
                # Get current block
                block = exhibitor_blocks[index]
                
                # Scroll to block
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", block)
                time.sleep(0.5)
                
                # Find "Find out more" button within this block
                try:
                    find_out_more_button = block.find_element(By.XPATH, ".//a[contains(@class, 'js-librarylink-entry') and contains(text(), 'Find out more')]")
                except:
                    # Try alternative - any js-librarylink-entry
                    try:
                        find_out_more_button = block.find_element(By.XPATH, ".//a[contains(@class, 'js-librarylink-entry')]")
                    except:
                        print(f"⚠ No button found in block {index+1}, skipping...")
                        continue
                
                # Get exhibitor name
                exhibitor_name = find_out_more_button.get_attribute("aria-label") or f"Exhibitor_{page_number}_{index+1}"
                print(f"🔍 [{index+1}/{total_blocks}] Processing: {exhibitor_name}")
                
                # Click "Find out more" button using JavaScript to ensure it works
                try:
                    driver.execute_script("arguments[0].click();", find_out_more_button)
                except:
                    # Fallback to regular click
                    find_out_more_button.click()
                time.sleep(2)
                
                # Wait for modal and scrape data
                try:
                    # Wait for modal to load
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, "//h1[contains(@class, 'm-exhibitor-entry__item__header__infos__title')]"))
                    )
                    
                    # Extract all data fields
                    name = exhibitor_name
                    try:
                        name = driver.find_element(By.XPATH, "//h1[contains(@class, 'm-exhibitor-entry__item__header__infos__title')]").text
                    except:
                        pass
                    
                    stand = "N/A"
                    try:
                        stand = driver.find_element(By.XPATH, "//div[contains(@class, 'm-exhibitor-entry__item__header__infos__stand')]").text
                    except:
                        pass
                    
                    description = "N/A"
                    try:
                        description = driver.find_element(By.XPATH, "//div[contains(@class, 'm-exhibitor-entry__item__body__description')]").text
                    except:
                        pass
                    
                    address = "N/A"
                    try:
                        address = driver.find_element(By.XPATH, "//div[contains(@class, 'm-exhibitor-entry__item__body__contacts__address')]").text
                        address = address.replace("Address\n", "").replace("Address", "").strip()
                    except:
                        pass
                    
                    website = "N/A"
                    try:
                        website = driver.find_element(By.XPATH, "//a[contains(@class, 'm-button-primary') and contains(text(), 'Visit website')]").get_attribute("href")
                    except:
                        pass
                    
                    facebook = "N/A"
                    try:
                        facebook = driver.find_element(By.XPATH, "//a[contains(@href, 'facebook.com')]").get_attribute("href")
                    except:
                        pass
                    
                    twitter = "N/A"
                    try:
                        twitter = driver.find_element(By.XPATH, "//a[contains(@href, 'twitter.com') or contains(@href, 'x.com')]").get_attribute("href")
                    except:
                        pass
                    
                    linkedin = "N/A"
                    try:
                        linkedin = driver.find_element(By.XPATH, "//a[contains(@href, 'linkedin.com')]").get_attribute("href")
                    except:
                        pass
                    
                    instagram = "N/A"
                    try:
                        instagram = driver.find_element(By.XPATH, "//a[contains(@href, 'instagram.com')]").get_attribute("href")
                    except:
                        pass
                    
                    youtube = "N/A"
                    try:
                        youtube = driver.find_element(By.XPATH, "//a[contains(@href, 'youtube.com')]").get_attribute("href")
                    except:
                        pass
                    
                    # Check for duplicates by Name
                    is_duplicate = any(existing['Name'] == name for existing in all_exhibitors)
                    
                    if not is_duplicate:
                        # Store exhibitor data
                        exhibitor_data = {
                            'Name': name,
                            'Stand': stand,
                            'Description': description,
                            'Address': address,
                            'Website': website,
                            'Facebook': facebook,
                            'Twitter': twitter,
                            'LinkedIn': linkedin,
                            'Instagram': instagram,
                            'YouTube': youtube
                        }
                        all_exhibitors.append(exhibitor_data)
                        print(f"   ✓ Scraped: {name}")
                        
                        # Save to CSV immediately after each scrape
                        with open('ICEGaming-stands.csv', 'w', newline='', encoding='utf-8') as csvfile:
                            fieldnames = ['Name', 'Stand', 'Description', 'Address', 'Website', 
                                         'Facebook', 'Twitter', 'LinkedIn', 'Instagram', 'YouTube']
                            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                            writer.writeheader()
                            writer.writerows(all_exhibitors)
                        
                    else:
                        print(f"   ⊗ Duplicate: {name}")
                    
                    # Close modal with ESC key
                    from selenium.webdriver.common.keys import Keys
                    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                    time.sleep(1)
                    
                except Exception as modal_error:
                    print(f"   ✗ Error scraping modal: {modal_error}")
                    # Force close modal
                    try:
                        from selenium.webdriver.common.keys import Keys
                        driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                        time.sleep(0.5)
                    except:
                        pass
                
            except Exception as e:
                print(f"   ✗ Error processing button {index+1}: {e}")
                continue
        
        # Check if there are exhibitors on this page
        if total_blocks == 0:
            print(f"\n{'='*60}")
            print(f"✓ No exhibitors found on page {page_number}")
            print(f"✓ Reached the end. Last valid page was: {page_number - 1}")
            print(f"{'='*60}")
            break
        
        # Check if we reached a page that doesn't exist (look for error message or redirect)
        try:
            # Check if page shows "no results" or similar message
            no_results = driver.find_elements(By.XPATH, "//*[contains(text(), 'No results') or contains(text(), 'no exhibitors')]")
            if no_results:
                print(f"\n{'='*60}")
                print(f"✓ No more results. Last valid page was: {page_number}")
                print(f"{'='*60}")
                break
        except:
            pass
        
        # Move to next page
        print(f"\n➡ Moving to page {page_number + 1}...")
        page_number += 1
        
        # Safety limit to prevent infinite loop
        if page_number > 50:
            print(f"\n⚠ Reached safety limit of 50 pages. Stopping.")
            break
    
    # Save to CSV
    print(f"\n{'='*60}")
    print(f"✓ SCRAPING COMPLETE!")
    print(f"✓ Total pages scraped: {page_number - 1}")
    print(f"✓ Total unique exhibitors: {len(all_exhibitors)}")
    print(f"{'='*60}\n")
    
    with open('ICEGaming-stands.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Name', 'Stand', 'Description', 'Address', 'Website', 
                     'Facebook', 'Twitter', 'LinkedIn', 'Instagram', 'YouTube']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_exhibitors)
    
    print(f"✓ Data saved to ICEGaming-stands.csv ({len(all_exhibitors)} rows)\n")

except KeyboardInterrupt:
    print("\n\n⚠ Interrupted by user (Ctrl+C)")
    print(f"Saving {len(all_exhibitors)} exhibitors collected so far...")
    
    # Save partial data
    if all_exhibitors:
        with open('ICEGaming-stands.csv', 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['Name', 'Stand', 'Description', 'Address', 'Website', 
                         'Facebook', 'Twitter', 'LinkedIn', 'Instagram', 'YouTube']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_exhibitors)
        print(f"✓ Partial data saved to ICEGaming-stands.csv ({len(all_exhibitors)} rows)")

except Exception as ex:
    print(f"\n✗ Main error: {ex}")
    import traceback
    traceback.print_exc()

finally:
    print("\nClosing browser...")
    driver.quit()
    print("Done!")


