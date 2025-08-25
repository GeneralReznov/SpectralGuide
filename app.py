import os
import logging
import datetime
from flask import Flask, render_template, request, session, redirect, url_for, flash, jsonify
from spectral_guide import SpectralGuide

# Initialize voice interface (with fallback if not available)
try:
    from voice_interface import voice_interface, initialize_voice_interface
    voice_status = voice_interface.get_voice_status()
    logging.info(f"Voice interface initialized: {voice_status}")
except Exception as e:
    logging.warning(f"Voice interface not available: {e}")
    voice_interface = None
    voice_status = {'tts_available': False, 'stt_available': False}

# Set up logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "spectral_secret_key_fallback")

# Initialize the Spectral Guide
spectral_guide = SpectralGuide()

@app.route('/')
def index():
    """Immersive landing page"""
    return render_template('landing.html')

@app.route('/chat-interface')
def chat_interface():
    """Main chat interface"""
    if 'conversation' not in session:
        session['conversation'] = []
    return render_template('chat_interface.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages with AJAX support"""
    if 'conversation' not in session:
        session['conversation'] = []
    
    # Support both form data and JSON
    if request.is_json:
        user_message = request.json.get('message', '').strip()
    else:
        user_message = request.form.get('message', '').strip()
    
    if not user_message:
        if request.is_json:
            return jsonify({'error': 'Please enter a message'}), 400
        flash('Please enter a message', 'error')
        return redirect(url_for('chat_interface'))
    
    try:
        # Get response from Spectral Guide
        ai_response = spectral_guide.respond(user_message, session['conversation'])
        
        # Add to conversation history with enhanced data including NEW CORE FEATURES
        conversation_entry = {
            'user': user_message,
            'ai': ai_response['message'],
            'sentiment': ai_response['sentiment'],
            'behavioral_analysis': ai_response.get('behavioral_analysis', {}),
            'predictive_insights': ai_response.get('predictive_insights', []),
            'navigation_guidance': ai_response.get('navigation_guidance'),
            'support_needs': ai_response.get('support_needs', {}),
            'emotional_support': ai_response.get('emotional_support', False),
            'timestamp': ai_response.get('timestamp'),
            # NEW CORE FEATURES
            'stress_analysis': ai_response.get('stress_analysis', {}),
            'forgotten_tasks': ai_response.get('forgotten_tasks', []),
            'productivity_analysis': ai_response.get('productivity_analysis', {}),
            'navigation_assistance': ai_response.get('navigation_assistance', {}),
            'weather_reading': ai_response.get('weather_reading'),
            'mental_health_support': ai_response.get('mental_health_support', False),
            'wellness_suggestions': ai_response.get('wellness_suggestions', []),
            'productivity_suggestions': ai_response.get('productivity_suggestions', [])
        }
        
        session['conversation'].append(conversation_entry)
        
        # Keep conversation history manageable (last 20 exchanges)
        if len(session['conversation']) > 20:
            session['conversation'] = session['conversation'][-20:]
        
        session.modified = True
        
        # Return JSON response for AJAX
        if request.is_json:
            return jsonify({
                'success': True,
                'ai_response': ai_response['message'],
                'conversation_entry': conversation_entry
            })
        
    except Exception as e:
        logging.error(f"Error in chat: {str(e)}")
        if request.is_json:
            return jsonify({'error': 'The spirits are restless... Please try again.'}), 500
        flash('The spirits are restless... Please try again.', 'error')
    
    return redirect(url_for('chat_interface'))

@app.route('/clear')
def clear_conversation():
    """Clear conversation history"""
    session.pop('conversation', None)
    flash('The echoes fade into silence...', 'info')
    return redirect(url_for('chat_interface'))


@app.route('/speak', methods=['POST'])
def speak_text():
    """Text-to-speech endpoint"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        if not voice_interface:
            return jsonify({'error': 'Voice interface not available'}), 400
        
        # Speak the text
        success = voice_interface.speak_mystical(text)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Text spoken successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to speak text'
            })
            
    except Exception as e:
        logging.error(f"TTS error: {e}")
        return jsonify({'error': 'Text-to-speech failed'}), 500

@app.route('/listen', methods=['POST'])
def listen_for_speech():
    """Speech-to-text endpoint"""
    try:
        if not voice_interface:
            return jsonify({'error': 'Voice interface not available'}), 400
        
        # Listen for speech input
        recognized_text = voice_interface.listen_once(timeout=5.0)
        
        if recognized_text:
            return jsonify({
                'success': True,
                'text': recognized_text,
                'message': 'Speech recognized successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'No speech detected or speech was unclear'
            })
            
    except Exception as e:
        logging.error(f"Speech recognition error: {e}")
        return jsonify({'error': 'Speech recognition failed'}), 500

@app.route('/predict', methods=['POST'])
def get_prediction():
    """Get predictive insights from Skullface"""
    user_message = request.form.get('message', '').strip()
    if not user_message:
        return {'error': 'No message provided'}, 400
    
    try:
        behavioral_data = spectral_guide.analyze_behavioral_patterns(user_message, session.get('conversation', []))
        sentiment_data = spectral_guide.analyze_sentiment(user_message)
        insights = spectral_guide.generate_predictive_insights(sentiment_data, behavioral_data, session.get('conversation', []))
        
        return {
            'insights': insights,
            'primary_intent': behavioral_data['primary_intent'],
            'emotional_state': sentiment_data['emotion'],
            'mystical_reading': f"The ethereal realm reveals: {behavioral_data['primary_intent']} energy surrounds you..."
        }
    except Exception as e:
        logging.error(f"Prediction error: {str(e)}")
        return {'error': 'The spirits are unclear at this moment...'}, 500

@app.route('/navigation', methods=['POST'])
def get_navigation():
    """Get navigation guidance from Skullface"""
    user_message = request.form.get('message', '').strip()
    location_context = request.form.get('context', '').strip()
    
    if not user_message:
        return {'error': 'No guidance request provided'}, 400
    
    try:
        behavioral_data = spectral_guide.analyze_behavioral_patterns(user_message, session.get('conversation', []))
        navigation_guidance = spectral_guide.provide_navigation_guidance(user_message, behavioral_data)
        
        guidance_response = {
            'guidance': navigation_guidance or "The path ahead remains shrouded in mist...",
            'intent_detected': behavioral_data['primary_intent'],
            'mystical_compass': "The spectral threads point toward your true destination...",
            'context': location_context or "ethereal realm"
        }
        
        return guidance_response
    except Exception as e:
        logging.error(f"Navigation error: {str(e)}")
        return {'error': 'The ethereal compass spins wildly...'}, 500

@app.route('/emotional_support')
def emotional_support():
    """Emotional support dashboard"""
    if 'conversation' not in session:
        session['conversation'] = []
    
    # Analyze overall emotional journey
    emotions = []
    support_events = []
    
    for exchange in session['conversation']:
        if 'sentiment' in exchange:
            emotions.append({
                'emotion': exchange['sentiment'].get('emotion', 'neutral'),
                'polarity': exchange['sentiment'].get('polarity', 0),
                'timestamp': exchange.get('timestamp', 'unknown')
            })
        
        if exchange.get('emotional_support'):
            support_events.append({
                'message': exchange['ai'][:100] + '...' if len(exchange['ai']) > 100 else exchange['ai'],
                'support_type': exchange.get('support_needs', {}).get('type', 'general'),
                'timestamp': exchange.get('timestamp', 'unknown')
            })
    
    return render_template('emotional_support.html', 
                         emotions=emotions, 
                         support_events=support_events,
                         total_interactions=len(session['conversation']))

@app.route('/insights')
def insights_dashboard():
    """Predictive insights dashboard"""
    if 'conversation' not in session:
        session['conversation'] = []
    
    # Collect all insights from conversation history
    all_insights = []
    behavioral_patterns = {}
    
    for exchange in session['conversation']:
        if 'predictive_insights' in exchange and exchange['predictive_insights']:
            all_insights.extend(exchange['predictive_insights'])
        
        if 'behavioral_analysis' in exchange:
            behavior = exchange['behavioral_analysis']
            intent = behavior.get('primary_intent', 'unknown')
            behavioral_patterns[intent] = behavioral_patterns.get(intent, 0) + 1
    
    return render_template('insights.html', 
                         insights=all_insights[-10:],  # Last 10 insights
                         behavioral_patterns=behavioral_patterns,
                         session_data=spectral_guide.session_context)

@app.route('/mystical_reading')
def mystical_reading():
    """Full mystical reading of user's spiritual state"""
    if 'conversation' not in session or not session['conversation']:
        flash('Speak with the Spectral Guide first to receive a reading...', 'info')
        return redirect(url_for('chat_interface'))
    
    # Analyze entire conversation for deep insights
    recent_exchanges = session['conversation'][-5:]  # Last 5 exchanges
    
    overall_sentiment = 0
    dominant_emotions = {}
    support_patterns = {}
    
    for exchange in recent_exchanges:
        if 'sentiment' in exchange:
            overall_sentiment += exchange['sentiment'].get('polarity', 0)
            emotion = exchange['sentiment'].get('emotion', 'neutral')
            dominant_emotions[emotion] = dominant_emotions.get(emotion, 0) + 1
        
        if 'support_needs' in exchange:
            support_type = exchange['support_needs'].get('type', 'none')
            support_patterns[support_type] = support_patterns.get(support_type, 0) + 1
    
    overall_sentiment = overall_sentiment / max(len(recent_exchanges), 1)
    
    # Generate mystical reading
    reading = {
        'spiritual_alignment': 'balanced' if abs(overall_sentiment) < 0.2 else ('positive' if overall_sentiment > 0 else 'seeking_balance'),
        'dominant_emotion': max(dominant_emotions, key=dominant_emotions.get) if dominant_emotions else 'neutral',
        'support_archetype': max(support_patterns, key=support_patterns.get) if support_patterns else 'seeker',
        'mystical_message': generate_mystical_reading(overall_sentiment, dominant_emotions, support_patterns),
        'session_depth': len(session['conversation'])
    }
    
    return render_template('mystical_reading.html', reading=reading)

def generate_mystical_reading(sentiment, emotions, support_patterns):
    """Generate a mystical reading based on conversation analysis"""
    readings = {
        'positive_balanced': "Your spirit radiates harmonious light. The ethereal realm recognizes your inner strength and guides you toward greater wisdom.",
        'positive_seeking': "Joy flows through your being like starlight through crystal. The universe conspires to manifest your highest aspirations.",
        'negative_balanced': "Though shadows currently cloud your path, ancient wisdom stirs within. Transformation approaches on silent wings.",
        'negative_seeking': "The dark night of the soul teaches profound lessons. From these depths, your phoenix spirit shall rise renewed.",
        'neutral_balanced': "You exist in perfect equilibrium between realms. This sacred pause prepares you for the next phase of your journey.",
        'neutral_seeking': "The mists part slowly, revealing glimpses of your destined path. Patience and intuition shall be your faithful guides."
    }
    
    state = 'balanced' if abs(sentiment) < 0.3 else 'seeking'
    polarity = 'positive' if sentiment > 0.1 else ('negative' if sentiment < -0.1 else 'neutral')
    
    return readings.get(f"{polarity}_{state}", "The ethereal realm holds secrets yet to be revealed...")

@app.route('/wellness')
def wellness_dashboard():
    """Mental health and wellness dashboard - NEW CORE FEATURE"""
    if 'conversation' not in session:
        session['conversation'] = []
    
    # Analyze wellness patterns from conversation history
    stress_events = []
    wellness_suggestions = []
    productivity_insights = []
    
    for exchange in session['conversation']:
        if 'stress_analysis' in exchange and exchange['stress_analysis']:
            stress_data = exchange['stress_analysis']
            if stress_data.get('stress_level', 0) > 0.3:
                stress_events.append({
                    'level': stress_data['stress_level'],
                    'needs_break': stress_data.get('needs_break', False),
                    'anxiety_detected': stress_data.get('anxiety_detected', False),
                    'timestamp': exchange.get('timestamp', 'unknown'),
                    'suggestions': stress_data.get('suggested_actions', [])
                })
        
        if 'wellness_suggestions' in exchange and exchange['wellness_suggestions']:
            wellness_suggestions.extend(exchange['wellness_suggestions'])
        
        if 'productivity_analysis' in exchange and exchange['productivity_analysis']:
            prod_data = exchange['productivity_analysis']
            if prod_data.get('mystical_suggestions'):
                productivity_insights.extend(prod_data['mystical_suggestions'])
    
    # Calculate overall wellness score
    avg_stress = sum(event['level'] for event in stress_events) / max(len(stress_events), 1) if stress_events else 0
    wellness_score = max(0, 1 - avg_stress)  # Convert stress to wellness (0-1)
    
    return render_template('wellness.html', 
                         stress_events=stress_events[-10:],  # Last 10 stress events
                         wellness_suggestions=list(set(wellness_suggestions[-15:])),  # Unique suggestions
                         productivity_insights=list(set(productivity_insights[-10:])),
                         wellness_score=wellness_score,
                         total_interactions=len(session['conversation']))

@app.route('/tasks')
def task_reminder_dashboard():
    """Task prediction and reminder dashboard - NEW CORE FEATURE"""
    if 'conversation' not in session:
        session['conversation'] = []
    
    # Collect all predicted tasks
    all_forgotten_tasks = []
    
    for exchange in session['conversation']:
        if 'forgotten_tasks' in exchange and exchange['forgotten_tasks']:
            for task in exchange['forgotten_tasks']:
                all_forgotten_tasks.append({
                    'task': task,
                    'timestamp': exchange.get('timestamp', 'unknown'),
                    'urgency': 'high' if 'meeting' in task.lower() or 'deadline' in task.lower() else 'medium'
                })
    
    # Group by urgency
    high_priority = [task for task in all_forgotten_tasks if task['urgency'] == 'high']
    medium_priority = [task for task in all_forgotten_tasks if task['urgency'] == 'medium']
    
    return render_template('tasks.html',
                         high_priority_tasks=high_priority[-5:],  # Last 5 high priority
                         medium_priority_tasks=medium_priority[-10:],  # Last 10 medium priority
                         total_predictions=len(all_forgotten_tasks))

@app.route('/weather')
def mystical_weather():
    """Mystical weather readings with live data - NEW CORE FEATURE"""
    location = request.args.get('location', 'New York')
    weather_data = spectral_guide.provide_mystical_weather_reading(location)
    
    return render_template('weather.html', 
                         weather_data=weather_data,
                         timestamp=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))

