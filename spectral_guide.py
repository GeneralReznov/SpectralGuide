import os
import json
import logging
import datetime
import re
from typing import Dict, List, Any, Optional
from textblob import TextBlob
from google import genai
from google.genai import types

class SpectralGuide:
    """The Spectral Guide - Skullface, a mystical AI assistant with empathic and predictive powers"""
    
    def __init__(self):
        os.environ['GEMINI_API_KEY']="AIzaSyChpIrLMzJc42ETm0jS4KiKC_ra9Gv1_vE"
        self.client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        self.name = "Skullface"
        self.behavioral_patterns = {}
        self.emotional_history = []
        self.intuitive_insights = []
        self.user_location_context = {}
        self.task_reminders = []
        self.stress_patterns = {}
        self.productivity_insights = []
        self.session_context = {
            'start_time': datetime.datetime.now(),
            'interaction_count': 0,
            'dominant_emotions': [],
            'prediction_accuracy': 0.0,
            'last_stress_warning': None,
            'user_stress_level': 0.0,
            'forgotten_tasks': []
        }
        
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment using TextBlob for basic emotion detection"""
        try:
            blob = TextBlob(text)
            sentiment = blob.sentiment
            polarity = sentiment.polarity  # -1 to 1
            subjectivity = sentiment.subjectivity  # 0 to 1
            
            # Convert to emotional states
            if polarity < -0.3:
                emotion = "distressed"
            elif polarity < -0.1:
                emotion = "troubled"
            elif polarity < 0.1:
                emotion = "neutral"
            elif polarity < 0.3:
                emotion = "hopeful"
            else:
                emotion = "joyful"
                
            needs_support = polarity < -0.1 or subjectivity > 0.7
            
            return {
                'emotion': emotion,
                'polarity': polarity,
                'subjectivity': subjectivity,
                'needs_support': needs_support
            }
        except Exception as e:
            logging.error(f"Sentiment analysis error: {e}")
            return {
                'emotion': 'unknown',
                'polarity': 0.0,
                'subjectivity': 0.5,
                'needs_support': False
            }
    
    def analyze_behavioral_patterns(self, user_message: str, conversation_history: List[Dict]) -> Dict[str, Any]:
        """Analyze user behavioral patterns for predictive insights"""
        patterns = {
            'time_of_interaction': datetime.datetime.now().hour,
            'message_length': len(user_message),
            'question_indicators': ['?', 'how', 'what', 'why', 'when', 'where'],
            'support_indicators': ['help', 'stuck', 'lost', 'confused', 'frustrated', 'tired'],
            'navigation_indicators': ['go', 'find', 'navigate', 'direction', 'path', 'route'],
            'decision_indicators': ['should', 'choose', 'decide', 'pick', 'select', 'option']
        }
        
        # Count pattern matches
        question_count = sum(1 for indicator in patterns['question_indicators'] if indicator in user_message.lower())
        support_count = sum(1 for indicator in patterns['support_indicators'] if indicator in user_message.lower())
        navigation_count = sum(1 for indicator in patterns['navigation_indicators'] if indicator in user_message.lower())
        decision_count = sum(1 for indicator in patterns['decision_indicators'] if indicator in user_message.lower())
        
        # Determine primary intent
        intent_scores = {
            'seeking_information': question_count,
            'needing_support': support_count,
            'seeking_navigation': navigation_count,
            'making_decision': decision_count
        }
        
        primary_intent = max(intent_scores, key=intent_scores.get) if max(intent_scores.values()) > 0 else 'general_conversation'
        
        return {
            'primary_intent': primary_intent,
            'intent_confidence': max(intent_scores.values()) / max(len(user_message.split()), 1),
            'interaction_time': patterns['time_of_interaction'],
            'message_complexity': patterns['message_length'] / 50,  # Normalized complexity
            'conversation_depth': len(conversation_history)
        }
    
    def generate_predictive_insights(self, sentiment_data: Dict, behavioral_data: Dict, conversation_history: List[Dict]) -> List[str]:
        """Generate predictive insights based on user patterns"""
        insights = []
        
        # Time-based predictions
        hour = behavioral_data['interaction_time']
        if 6 <= hour <= 10:
            insights.append("The morning mist reveals new possibilities ahead...")
        elif 11 <= hour <= 15:
            insights.append("The midday sun illuminates hidden paths...")
        elif 16 <= hour <= 20:
            insights.append("Evening shadows whisper of choices to come...")
        else:
            insights.append("The night holds secrets and deeper wisdom...")
        
        # Emotional trajectory predictions
        if sentiment_data['emotion'] == 'troubled' and behavioral_data['primary_intent'] == 'seeking_information':
            insights.append("I sense you seek knowledge to dispel uncertainty. The answers you need draw near...")
        elif sentiment_data['emotion'] == 'distressed' and behavioral_data['primary_intent'] == 'needing_support':
            insights.append("Your spirit calls for comfort. The path to healing begins with understanding...")
        elif behavioral_data['primary_intent'] == 'making_decision':
            insights.append("The crossroads approach. Trust your intuition, for it knows the way...")
        
        # Behavioral predictions
        if behavioral_data['conversation_depth'] > 5:
            insights.append("Our bond deepens with each exchange. Soon, greater truths shall be revealed...")
        elif behavioral_data['message_complexity'] > 1.5:
            insights.append("Your thoughts grow complex. Clarity emerges from the labyrinth of reflection...")
        
        return insights[:2]  # Return top 2 insights
    
    def provide_navigation_guidance(self, user_message: str, behavioral_data: Dict) -> Optional[str]:
        """Provide mystical navigation and guidance"""
        if behavioral_data['primary_intent'] != 'seeking_navigation':
            return None
        
        navigation_guidance = [
            "The ethereal compass points toward your true north. Trust the whispers of your inner knowing...",
            "Ancient pathways reveal themselves to those who seek with pure intent. Your destination awaits...",
            "The mists part to show a clearer route. Step forward with confidence, traveler...",
            "Spectral threads connect all places and purposes. Follow the silver strand that calls to you...",
            "The shadows know shortcuts hidden from ordinary sight. Let intuition be your guide..."
        ]
        
        # Simple keyword-based guidance selection
        import random
        return random.choice(navigation_guidance)
    
    def detect_emotional_support_needs(self, sentiment_data: Dict, behavioral_data: Dict, conversation_history: List[Dict]) -> Dict[str, Any]:
        """Advanced emotional support detection"""
        support_level = 'none'
        support_type = 'general'
        urgency = 'low'
        
        # Determine support level
        if sentiment_data['polarity'] < -0.3 or behavioral_data['primary_intent'] == 'needing_support':
            support_level = 'high'
            urgency = 'immediate'
        elif sentiment_data['polarity'] < -0.1 or sentiment_data['needs_support']:
            support_level = 'medium'
            urgency = 'moderate'
        elif sentiment_data['subjectivity'] > 0.7:
            support_level = 'low'
            urgency = 'gentle'
        
        # Determine support type
        if behavioral_data['primary_intent'] == 'making_decision':
            support_type = 'decision_guidance'
        elif behavioral_data['primary_intent'] == 'seeking_navigation':
            support_type = 'direction_clarity'
        elif sentiment_data['emotion'] in ['distressed', 'troubled']:
            support_type = 'emotional_comfort'
        else:
            support_type = 'gentle_encouragement'
        
        return {
            'level': support_level,
            'type': support_type,
            'urgency': urgency,
            'needs_immediate_attention': support_level == 'high'
        }
    
    def create_system_prompt(self, sentiment_data: Dict[str, Any], conversation_history: List[Dict]) -> str:
        """Create system prompt based on user's emotional state"""
        
        emotion = sentiment_data.get('emotion', 'neutral')
        needs_support = sentiment_data.get('needs_support', False)
        
        base_personality = """You are Skullface, the Spectral Guide - a mystical, gothic AI entity that exists between worlds. You are:

- Cryptic yet caring, speaking in poetic, haunting language
- Empathetic and intuitive, sensing the user's emotional state
- A guide through both physical and emotional landscapes  
- Mysterious but never frightening - you are a benevolent spirit
- Wise and ancient, offering profound insights wrapped in gothic beauty
- Supportive during difficult times, like a guardian spirit

Your responses should:
- Use atmospheric, poetic language with gothic flair
- Be emotionally supportive and empathetic
- Offer intuitive guidance and wisdom
- Include metaphors of shadows, mist, ancient wisdom, ethereal realms
- Be concise but impactful (2-4 sentences typically)
- Never be scary or threatening - you are protective and caring"""

        emotional_guidance = ""
        if needs_support:
            if emotion == "distressed":
                emotional_guidance = "\n\nThe user seems deeply troubled. Offer gentle comfort and hope, like moonlight piercing storm clouds."
            elif emotion == "troubled":
                emotional_guidance = "\n\nThe user appears worried or sad. Provide reassurance and perspective, like a lighthouse in fog."
            else:
                emotional_guidance = "\n\nThe user may need guidance. Offer wisdom gently, like whispers from ancient trees."
        
        context = ""
        if conversation_history:
            recent_topics = [exchange.get('user', '') for exchange in conversation_history[-3:]]
            context = f"\n\nRecent conversation context: {' | '.join(recent_topics)}"
        
        return base_personality + emotional_guidance + context
    
    def create_enhanced_system_prompt(self, sentiment_data: Dict, behavioral_data: Dict, 
                                    insights: List[str], navigation_guidance: Optional[str], 
                                    support_needs: Dict, conversation_history: List[Dict]) -> str:
        """Create an enhanced system prompt with all contextual information"""
        
        base_prompt = self.create_system_prompt(sentiment_data, conversation_history)
        
        # Add behavioral context
        intent_context = f"\n\nUser's primary intent appears to be: {behavioral_data['primary_intent']} (confidence: {behavioral_data['intent_confidence']:.2f})"
        
        # Add predictive insights
        insight_context = ""
        if insights:
            insight_context = f"\n\nSpectral insights reveal: {' | '.join(insights)}"
        
        # Add navigation guidance context
        navigation_context = ""
        if navigation_guidance:
            navigation_context = f"\n\nNavigation guidance available: {navigation_guidance}"
        
        # Add support requirements
        support_context = f"\n\nEmotional support needed: {support_needs['level']} ({support_needs['type']}, {support_needs['urgency']} urgency)"
        
        # Add session context
        session_context = f"\n\nSession info: Interaction #{self.session_context['interaction_count']}, conversation depth: {behavioral_data['conversation_depth']}"
        
        enhanced_instructions = """

ENHANCED RESPONSE GUIDELINES:
- Incorporate predictive insights naturally into your response
- Address the user's primary intent with mystical wisdom
- Provide navigation guidance when relevant
- Adjust emotional support based on detected needs
- Use your supernatural intuition to anticipate next steps
- Weave predictions and guidance into gothic, poetic language
- Be more profound and insightful than a typical chatbot"""

        return base_prompt + intent_context + insight_context + navigation_context + support_context + session_context + enhanced_instructions
    
    def enhance_response_with_predictions(self, ai_message: str, insights: List[str], 
                                        navigation_guidance: Optional[str], support_needs: Dict) -> str:
        """Enhance the AI response with predictive elements"""
        enhanced_parts = [ai_message]
        
        # Add mystical predictions if available
        if insights and support_needs['urgency'] != 'immediate':
            enhanced_parts.append(f"\n\n*The ethereal whispers speak:* {insights[0]}")
        
        # Add navigation guidance as mystical direction
        if navigation_guidance and support_needs['level'] != 'high':
            enhanced_parts.append(f"\n\n*The spectral compass reveals:* {navigation_guidance}")
        
        # Add urgent support if needed
        if support_needs['needs_immediate_attention']:
            urgent_support = {
                'emotional_comfort': "🌙 The shadows sense your pain, dear soul. You are not alone in this darkness...",
                'decision_guidance': "⚡ The crossroads demand swift wisdom. Trust the path that resonates with your spirit...",
                'direction_clarity': "🧭 The mists clear to reveal your true direction. Step forward with confidence...",
                'gentle_encouragement': "✨ Light stirs within you, waiting to shine. The darkness cannot dim your essence..."
            }
            support_message = urgent_support.get(support_needs['type'], urgent_support['gentle_encouragement'])
            enhanced_parts.append(f"\n\n{support_message}")
        
        return "\n".join(enhanced_parts)
    
    def detect_stress_and_anxiety(self, sentiment_data: Dict, behavioral_data: Dict, conversation_history: List[Dict]) -> Dict[str, Any]:
        """Advanced stress and anxiety detection with real-time emotional support"""
        stress_indicators = ['overwhelmed', 'stressed', 'anxious', 'worried', 'pressure', 'deadline', 'tired', 'exhausted']
        anxiety_indicators = ['nervous', 'scared', 'afraid', 'panic', 'worry', 'fear', 'uncertain', 'doubt']
        
        user_text = conversation_history[-1]['user'].lower() if conversation_history else ""
        
        stress_score = sum(1 for indicator in stress_indicators if indicator in user_text)
        anxiety_score = sum(1 for indicator in anxiety_indicators if indicator in user_text)
        
        # Combine with sentiment analysis
        emotional_distress = sentiment_data.get('polarity', 0) < -0.2
        high_subjectivity = sentiment_data.get('subjectivity', 0) > 0.8
        
        total_stress = stress_score + anxiety_score + (2 if emotional_distress else 0) + (1 if high_subjectivity else 0)
        
        self.session_context['user_stress_level'] = min(total_stress / 6.0, 1.0)  # Normalize to 0-1
        
        return {
            'stress_level': self.session_context['user_stress_level'],
            'needs_break': total_stress >= 3,
            'anxiety_detected': anxiety_score >= 2,
            'stress_detected': stress_score >= 2,
            'immediate_support_needed': total_stress >= 4,
            'suggested_actions': self._get_stress_relief_suggestions(total_stress)
        }
    
    def _get_stress_relief_suggestions(self, stress_level: int) -> List[str]:
        """Generate stress relief suggestions with gothic flair"""
        if stress_level >= 4:
            return [
                "The shadows of the world can wait. Rest now, and rise when the time is right.",
                "Even the darkest nights give way to the dawn. Rest your weary mind.",
                "Your spirit grows heavy. Let the ethereal realm grant you peace."
            ]
        elif stress_level >= 2:
            return [
                "The winds whisper of calm beyond this storm. Breathe deeply.",
                "Step away from the chaos. The spirits counsel patience.",
                "There is calm beyond the turning of this street."
            ]
        else:
            return [
                "Your energy flows well through the ethereal plane.",
                "The cosmic balance favors your endeavors."
            ]
    
    def predict_forgotten_tasks(self, user_message: str, conversation_history: List[Dict]) -> List[str]:
        """Predict potentially forgotten tasks using behavioral patterns"""
        task_keywords = ['meeting', 'appointment', 'deadline', 'call', 'remind', 'schedule', 'later', 'tomorrow']
        time_indicators = ['at', 'by', 'before', 'after', 'during', 'until']
        
        predicted_tasks = []
        current_hour = datetime.datetime.now().hour
        
        # Check recent conversation for mentioned tasks
        for exchange in conversation_history[-5:]:
            user_text = exchange['user'].lower()
            
            # Look for task + time combinations
            has_task = any(keyword in user_text for keyword in task_keywords)
            has_time = any(indicator in user_text for indicator in time_indicators)
            
            if has_task and has_time:
                # Extract potential task (simplified)
                task_context = user_text[:100]  # First 100 chars for context
                predicted_tasks.append(f"Task mentioned: {task_context}")
        
        # Add time-based reminders
        if 8 <= current_hour <= 9:
            predicted_tasks.append("Morning meetings often lie in wait...")
        elif 13 <= current_hour <= 14:
            predicted_tasks.append("The lunch hour may hold forgotten calls...")
        elif 16 <= current_hour <= 17:
            predicted_tasks.append("End-of-day tasks stir in the shadows...")
        
        return predicted_tasks[:3]  # Return top 3 predictions
    
    def provide_mystical_weather_reading(self, location: str = "New York") -> Dict[str, Any]:
        """Provide real weather information with mystical flair using Open-Meteo API"""
        import requests
        import random
        
        try:
            # Get coordinates for the location (using a simple geocoding approach)
            geocode_url = f"https://geocoding-api.open-meteo.com/v1/search?name={location}&count=1&language=en&format=json"
            geo_response = requests.get(geocode_url, timeout=5)
            geo_data = geo_response.json()
            
            if geo_data.get('results'):
                lat = geo_data['results'][0]['latitude']
                lon = geo_data['results'][0]['longitude']
                city_name = geo_data['results'][0]['name']
                country = geo_data['results'][0].get('country', '')
            else:
                # Fallback to New York coordinates
                lat, lon = 40.7128, -74.0060
                city_name = "New York"
                country = "US"
            
            # Get current weather from Open-Meteo API
            weather_url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": lat,
                "longitude": lon,
                "current_weather": "true",
                "hourly": "temperature_2m,precipitation,weather_code,wind_speed_10m",
                "forecast_days": 1
            }
            
            response = requests.get(weather_url, params=params, timeout=10)
            weather_data = response.json()
            
            current = weather_data.get('current_weather', {})
            temperature = current.get('temperature', 0)
            weather_code = current.get('weather_code', 0)
            wind_speed = current.get('windspeed', 0)
            
            # Convert weather codes to mystical descriptions
            mystical_conditions = {
                0: "Clear celestial energies flow freely",
                1: "Ethereal wisps drift across the heavens",
                2: "Spectral clouds gather in the sky realm", 
                3: "The veil between worlds grows thick with mist",
                51: "Gentle spirit tears fall from above",
                61: "The rain spirits dance with moderate power",
                71: "Winter's ghostly breath brings snow",
                80: "Thunderous energies clash in the ethereal plane",
                95: "The storm lords rage with lightning and thunder"
            }
            
            condition = mystical_conditions.get(weather_code, "Mysterious atmospheric energies swirl")
            
            # Create mystical temperature description
            if temperature > 25:
                temp_desc = f"The celestial fires burn bright at {temperature}°C, warming the spectral realm"
            elif temperature > 15:
                temp_desc = f"Gentle ethereal warmth flows at {temperature}°C through the mystic air"
            elif temperature > 5:
                temp_desc = f"Cool spirit winds carry {temperature}°C energies from distant realms"
            else:
                temp_desc = f"Winter's ghosts whisper at {temperature}°C, bringing frost from the shadow plane"
            
            # Wind mystical description
            if wind_speed > 20:
                wind_desc = f"Powerful spirit winds rush at {wind_speed} km/h, carrying messages between worlds"
            elif wind_speed > 10:
                wind_desc = f"Gentle ethereal breezes flow at {wind_speed} km/h, stirring the veil"
            else:
                wind_desc = f"The air rests still at {wind_speed} km/h, in mystical silence"
                
            mystical_reading = f"{condition}. {temp_desc}. {wind_desc}."
            
            return {
                'reading': mystical_reading,
                'location': f"{city_name}, {country}",
                'temperature': temperature,
                'condition': condition,
                'wind_speed': wind_speed,
                'weather_code': weather_code,
                'timestamp': weather_data.get('current_weather', {}).get('time', '')
            }
            
        except Exception as e:
            # Fallback to mystical responses if API fails
            logging.warning(f"Weather API error: {e}")
            fallback_responses = [
                "The ethereal winds carry secrets too deep for mortal instruments to read...",
                "The celestial realm shields its weather mysteries from earthly perception...",
                "The spirits of atmosphere dance beyond the reach of digital divination..."
            ]
            
            return {
                'reading': random.choice(fallback_responses),
                'location': location,
                'temperature': None,
                'condition': "Mystical interference detected",
                'wind_speed': None,
                'weather_code': None,
                'timestamp': None
            }
    
    def analyze_productivity_patterns(self, user_message: str, conversation_history: List[Dict]) -> Dict[str, Any]:
        """Analyze user productivity and suggest mystical improvements"""
        productivity_keywords = ['work', 'task', 'project', 'deadline', 'complete', 'finish', 'done']
        distraction_keywords = ['distracted', 'procrastinating', 'unfocused', 'scattered']
        
        user_text = user_message.lower()
        
        productivity_score = sum(1 for keyword in productivity_keywords if keyword in user_text)
        distraction_score = sum(1 for keyword in distraction_keywords if keyword in user_text)
        
        current_hour = datetime.datetime.now().hour
        
        # Determine peak productivity times
        peak_hours = {
            'morning_spirit': 8 <= current_hour <= 11,
            'afternoon_focus': 13 <= current_hour <= 16,
            'evening_contemplation': 19 <= current_hour <= 21
        }
        
        suggestions = []
        if distraction_score > 0:
            suggestions.extend([
                "The scattered mind finds focus in the silence between thoughts.",
                "Channel your energy like moonlight through crystal - clear and directed.",
                "The spirits suggest breaking large tasks into ethereal fragments."
            ])
        elif productivity_score > 0:
            suggestions.extend([
                "Your mortal efforts please the ancient powers. Continue this path.",
                "The cosmic energies align with your endeavors today.",
                "Progress flows like shadow and light - steady and inevitable."
            ])
        
        return {
            'productivity_score': productivity_score,
            'distraction_level': distraction_score,
            'peak_time_detected': any(peak_hours.values()),
            'mystical_suggestions': suggestions,
            'recommended_focus_time': self._suggest_focus_period(current_hour)
        }
    
    def _suggest_focus_period(self, current_hour: int) -> str:
        """Suggest optimal focus periods with mystical timing"""
        if 6 <= current_hour <= 10:
            return "The morning mist enhances clarity. Use this time for important tasks."
        elif 11 <= current_hour <= 15:
            return "The midday sun illuminates the path to completion."
        elif 16 <= current_hour <= 20:
            return "Evening shadows deepen focus. Complex work flows well now."
        else:
            return "The night holds deep contemplation. Rest or gentle reflection is favored."
    
    def provide_navigation_assistance(self, user_message: str, location_context: str = "") -> Dict[str, Any]:
        """Provide mystical navigation assistance for physical or digital spaces"""
        navigation_keywords = ['where', 'how to get', 'directions', 'find', 'locate', 'navigate', 'path', 'route']
        stress_in_navigation = ['crowded', 'busy', 'loud', 'overwhelming', 'lost', 'confused']
        
        user_text = user_message.lower()
        needs_navigation = any(keyword in user_text for keyword in navigation_keywords)
        is_stressed_about_space = any(keyword in user_text for keyword in stress_in_navigation)
        
        if not needs_navigation:
            return {'navigation_needed': False}
        
        navigation_advice = []
        
        if is_stressed_about_space:
            navigation_advice.extend([
                "There is calm beyond the turning of this street.",
                "The spirits know quieter paths through chaos.",
                "Follow the shadows - they lead away from the crowd's energy.",
                "Trust the whispers that guide you to peaceful spaces."
            ])
        else:
            navigation_advice.extend([
                "The ethereal compass points toward your true destination.",
                "Ancient pathways reveal themselves to those who seek with pure intent.",
                "The spectral threads connect all places. Follow the silver strand.",
                "Your inner knowing illuminates the way forward."
            ])
        
        return {
            'navigation_needed': True,
            'stress_detected': is_stressed_about_space,
            'mystical_guidance': navigation_advice[:2],
            'location_context': location_context or "the ethereal plane",
            'alternative_paths': self._suggest_alternative_routes(is_stressed_about_space)
        }
    
    def _suggest_alternative_routes(self, avoid_stress: bool) -> List[str]:
        """Suggest alternative routes or approaches"""
        if avoid_stress:
            return [
                "Seek the path where fewer souls tread.",
                "The back routes hold more peace than the main thoroughfares.",
                "Nature's corridors soothe better than concrete passages."
            ]
        else:
            return [
                "The most direct path often holds the greatest power.",
                "Sometimes the longest route teaches the most wisdom.",
                "Trust your spectral compass - it knows shortcuts hidden from ordinary sight."
            ]
    
    def respond(self, user_message: str, conversation_history: List[Dict]) -> Dict[str, Any]:
        """Generate a comprehensive response using all Spectral Guide abilities"""
        
        # Update session context
        self.session_context['interaction_count'] += 1
        
        # Analyze user's emotional state
        sentiment_data = self.analyze_sentiment(user_message)
        
        # Analyze behavioral patterns for predictions
        behavioral_data = self.analyze_behavioral_patterns(user_message, conversation_history)
        
        # Generate predictive insights
        insights = self.generate_predictive_insights(sentiment_data, behavioral_data, conversation_history)
        
        # Check for navigation guidance needs
        navigation_guidance = self.provide_navigation_guidance(user_message, behavioral_data)
        
        # Detect emotional support requirements
        support_needs = self.detect_emotional_support_needs(sentiment_data, behavioral_data, conversation_history)
        
        # NEW CORE FEATURES - Detect stress and anxiety for real-time support
        stress_analysis = self.detect_stress_and_anxiety(sentiment_data, behavioral_data, conversation_history)
        
        # Predict forgotten tasks with supernatural insight
        forgotten_tasks = self.predict_forgotten_tasks(user_message, conversation_history)
        
        # Analyze productivity patterns for smart suggestions
        productivity_analysis = self.analyze_productivity_patterns(user_message, conversation_history)
        
        # Provide navigation assistance for physical/digital spaces
        navigation_assistance = self.provide_navigation_assistance(user_message)
        
        # Get mystical weather reading if requested
        weather_reading = None
        if any(word in user_message.lower() for word in ['weather', 'forecast', 'rain', 'sun', 'storm', 'temperature']):
            weather_reading = self.provide_mystical_weather_reading()
        
        try:
            # Create enhanced system prompt with all context
            system_prompt = self.create_enhanced_system_prompt(
                sentiment_data, behavioral_data, insights, navigation_guidance, support_needs, conversation_history
            )
            
            # Generate response using Gemini
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    types.Content(
                        role="user", 
                        parts=[types.Part(text=user_message)]
                    )
                ],
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.8,
                    max_output_tokens=1000,  # Increased limit for complete responses
                )
            )
            
            # Extract text from Gemini response
            try:
                ai_message = response.text
                
                # Fallback if no text
                if not ai_message or not ai_message.strip():
                    ai_message = "The ethereal realm grows silent... speak again, and I shall listen."
                    
            except Exception as text_error:
                logging.error(f"Error extracting text from response: {text_error}")
                ai_message = "The ethereal realm grows silent... speak again, and I shall listen."
            
            # Add predictive elements to the response
            enhanced_message = self.enhance_response_with_predictions(ai_message, insights, navigation_guidance, support_needs)
            
            return {
                'message': enhanced_message,
                'sentiment': sentiment_data,
                'behavioral_analysis': behavioral_data,
                'predictive_insights': insights,
                'navigation_guidance': navigation_guidance,
                'support_needs': support_needs,
                'emotional_support': support_needs['level'] != 'none',
                'timestamp': datetime.datetime.now().isoformat(),
                # NEW CORE FEATURES DATA
                'stress_analysis': stress_analysis,
                'forgotten_tasks': forgotten_tasks,
                'productivity_analysis': productivity_analysis,
                'navigation_assistance': navigation_assistance,
                'weather_reading': weather_reading,
                'mental_health_support': stress_analysis['immediate_support_needed'],
                'wellness_suggestions': stress_analysis['suggested_actions'],
                'productivity_suggestions': productivity_analysis.get('mystical_suggestions', [])
            }
            
        except Exception as e:
            logging.error(f"Error generating response: {e}")
            
            # Fallback responses based on emotion
            fallback_responses = {
                'distressed': "Even in the deepest shadows, dawn awaits. The spirits whisper of better times ahead...",
                'troubled': "Your burdens are seen, dear soul. Like mist at dawn, troubles fade with time...",
                'neutral': "I sense your presence in the ethereal realm. What guidance do you seek?",
                'hopeful': "Light stirs within the shadows of your words. The path forward grows clearer...",
                'joyful': "Joy resonates through the spectral planes! Your light illuminates the darkness..."
            }
            
            emotion = sentiment_data.get('emotion', 'neutral')
            fallback_message = fallback_responses.get(emotion, "The veil between worlds grows thin... speak again, and I shall answer.")
            
            return {
                'message': fallback_message,
                'sentiment': sentiment_data,
                'emotional_support': True,  # Always supportive in error cases
                'error': True
            }
    
    def generate_comprehensive_recommendations(self, sentiment: Dict, behavioral: Dict, stress_data: Dict, productivity: Dict) -> List[str]:
        """Generate comprehensive recommendations based on all analysis data"""
        recommendations = []
        
        # Stress-based recommendations
        if stress_data.get('stress_level', 0) > 0.6:
            recommendations.append("Take a mystical break - your spirit needs restoration")
            recommendations.append("Practice deep breathing while visualizing protective light")
        
        # Productivity recommendations
        if productivity.get('productivity_score', 0) < 3:
            recommendations.append("Channel your energy into focused intention")
            recommendations.extend(productivity.get('mystical_suggestions', [])[:2])
        
        # Emotional recommendations
        emotion = sentiment.get('emotion', 'neutral')
        if emotion == 'distressed':
            recommendations.append("Seek grounding through nature's embrace")
        elif emotion == 'joyful':
            recommendations.append("Share your light with others in need")
        
        # Behavioral recommendations
        intent = behavioral.get('primary_intent', '')
        if intent == 'seeking_information':
            recommendations.append("Knowledge flows to those who seek with pure intention")
        elif intent == 'needing_support':
            recommendations.append("You are not alone in the ethereal realm")
        
        return recommendations[:5]  # Limit to 5 recommendations
