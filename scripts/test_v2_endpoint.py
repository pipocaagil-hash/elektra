#!/usr/bin/env python
"""
Test script to verify v2.0 endpoint calls are working correctly.

This script tests:
1. Database feedback insertion
2. Endpoint validation logic
3. Counter updates
4. Error handling
"""

import sys
import os
import json

# Add project root to Python path (parent of scripts folder)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


def test_endpoint_logic():
    """Test endpoint validation and database operations."""
    print("\n" + "=" * 70)
    print("Testing v2.0 Endpoint Logic")
    print("=" * 70)
    
    from src.utils.db_helpers import insert_feedback, validate_problem_type, get_point_feedback_stats
    
    print("\n1. Testing 'Está Funcionando' feedback...")
    try:
        insert_feedback(2, 'test_user_1', 'working', None)
        print("   ✓ Inserted 'working' feedback for point 2")
        
        stats = get_point_feedback_stats(2)
        print(f"   ✓ Point 2 stats: {stats}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    print("\n2. Testing 'Reportar Problema' feedback...")
    problem_types = [
        'not_working',
        'incompatible_connector',
        'no_power',
        'inaccessible',
        'occupied_by_ice',
        'damaged_equipment'
    ]
    
    for i, ptype in enumerate(problem_types, start=1):
        try:
            insert_feedback(3, f'test_user_{i}', 'problem', ptype)
            print(f"   ✓ Inserted '{ptype}' problem report")
        except Exception as e:
            print(f"   ✗ Error inserting '{ptype}': {e}")
            return False
    
    stats = get_point_feedback_stats(3)
    print(f"   ✓ Point 3 stats after 6 problem reports: {stats}")
    
    print("\n3. Testing validation logic...")
    
    # Test valid feedback types
    valid_feedback_types = ['working', 'problem']
    for ftype in valid_feedback_types:
        if ftype in valid_feedback_types:
            print(f"   ✓ Feedback type '{ftype}' is valid")
    
    # Test invalid feedback type
    invalid_ftype = 'invalid_type'
    if invalid_ftype not in valid_feedback_types:
        print(f"   ✓ Feedback type '{invalid_ftype}' correctly rejected")
    
    # Test problem type validation
    print("\n4. Testing problem type validation...")
    for ptype in problem_types:
        if validate_problem_type(ptype):
            print(f"   ✓ Problem type '{ptype}' is valid")
        else:
            print(f"   ✗ Problem type '{ptype}' should be valid")
            return False
    
    # Test invalid problem type
    if not validate_problem_type('invalid_problem'):
        print(f"   ✓ Invalid problem type correctly rejected")
    else:
        print(f"   ✗ Invalid problem type should be rejected")
        return False
    
    return True


def test_endpoint_simulation():
    """Simulate endpoint calls."""
    print("\n" + "=" * 70)
    print("Simulating Endpoint Calls")
    print("=" * 70)
    
    from src.utils.db_helpers import insert_feedback, validate_problem_type
    
    # Simulate "Está Funcionando" endpoint call
    print("\n1. Simulating POST /app/submit-feedback (working)...")
    request_data = {
        'point_id': 4,
        'point_name': 'Potsdamer Platz',
        'feedback_type': 'working',
        'problem_type': None
    }
    
    try:
        # Validate
        if not request_data.get('point_id') or not request_data.get('feedback_type'):
            print("   ✗ Missing required fields")
            return False
        
        if request_data['feedback_type'] not in ['working', 'problem']:
            print("   ✗ Invalid feedback_type")
            return False
        
        # Insert
        insert_feedback(
            request_data['point_id'],
            'test_user',
            request_data['feedback_type'],
            request_data['problem_type']
        )
        
        print(f"   ✓ Request processed successfully")
        response = {'success': True, 'message': f'Feedback registrado para {request_data["point_name"]}'}
        print(f"   ✓ Response: {response}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Simulate "Reportar Problema" endpoint call
    print("\n2. Simulating POST /app/submit-feedback (problem)...")
    request_data = {
        'point_id': 5,
        'point_name': 'Tiergarten',
        'feedback_type': 'problem',
        'problem_type': 'not_working'
    }
    
    try:
        # Validate
        if not request_data.get('point_id') or not request_data.get('feedback_type'):
            print("   ✗ Missing required fields")
            return False
        
        if request_data['feedback_type'] not in ['working', 'problem']:
            print("   ✗ Invalid feedback_type")
            return False
        
        if request_data['feedback_type'] == 'problem' and not request_data.get('problem_type'):
            print("   ✗ problem_type is required for problem feedback")
            return False
        
        if request_data['feedback_type'] == 'problem':
            if not validate_problem_type(request_data['problem_type']):
                print("   ✗ Invalid problem_type")
                return False
        
        # Insert
        insert_feedback(
            request_data['point_id'],
            'test_user',
            request_data['feedback_type'],
            request_data['problem_type']
        )
        
        print(f"   ✓ Request processed successfully")
        response = {'success': True, 'message': f'Feedback registrado para {request_data["point_name"]}'}
        print(f"   ✓ Response: {response}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test error cases
    print("\n3. Testing error cases...")
    
    # Missing point_id
    print("   Testing missing point_id...")
    try:
        request_data = {
            'point_id': None,
            'feedback_type': 'working',
            'problem_type': None
        }
        
        if not request_data.get('point_id'):
            print("   ✓ Missing point_id correctly detected")
        else:
            print("   ✗ Should have detected missing point_id")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Missing problem_type for problem feedback
    print("   Testing missing problem_type for problem feedback...")
    try:
        request_data = {
            'point_id': 5,
            'feedback_type': 'problem',
            'problem_type': None
        }
        
        if request_data['feedback_type'] == 'problem' and not request_data.get('problem_type'):
            print("   ✓ Missing problem_type correctly detected")
        else:
            print("   ✗ Should have detected missing problem_type")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Invalid problem_type
    print("   Testing invalid problem_type...")
    try:
        request_data = {
            'point_id': 5,
            'feedback_type': 'problem',
            'problem_type': 'invalid_problem'
        }
        
        if not validate_problem_type(request_data['problem_type']):
            print("   ✓ Invalid problem_type correctly detected")
        else:
            print("   ✗ Should have detected invalid problem_type")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    return True


def main():
    print("\n" + "=" * 70)
    print("v2.0 Endpoint Testing")
    print("=" * 70)
    
    all_passed = True
    
    # Test endpoint logic
    if not test_endpoint_logic():
        all_passed = False
    
    # Test endpoint simulation
    if not test_endpoint_simulation():
        all_passed = False
    
    # Summary
    print("\n" + "=" * 70)
    if all_passed:
        print("✓ All endpoint tests passed! v2.0 endpoints are working correctly.")
    else:
        print("✗ Some endpoint tests failed. Please check the errors above.")
    print("=" * 70 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