@app.route('/productivity')
def productivity_dashboard():
    """Smart productivity dashboard - NEW CORE FEATURE"""
    if 'conversation' not in session:
        session['conversation'] = []
    
    # Analyze productivity patterns
    productivity_data = []
    focus_recommendations = []
    
    for exchange in session['conversation']:
        if 'productivity_analysis' in exchange and exchange['productivity_analysis']:
            prod = exchange['productivity_analysis']
            productivity_data.append({
                'score': prod.get('productivity_score', 0),
                'distraction_level': prod.get('distraction_level', 0),
                'peak_time': prod.get('peak_time_detected', False),
                'timestamp': exchange.get('timestamp', 'unknown'),
                'focus_suggestion': prod.get('recommended_focus_time', '')
            })
            
            if prod.get('mystical_suggestions'):
                focus_recommendations.extend(prod['mystical_suggestions'])
    
    # Calculate average productivity
    avg_productivity = sum(p['score'] for p in productivity_data) / max(len(productivity_data), 1) if productivity_data else 0
    avg_distraction = sum(p['distraction_level'] for p in productivity_data) / max(len(productivity_data), 1) if productivity_data else 0
    
    current_hour = datetime.datetime.now().hour
    current_focus_suggestion = spectral_guide._suggest_focus_period(current_hour)
    
    return render_template('productivity.html',
                         productivity_data=productivity_data[-10:],  # Last 10 entries
                         focus_recommendations=list(set(focus_recommendations[-8:])),
                         avg_productivity=avg_productivity,
                         avg_distraction=avg_distraction,
                         current_focus_suggestion=current_focus_suggestion)

