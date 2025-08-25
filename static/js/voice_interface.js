/**
 * Enhanced Voice Interface for The Spectral Guide
 * Provides complete browser-based TTS and STT functionality with proper permission handling
 */

class SpectralVoiceInterface {
    constructor() {
        this.isAvailable = false;
        this.ttsAvailable = false;
        this.sttAvailable = false;
        this.isListening = false;
        this.autoSpeak = false;
        
        // Browser Speech APIs
        this.speechRecognition = null;
        this.speechSynthesis = null;
        this.voices = [];
        this.selectedVoice = null;
        
        // Microphone permission status
        this.microphonePermission = 'prompt'; // 'granted', 'denied', 'prompt'
        
        // Fallback to server APIs
        this.serverTTSAvailable = false;
        this.serverSTTAvailable = false;
        
        this.initialize();
    }

    async initialize() {
        try {
            // First, check server capabilities
            await this.checkServerCapabilities();
            
            // Then initialize browser capabilities
            await this.initializeBrowserAPIs();
            await this.checkMicrophonePermission();
            
            this.isAvailable = this.ttsAvailable || this.sttAvailable;
            
            console.log('🔮 Voice Interface Status:', {
                available: this.isAvailable,
                tts: this.ttsAvailable,
                stt: this.sttAvailable,
                browserSTT: this.speechRecognition !== null,
                browserTTS: this.speechSynthesis !== null,
                serverTTS: this.serverTTSAvailable,
                serverSTT: this.serverSTTAvailable,
                micPermission: this.microphonePermission
            });
            
            this.setupVoiceControls();
            this.updateUI();
            
        } catch (error) {
            console.warn('Voice interface initialization failed:', error);
            this.setupFallbackUI();
        }
    }

    async checkServerCapabilities() {
        try {
            const response = await fetch('/voice/status');
            const data = await response.json();
            
            this.serverTTSAvailable = data.status?.tts_available || false;
            this.serverSTTAvailable = data.status?.stt_available || false;
            
        } catch (error) {
            console.warn('Server voice capabilities not available:', error);
            this.serverTTSAvailable = false;
            this.serverSTTAvailable = false;
        }
    }

    async initializeBrowserAPIs() {
        // Initialize Speech Recognition (STT)
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.speechRecognition = new SpeechRecognition();
            
            // Configure speech recognition
            this.speechRecognition.continuous = false;
            this.speechRecognition.interimResults = false;
            this.speechRecognition.lang = 'en-US';
            this.speechRecognition.maxAlternatives = 1;
            
            // Set up event handlers
            this.speechRecognition.onstart = () => {
                console.log('🎤 Speech recognition started');
                this.isListening = true;
                this.updateListeningUI(true);
            };
            
            this.speechRecognition.onend = () => {
                console.log('🎤 Speech recognition ended');
                this.isListening = false;
                this.updateListeningUI(false);
            };
            
            this.speechRecognition.onresult = (event) => {
                const result = event.results[0][0].transcript;
                console.log('🎤 Speech recognized:', result);
                this.handleSpeechResult(result);
            };
            
            this.speechRecognition.onerror = (event) => {
                console.error('🎤 Speech recognition error:', event.error);
                this.isListening = false;
                this.updateListeningUI(false);
                this.handleSpeechError(event.error);
            };
            
            this.sttAvailable = true;
        }
        
        // Initialize Speech Synthesis (TTS)
        if ('speechSynthesis' in window) {
            this.speechSynthesis = window.speechSynthesis;
            
            // Load available voices
            this.loadVoices();
            
            // Handle voices changed event (some browsers load voices asynchronously)
            if (this.speechSynthesis.onvoiceschanged !== undefined) {
                this.speechSynthesis.onvoiceschanged = () => this.loadVoices();
            }
            
            this.ttsAvailable = true;
        }
        
