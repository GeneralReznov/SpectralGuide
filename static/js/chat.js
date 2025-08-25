/**
 * Gothic Chat Interface JavaScript
 * Handles atmospheric effects and chat interactions for the Spectral Guide
 */

document.addEventListener('DOMContentLoaded', function() {
    initializeSpectralEffects();
    initializeChatInterface();
});

/**
 * Initialize atmospheric effects for the gothic interface
 */
function initializeSpectralEffects() {
    // Add subtle floating particles effect
    createSpectralParticles();
    
    // Add typing indicator functionality
    setupTypingIndicator();
    
    // Add smooth scroll behavior
    setupSmoothScrolling();
}

/**
 * Initialize chat interface functionality
 */
function initializeChatInterface() {
    const messageInput = document.querySelector('input[name="message"]');
    const chatForm = document.querySelector('form');
    const messagesContainer = document.getElementById('chatMessages');
    
    if (messageInput && chatForm) {
        // Auto-focus on input
        messageInput.focus();
        
        // Add form submission handling
        chatForm.addEventListener('submit', function(e) {
            const message = messageInput.value.trim();
            if (!message) {
                e.preventDefault();
                showEtherealWarning('The void requires words to respond...');
                return;
            }
            
            // Add loading state
            showLoadingState();
        });
        
        // Add enter key handling
        messageInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                chatForm.dispatchEvent(new Event('submit'));
            }
        });
        
        // Add character limit warning
        messageInput.addEventListener('input', function() {
            const maxLength = 1000;
            const currentLength = this.value.length;
            
            if (currentLength > maxLength * 0.9) {
                const remaining = maxLength - currentLength;
                if (remaining <= 0) {
                    this.value = this.value.substring(0, maxLength);
                    showEtherealWarning('The spectral realm has limits... speak more concisely.');
                }
            }
        });
    }
    
    // Auto-scroll to bottom of messages
    if (messagesContainer) {
        scrollToBottom(messagesContainer);
        
        // Setup mutation observer to auto-scroll on new messages
        const observer = new MutationObserver(function() {
            scrollToBottom(messagesContainer);
        });
        observer.observe(messagesContainer, { childList: true, subtree: true });
    }
}

/**
 * Create floating spectral particles effect
 */