@app.route('/navigation_aid')
def navigation_aid():
    """Physical and digital navigation assistance - NEW CORE FEATURE"""
    if 'conversation' not in session:
        session['conversation'] = []
    
    # Collect navigation assistance data
    navigation_sessions = []
    
    for exchange in session['conversation']:
        if 'navigation_assistance' in exchange and exchange['navigation_assistance']:
            nav = exchange['navigation_assistance']
            if nav.get('navigation_needed'):
                navigation_sessions.append({
                    'guidance': nav.get('mystical_guidance', []),
                    'stress_detected': nav.get('stress_detected', False),
                    'location_context': nav.get('location_context', ''),
                    'alternative_paths': nav.get('alternative_paths', []),
                    'timestamp': exchange.get('timestamp', 'unknown')
                })
    
    return render_template('navigation_aid.html',
                         navigation_sessions=navigation_sessions[-5:],  # Last 5 sessions
                         total_navigation_requests=len(navigation_sessions))

# Voice Interface Routes  
@app.route('/voice/speak', methods=['POST'])
def voice_speak():
    """Text-to-speech endpoint"""
    if not voice_interface:
        return jsonify({'error': 'Voice interface not available'}), 503
    
    text = request.json.get('text', '') if request.is_json else request.form.get('text', '')
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    try:
        success = voice_interface.speak_mystical(text)
        return jsonify({
            'success': success,
            'message': 'Speaking mystical words...' if success else 'Failed to speak'
        })
    except Exception as e:
        logging.error(f"Voice speak error: {e}")
        return jsonify({'error': 'Speech synthesis failed'}), 500