        // Fallback to server TTS if browser TTS not available
        if (!this.ttsAvailable && this.serverTTSAvailable) {
            this.ttsAvailable = true;
        }
    }

    async checkMicrophonePermission() {
        if (!navigator.permissions) {
            console.warn('Permissions API not supported');
            return;
        }
        
        try {
            const permission = await navigator.permissions.query({ name: 'microphone' });
            this.microphonePermission = permission.state;
            
            permission.onchange = () => {
                this.microphonePermission = permission.state;
                this.updateUI();
            };
            
        } catch (error) {
            console.warn('Could not check microphone permission:', error);
        }
    }

    async requestMicrophonePermission() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            
            // Permission granted - stop the stream immediately
            stream.getTracks().forEach(track => track.stop());
            
            this.microphonePermission = 'granted';
            this.showVoiceAlert('Microphone access granted! You can now use voice input.', 'success');
            this.updateUI();
            
            return true;
            
        } catch (error) {
            console.error('Microphone permission denied:', error);
            this.microphonePermission = 'denied';
            this.showVoiceAlert('Microphone access denied. Please enable microphone permissions in your browser settings.', 'error');
            this.updateUI();
            
            return false;
        }
    }

    loadVoices() {
        this.voices = this.speechSynthesis.getVoices();
        
        // Try to find a suitable voice (prefer female, English voices for mystical effect)
        this.selectedVoice = this.voices.find(voice => 
            voice.lang.startsWith('en') && voice.name.toLowerCase().includes('female')
        ) || this.voices.find(voice => 
            voice.lang.startsWith('en')
        ) || this.voices[0];
        
        if (this.selectedVoice) {
            console.log('🗣️ Selected voice:', this.selectedVoice.name);
        }
    }

    setupVoiceControls() {
        const chatContainer = document.querySelector('.spectral-chat-container');
        if (!chatContainer) return;

        const voicePanel = document.createElement('div');
        voicePanel.className = 'voice-interface-panel mt-3';
        voicePanel.innerHTML = `
            <div class="card spectral-card">
                <div class="card-header">
                    <h6 class="mb-0">
                        <i class="fas fa-ghost"></i> Spectral Voice Interface
                    </h6>
                </div>
                <div class="card-body">
                    <div class="row mb-3">
                        <div class="col-12">
                            <div class="alert alert-info mb-2">
                                <h6 class="mb-2"><i class="fas fa-info-circle"></i> How to Use Voice Features:</h6>
                                <ol class="mb-0 small">
                                    <li><strong>Enable Microphone:</strong> Click "Enable Mic" button to grant microphone access</li>
                                    <li><strong>Voice Input:</strong> Click "Listen" button and speak your message</li>
                                    <li><strong>Hear Responses:</strong> Click "Speak Response" to hear AI responses aloud</li>
                                    <li><strong>Auto Mode:</strong> Enable "Auto-Speak" for automatic voice responses</li>
                                </ol>
                            </div>
                        </div>
                    </div>
                    <div class="row">
                        <div class="col-md-3">
                            <button id="speakLastBtn" class="btn btn-spectral btn-sm w-100" disabled>
                                <i class="fas fa-volume-up"></i> Speak Response
                            </button>
                        </div>
                        <div class="col-md-3">
                            <button id="listenBtn" class="btn btn-spectral btn-sm w-100" disabled>
                                <i class="fas fa-microphone"></i> <span id="listenText">Listen</span>
                            </button>
                        </div>
                        <div class="col-md-3">
                            <button id="micPermissionBtn" class="btn btn-warning btn-sm w-100" style="display: none;">
                                <i class="fas fa-microphone-slash"></i> Enable Mic
                            </button>
                        </div>
                        <div class="col-md-3">
                            <button id="autoSpeakBtn" class="btn btn-outline-spectral btn-sm w-100">
                                <i class="fas fa-magic"></i> <span id="autoText">Auto-Speak</span>
                            </button>
                        </div>
                    </div>
                    <div class="row mt-2">
                        <div class="col-12">
                            <small id="voiceStatus" class="text-muted">Initializing spectral voice...</small>
                        </div>
                    </div>
                </div>
            </div>
        `;

        chatContainer.appendChild(voicePanel);
        this.attachEventListeners();
    }

    setupFallbackUI() {
        const chatContainer = document.querySelector('.spectral-chat-container');
        if (!chatContainer) return;

        const fallbackPanel = document.createElement('div');
        fallbackPanel.className = 'voice-interface-panel mt-3';
        fallbackPanel.innerHTML = `
            <div class="alert alert-warning">
                <i class="fas fa-ghost me-2"></i>
                <strong>Voice Interface:</strong> Your browser doesn't support speech features. Please try a modern browser like Chrome, Firefox, or Safari.
            </div>
        `;

        chatContainer.appendChild(fallbackPanel);
    }

    attachEventListeners() {
        document.getElementById('speakLastBtn')?.addEventListener('click', () => this.speakLastMessage());
        document.getElementById('listenBtn')?.addEventListener('click', () => this.toggleListening());
        document.getElementById('autoSpeakBtn')?.addEventListener('click', () => this.toggleAutoSpeak());
        document.getElementById('micPermissionBtn')?.addEventListener('click', () => this.requestMicrophonePermission());
    }

    updateUI() {
        const speakBtn = document.getElementById('speakLastBtn');
        const listenBtn = document.getElementById('listenBtn');
        const micPermissionBtn = document.getElementById('micPermissionBtn');
        const statusEl = document.getElementById('voiceStatus');

        // Update speak button
        if (speakBtn && this.ttsAvailable) {
            speakBtn.disabled = false;
            speakBtn.className = 'btn btn-success btn-sm w-100';
        }

        // Update listen button based on microphone permission
        if (listenBtn) {
            if (this.sttAvailable && this.microphonePermission === 'granted') {
                listenBtn.disabled = false;
                listenBtn.className = 'btn btn-info btn-sm w-100';
            } else if (this.sttAvailable && this.microphonePermission === 'prompt') {
                listenBtn.disabled = true;
                listenBtn.className = 'btn btn-warning btn-sm w-100';
                listenBtn.title = 'Click "Enable Mic" first to grant microphone permission';
            } else {
                listenBtn.disabled = true;
                listenBtn.className = 'btn btn-secondary btn-sm w-100';
            }
        }

        // Show/hide microphone permission button
        if (micPermissionBtn) {
            if (this.sttAvailable && this.microphonePermission !== 'granted') {
                micPermissionBtn.style.display = 'block';
                if (this.microphonePermission === 'denied') {
                    micPermissionBtn.innerHTML = '<i class="fas fa-microphone-slash"></i> Mic Blocked';
                    micPermissionBtn.className = 'btn btn-danger btn-sm w-100';
                    micPermissionBtn.title = 'Microphone access blocked. Please enable in browser settings.';
                    micPermissionBtn.disabled = true;
                } else {
                    micPermissionBtn.innerHTML = '<i class="fas fa-microphone"></i> Enable Mic';
                    micPermissionBtn.className = 'btn btn-warning btn-sm w-100';
                    micPermissionBtn.disabled = false;
                }
            } else {
                micPermissionBtn.style.display = 'none';
            }
        }

        // Update status text
        if (statusEl) {
            let status = 'Voice: ';
            if (this.ttsAvailable && this.sttAvailable && this.microphonePermission === 'granted') {
                status += 'Full voice interface ready';
            } else if (this.ttsAvailable && this.sttAvailable) {
                status += 'Voice ready - microphone permission needed';
            } else if (this.ttsAvailable) {
                status += 'Speech synthesis ready';
            } else if (this.sttAvailable) {
                status += 'Speech recognition ready';
            } else {
                status += 'Limited voice capabilities';
            }
            statusEl.textContent = status;
        }
    }

    updateListeningUI(listening) {
        const listenBtn = document.getElementById('listenBtn');
        const listenText = document.getElementById('listenText');

        if (!listenBtn || !listenText) return;

        if (listening) {
            listenBtn.className = 'btn btn-danger btn-sm w-100';
            listenText.innerHTML = '<i class="fas fa-circle pulse"></i> Listening...';
        } else {
            listenBtn.className = 'btn btn-info btn-sm w-100';
            listenText.textContent = 'Listen';
        }
    }

    async speakLastMessage() {
        const lastAiMessage = document.querySelector('.ai-message:last-of-type .message-content');
        if (!lastAiMessage) {
            this.showVoiceAlert('No message to speak', 'warning');
            return;
        }

        const text = lastAiMessage.textContent || lastAiMessage.innerText;
        return this.speak(text);
    }

    async speak(text) {
        if (!this.ttsAvailable) {
            this.showVoiceAlert('Text-to-speech not available', 'warning');
            return false;
        }

        try {
            this.showVoiceAlert('Speaking in ethereal tones...', 'info');
            
            // Try browser TTS first
            if (this.speechSynthesis && this.selectedVoice) {
                return this.speakWithBrowserTTS(text);
            }
            // Fallback to server TTS
            else if (this.serverTTSAvailable) {
                return this.speakWithServerTTS(text);
            }
            
            this.showVoiceAlert('No speech synthesis available', 'error');
            return false;
            
        } catch (error) {
            console.error('TTS error:', error);
            this.showVoiceAlert('Voice synthesis failed', 'error');
            return false;
        }
    }

    speakWithBrowserTTS(text) {
        return new Promise((resolve) => {
            // Stop any current speech
            this.speechSynthesis.cancel();
            
            const utterance = new SpeechSynthesisUtterance(text);
            
            // Configure utterance for mystical effect
            utterance.voice = this.selectedVoice;
            utterance.rate = 0.8; // Slightly slower for mystical effect
            utterance.pitch = 0.9; // Slightly lower pitch
            utterance.volume = 0.8;
            
            utterance.onend = () => {
                this.showVoiceAlert('Mystical voice has spoken', 'success');
                resolve(true);
            };
            
            utterance.onerror = (error) => {
                console.error('Browser TTS error:', error);
                this.showVoiceAlert('Browser speech failed', 'error');
                resolve(false);
            };
            
            this.speechSynthesis.speak(utterance);
        });
    }

    async speakWithServerTTS(text) {
        try {
            const response = await fetch('/voice/speak', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: text })
            });

            const data = await response.json();

            if (data.success) {
                this.showVoiceAlert('Server TTS failed, falling back to browser TTS', 'warning');
                return true;
            } else {
                this.showVoiceAlert('Failed to channel voice', 'error');
                return false;
            }
        } catch (error) {
            console.error('Server TTS error:', error);
            this.showVoiceAlert('Server voice synthesis failed', 'error');
            return false;
        }
    }

    async toggleListening() {
        if (!this.sttAvailable) {
            this.showVoiceAlert('Speech recognition not available', 'warning');
            return;
        }

        if (this.microphonePermission !== 'granted') {
            this.showVoiceAlert('Please enable microphone access first', 'warning');
            return;
        }

        if (this.isListening) {
            this.stopListening();
            return;
        }

        this.startListening();
    }

    startListening() {
        if (!this.speechRecognition) {
            this.showVoiceAlert('Speech recognition not supported in this browser', 'warning');
            return;
        }

        try {
            this.showVoiceAlert('Listening for spectral whispers...', 'info');
            this.speechRecognition.start();
        } catch (error) {
            console.error('Failed to start speech recognition:', error);
            this.showVoiceAlert('Failed to start listening', 'error');
        }
    }

    stopListening() {
        if (this.speechRecognition && this.isListening) {
            this.speechRecognition.stop();
        }
    }

    handleSpeechResult(text) {
        const messageInput = document.querySelector('input[name="message"]');
        if (messageInput) {
            messageInput.value = text;
            messageInput.focus();
            this.showVoiceAlert(`Heard: "${text}"`, 'success');
            
            // Auto-submit if enabled
            const autoSubmitEnabled = localStorage.getItem('spectral_auto_submit') === 'true';
            if (autoSubmitEnabled) {
                const chatForm = document.querySelector('form');
                if (chatForm) {
                    setTimeout(() => chatForm.dispatchEvent(new Event('submit')), 1000);
                }
            }
        }
    }

    handleSpeechError(error) {
        let message = 'Speech recognition error';
        
        switch (error) {
            case 'no-speech':
                message = 'No speech detected in the ethereal realm';
                break;
            case 'audio-capture':
                message = 'Microphone not available';
                break;
            case 'not-allowed':
                message = 'Microphone permission denied';
                this.microphonePermission = 'denied';
                this.updateUI();
                break;
            case 'network':
                message = 'Network error during speech recognition';
                break;
            default:
                message = `Speech recognition error: ${error}`;
        }
        
        this.showVoiceAlert(message, 'error');
    }

    toggleAutoSpeak() {
        this.autoSpeak = !this.autoSpeak;
        const autoSpeakBtn = document.getElementById('autoSpeakBtn');
        const autoText = document.getElementById('autoText');

        if (this.autoSpeak) {
            autoSpeakBtn.className = 'btn btn-spectral btn-sm w-100';
            autoText.textContent = 'Auto: ON';
            this.showVoiceAlert('Auto-speak enabled', 'success');
            
            // Hook into message responses
            this.observeNewMessages();
        } else {
            autoSpeakBtn.className = 'btn btn-outline-spectral btn-sm w-100';
            autoText.textContent = 'Auto-Speak';
            this.showVoiceAlert('Auto-speak disabled', 'info');
        }

        localStorage.setItem('spectral_auto_speak', this.autoSpeak.toString());
    }

    observeNewMessages() {
        if (!this.autoSpeak) return;

        const chatMessages = document.getElementById('chatMessages');
        if (!chatMessages) return;

        const observer = new MutationObserver((mutations) => {
            mutations.forEach((mutation) => {
                mutation.addedNodes.forEach((node) => {
                    if (node.nodeType === Node.ELEMENT_NODE && 
                        node.classList.contains('ai-message') && 
                        !node.classList.contains('loading') &&
                        this.autoSpeak) {
                        
                        const messageContent = node.querySelector('.message-content');
                        if (messageContent) {
                            const text = messageContent.textContent || messageContent.innerText;
                            setTimeout(() => this.speak(text), 500);
                        }
                    }
                });
            });
        });

        observer.observe(chatMessages, { childList: true, subtree: true });
    }

    showVoiceAlert(message, type) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${this.getAlertClass(type)} alert-dismissible fade show voice-alert`;
        alertDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 1050;
            max-width: 350px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        `;
        alertDiv.innerHTML = `
            <i class="fas fa-ghost me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        document.body.appendChild(alertDiv);

        // Auto-dismiss after 4 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 4000);
    }

    getAlertClass(type) {
        switch (type) {
            case 'success': return 'success';
            case 'error': return 'danger';
            case 'warning': return 'warning';
            default: return 'info';
        }
    }
}

// Voice interface CSS
const voiceStyles = document.createElement('style');
voiceStyles.textContent = `
    .voice-interface-panel {
        animation: spectralGlow 2s ease-in-out infinite alternate;
    }

    .spectral-card {
        background: rgba(139, 69, 19, 0.05);
        border: 1px solid rgba(139, 69, 19, 0.2);
        border-radius: 12px;
    }

    .spectral-card .card-header {
        background: rgba(139, 69, 19, 0.1);
        border-bottom: 1px solid rgba(139, 69, 19, 0.2);
        color: #8B4513;
    }

    .btn-spectral {
        background: linear-gradient(135deg, rgba(139, 69, 19, 0.2), rgba(222, 184, 135, 0.2));
        border: 1px solid rgba(139, 69, 19, 0.3);
        color: #8B4513;
        transition: all 0.3s ease;
    }

    .btn-spectral:hover {
        background: linear-gradient(135deg, rgba(139, 69, 19, 0.3), rgba(222, 184, 135, 0.3));
        border-color: #DEB887;
        color: #654321;
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(139, 69, 19, 0.3);
    }

    .btn-outline-spectral {
        border: 1px solid rgba(139, 69, 19, 0.3);
        color: #8B4513;
        background: transparent;
    }

    .btn-outline-spectral:hover {
        background: rgba(139, 69, 19, 0.1);
        border-color: #DEB887;
    }

    @keyframes spectralGlow {
        0% { box-shadow: 0 0 5px rgba(139, 69, 19, 0.2); }
        100% { box-shadow: 0 0 20px rgba(139, 69, 19, 0.4), 0 0 30px rgba(222, 184, 135, 0.2); }
    }

    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }

    .pulse {
        animation: pulse 1s infinite;
    }

    .voice-alert {
        animation: slideInRight 0.5s ease-out;
    }

    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
`;
document.head.appendChild(voiceStyles);

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    // Wait a bit for other scripts to load
    setTimeout(() => {
        window.spectralVoice = new SpectralVoiceInterface();
    }, 1000);
});

// Global voice interface functions for external access
window.spectralVoiceSpeak = function(text) {
    if (window.spectralVoice) {
        return window.spectralVoice.speak(text);
    }
    return false;
};

window.spectralVoiceRequestMicrophone = function() {
    if (window.spectralVoice) {
        return window.spectralVoice.requestMicrophonePermission();
    }
    return false;
};