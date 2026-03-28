import streamlit as st
import speech_recognition as sr
import pyttsx3
import wikipedia
import pywhatkit as kit
import datetime
import requests
import os
import time
import subprocess
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.service import Service as FirefoxService

# Initialize Speech Recognizer
recognizer = sr.Recognizer()

# Path to GeckoDriver (Update this path)
GECKO_DRIVER_PATH = "C:/Users/jijua/Desktop/python/geckodriver.exe"

# Store chat history for better interaction
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

def speak(text):
    """Fix Sonic not speaking by using subprocess to run pyttsx3 separately."""
    st.session_state.chat_history.append(("🤖 Sonic", text))
    st.write(f"🗣 Sonic: {text}")
    
    # Use subprocess to run pyttsx3 in a separate process
    subprocess.Popen(["python", "-c", f"import pyttsx3; engine = pyttsx3.init(); engine.say('{text}'); engine.runAndWait()"])
    
def listen():
    """Listen to user's voice input and return text."""
    with sr.Microphone() as source:
        st.write("🎤 Listening... (Speak within 10 seconds)")
        recognizer.adjust_for_ambient_noise(source, duration=1)  # Reduce background noise

        try:
            # Increased timeout to 10s and set phrase time limit to 5s
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=5)
            command = recognizer.recognize_google(audio)
            st.success(f"🗣 You said: {command}")
            st.session_state.chat_history.append(("🧑‍💻 You", command))  # Store user input
            return command.lower()
        
        except sr.WaitTimeoutError:
            st.warning("⏳ Timeout! You didn't speak in time. Try again.")
            return ""  # Return empty string to prevent errors
        
        except sr.UnknownValueError:
            st.error("❌ Sorry, I didn't understand that.")
            return ""
        
        except sr.RequestError:
            st.error("❌ Could not connect to Google Speech API.")
            return ""

def get_weather(city):
    """Fetch weather details."""
    api_key = "86ef6a7a93bb63ff9a72d2c19ec74417"  # Replace with your API key
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        return f"The temperature in {city} is {temp}°C with {desc}."
    else:
        return "Couldn't fetch weather details."

def google_search(query):
    """Perform a Google search using Selenium."""
    if not query:
        speak("Please specify what you want to search for.")
        return

    speak(f"Searching Google for {query}. Please wait...")
    service = FirefoxService(GECKO_DRIVER_PATH)
    driver = webdriver.Firefox(service=service)

    try:
        driver.get("https://www.bing.com/")
        time.sleep(2)

        search_box = driver.find_element(By.NAME, "q")
        search_box.send_keys(query)
        search_box.send_keys(Keys.RETURN)

        st.success(f"🔍 Google search results for '{query}' are displayed in the browser.")
        speak("Here are your search results.")
        time.sleep(5)

    except Exception as e:
        st.error(f"❌ Error: {e}")
        speak("I encountered an issue while searching Google.")
    
    finally:
        driver.quit()

def generate_image(description):
    """Generate an image using Craiyon."""
    if description:
        url = f"https://www.craiyon.com/?prompt={description.replace(' ', '%20')}"
        st.markdown(f"[🖼️ Click here to view the generated image]({url})", unsafe_allow_html=True)
        speak(f"Generating an image for {description}.")
    else:
        speak("Please specify what image you would like to generate.")
        
def generate_video(description):
    """Automate video generation using DeepAI."""
    if not description:
        speak("Please specify what video you would like to generate.")
        return
    
    speak(f"Generating a video for {description}. Please wait...")

    service = FirefoxService(GECKO_DRIVER_PATH)
    driver = webdriver.Firefox(service=service)

    try:
        driver.get("https://deepai.org/")
        time.sleep(5)

        VIDEO_button = driver.find_element(By.ID, "videoSubmitButton")
        VIDEO_button.click()
        time.sleep(2)

        input_field = driver.find_element(By.ID, "heroChatBox")
        input_field.clear()
        input_field.send_keys(description)
        time.sleep(2)

        submit_button = driver.find_element(By.ID, "mainSubmitButton")
        submit_button.click()
        time.sleep(30)  # Reduced wait time

        speak("Your video is being generated. Please check the browser.")
        st.success("✅ Video generation completed! Check the browser.")
    except Exception as e:
        speak("I encountered an issue while generating the video.")
        st.error(f"❌ Error: {e}")
    finally:
        driver.quit()

def execute_command(command):
    """Process user command."""
    if 'wikipedia' in command:
        topic = command.replace("wikipedia", "").strip()
        try:
            result = wikipedia.summary(topic, sentences=2)
            st.write(result)
            speak(result)
        except wikipedia.exceptions.DisambiguationError:
            speak("Too many results. Please be more specific.")
        except wikipedia.exceptions.PageError:
            speak("No information found.")

    elif 'play' in command:
        song = command.replace("play", "").strip()
        speak(f"Playing {song} on YouTube.")
        kit.playonyt(song)

    elif 'time' in command:
        time_now = datetime.datetime.now().strftime("%H:%M")
        st.write(f"⏰ Current time: {time_now}")
        speak(f"The current time is {time_now}")

    elif 'weather' in command:
        city = command.replace("weather", "").strip()
        weather_info = get_weather(city)
        st.write(weather_info)
        speak(weather_info)

    elif 'search' in command:
        query = command.replace("search", "").strip()
        google_search(query)

    elif 'generate image' in command:
        description = command.replace("generate image of", "").strip()
        generate_image(description)

    elif 'generate video' in command:
        description = command.replace("generate video of", "").strip()
        generate_video(description)

    elif 'hello' in command:
        st.write("🤖 Hello! How can I assist you today?")
        speak("Hello! How can I assist you today?")

    elif 'exit' in command or 'quit' in command:
        st.write("👋 Goodbye!")
        speak("Goodbye!")

    elif 'thank you' in command:
        st.write("🙏 You're welcome!")
        speak("You're welcome!")

    else:
        speak("I am not sure how to help with that.")

# Streamlit UI
st.title("🤖 Sonic Voice Assistant")
st.write("🎙️ Click the button to give a voice command.")

if st.button("Start Listening"):
    command = listen()
    if command:
        execute_command(command)
        