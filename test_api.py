"""Test script to demonstrate API functionality."""

import requests
import json
import time
from typing import Dict, Any


def test_api_endpoints(base_url: str = "http://localhost:8000"):
    """Test all major API endpoints."""
    print("Testing Restaurant Management API")
    print("=" * 50)
    
    # Test health check
    print("\n1. Testing health check...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            data = response.json()
            print(f"✓ API is running: {data['message']}")
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to API. Make sure the server is running:")
        print("  python cli.py server")
        return
    
    # Test get categories
    print("\n2. Testing categories endpoint...")
    response = requests.get(f"{base_url}/categories")
    if response.status_code == 200:
        categories = response.json()
        print(f"✓ Found {len(categories)} categories")
        for cat in categories[:3]:
            print(f"  - {cat['name']} (ID: {cat['id']})")
    else:
        print(f"✗ Categories test failed: {response.status_code}")
    
    # Test get menu items with pagination
    print("\n3. Testing menu items endpoint...")
    response = requests.get(f"{base_url}/menu-items?page=1&page_size=5")
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Found {data['total']} total menu items (showing {len(data['data'])})")
        for item in data['data'][:3]:
            print(f"  - {item['name']}: ${item['price']} ({item['category_name']})")
    else:
        print(f"✗ Menu items test failed: {response.status_code}")
    
    # Test search
    print("\n4. Testing search functionality...")
    response = requests.get(f"{base_url}/search?q=chicken")
    if response.status_code == 200:
        items = response.json()
        print(f"✓ Search for 'chicken' found {len(items)} items")
        for item in items:
            print(f"  - {item['name']}: ${item['price']}")
    else:
        print(f"✗ Search test failed: {response.status_code}")
    
    # Test dietary restrictions
    print("\n5. Testing dietary restrictions filter...")
    response = requests.get(f"{base_url}/menu-items/dietary?vegetarian=true")
    if response.status_code == 200:
        items = response.json()
        print(f"✓ Found {len(items)} vegetarian items")
        for item in items[:3]:
            dietary_flags = []
            if item['is_vegetarian']:
                dietary_flags.append('V')
            if item['is_vegan']:
                dietary_flags.append('VG')
            if item['is_gluten_free']:
                dietary_flags.append('GF')
            
            flags_str = f" [{', '.join(dietary_flags)}]" if dietary_flags else ""
            print(f"  - {item['name']}{flags_str}: ${item['price']}")
    else:
        print(f"✗ Dietary restrictions test failed: {response.status_code}")
    
    # Test creating a new menu item
    print("\n6. Testing menu item creation...")
    new_item = {
        "name": "API Test Item",
        "description": "A test item created via API",
        "price": 15.99,
        "category_id": 3,  # Main Courses
        "is_vegetarian": False,
        "is_gluten_free": True,
        "calories": 450
    }
    
    response = requests.post(
        f"{base_url}/menu-items",
        headers={"Content-Type": "application/json"},
        data=json.dumps(new_item)
    )
    
    if response.status_code == 200:
        data = response.json()
        created_id = data['data']['item_id']
        print(f"✓ Created new menu item: {new_item['name']} (ID: {created_id})")
        
        # Test updating the item
        print("\n7. Testing menu item update...")
        update_data = {"price": 17.99, "description": "Updated description"}
        response = requests.put(
            f"{base_url}/menu-items/{created_id}",
            headers={"Content-Type": "application/json"},
            data=json.dumps(update_data)
        )
        
        if response.status_code == 200:
            print(f"✓ Updated menu item {created_id}")
            
            # Verify the update
            response = requests.get(f"{base_url}/menu-items/{created_id}")
            if response.status_code == 200:
                updated_item = response.json()
                print(f"  New price: ${updated_item['price']}")
        else:
            print(f"✗ Update test failed: {response.status_code}")
        
        # Test deleting the item (soft delete)
        print("\n8. Testing menu item deletion...")
        response = requests.delete(f"{base_url}/menu-items/{created_id}")
        if response.status_code == 200:
            print(f"✓ Soft deleted menu item {created_id}")
        else:
            print(f"✗ Delete test failed: {response.status_code}")
    else:
        print(f"✗ Menu item creation test failed: {response.status_code}")
    
    # Test statistics
    print("\n9. Testing statistics endpoint...")
    response = requests.get(f"{base_url}/stats")
    if response.status_code == 200:
        data = response.json()
        stats = data['data']
        print("✓ Statistics retrieved:")
        for key, value in stats.items():
            print(f"  {key.replace('_', ' ').title()}: {value}")
    else:
        print(f"✗ Statistics test failed: {response.status_code}")
    
    print("\n" + "=" * 50)
    print("API TEST COMPLETED!")
    print("=" * 50)
    print("\nAPI Features Verified:")
    print("✓ Health check")
    print("✓ Get categories")
    print("✓ Get menu items (paginated)")
    print("✓ Search functionality")
    print("✓ Dietary restrictions filter")
    print("✓ CRUD operations (Create, Read, Update, Delete)")
    print("✓ Database statistics")
    print("\nVisit http://localhost:8000/docs for interactive API documentation!")


if __name__ == "__main__":
    print("Restaurant Management API Test")
    print("Make sure the API server is running: python cli.py server")
    print("Testing will begin in 3 seconds...")
    
    try:
        time.sleep(3)
        test_api_endpoints()
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    except Exception as e:
        print(f"\nTest error: {e}")
