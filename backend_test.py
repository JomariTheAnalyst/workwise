#!/usr/bin/env python3
"""
Backend API Testing Suite for Shadow AI Coding Agent Platform
Tests all backend endpoints with real API keys and data
"""

import requests
import json
import uuid
import time
from datetime import datetime
import os
from pathlib import Path

# Configuration
BASE_URL = "https://codepilot-5.preview.emergentagent.com/api"
TIMEOUT = 30

# Test data
TEST_SESSION_ID = str(uuid.uuid4())
TEST_OPENROUTER_KEY = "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"
TEST_GEMINI_KEY = "AIzaSyDGOmGxyEWKofCBxcDQ4SBKrrzGhIPY8hE"

class BackendTester:
    def __init__(self):
        self.session = requests.Session()
        self.session.timeout = TIMEOUT
        self.results = {}
        
    def log_result(self, test_name, success, message, details=None):
        """Log test results"""
        self.results[test_name] = {
            "success": success,
            "message": message,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        if details:
            print(f"   Details: {details}")
    
    def test_api_root(self):
        """Test API root endpoint"""
        try:
            response = self.session.get(f"{BASE_URL}/")
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    self.log_result("API Root", True, "API root endpoint accessible")
                    return True
                else:
                    self.log_result("API Root", False, "Invalid response format")
                    return False
            else:
                self.log_result("API Root", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("API Root", False, f"Connection error: {str(e)}")
            return False
    
    def test_settings_api(self):
        """Test Settings Management API"""
        print("\n=== Testing Settings Management API ===")
        
        # Test GET settings (should return defaults)
        try:
            response = self.session.get(f"{BASE_URL}/settings")
            if response.status_code == 200:
                settings = response.json()
                self.log_result("Settings GET", True, "Retrieved settings successfully", settings)
            else:
                self.log_result("Settings GET", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("Settings GET", False, f"Error: {str(e)}")
            return False
        
        # Test POST settings with API keys
        test_settings = {
            "openrouter_api_key": TEST_OPENROUTER_KEY,
            "gemini_api_key": TEST_GEMINI_KEY,
            "default_provider": "openrouter",
            "default_model": "anthropic/claude-3.5-sonnet",
            "system_message": "You are Shadow, an AI coding assistant for testing.",
            "max_tokens": 2000,
            "temperature": 0.5
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/settings", json=test_settings)
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success":
                    self.log_result("Settings POST", True, "Settings saved successfully")
                    return True
                else:
                    self.log_result("Settings POST", False, f"Unexpected response: {result}")
                    return False
            else:
                self.log_result("Settings POST", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("Settings POST", False, f"Error: {str(e)}")
            return False
    
    def test_session_management(self):
        """Test Session Management API"""
        print("\n=== Testing Session Management API ===")
        
        # Test create session
        try:
            response = self.session.post(f"{BASE_URL}/sessions")
            if response.status_code == 200:
                session_data = response.json()
                if "id" in session_data:
                    global TEST_SESSION_ID
                    TEST_SESSION_ID = session_data["id"]
                    self.log_result("Session Create", True, f"Created session: {TEST_SESSION_ID}")
                else:
                    self.log_result("Session Create", False, "No session ID in response")
                    return False
            else:
                self.log_result("Session Create", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("Session Create", False, f"Error: {str(e)}")
            return False
        
        # Test get sessions
        try:
            response = self.session.get(f"{BASE_URL}/sessions")
            if response.status_code == 200:
                sessions = response.json()
                if isinstance(sessions, list):
                    self.log_result("Sessions List", True, f"Retrieved {len(sessions)} sessions")
                else:
                    self.log_result("Sessions List", False, "Invalid response format")
                    return False
            else:
                self.log_result("Sessions List", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("Sessions List", False, f"Error: {str(e)}")
            return False
        
        # Test get messages for session
        try:
            response = self.session.get(f"{BASE_URL}/sessions/{TEST_SESSION_ID}/messages")
            if response.status_code == 200:
                messages = response.json()
                if isinstance(messages, list):
                    self.log_result("Session Messages", True, f"Retrieved {len(messages)} messages")
                    return True
                else:
                    self.log_result("Session Messages", False, "Invalid response format")
                    return False
            else:
                self.log_result("Session Messages", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("Session Messages", False, f"Error: {str(e)}")
            return False
    
    def test_openrouter_integration(self):
        """Test OpenRouter LLM Integration"""
        print("\n=== Testing OpenRouter LLM Integration ===")
        
        chat_request = {
            "session_id": TEST_SESSION_ID,
            "message": "Hello! Can you help me write a simple Python function to calculate fibonacci numbers?",
            "provider": "openrouter",
            "model": "anthropic/claude-3.5-sonnet"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/chat", json=chat_request)
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success" and "message" in result:
                    message = result["message"]
                    if message.get("role") == "assistant" and message.get("content"):
                        self.log_result("OpenRouter Chat", True, 
                                      f"Generated response with {len(message['content'])} characters")
                        return True
                    else:
                        self.log_result("OpenRouter Chat", False, "Invalid message format in response")
                        return False
                else:
                    self.log_result("OpenRouter Chat", False, f"Unexpected response: {result}")
                    return False
            else:
                self.log_result("OpenRouter Chat", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("OpenRouter Chat", False, f"Error: {str(e)}")
            return False
    
    def test_gemini_integration(self):
        """Test Gemini LLM Integration"""
        print("\n=== Testing Gemini LLM Integration ===")
        
        chat_request = {
            "session_id": TEST_SESSION_ID,
            "message": "What are the key principles of clean code? Give me 3 main points.",
            "provider": "gemini",
            "model": "gemini-2.0-flash-exp"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/chat", json=chat_request)
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success" and "message" in result:
                    message = result["message"]
                    if message.get("role") == "assistant" and message.get("content"):
                        self.log_result("Gemini Chat", True, 
                                      f"Generated response with {len(message['content'])} characters")
                        return True
                    else:
                        self.log_result("Gemini Chat", False, "Invalid message format in response")
                        return False
                else:
                    self.log_result("Gemini Chat", False, f"Unexpected response: {result}")
                    return False
            else:
                self.log_result("Gemini Chat", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("Gemini Chat", False, f"Error: {str(e)}")
            return False
    
    def test_file_operations(self):
        """Test File Operations API"""
        print("\n=== Testing File Operations API ===")
        
        # Test list operation
        try:
            list_request = {"path": "/app", "operation": "list"}
            response = self.session.post(f"{BASE_URL}/files", json=list_request)
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success" and "items" in result:
                    self.log_result("File List", True, f"Listed {len(result['items'])} items")
                else:
                    self.log_result("File List", False, f"Unexpected response: {result}")
                    return False
            else:
                self.log_result("File List", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("File List", False, f"Error: {str(e)}")
            return False
        
        # Test create and write operation
        test_file_path = "/tmp/shadow_test.txt"
        test_content = "# Shadow AI Test File\nThis is a test file created by the backend testing suite.\nTimestamp: " + datetime.now().isoformat()
        
        try:
            create_request = {"path": test_file_path, "operation": "create", "content": test_content}
            response = self.session.post(f"{BASE_URL}/files", json=create_request)
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success":
                    self.log_result("File Create", True, "Created test file successfully")
                else:
                    self.log_result("File Create", False, f"Unexpected response: {result}")
                    return False
            else:
                self.log_result("File Create", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("File Create", False, f"Error: {str(e)}")
            return False
        
        # Test read operation
        try:
            read_request = {"path": test_file_path, "operation": "read"}
            response = self.session.post(f"{BASE_URL}/files", json=read_request)
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success" and "content" in result:
                    if test_content in result["content"]:
                        self.log_result("File Read", True, "Read test file successfully")
                    else:
                        self.log_result("File Read", False, "File content doesn't match")
                        return False
                else:
                    self.log_result("File Read", False, f"Unexpected response: {result}")
                    return False
            else:
                self.log_result("File Read", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("File Read", False, f"Error: {str(e)}")
            return False
        
        # Test delete operation
        try:
            delete_request = {"path": test_file_path, "operation": "delete"}
            response = self.session.post(f"{BASE_URL}/files", json=delete_request)
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success":
                    self.log_result("File Delete", True, "Deleted test file successfully")
                    return True
                else:
                    self.log_result("File Delete", False, f"Unexpected response: {result}")
                    return False
            else:
                self.log_result("File Delete", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("File Delete", False, f"Error: {str(e)}")
            return False
    
    def test_terminal_api(self):
        """Test Terminal API"""
        print("\n=== Testing Terminal API ===")
        
        # Test simple command
        terminal_request = {
            "command": "echo 'Shadow AI Terminal Test'",
            "session_id": TEST_SESSION_ID
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/terminal", json=terminal_request)
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success":
                    output = result.get("output", "").strip()
                    if "Shadow AI Terminal Test" in output:
                        self.log_result("Terminal Execute", True, "Terminal command executed successfully")
                        return True
                    else:
                        self.log_result("Terminal Execute", False, f"Unexpected output: {output}")
                        return False
                else:
                    self.log_result("Terminal Execute", False, f"Command failed: {result}")
                    return False
            else:
                self.log_result("Terminal Execute", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("Terminal Execute", False, f"Error: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting Shadow AI Backend API Testing Suite")
        print(f"📡 Testing against: {BASE_URL}")
        print("=" * 60)
        
        # Test API connectivity first
        if not self.test_api_root():
            print("❌ API root test failed - stopping tests")
            return False
        
        # Run all tests
        tests = [
            ("Settings Management", self.test_settings_api),
            ("Session Management", self.test_session_management),
            ("OpenRouter Integration", self.test_openrouter_integration),
            ("Gemini Integration", self.test_gemini_integration),
            ("File Operations", self.test_file_operations),
            ("Terminal API", self.test_terminal_api)
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            try:
                if test_func():
                    passed += 1
            except Exception as e:
                self.log_result(test_name, False, f"Test crashed: {str(e)}")
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"🏁 Testing Complete: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed! Backend is working correctly.")
        else:
            print(f"⚠️  {total - passed} tests failed. Check the details above.")
        
        return passed == total

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    
    # Save results to file
    with open("/app/backend_test_results.json", "w") as f:
        json.dump(tester.results, f, indent=2)
    
    print(f"\n📄 Detailed results saved to: /app/backend_test_results.json")
    exit(0 if success else 1)