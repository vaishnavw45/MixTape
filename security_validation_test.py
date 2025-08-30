#!/usr/bin/env python3
"""
Focused Security Validation Test for YouTube URL Processing
Tests the specific scenarios mentioned in the review request
"""

import requests
import json

BACKEND_URL = "https://mixtape-hub.preview.emergentagent.com/api"

def test_specific_urls():
    """Test the exact URLs mentioned in the review request"""
    
    print("=" * 80)
    print("SECURITY VALIDATION TEST - YOUTUBE URL PROCESSING")
    print("=" * 80)
    
    # Test 1: Valid YouTube URLs (should work)
    print("\n1. TESTING VALID YOUTUBE URLs (should be accepted):")
    valid_urls = [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/9bZkp7q19f0",
        "https://www.youtube.com/embed/kJQP7kiw5Fk", 
        "http://youtube.com/watch?v=L_jWHffIx5E"  # without www
    ]
    
    for url in valid_urls:
        test_data = {
            "recipient_name": "Security Test",
            "tracks": [{"url": url, "title": "Test Track"}]
        }
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/mixtapes",
                json=test_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                video_id = data["tracks"][0]["video_id"]
                print(f"   ✅ ACCEPTED: {url} -> Video ID: {video_id}")
            else:
                print(f"   ❌ REJECTED: {url} -> HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ ERROR: {url} -> {str(e)}")
    
    # Test 2: Invalid/Malicious URLs (should be rejected)
    print("\n2. TESTING INVALID/MALICIOUS URLs (should be rejected):")
    invalid_urls = [
        "https://www.notyoutube.com/watch?v=dQw4w9WgXcQ",  # fake domain
        "https://malicious.com/youtube.com/watch?v=dQw4w9WgXcQ",  # domain in path
        "https://www.youtube.com.evil.com/watch?v=dQw4w9WgXcQ",  # subdomain attack
        "youtube.com/watch?v=dQw4w9WgXcQ"  # no protocol
    ]
    
    for url in invalid_urls:
        test_data = {
            "recipient_name": "Security Test",
            "tracks": [{"url": url, "title": "Test Track"}]
        }
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/mixtapes",
                json=test_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 400:
                error_data = response.json()
                print(f"   ✅ REJECTED: {url}")
                print(f"      Error: {error_data.get('detail', 'Unknown error')}")
            else:
                print(f"   ❌ ACCEPTED: {url} -> HTTP {response.status_code} (SECURITY ISSUE!)")
                
        except Exception as e:
            print(f"   ❌ ERROR: {url} -> {str(e)}")
    
    # Test 3: Edge Cases
    print("\n3. TESTING EDGE CASES:")
    edge_cases = [
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=30s", True, "URL with additional parameters"),
        ("https://WWW.YOUTUBE.COM/watch?v=dQw4w9WgXcQ", True, "Mixed case domain"),
        ("https://www.youtube.com/watch?v=short", False, "Invalid video ID length (too short)"),
        ("https://www.youtube.com/watch?v=way_too_long_video_id", False, "Invalid video ID length (too long)")
    ]
    
    for url, should_pass, description in edge_cases:
        test_data = {
            "recipient_name": "Edge Case Test",
            "tracks": [{"url": url, "title": description}]
        }
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/mixtapes",
                json=test_data,
                headers={"Content-Type": "application/json"}
            )
            
            if should_pass:
                if response.status_code == 200:
                    data = response.json()
                    video_id = data["tracks"][0]["video_id"]
                    print(f"   ✅ ACCEPTED: {description}")
                    print(f"      URL: {url} -> Video ID: {video_id}")
                else:
                    print(f"   ❌ REJECTED: {description} (should be accepted)")
                    print(f"      URL: {url} -> HTTP {response.status_code}")
            else:
                if response.status_code == 400:
                    print(f"   ✅ REJECTED: {description}")
                    print(f"      URL: {url}")
                else:
                    print(f"   ❌ ACCEPTED: {description} (should be rejected)")
                    print(f"      URL: {url} -> HTTP {response.status_code}")
                    
        except Exception as e:
            print(f"   ❌ ERROR: {description} -> {str(e)}")
    
    print("\n" + "=" * 80)
    print("SECURITY VALIDATION COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    test_specific_urls()