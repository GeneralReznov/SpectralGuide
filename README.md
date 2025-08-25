# Spectral Guide - Skullface

## Overview

The Spectral Guide is a fully-featured gothic-themed AI assistant application featuring "Skullface," a mystical entity that provides comprehensive emotional intelligence, predictive insights, navigation guidance, and mystical readings. Built as a Flask web application with advanced sentiment analysis, behavioral pattern recognition, and multi-dashboard functionality, it offers users a complete supernatural support experience with real-time emotional support detection and predictive navigation capabilities.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templates with Flask for server-side rendering
- **UI Framework**: Bootstrap 5 for responsive layout and components
- **Styling Approach**: Custom gothic CSS with CSS variables for theming, atmospheric effects, and mystical visual elements
- **JavaScript Architecture**: Vanilla JavaScript for chat interactions, atmospheric effects, and UI enhancements
- **Font Strategy**: Google Fonts integration with gothic-themed typography (Creepster, Nosifer, Cinzel, Crimson Text)

### Backend Architecture
- **Web Framework**: Flask with session-based conversation management and multiple route endpoints
- **Application Structure**: Multi-route Flask app (`app.py`) with comprehensive AI logic in `SpectralGuide` class (`spectral_guide.py`)
- **Session Management**: Flask sessions for maintaining enhanced conversation history with behavioral analysis data
- **Error Handling**: Comprehensive try-catch blocks with logging and graceful fallback responses
- **Response Processing**: Advanced AI responses including sentiment analysis, behavioral patterns, predictive insights, navigation guidance, and emotional support detection
- **API Endpoints**: `/predict`, `/navigation`, `/emotional_support`, `/insights`, `/mystical_reading` for specialized features

### AI and Natural Language Processing
- **Primary AI Service**: Google Gemini API (gemini-2.5-flash) for enhanced conversational responses
- **Sentiment Analysis**: TextBlob library for comprehensive emotion detection and polarity analysis
- **Behavioral Analysis**: Advanced pattern recognition for intent detection and conversation depth analysis
- **Predictive Insights**: Time-based and behavioral predictions with mystical guidance generation
- **Navigation Intelligence**: Contextual pathfinding and decision guidance system
- **Emotional Support**: Multi-level support detection with urgency classification and type-specific responses
- **Conversation Context**: Enhanced session-based history with behavioral metadata and predictive elements

### Data Management
- **Session Storage**: Flask sessions for temporary conversation storage
- **Data Persistence**: In-memory session management (no permanent database)
- **Conversation Limits**: Automatic pruning to maintain performance (20 exchange limit)

## External Dependencies

### AI and ML Services
- **Google Gemini API**: Primary conversational AI service requiring `GEMINI_API_KEY` environment variable
- **TextBlob**: Local sentiment analysis and natural language processing library

### Frontend Libraries
- **Bootstrap 5.3.0**: CSS framework via CDN for responsive UI components
- **Font Awesome 6.0.0**: Icon library via CDN for gothic-themed icons
- **Google Fonts**: Typography service for atmospheric font loading

### Python Dependencies
- **Flask**: Core web framework for routing, templating, and session management
- **TextBlob**: Sentiment analysis and basic NLP functionality
- **Google GenAI**: Official Google Gemini API client library

### Environment Configuration
- **SESSION_SECRET**: Flask session encryption key (defaults to fallback value)
- **GEMINI_API_KEY**: Required Google Gemini API authentication key
- **Logging**: Python's built-in logging configured for DEBUG level

### Development and Deployment
- **Entry Point**: `main.py` imports and runs the Flask application
- **Static Assets**: CSS and JavaScript files served from `/static` directory
- **Template System**: Jinja2 templates with base template inheritance pattern
