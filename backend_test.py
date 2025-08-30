#!/usr/bin/env python3
"""
Backend API Testing for Mixtape Radio
Tests all backend endpoints and functionality
"""

import requests
import json
import sys
from datetime import datetime
import uuid

# Get backend URL from environment
BACKEND_URL = "https://mixtape-hub.preview.emergentagent.com/api"

class MixtapeAPITester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.session = requests.Session()
        self.test_results = []
        
    def log_test(self, test_name, success, message, details=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = {
            "test": test_name,
            "status": status,
            "message": message,
            "details": details or {}
        }
        self.test_results.append(result)
        print(f"{status}: {test_name} - {message}")
        if details and not success:
            print(f"   Details: {details}")
    
    def test_basic_connection(self):
        """Test 1: Basic API connection"""
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                if data.get("message") == "Mixtape Radio API":
                    self.log_test("Basic Connection", True, "API root endpoint working correctly")
                    return True
                else:
                    self.log_test("Basic Connection", False, f"Unexpected response: {data}")
                    return False
            else:
                self.log_test("Basic Connection", False, f"HTTP {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_test("Basic Connection", False, f"Connection error: {str(e)}")
            return False
    
    def test_mixtape_creation_valid(self):
        """Test 2: Create mixtape with valid YouTube URLs"""
        test_data = {
            "recipient_name": "Sarah",
            "tracks": [
                {
                    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    "title": "Never Gonna Give You Up"
                },
                {
                    "url": "https://youtu.be/9bZkp7q19f0",
                    "title": "Gangnam Style"
                },
                {
                    "url": "https://www.youtube.com/embed/kJQP7kiw5Fk",
                    "title": "Despacito"
                }
            ]
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/mixtapes",
                json=test_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                # Verify response structure
                required_fields = ["id", "recipient_name", "tracks", "created_at"]
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    self.log_test("Mixtape Creation (Valid)", False, f"Missing fields: {missing_fields}")
                    return None
                
                # Verify video IDs were extracted
                expected_video_ids = ["dQw4w9WgXcQ", "9bZkp7q19f0", "kJQP7kiw5Fk"]
                actual_video_ids = [track["video_id"] for track in data["tracks"]]
                
                if actual_video_ids == expected_video_ids:
                    self.log_test("Mixtape Creation (Valid)", True, "Mixtape created successfully with correct video IDs")
                    return data["id"]  # Return ID for later tests
                else:
                    self.log_test("Mixtape Creation (Valid)", False, f"Video ID mismatch. Expected: {expected_video_ids}, Got: {actual_video_ids}")
                    return None
            else:
                self.log_test("Mixtape Creation (Valid)", False, f"HTTP {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            self.log_test("Mixtape Creation (Valid)", False, f"Request error: {str(e)}")
            return None
    
    def test_mixtape_creation_no_recipient(self):
        """Test 3: Create mixtape without recipient name"""
        test_data = {
            "tracks": [
                {
                    "url": "https://www.youtube.com/watch?v=L_jWHffIx5E",
                    "title": "Smells Like Teen Spirit"
                },
                {
                    "url": "https://youtu.be/fJ9rUzIMcZQ",
                    "title": "Bohemian Rhapsody"
                }
            ]
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/mixtapes",
                json=test_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("recipient_name") is None and len(data["tracks"]) == 2:
                    self.log_test("Mixtape Creation (No Recipient)", True, "Mixtape created successfully without recipient")
                    return data["id"]
                else:
                    self.log_test("Mixtape Creation (No Recipient)", False, f"Unexpected data structure: {data}")
                    return None
            else:
                self.log_test("Mixtape Creation (No Recipient)", False, f"HTTP {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            self.log_test("Mixtape Creation (No Recipient)", False, f"Request error: {str(e)}")
            return None
    
    def test_mixtape_creation_invalid_url(self):
        """Test 4: Test error handling for invalid YouTube URLs"""
        test_data = {
            "recipient_name": "Test User",
            "tracks": [
                {
                    "url": "https://www.notyoutube.com/watch?v=invalid",
                    "title": "Invalid URL"
                }
            ]
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/mixtapes",
                json=test_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 400:
                error_data = response.json()
                if "Invalid YouTube URL" in error_data.get("detail", ""):
                    self.log_test("Invalid URL Handling", True, "Correctly rejected invalid YouTube URL")
                    return True
                else:
                    self.log_test("Invalid URL Handling", False, f"Wrong error message: {error_data}")
                    return False
            else:
                self.log_test("Invalid URL Handling", False, f"Expected 400 error, got {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Invalid URL Handling", False, f"Request error: {str(e)}")
            return False
    
    def test_mixtape_retrieval(self, mixtape_id):
        """Test 5: Retrieve existing mixtape"""
        if not mixtape_id:
            self.log_test("Mixtape Retrieval", False, "No valid mixtape ID available for testing")
            return False
            
        try:
            response = self.session.get(f"{self.base_url}/mixtapes/{mixtape_id}")
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ["id", "tracks", "created_at"]
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    self.log_test("Mixtape Retrieval", False, f"Missing fields in response: {missing_fields}")
                    return False
                
                if data["id"] == mixtape_id:
                    self.log_test("Mixtape Retrieval", True, "Successfully retrieved mixtape by ID")
                    return True
                else:
                    self.log_test("Mixtape Retrieval", False, f"ID mismatch. Expected: {mixtape_id}, Got: {data['id']}")
                    return False
            else:
                self.log_test("Mixtape Retrieval", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Mixtape Retrieval", False, f"Request error: {str(e)}")
            return False
    
    def test_mixtape_not_found(self):
        """Test 6: Test 404 handling for non-existent mixtape"""
        fake_id = str(uuid.uuid4())
        
        try:
            response = self.session.get(f"{self.base_url}/mixtapes/{fake_id}")
            
            if response.status_code == 404:
                error_data = response.json()
                if "not found" in error_data.get("detail", "").lower():
                    self.log_test("404 Error Handling", True, "Correctly returned 404 for non-existent mixtape")
                    return True
                else:
                    self.log_test("404 Error Handling", False, f"Wrong error message: {error_data}")
                    return False
            else:
                self.log_test("404 Error Handling", False, f"Expected 404 error, got {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("404 Error Handling", False, f"Request error: {str(e)}")
            return False
    
    def test_youtube_url_formats(self):
        """Test 7: Test various YouTube URL formats"""
        url_formats = [
            ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
            ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
            ("https://www.youtube.com/embed/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
            ("https://www.youtube.com/v/dQw4w9WgXcQ", "dQw4w9WgXcQ")
        ]
        
        all_passed = True
        
        for url, expected_id in url_formats:
            test_data = {
                "recipient_name": "URL Format Test",
                "tracks": [{"url": url, "title": "Test Track"}]
            }
            
            try:
                response = self.session.post(
                    f"{self.base_url}/mixtapes",
                    json=test_data,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    actual_id = data["tracks"][0]["video_id"]
                    if actual_id == expected_id:
                        print(f"   ✅ {url} -> {actual_id}")
                    else:
                        print(f"   ❌ {url} -> Expected: {expected_id}, Got: {actual_id}")
                        all_passed = False
                else:
                    print(f"   ❌ {url} -> HTTP {response.status_code}")
                    all_passed = False
                    
            except Exception as e:
                print(f"   ❌ {url} -> Error: {str(e)}")
                all_passed = False
        
        self.log_test("YouTube URL Formats", all_passed, "All URL formats processed correctly" if all_passed else "Some URL formats failed")
        return all_passed
    
    def test_valid_youtube_urls_security_fix(self):
        """Test 8: Test valid YouTube URLs after security fix"""
        valid_urls = [
            ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
            ("https://youtu.be/9bZkp7q19f0", "9bZkp7q19f0"),
            ("https://www.youtube.com/embed/kJQP7kiw5Fk", "kJQP7kiw5Fk"),
            ("http://youtube.com/watch?v=L_jWHffIx5E", "L_jWHffIx5E"),  # without www
            ("https://youtube.com/watch?v=fJ9rUzIMcZQ&t=30s", "fJ9rUzIMcZQ"),  # with additional params
            ("https://www.YOUTUBE.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),  # mixed case
        ]
        
        all_passed = True
        
        print("   Testing valid YouTube URLs:")
        for url, expected_id in valid_urls:
            test_data = {
                "recipient_name": "Security Test",
                "tracks": [{"url": url, "title": "Valid URL Test"}]
            }
            
            try:
                response = self.session.post(
                    f"{self.base_url}/mixtapes",
                    json=test_data,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    actual_id = data["tracks"][0]["video_id"]
                    if actual_id == expected_id:
                        print(f"   ✅ VALID: {url} -> {actual_id}")
                    else:
                        print(f"   ❌ VALID: {url} -> Expected: {expected_id}, Got: {actual_id}")
                        all_passed = False
                else:
                    print(f"   ❌ VALID: {url} -> HTTP {response.status_code} (should be 200)")
                    all_passed = False
                    
            except Exception as e:
                print(f"   ❌ VALID: {url} -> Error: {str(e)}")
                all_passed = False
        
        self.log_test("Valid YouTube URLs (Security Fix)", all_passed, "All valid URLs accepted" if all_passed else "Some valid URLs were rejected")
        return all_passed
    
    def test_invalid_malicious_urls_security_fix(self):
        """Test 9: Test invalid/malicious URLs are properly rejected"""
        invalid_urls = [
            "https://www.notyoutube.com/watch?v=dQw4w9WgXcQ",  # fake domain
            "https://malicious.com/youtube.com/watch?v=dQw4w9WgXcQ",  # domain in path
            "https://www.youtube.com.evil.com/watch?v=dQw4w9WgXcQ",  # subdomain attack
            "youtube.com/watch?v=dQw4w9WgXcQ",  # no protocol
            "https://youtube-fake.com/watch?v=dQw4w9WgXcQ",  # similar domain
            "https://www.youtube.co.uk/watch?v=dQw4w9WgXcQ",  # wrong TLD
            "https://www.youtube.com/watch?v=",  # empty video ID
            "https://www.youtube.com/watch?v=invalid_id_too_short",  # invalid ID length
            "https://www.youtube.com/watch?v=invalid_id_way_too_long_for_youtube",  # invalid ID length
            "https://www.youtube.com/watch",  # missing video ID
            "https://youtu.be/",  # empty youtu.be
            "https://www.youtube.com/embed/",  # empty embed
        ]
        
        all_passed = True
        
        print("   Testing invalid/malicious URLs:")
        for url in invalid_urls:
            test_data = {
                "recipient_name": "Security Test",
                "tracks": [{"url": url, "title": "Invalid URL Test"}]
            }
            
            try:
                response = self.session.post(
                    f"{self.base_url}/mixtapes",
                    json=test_data,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 400:
                    error_data = response.json()
                    if "Invalid YouTube URL" in error_data.get("detail", ""):
                        print(f"   ✅ REJECTED: {url}")
                    else:
                        print(f"   ❌ REJECTED: {url} -> Wrong error message: {error_data}")
                        all_passed = False
                else:
                    print(f"   ❌ ACCEPTED: {url} -> HTTP {response.status_code} (should be 400)")
                    all_passed = False
                    
            except Exception as e:
                print(f"   ❌ ERROR: {url} -> {str(e)}")
                all_passed = False
        
        self.log_test("Invalid/Malicious URLs (Security Fix)", all_passed, "All invalid URLs rejected" if all_passed else "Some invalid URLs were accepted")
        return all_passed
    
    def test_edge_cases_security_fix(self):
        """Test 10: Test edge cases for URL validation"""
        edge_cases = [
            # URLs with additional parameters - should work
            ("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=30s&list=PLxyz", "dQw4w9WgXcQ", True),
            ("https://youtu.be/9bZkp7q19f0?t=45", "9bZkp7q19f0", True),
            # Mixed case domains - should work
            ("https://WWW.YOUTUBE.COM/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ", True),
            ("https://YOUTU.BE/9bZkp7q19f0", "9bZkp7q19f0", True),
            # Invalid video ID lengths - should fail
            ("https://www.youtube.com/watch?v=short", None, False),
            ("https://www.youtube.com/watch?v=way_too_long_video_id_here", None, False),
            # Special characters in video ID - should fail
            ("https://www.youtube.com/watch?v=dQw4w9WgXc@", None, False),
            ("https://www.youtube.com/watch?v=dQw4w9WgXc$", None, False),
        ]
        
        all_passed = True
        
        print("   Testing edge cases:")
        for url, expected_id, should_pass in edge_cases:
            test_data = {
                "recipient_name": "Edge Case Test",
                "tracks": [{"url": url, "title": "Edge Case Test"}]
            }
            
            try:
                response = self.session.post(
                    f"{self.base_url}/mixtapes",
                    json=test_data,
                    headers={"Content-Type": "application/json"}
                )
                
                if should_pass:
                    if response.status_code == 200:
                        data = response.json()
                        actual_id = data["tracks"][0]["video_id"]
                        if actual_id == expected_id:
                            print(f"   ✅ EDGE CASE PASS: {url} -> {actual_id}")
                        else:
                            print(f"   ❌ EDGE CASE FAIL: {url} -> Expected: {expected_id}, Got: {actual_id}")
                            all_passed = False
                    else:
                        print(f"   ❌ EDGE CASE FAIL: {url} -> HTTP {response.status_code} (should be 200)")
                        all_passed = False
                else:
                    if response.status_code == 400:
                        print(f"   ✅ EDGE CASE REJECT: {url}")
                    else:
                        print(f"   ❌ EDGE CASE ACCEPT: {url} -> HTTP {response.status_code} (should be 400)")
                        all_passed = False
                        
            except Exception as e:
                print(f"   ❌ EDGE CASE ERROR: {url} -> {str(e)}")
                all_passed = False
        
        self.log_test("Edge Cases (Security Fix)", all_passed, "All edge cases handled correctly" if all_passed else "Some edge cases failed")
        return all_passed
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        print("=" * 60)
        print("MIXTAPE RADIO BACKEND API TESTS")
        print("=" * 60)
        print(f"Testing against: {self.base_url}")
        print()
        
        # Test 1: Basic connection
        connection_ok = self.test_basic_connection()
        
        if not connection_ok:
            print("\n❌ CRITICAL: Cannot connect to API. Stopping tests.")
            return False
        
        # Test 2: Create mixtape with valid data
        mixtape_id = self.test_mixtape_creation_valid()
        
        # Test 3: Create mixtape without recipient
        self.test_mixtape_creation_no_recipient()
        
        # Test 4: Invalid URL handling
        self.test_mixtape_creation_invalid_url()
        
        # Test 5: Retrieve mixtape (if we have an ID)
        self.test_mixtape_retrieval(mixtape_id)
        
        # Test 6: 404 handling
        self.test_mixtape_not_found()
        
        # Test 7: URL format testing
        self.test_youtube_url_formats()
        
        # Test 8: Security Fix - Valid YouTube URLs
        self.test_valid_youtube_urls_security_fix()
        
        # Test 9: Security Fix - Invalid/Malicious URLs
        self.test_invalid_malicious_urls_security_fix()
        
        # Test 10: Security Fix - Edge Cases
        self.test_edge_cases_security_fix()
        
        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if "✅ PASS" in result["status"])
        total = len(self.test_results)
        
        for result in self.test_results:
            print(f"{result['status']}: {result['test']}")
        
        print(f"\nResults: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed!")
            return True
        else:
            print("⚠️  Some tests failed. Check the details above.")
            return False

def main():
    """Main test execution"""
    tester = MixtapeAPITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()