function createSpectralParticles() {
    // Only add particles on larger screens to avoid performance issues
    if (window.innerWidth < 768) return;
    
    const particleContainer = document.createElement('div');
    particleContainer.className = 'spectral-particles';
    particleContainer.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
    `;
    
    document.body.appendChild(particleContainer);
    
    // Create a few floating particles
    for (let i = 0; i < 5; i++) {
        setTimeout(() => createParticle(particleContainer), i * 2000);
    }
}

/**
 * Create a single floating particle
 */
function createParticle(container) {
    const particle = document.createElement('div');
    const size = Math.random() * 4 + 2;
    const left = Math.random() * 100;
    const duration = Math.random() * 20 + 10;
    
    particle.style.cssText = `
        position: absolute;
        width: ${size}px;
        height: ${size}px;
        background: radial-gradient(circle, #9370db, transparent);
        border-radius: 50%;
        left: ${left}%;
        bottom: -10px;
        opacity: 0.3;
        animation: floatUp ${duration}s linear infinite;
        box-shadow: 0 0 10px #9370db;
    `;
    
    // Add CSS animation if not already added
    if (!document.getElementById('particle-styles')) {
        const style = document.createElement('style');
        style.id = 'particle-styles';
        style.textContent = `
            @keyframes floatUp {
                from {
                    bottom: -10px;
                    opacity: 0;
                }
                10% {
                    opacity: 0.3;
                }
                90% {
                    opacity: 0.3;
                }
                to {
                    bottom: 100vh;
                    opacity: 0;
                }
            }
        `;
        document.head.appendChild(style);
    }
    
    container.appendChild(particle);
    
    // Remove particle after animation
    setTimeout(() => {
        if (particle.parentNode) {
            particle.parentNode.removeChild(particle);
        }
        // Create a new particle to replace it
        if (container.parentNode) {
            setTimeout(() => createParticle(container), Math.random() * 5000);
        }
    }, duration * 1000);
}

/**
 * Setup typing indicator for form submissions
 */
function setupTypingIndicator() {
    // This could be expanded to show when the AI is "thinking"
    // For now, it's a placeholder for future enhancement
}

/**
 * Setup smooth scrolling behavior
 */
function setupSmoothScrolling() {
    // Smooth scroll for any internal links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

/**
 * Scroll to bottom of messages container
 */
function scrollToBottom(container) {
    if (container) {
        container.scrollTo({
            top: container.scrollHeight,
            behavior: 'smooth'
        });
    }
}

/**
 * Show loading state during form submission
 */
function showLoadingState() {
    const submitBtn = document.querySelector('.spectral-btn');
    if (submitBtn) {
        const originalContent = submitBtn.innerHTML;
        submitBtn.innerHTML = '<span class="loading-indicator"></span> Consulting the spirits...';
        submitBtn.disabled = true;
        
        // Re-enable after a delay (form submission will redirect anyway)
        setTimeout(() => {
            submitBtn.innerHTML = originalContent;
            submitBtn.disabled = false;
        }, 5000);
    }
}

/**
 * Show ethereal warning message
 */
function showEtherealWarning(message) {
    // Create a temporary warning element
    const warning = document.createElement('div');
    warning.className = 'alert alert-warning spectral-alert fade show';
    warning.style.cssText = 'position: fixed; top: 20px; left: 50%; transform: translateX(-50%); z-index: 9999; max-width: 400px;';
    warning.innerHTML = `
        <i class="fas fa-ghost me-2"></i>
        ${message}
    `;
    
    document.body.appendChild(warning);
    
    // Auto-remove after 3 seconds
    setTimeout(() => {
        warning.classList.remove('show');
        setTimeout(() => {
            if (warning.parentNode) {
                warning.parentNode.removeChild(warning);
            }
        }, 150);
    }, 3000);
}

/**
 * Add atmospheric sound effects (optional enhancement)
 * Uncomment and expand if you want to add audio effects
 */
/*
function initializeSpectralSounds() {
    // Could use tone.js to create atmospheric background sounds
    // This would require additional implementation
}
*/

/**
 * Handle keyboard shortcuts
 */
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + Enter to clear conversation
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        const clearLink = document.querySelector('a[href*="clear"]');
        if (clearLink && confirm('Clear the ethereal conversation history?')) {
            window.location.href = clearLink.href;
        }
    }
    
    // Escape to focus on input
    if (e.key === 'Escape') {
        const messageInput = document.querySelector('input[name="message"]');
        if (messageInput) {
            messageInput.focus();
        }
    }
});

/**
 * Handle window resize for responsive particles
 */
window.addEventListener('resize', function() {
    // Remove particles on small screens
    if (window.innerWidth < 768) {
        const particleContainer = document.querySelector('.spectral-particles');
        if (particleContainer) {
            particleContainer.remove();
        }
    } else {
        // Re-initialize particles if they don't exist
        if (!document.querySelector('.spectral-particles')) {
            createSpectralParticles();
        }
    }
});

/**
 * Error handling for network issues
 */
window.addEventListener('error', function(e) {
    console.error('Spectral Guide Error:', e.error);
    // Could add user-friendly error display here
});

/**
 * Handle beforeunload to warn about losing conversation
 */
window.addEventListener('beforeunload', function(e) {
    const hasConversation = document.querySelectorAll('.message-bubble').length > 1;
    if (hasConversation) {
        e.preventDefault();
        e.returnValue = 'Your spectral conversation will be lost...';
        return e.returnValue;
    }
});