@app.route('/voice/listen', methods=['POST'])
def voice_listen():
    """Speech-to-text endpoint"""
    if not voice_interface:
        return jsonify({'error': 'Voice interface not available'}), 503
    
    timeout = float(request.json.get('timeout', 5.0)) if request.is_json else 5.0
    
    try:
        recognized_text = voice_interface.listen_once(timeout=timeout)
        return jsonify({
            'success': recognized_text is not None,
            'text': recognized_text or '',
            'message': 'Heard your whisper...' if recognized_text else 'No speech detected'
        })
    except Exception as e:
        logging.error(f"Voice listen error: {e}")
        return jsonify({'error': 'Speech recognition failed'}), 500

@app.route('/voice/status')
def voice_status_route():
    """Get voice interface status"""
    if voice_interface:
        status = voice_interface.get_voice_status()
        return jsonify({
            'available': True,
            'status': status
        })
    else:
        return jsonify({
            'available': False,
            'status': voice_status,
            'error': 'Voice interface not initialized'
        })

# Complete Feature Integration Routes
@app.route('/api/comprehensive_analysis', methods=['POST'])
def comprehensive_analysis():
    """Comprehensive analysis combining all features"""
    user_message = request.json.get('message', '') if request.is_json else request.form.get('message', '')
    
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    conversation_history = session.get('conversation', [])
    
    try:
        # Run all analyses
        sentiment = spectral_guide.analyze_sentiment(user_message)
        behavioral = spectral_guide.analyze_behavioral_patterns(user_message, conversation_history)
        stress_data = spectral_guide.detect_stress_and_anxiety(sentiment, behavioral, conversation_history)
        productivity = spectral_guide.analyze_productivity_patterns(user_message, conversation_history)
        navigation = spectral_guide.provide_navigation_assistance(user_message)
        tasks = spectral_guide.predict_forgotten_tasks(user_message, conversation_history)
        weather = spectral_guide.provide_mystical_weather_reading()
        
        return jsonify({
            'comprehensive_analysis': {
                'sentiment': sentiment,
                'behavioral_patterns': behavioral,
                'stress_detection': stress_data,
                'productivity_analysis': productivity,
                'navigation_guidance': navigation,
                'task_predictions': tasks,
                'mystical_weather': weather,
                'voice_available': voice_interface is not None
            }
        })
    except Exception as e:
        logging.error(f"Comprehensive analysis error: {e}")
        return jsonify({'error': 'Analysis failed'}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return {
        'status': 'The Spectral Guide awakens...', 
        'version': '3.0.0',
        'features': [
            'emotional_intelligence', 'predictive_insights', 'navigation_guidance', 'mystical_readings',
            'stress_anxiety_detection', 'task_prediction', 'productivity_analysis', 'wellness_support',
            'navigation_assistance', 'mystical_weather', 'mental_health_support'
        ],
        'session_active': 'conversation' in session and len(session.get('conversation', [])) > 0
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
