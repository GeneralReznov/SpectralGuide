#!/usr/bin/env python3
"""
Comprehensive test suite for the Spectral Guide application
Tests all core and advanced features for 100% deployment readiness
"""

import sys
import os
import requests
import json
import time
from typing import Dict, List, Any

class SpectralGuideTestSuite:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
    
    def log_test(self, test_name: str, passed: bool, details: str = ""):
        """Log test results"""
        status = "✓ PASS" if passed else "✗ FAIL"
        self.test_results.append({
            'test': test_name,
            'passed': passed,
            'details': details
        })
        print(f"{status}: {test_name}")
        if details and not passed:
            print(f"    Details: {details}")
    
    def test_health_endpoint(self) -> bool:
        """Test the health endpoint and feature availability"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            if response.status_code == 200:
                data = response.json()
                required_features = ["emotional_intelligence", "predictive_insights", "navigation_guidance", "mystical_readings"]
                has_all_features = all(feature in data.get('features', []) for feature in required_features)
                self.log_test("Health Endpoint", has_all_features, f"Features: {data.get('features', [])}")
                return has_all_features
            else:
                self.log_test("Health Endpoint", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Health Endpoint", False, str(e))
            return False
    
    def test_main_page_load(self) -> bool:
        """Test main page loads correctly"""
        try:
            response = self.session.get(self.base_url)
            success = response.status_code == 200 and "Spectral Guide" in response.text
            self.log_test("Main Page Load", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Main Page Load", False, str(e))
            return False
    
    def test_chat_functionality(self) -> bool:
        """Test core chat functionality"""
        try:
            # Test a conversation with emotional content
            chat_data = {
                'message': 'I am feeling overwhelmed and need guidance with a big decision'
            }
            response = self.session.post(f"{self.base_url}/chat", data=chat_data, allow_redirects=False)
            
            # Check if it redirects (expected behavior)
            success = response.status_code in [302, 200]
            self.log_test("Chat Functionality", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Chat Functionality", False, str(e))
            return False
    
    def test_emotional_support_page(self) -> bool:
        """Test emotional support dashboard"""
        try:
            response = self.session.get(f"{self.base_url}/emotional_support")
            success = response.status_code == 200 and "Emotional Support" in response.text
            self.log_test("Emotional Support Page", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Emotional Support Page", False, str(e))
            return False
    
    def test_insights_dashboard(self) -> bool:
        """Test insights dashboard"""
        try:
            response = self.session.get(f"{self.base_url}/insights")
            success = response.status_code == 200 and "Insights" in response.text
            self.log_test("Insights Dashboard", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Insights Dashboard", False, str(e))
            return False
    
    def test_mystical_reading_page(self) -> bool:
        """Test mystical reading page"""
        try:
            # First, send a message to create conversation history
            chat_data = {'message': 'Hello Skullface, I seek wisdom'}
            self.session.post(f"{self.base_url}/chat", data=chat_data)
            
            # Then test the mystical reading page
            response = self.session.get(f"{self.base_url}/mystical_reading")
            success = response.status_code == 200 and "Mystical Reading" in response.text
            self.log_test("Mystical Reading Page", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Mystical Reading Page", False, str(e))
            return False
    
    def test_predictive_api(self) -> bool:
        """Test predictive insights API"""
        try:
            predict_data = {'message': 'I am confused about my future career path'}
            response = self.session.post(f"{self.base_url}/predict", data=predict_data)
            success = response.status_code == 200
            if success and response.headers.get('content-type', '').startswith('application/json'):
                data = response.json()
                has_insights = 'insights' in data and 'primary_intent' in data
                self.log_test("Predictive API", has_insights, f"Data keys: {list(data.keys()) if success else 'N/A'}")
                return has_insights
            else:
                self.log_test("Predictive API", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Predictive API", False, str(e))
            return False
    
    def test_navigation_api(self) -> bool:
        """Test navigation guidance API"""
        try:
            nav_data = {
                'message': 'I need guidance on which direction to take',
                'context': 'life decisions'
            }
            response = self.session.post(f"{self.base_url}/navigation", data=nav_data)
            success = response.status_code == 200
            if success and response.headers.get('content-type', '').startswith('application/json'):
                data = response.json()
                has_guidance = 'guidance' in data and 'intent_detected' in data
                self.log_test("Navigation API", has_guidance, f"Data keys: {list(data.keys()) if success else 'N/A'}")
                return has_guidance
            else:
                self.log_test("Navigation API", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Navigation API", False, str(e))
            return False
    
    def test_clear_conversation(self) -> bool:
        """Test conversation clearing"""
        try:
            response = self.session.get(f"{self.base_url}/clear", allow_redirects=False)
            success = response.status_code in [302, 200]
            self.log_test("Clear Conversation", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Clear Conversation", False, str(e))
            return False
    
    def run_all_tests(self) -> Dict[str, Any]:
        """Run all tests and return summary"""
        print("🔮 Starting Spectral Guide Comprehensive Test Suite...")
        print("=" * 60)
        
        tests = [
            self.test_health_endpoint,
            self.test_main_page_load,
            self.test_chat_functionality,
            self.test_emotional_support_page,
            self.test_insights_dashboard,
            self.test_mystical_reading_page,
            self.test_predictive_api,
            self.test_navigation_api,
            self.test_clear_conversation
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_func in tests:
            if test_func():
                passed_tests += 1
            time.sleep(0.5)  # Brief pause between tests
        
        print("=" * 60)
        success_rate = (passed_tests / total_tests) * 100
        print(f"Test Results: {passed_tests}/{total_tests} passed ({success_rate:.1f}%)")
        
        if success_rate >= 90:
            print("🎉 DEPLOYMENT READY - All critical features working!")
        elif success_rate >= 70:
            print("⚠️  MOSTLY READY - Minor issues need attention")
        else:
            print("❌ NOT READY - Critical issues need fixing")
        
        return {
            'passed': passed_tests,
            'total': total_tests,
            'success_rate': success_rate,
            'deployment_ready': success_rate >= 90,
            'results': self.test_results
        }

if __name__ == "__main__":
    # Check if server is running
    base_url = "http://localhost:5000"
    
    print("🔮 Spectral Guide Test Suite")
    print("Testing comprehensive functionality for deployment readiness...")
    print()
    
    # Wait a moment for server to be ready
    time.sleep(2)
    
    test_suite = SpectralGuideTestSuite(base_url)
    results = test_suite.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if results['deployment_ready'] else 1)