import logging
import sys
from appium import webdriver
from appium.options.common.base import AppiumOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
logger = logging.getLogger(__name__)
import os


def clean_device(device):
    device_id = device['device_id']
    logging.info(f"Cleaning {device_id} for iMessage")
    deleteConversations = 0
    APITOKEN = os.getenv('Messages_API_Token')
    APPIUM = f'https://appium-dev.headspin.io:443/v0/{APITOKEN}/wd/hub'
    #com.apple.MobileSMS
    options = AppiumOptions()
    options.load_capabilities({
        "appium:options": {
            "automationName": "xcuitest",
            "platformName": "ios",
            "bundleId": "com.apple.MobileSMS",
        },
        "headspin:options": {
            "selector": f"device_id:{device_id}",
            "capture.video": True,
            "capture.network": False,
            # "testName": "iMessageCleaner",
            # "autoDownloadChromedriver": True,
        },
    })

    try:
        logging.debug(f"{device_id}: Starting Driver")
        driver = webdriver.Remote(
            command_executor=APPIUM,
            options=options
        )
        logging.debug(f"{device_id}: Driver Started")
    except Exception as f:
        logging.error(f"Failed to start appium driver for {device_id} in iMessage cleaner")
        logging.error(f)
        sys.exit(1)

    try:
        time.sleep(5)
        wait = WebDriverWait(driver, 10)

        wait.until(EC.presence_of_element_located(
            (By.ACCESSIBILITY_ID, 'optionsButton'))).click()
        time.sleep(3)

        wait.until(EC.presence_of_element_located(
            (By.ACCESSIBILITY_ID, 'Select Messages'))).click()

        converstations = wait.until(EC.presence_of_all_elements_located(
            (By.XPATH, '//XCUIElementTypeCell')))

        for convos in converstations[:7]:
            if "outbound" in convos.text.lower():
                logging.debug(f"{device_id} skpping message: " + convos.text)
            else:
                logging.debug(f"{device_id} Deleting convo: " + convos.text)
                buttons = convos.find_elements(
                    By.XPATH, './/XCUIElementTypeOther/XCUIElementTypeImage[@name="circle"]')
                #logging.debug(len(buttons))
                buttons[0].click()
                deleteConversations += 1

        wait.until(EC.presence_of_element_located(
            (By.ACCESSIBILITY_ID, 'Delete'))).click()

        deleteButtons = wait.until(EC.presence_of_all_elements_located(
            (By.XPATH, '//XCUIElementTypeButton[@name="Delete"]')))
        visible_button = next((btn for btn in deleteButtons if btn.is_displayed()), None)

        if visible_button:
            visible_button.click()
        else:
            logging.error(f"{device_id}: No visible delete button found.")
            deleteConversations = 0

        time.sleep(8)
    
    finally:
        logging.debug(f"{device_id}: Quiting Driver in Finally Block")
        sid = driver.session_id
        logging.info(f'{device_id}: {deleteConversations} conversation(s) have been deleted for iMessage')
        logging.info(f'{device_id} session link: https://ui.headspin.io/sessions/{sid}/waterfall')
        driver.quit()
