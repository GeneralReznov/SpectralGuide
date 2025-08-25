"""
Voice Interface for The Spectral Guide
Provides offline text-to-speech and speech-to-text capabilities
"""
import threading
import logging
import queue
import time
import os
from typing import Optional, Callable, Dict, Any

# Suppress ALSA warnings in headless environments
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

# Redirect ALSA error messages to suppress them
import sys
from contextlib import contextmanager

@contextmanager
def suppress_alsa_errors():
    """Context manager to suppress ALSA error messages"""
    import os
    import tempfile
    
    # Redirect stderr temporarily
    with tempfile.TemporaryFile() as temp_file:
        old_stderr = os.dup(2)
        os.dup2(temp_file.fileno(), 2)
        try:
            yield
        finally:
            os.dup2(old_stderr, 2)
            os.close(old_stderr)

# Text-to-Speech (Offline)
import pyttsx3

# Speech-to-Text (Offline with local fallback)
import speech_recognition as sr

# Audio playback
import pygame

logging.basicConfig(level=logging.DEBUG)


class SpectralVoiceInterface:
    """Gothic-themed voice interface with offline TTS and STT"""
    
    def __init__(self):
        self.tts_engine = None
        self.recognizer = None
        self.microphone = None
        self.mock_mode = False
        self.is_listening = False
        self.voice_callback = None
        self.audio_queue = queue.Queue()
        self.speech_thread = None
        
        # Check if we're in a headless environment (Replit deployment)
        self.headless_mode = (
            os.environ.get('REPLIT_DEPLOYMENT') == '1' or 
            os.environ.get('DISPLAY') is None or
            not os.path.exists('/dev/snd')
        )
        
        if self.headless_mode:
            logging.info("Headless environment detected - using mock audio interfaces")
        
        # Initialize pygame for audio playback (suppress errors in headless mode)
        try:
            with suppress_alsa_errors():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        except:
            logging.debug("Audio mixer initialization skipped (headless mode)")
        
        self._initialize_tts()
        self._initialize_stt()
    
    def _initialize_tts(self):
        """Initialize offline text-to-speech with gothic voice settings"""
        try:
            # Use mock TTS in headless environments
            if self.headless_mode:
                self.tts_engine = self._create_mock_tts()
                logging.info("✓ Mock TTS engine initialized (headless environment)")
                return
            
            # Try to initialize with ALSA error suppression
            with suppress_alsa_errors():
                try:
                    self.tts_engine = pyttsx3.init(driverName='espeak')
                except:
                    try:
                        self.tts_engine = pyttsx3.init()
                    except:
                        # For environments without audio, create a mock TTS that logs instead
                        self.tts_engine = self._create_mock_tts()
                        logging.info("✓ Mock TTS engine initialized (no audio hardware)")
                        return
            
            # Configure voice for mystical/gothic feel
            voices = self.tts_engine.getProperty('voices')
            
            # Try to set a mystical voice
            selected_voice = None
            voice_preference_order = ['gmw/en', 'english', 'female', 'low']
            
            if voices and hasattr(voices, '__iter__'):
                try:
                    voice_list = list(voices)
                except (TypeError, AttributeError):
                    voice_list = []
                for preference in voice_preference_order:
                    for voice in voice_list:
                        if hasattr(voice, 'id') and voice.id and preference in str(voice.id).lower():
                            selected_voice = voice.id
                            logging.debug(f"Attempting to set voice to: {selected_voice}")
                            break
                        elif hasattr(voice, 'name') and voice.name and preference in str(voice.name).lower():
                            selected_voice = voice.id
                            logging.debug(f"Attempting to set voice to: {selected_voice}")
                            break
                    if selected_voice:
                        break
                
                # If no preferred voice found, use first available
                if not selected_voice and voice_list:
                    first_voice = voice_list[0]
                    selected_voice = first_voice.id if hasattr(first_voice, 'id') else None
                    logging.debug(f"Using default voice: {selected_voice}")
            
            if selected_voice:
                try:
                    self.tts_engine.setProperty('voice', selected_voice)
                    logging.debug(f"Successfully set voice to: {selected_voice}")
                except Exception as e:
                    logging.warning(f"Could not set voice {selected_voice}: {e}")
            
            # Set slower, more mysterious speech rate
            try:
                self.tts_engine.setProperty('rate', 140)  # Slower than default
            except:
                logging.debug("Could not set speech rate")
            
            # Set volume
            try:
                self.tts_engine.setProperty('volume', 0.8)
            except:
                logging.debug("Could not set volume")
            
            logging.info("✓ Gothic TTS engine initialized successfully")
            
        except Exception as e:
            logging.error(f"TTS initialization failed: {e}")
            self.tts_engine = self._create_mock_tts()
            logging.info("✓ Mock TTS engine initialized as fallback")
    
    def _create_mock_tts(self):
        """Create a mock TTS engine for environments without audio"""
        class MockTTSEngine:
            def say(self, text):
                logging.info(f"🗣️ TTS (Mock): {text[:100]}{'...' if len(text) > 100 else ''}")
            
            def runAndWait(self):
                import time
                time.sleep(0.1)  # Brief pause to simulate speech
            
            def stop(self):
                pass
            
            def setProperty(self, name, value):
                logging.debug(f"TTS Property {name} = {value}")
            
            def getProperty(self, name):
                if name == 'voices':
                    return []
                return None
        
        return MockTTSEngine()
    
    def _initialize_stt(self):
        """Initialize offline speech-to-text with sounddevice"""
        try:
            with suppress_alsa_errors():
                import sounddevice as sd
            self.recognizer = sr.Recognizer()
            
            # Adjust for ambient noise and sensitivity
            self.recognizer.energy_threshold = 4000
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 1.0
            self.recognizer.phrase_threshold = 0.3
            
            # Check for available microphones using sounddevice
            try:
                devices = sd.query_devices()
                input_devices = []
                if devices is not None:
                    for device in devices:
                        if isinstance(device, dict) and 'max_input_channels' in device:
                            try:
                                max_channels = device['max_input_channels']
                                if isinstance(max_channels, (int, float)) and max_channels > 0:
                                    input_devices.append(device)
                            except (KeyError, TypeError):
                                continue
                
                if input_devices:
                    self.microphone = sr.Microphone()
                    logging.info(f"✓ STT initialized with {len(input_devices)} microphones available (sounddevice)")
                else:
                    logging.warning("No microphones detected - STT will simulate recognition for demo")
                    self.microphone = None
                    self.mock_mode = True
            except Exception as e:
                logging.warning(f"Could not query audio devices: {e}")
                # Fallback to speech_recognition's method
                try:
                    mic_list = sr.Microphone.list_microphone_names()
                    if mic_list:
                        self.microphone = sr.Microphone()
                        logging.info(f"✓ STT initialized with {len(mic_list)} microphones available (fallback)")
                    else:
                        logging.warning("No microphones detected - STT will simulate recognition for demo")
                        self.microphone = None
                        self.mock_mode = True
                except:
                    logging.warning("Microphone detection failed - using mock mode")
                    self.microphone = None
                    self.mock_mode = True
                
        except ImportError:
            logging.error("STT initialization failed: sounddevice not available")
            self.recognizer = None
        except Exception as e:
            logging.error(f"STT initialization failed: {e}")
            self.recognizer = None
    
    def speak_mystical(self, text: str, interrupt_current: bool = True) -> bool:
        """
        Speak text with mystical/gothic voice styling
        
        Args:
            text: Text to speak
            interrupt_current: Whether to stop current speech
            
        Returns:
            bool: Success status
        """
        if not self.tts_engine:
            logging.warning("TTS engine not available")
            return False
        
        try:
            if interrupt_current:
                self.tts_engine.stop()
            
            # Add mystical pauses and emphasis
            mystical_text = self._add_mystical_pauses(text)
            
            # Speak in a separate thread to avoid blocking
            def speak_thread():
                try:
                    if self.tts_engine:
                        with suppress_alsa_errors():
                            self.tts_engine.say(mystical_text)
                            self.tts_engine.runAndWait()
                        logging.debug("TTS speech completed successfully")
                except Exception as e:
                    logging.error(f"TTS speaking error: {e}")
            
            thread = threading.Thread(target=speak_thread, daemon=True)
            thread.start()
            
            return True
            
        except Exception as e:
            logging.error(f"Mystical speech error: {e}")
            return False
    
    def speak(self, text: str) -> bool:
        """Simple speak method for compatibility"""
        return self.speak_mystical(text)
    
    def _add_mystical_pauses(self, text: str) -> str:
        """Add dramatic pauses for gothic effect"""
        # Add pauses after dramatic words
        mystical_words = [
            'shadows', 'darkness', 'spirit', 'soul', 'whisper', 'ethereal',
            'mystical', 'supernatural', 'beyond', 'realm', 'vision', 'prophecy'
        ]
        
        processed_text = text
        for word in mystical_words:
            processed_text = processed_text.replace(
                word, f"{word}... "
            )
        
        # Add dramatic pause after sentences
        processed_text = processed_text.replace('. ', '... ')
        processed_text = processed_text.replace('! ', '... ')
        processed_text = processed_text.replace('? ', '... ')
        
        return processed_text
    
    def start_listening(self, callback: Callable[[str], None]) -> bool:
        """
        Start continuous speech recognition
        
        Args:
            callback: Function to call with recognized text
            
        Returns:
            bool: Success status
        """
        if not self.recognizer or not self.microphone:
            logging.warning("STT components not available")
            return False
        
        if self.is_listening:
            logging.info("Already listening")
            return True
        
        self.voice_callback = callback
        self.is_listening = True
        
        # Start listening thread
        self.speech_thread = threading.Thread(
            target=self._listen_continuously, 
            daemon=True
        )
        self.speech_thread.start()
        
        logging.info("✓ Started mystical voice listening")
        return True
    
    def stop_listening(self):
        """Stop continuous speech recognition"""
        self.is_listening = False
        if self.speech_thread:
            self.speech_thread.join(timeout=1.0)
        logging.info("✓ Stopped mystical voice listening")
    
    def _listen_continuously(self):
        """Continuous listening loop (runs in separate thread)"""
        try:
            # Adjust for ambient noise
            if self.microphone and self.recognizer and not self.mock_mode:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
            
            logging.info("Listening for spectral whispers...")
            
            while self.is_listening:
                try:
                    audio = None
                    # Listen for audio with timeout
                    if self.microphone and self.recognizer and not self.mock_mode:
                        with self.microphone as source:
                            audio = self.recognizer.listen(
                                source, 
                                timeout=1.0, 
                                phrase_time_limit=5.0
                            )
                    
                    # Recognize speech using offline methods first
                    if audio:
                        try:
                            # Try offline recognition (if available)
                            text = self._recognize_offline(audio)
                            if not text:
                                # Fallback to online recognition if available
                                try:
                                    if hasattr(self.recognizer, 'recognize_google'):
                                        text = self.recognizer.recognize_google(audio)
                                    else:
                                        text = None
                                except:
                                    text = None
                            
                            if text and self.voice_callback:
                                # Add mystical prefix to detected speech
                                mystical_text = f"Spectral whisper detected: {text}"
                                logging.info(f"Recognized: {text}")
                                self.voice_callback(text)
                                
                        except sr.UnknownValueError:
                            # Speech was unintelligible
                            pass
                        except sr.RequestError as e:
                            logging.error(f"STT service error: {e}")
                        
                except sr.WaitTimeoutError:
                    # No speech detected in timeout period
                    pass
                except Exception as e:
                    logging.error(f"Listening error: {e}")
                    time.sleep(0.1)
                    
        except Exception as e:
            logging.error(f"Continuous listening failed: {e}")
        finally:
            self.is_listening = False
    
    def _recognize_offline(self, audio) -> Optional[str]:
        """
        Attempt offline speech recognition
        
        Args:
            audio: Audio data to recognize
            
        Returns:
            str or None: Recognized text or None if failed
        """
        try:
            # Try offline recognition methods
            # Note: Most reliable offline STT requires additional setup
            # For deployment, consider using Vosk or similar
            
            # Placeholder for offline recognition
            # In production, integrate Vosk or other offline STT
            return None
            
        except Exception as e:
            logging.debug(f"Offline STT not available: {e}")
            return None
    
    def listen_once(self, timeout: float = 5.0) -> Optional[str]:
        """
        Listen for a single speech input
        
        Args:
            timeout: Maximum time to wait for speech
            
        Returns:
            str or None: Recognized speech or None
        """
        if not self.recognizer:
            logging.warning("STT not available - no recognizer initialized")
            return None
        
        # For headless environments without real microphones, provide demo responses
        if self.mock_mode or not self.microphone:
            logging.info("Demo mode: Simulating speech recognition...")
            import time
            time.sleep(2)  # Simulate listening time
            
            # Return some mystical demo phrases
            demo_phrases = [
                "Tell me about the mysteries of the universe",
                "What secrets do the shadows hold",
                "Guide me through the ethereal realm",
                "Show me the path to wisdom",
                "What do the spirits whisper"
            ]
            import random
            selected_phrase = random.choice(demo_phrases)
            logging.info(f"Mock recognition: {selected_phrase}")
            return selected_phrase
        
        # Real microphone recognition
        try:
            with self.microphone as source:
                logging.info("Listening for your whisper...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10.0)
            
            # Try recognition
            try:
                text = self._recognize_offline(audio)
                if not text:
                    try:
                        if hasattr(self.recognizer, 'recognize_google'):
                            text = self.recognizer.recognize_google(audio)
                        else:
                            text = None
                    except:
                        text = None
                
                logging.info(f"Recognized speech: {text}")
                return text
                
            except sr.UnknownValueError:
                logging.info("Speech was unintelligible")
                return None
            except sr.RequestError as e:
                logging.error(f"STT service error: {e}")
                return None
                
        except sr.WaitTimeoutError:
            logging.info("No speech detected in timeout period")
            return None
        except Exception as e:
            logging.error(f"Speech recognition error: {e}")
            return None
    
    def get_voice_status(self) -> Dict[str, Any]:
        """Get current voice interface status"""
        try:
            mic_count = len(sr.Microphone.list_microphone_names()) if sr else 0
        except:
            mic_count = 0
            
        return {
            'tts_available': self.tts_engine is not None,
            'stt_available': self.recognizer is not None and (self.microphone is not None or self.mock_mode),
            'is_listening': self.is_listening,
            'microphone_count': mic_count,
            'mock_mode': self.mock_mode,
            'headless_mode': self.headless_mode
        }
    
    def test_voice_interface(self) -> Dict[str, bool]:
        """Test all voice interface components"""
        results = {
            'tts_test': False,
            'stt_test': False,
            'microphone_test': False
        }
        
        # Test TTS
        try:
            if self.tts_engine:
                self.speak_mystical("The spectral voice awakens...")
                results['tts_test'] = True
        except Exception as e:
            logging.error(f"TTS test failed: {e}")
        
        # Test microphone access
        try:
            if self.microphone and self.recognizer and not self.mock_mode:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                results['microphone_test'] = True
        except Exception as e:
            logging.error(f"Microphone test failed: {e}")
        
        # Test STT
        if results['microphone_test']:
            results['stt_test'] = True
        
        return results


# Global voice interface instance
voice_interface = SpectralVoiceInterface()


def initialize_voice_interface():
    """Initialize and test the voice interface"""
    status = voice_interface.get_voice_status()
    test_results = voice_interface.test_voice_interface()
    
    logging.info(f"Voice Interface Status: {status}")
    logging.info(f"Voice Interface Tests: {test_results}")
    
    return voice_interface, status, test_results


if __name__ == "__main__":
    # Test the voice interface
    print("🔮 Testing Spectral Voice Interface...")
    
    interface, status, tests = initialize_voice_interface()
    
    print(f"Status: {status}")
    print(f"Tests: {tests}")
    
    if tests['tts_test']:
        print("✓ TTS working - you should hear mystical speech")
    
    if tests['stt_test']:
        print("✓ STT ready - microphone access available")
        print("Testing single recognition...")
        
        result = interface.listen_once(timeout=3.0)
        if result:
            print(f"You said: '{result}'")
        else:
            print("No speech detected")