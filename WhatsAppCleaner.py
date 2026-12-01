import logging
import sys
from appium import webdriver
from appium.options.common.base import AppiumOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

logger = logging.getLogger(__name__)

def clean_device(device):
    device_id = device['device_id']
    logging.info(f"Clean {device_id} for WhatsApp Cleaner")

    deleteConversations = 0
    APITOKEN = os.getenv('Messages_API_Token')
    APPIUM = f'https://appium-dev.headspin.io:443/v0/{APITOKEN}/wd/hub'

    options = AppiumOptions()
    options.load_capabilities({
        "appium:options": {
            "automationName": "uiautomator2",
            "platformName": "Android",
            "autoGrantPermissions": True,
            "newCommandTimeout": 300,
            "appPackage": "com.whatsapp",
            "appActivity": "com.whatsapp.home.ui.HomeActivity",
            "noReset": True,
            "forceAppLaunch": True
        },
        "headspin:options": {
            # "selector": "device_note:*Whatsapp*",
            "selector": f"device_id:{device_id}",
            "capture.video": True,
            "capture.network": False,
             # "testName": "WhatsAppCleaner",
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
        logging.error(f"{device_id}: Failed to start appium driver for {device_id} in whatsApp cleaner")
        logging.error(f)
        sys.exit(1)

    try:
        messageWait = WebDriverWait(driver, 3)
        wait = WebDriverWait(driver, 10)
        try:
            #no reason to activate app if it is already open
            wait.until(EC.presence_of_element_located(
            (By.ID, 'com.whatsapp:id/toolbar_logo')))
            logging.debug(f"{device_id}: App is open")
        except:
            driver.activate_app('com.whatsapp')
            logging.debug(f"{device_id}: Open WhatsApp")
            wait.until(EC.presence_of_element_located(
                    (By.ID, 'com.whatsapp:id/toolbar_logo')))
        startNum = 2
        try:
            chatWindow = driver.find_element(By.XPATH, '(//android.widget.Button[@resource-id="com.whatsapp:id/contact_row_container"]')
            logging.debug(f"{device_id}: Found the element as a button")
        except:
            chatWindow = driver.find_element(By.XPATH, '(//android.widget.LinearLayout[@resource-id="com.whatsapp:id/contact_row_container"])[1]')
            logging.debug(f"{device_id}: Found the element as a linear layout")

            skipped_targets = chatWindow.find_elements(
                By.XPATH, './/android.widget.TextView[contains(@text, "Stage Sandbox")]')
            if skipped_targets:
                try:
                    chatWindow = driver.find_element(By.XPATH, '(//android.widget.LinearLayout[@resource-id="com.whatsapp:id/contact_row_container"])[2]')
                    startNum = 3
                except:
                    logging.debug(f"{device_id}: All messages are deleted!!")
                    sys.exit(0)
            else:
                logging.debug(f"{device_id}: Not our contact")        
        
        driver.execute_script('mobile: longClickGesture', {
            'elementId': chatWindow.id,
            'duration': 2000
        })
        deleteConversations += 1
        try:
            logging.debug(f"{device_id}: Looking for other chats other chats")
            chatList = driver.find_elements(By.XPATH, '(//android.widget.LinearLayout[@resource-id="com.whatsapp:id/contact_row_container"])')
            logging.debug(f"{device_id}: Found other chats")
            for i in range(startNum, len(chatList)+1):
                chat = driver.find_element(By.XPATH, f'(//android.widget.LinearLayout[@resource-id="com.whatsapp:id/contact_row_container"])[{i}]')
                skipped_targets = chat.find_elements(
                    By.XPATH, './/android.widget.TextView[contains(@text, "Stage Sandbox")]')
                contactNames = chat.find_elements(By.XPATH, './/android.widget.TextView')
                if skipped_targets:
                    logging.debug(f"{device_id}: This Contact needs Skipped...")
                else:
                    chat.click()
                    deleteConversations += 1

        except:
            logging.debug(f"{device_id}: No other chats")

        time.sleep(2)
        wait.until(EC.presence_of_element_located(
            (By.ACCESSIBILITY_ID, 'Delete chats'))).click()
        try:
            driver.find_element(By.XPATH, '//android.widget.Button[@content-desc="Delete all"]').click()
        except:
            driver.find_element(By.XPATH, '//android.widget.Button[@content-desc="Delete chat"]').click()
    

    finally:
        sid = driver.session_id
        logging.info(f'{device_id}: session link: https://ui.headspin.io/sessions/{sid}/waterfall')
        logging.info(f'{device_id}: {deleteConversations} conversation(s) have been deleted for messagener')
        driver.quit()
