import logging
import speech_recognition as sr
import pyttsx3
import time
from threading import Thread

from config import SPEECH_RATE, SPEECH_VOLUME

logger = logging.getLogger(__name__)

class VoiceEngine:
    def __init__(self):
        """Initialize voice recognition and synthesis"""
        # Initialize speech recognition
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 4000
        self.recognizer.dynamic_energy_threshold = True
        
        # Initialize text-to-speech engine
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', SPEECH_RATE)
        self.engine.setProperty('volume', SPEECH_VOLUME)
        
        # Get available voices
        voices = self.engine.getProperty('voices')
        if voices:
            # Set a more natural voice if available
            self.engine.setProperty('voice', voices[0].id)
        
        logger.info("Voice engine initialized")
        
    def listen(self):
        """Listen for voice input and convert to text"""
        with sr.Microphone() as source:
            logger.info("Listening...")
            try:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                # Listen for audio input
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
                # Try to recognize speech
                text = self.recognizer.recognize_google(audio)
                return text
            except sr.WaitTimeoutError:
                logger.info("No speech detected")
                return None
            except sr.UnknownValueError:
                logger.info("Could not understand audio")
                return None
            except sr.RequestError as e:
                logger.error(f"Could not request results; {str(e)}")
                return None
            except Exception as e:
                logger.error(f"Error in speech recognition: {str(e)}")
                return None
    
    def speak(self, text):
        """Convert text to speech"""
        if not text:
            return
            
        logger.info(f"Speaking: {text[:50]}...")
        
        # Run speech synthesis in a separate thread to avoid blocking
        def speak_thread():
            self.engine.say(text)
            self.engine.runAndWait()
        
        Thread(target=speak_thread).start()
        
    def speak_sync(self, text):
        """Convert text to speech (synchronous version)"""
        if not text:
            return
            
        logger.info(f"Speaking (sync): {text[:50]}...")
        self.engine.say(text)
        self.engine.runAndWait()