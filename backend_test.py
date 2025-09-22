import requests
import sys
import json
from datetime import datetime

class StudentInformationSystemTester:
    def __init__(self, base_url="https://scholar-portal-6.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.headers = {'Content-Type': 'application/json'}
        self.tests_run = 0
        self.tests_passed = 0
        self.created_student_id = None
        self.created_program_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, auth_required=True):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = self.headers.copy()
        
        if auth_required and self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and len(str(response_data)) < 500:
                        print(f"   Response: {response_data}")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timeout")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_admin_login(self):
        """Test admin login with default credentials"""
        print("\n" + "="*50)
        print("TESTING AUTHENTICATION")
        print("="*50)
        
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            data={"username": "admin", "password": "password"},
            auth_required=False
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            print(f"   Token obtained: {self.token[:20]}...")
            return True
        else:
            print("❌ Login failed - cannot proceed with authenticated tests")
            return False

    def test_auth_me(self):
        """Test getting current admin info"""
        success, response = self.run_test(
            "Get Current Admin Info",
            "GET",
            "auth/me",
            200
        )
        return success

    def test_create_program(self):
        """Test creating a new program"""
        print("\n" + "="*50)
        print("TESTING PROGRAM MANAGEMENT")
        print("="*50)
        
        program_data = {
            "code": "TEST101",
            "name": "Test Program",
            "description": "A test program for API testing",
            "duration_years": 4
        }
        
        success, response = self.run_test(
            "Create Program",
            "POST",
            "programs",
            200,
            data=program_data
        )
        
        if success and 'id' in response:
            self.created_program_id = response['id']
            print(f"   Created program ID: {self.created_program_id}")
        
        return success

    def test_get_programs(self):
        """Test getting all programs"""
        success, response = self.run_test(
            "Get All Programs",
            "GET",
            "programs",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} programs")
            for program in response[:3]:  # Show first 3 programs
                print(f"   - {program.get('code', 'N/A')}: {program.get('name', 'N/A')}")
        
        return success

    def test_create_student(self):
        """Test creating a new student"""
        print("\n" + "="*50)
        print("TESTING STUDENT MANAGEMENT")
        print("="*50)
        
        # Use created program ID or fallback
        program_id = self.created_program_id if self.created_program_id else "test-program-id"
        
        student_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": f"john.doe.{datetime.now().strftime('%H%M%S')}@test.com",
            "phone": "+1234567890",
            "date_of_birth": "2000-01-15",
            "gender": "male",
            "address": "123 Test Street, Test City",
            "program_id": program_id,
            "admission_date": "2024-01-15",
            "guardian": {
                "name": "Jane Doe",
                "relationship": "Mother",
                "phone": "+1234567891",
                "email": "jane.doe@test.com",
                "address": "123 Test Street, Test City",
                "occupation": "Teacher"
            },
            "emergency_contact": "+1234567892",
            "blood_group": "O+",
            "medical_conditions": "None"
        }
        
        success, response = self.run_test(
            "Create Student",
            "POST",
            "students",
            200,
            data=student_data
        )
        
        if success and 'id' in response:
            self.created_student_id = response['id']
            student_id = response.get('student_id', 'N/A')
            print(f"   Created student ID: {self.created_student_id}")
            print(f"   Generated student ID: {student_id}")
        
        return success

    def test_get_students(self):
        """Test getting all students"""
        success, response = self.run_test(
            "Get All Students",
            "GET",
            "students",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} students")
            for student in response[:3]:  # Show first 3 students
                name = f"{student.get('first_name', '')} {student.get('last_name', '')}"
                student_id = student.get('student_id', 'N/A')
                print(f"   - {student_id}: {name}")
        
        return success

    def test_get_student_by_id(self):
        """Test getting a specific student"""
        if not self.created_student_id:
            print("⚠️  Skipping get student by ID - no student created")
            return True
            
        success, response = self.run_test(
            "Get Student by ID",
            "GET",
            f"students/{self.created_student_id}",
            200
        )
        return success

    def test_update_student(self):
        """Test updating a student"""
        if not self.created_student_id:
            print("⚠️  Skipping update student - no student created")
            return True
            
        update_data = {
            "status": "active",
            "emergency_contact": "+1234567899"
        }
        
        success, response = self.run_test(
            "Update Student",
            "PUT",
            f"students/{self.created_student_id}",
            200,
            data=update_data
        )
        return success

    def test_search_students(self):
        """Test student search functionality"""
        success, response = self.run_test(
            "Search Students",
            "GET",
            "students?search=John&status=active",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Search returned {len(response)} students")
        
        return success

    def test_dashboard_stats(self):
        """Test dashboard statistics"""
        print("\n" + "="*50)
        print("TESTING DASHBOARD")
        print("="*50)
        
        success, response = self.run_test(
            "Get Dashboard Stats",
            "GET",
            "dashboard/stats",
            200
        )
        
        if success:
            stats = response
            print(f"   Total Students: {stats.get('total_students', 'N/A')}")
            print(f"   Active Students: {stats.get('active_students', 'N/A')}")
            print(f"   Total Programs: {stats.get('total_programs', 'N/A')}")
            print(f"   Recent Admissions: {stats.get('recent_admissions', 'N/A')}")
        
        return success

    def test_delete_student(self):
        """Test deleting a student"""
        if not self.created_student_id:
            print("⚠️  Skipping delete student - no student created")
            return True
            
        success, response = self.run_test(
            "Delete Student",
            "DELETE",
            f"students/{self.created_student_id}",
            200
        )
        return success

    def run_all_tests(self):
        """Run all tests in sequence"""
        print("🚀 Starting Student Information System API Tests")
        print(f"🌐 Testing against: {self.base_url}")
        
        # Authentication tests
        if not self.test_admin_login():
            print("\n❌ Authentication failed - stopping tests")
            return False
            
        self.test_auth_me()
        
        # Program management tests
        self.test_create_program()
        self.test_get_programs()
        
        # Student management tests
        self.test_create_student()
        self.test_get_students()
        self.test_get_student_by_id()
        self.test_update_student()
        self.test_search_students()
        
        # Dashboard tests
        self.test_dashboard_stats()
        
        # Cleanup
        self.test_delete_student()
        
        # Print final results
        print("\n" + "="*50)
        print("TEST RESULTS SUMMARY")
        print("="*50)
        print(f"📊 Tests passed: {self.tests_passed}/{self.tests_run}")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return True
        else:
            failed = self.tests_run - self.tests_passed
            print(f"❌ {failed} test(s) failed")
            return False

def main():
    tester = StudentInformationSystemTester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())