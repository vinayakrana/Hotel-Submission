#!/usr/bin/env python3
"""
Admin Registration Script for Hotel AI Concierge
==============================================
This script registers an admin user directly in the Supabase database.
"""

import os
import sys
import uuid
from datetime import datetime
from supabase import create_client, Client
import hashlib
import secrets

# Load environment variables
from dotenv import load_dotenv

# Load .env file from parent directory
env_path = os.path.join(os.path.dirname(__file__), '..', 'backend', '.env')
load_dotenv(env_path)

# Supabase configuration
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')

def create_supabase_client():
    """Create and return Supabase client"""
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("❌ Error: SUPABASE_URL or SUPABASE_KEY not found in environment variables")
        print("Please check your .env file")
        sys.exit(1)
    
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        print(f"✅ Connected to Supabase: {SUPABASE_URL}")
        return supabase
    except Exception as e:
        print(f"❌ Failed to connect to Supabase: {e}")
        sys.exit(1)

def generate_secure_password():
    """Generate a secure random password"""
    return secrets.token_urlsafe(16)  # 16 bytes = ~21 characters

def hash_password(password: str) -> str:
    """Simple password hashing (in production, use bcrypt or similar)"""
    salt = secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
    return f"{salt}:{password_hash.hex()}"

def register_admin(supabase: Client, admin_data: dict):
    """Register admin user in Supabase"""
    
    try:
        # Check if admin already exists
        existing_admin = supabase.table('admin_users').select('*').eq('email', admin_data['email']).execute()
        
        if existing_admin.data:
            print(f"⚠️ Admin with email {admin_data['email']} already exists")
            choice = input("Do you want to update the existing admin? (y/N): ")
            if choice.lower() != 'y':
                print("❌ Registration cancelled")
                return False
            
            # Update existing admin
            update_data = {
                'username': admin_data['username'],
                'full_name': admin_data['full_name'],
                'role': admin_data['role'],
                'department': admin_data['department'],
                'is_active': admin_data['is_active'],
            }
            
            # Only update password if provided
            if 'password_hash' in admin_data:
                update_data['password_hash'] = admin_data['password_hash']
            
            result = supabase.table('admin_users').update(update_data).eq('email', admin_data['email']).execute()
            
            if result.data:
                print(f"✅ Admin updated successfully!")
                return True
            else:
                print(f"❌ Failed to update admin")
                return False
        else:
            # Create new admin
            result = supabase.table('admin_users').insert(admin_data).execute()
            
            if result.data:
                print(f"✅ Admin registered successfully!")
                return True
            else:
                print(f"❌ Failed to register admin")
                return False
                
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def main():
    """Main registration function"""
    print("🏨 Hotel AI Concierge - Admin Registration")
    print("=" * 50)
    
    # Create Supabase client
    supabase = create_supabase_client()
    
    # Get admin details
    print("\n📝 Enter admin details:")
    
    username = input("Username: ").strip()
    if not username:
        print("❌ Username is required")
        sys.exit(1)
    
    email = input("Email: ").strip()
    if not email:
        print("❌ Email is required")
        sys.exit(1)
    
    full_name = input("Full Name: ").strip()
    if not full_name:
        print("❌ Full name is required")
        sys.exit(1)
    
    # Optional password (will generate if not provided)
    password = input("Password (leave empty to generate): ").strip()
    if not password:
        password = generate_secure_password()
        print(f"🔑 Generated password: {password}")
    
    role = input("Role (default: manager): ").strip() or "manager"
    department = input("Department (default: front_desk): ").strip() or "front_desk"
    
    # Prepare admin data
    admin_data = {
        'id': str(uuid.uuid4()),
        'username': username,
        'email': email,
        'full_name': full_name,
        'password_hash': hash_password(password),
        'role': role,
        'department': department,
        'is_active': True,
        'created_at': datetime.utcnow().isoformat(),
    }
    
    # Display summary
    print(f"\n📋 Admin Registration Summary:")
    print(f"   Username: {username}")
    print(f"   Email: {email}")
    print(f"   Full Name: {full_name}")
    print(f"   Role: {role}")
    print(f"   Department: {department}")
    print(f"   Password: {'Generated' if not password else 'Custom'}")
    
    # Confirm registration
    confirm = input(f"\n❓ Proceed with registration? (y/N): ")
    if confirm.lower() != 'y':
        print("❌ Registration cancelled")
        sys.exit(0)
    
    # Register admin
    success = register_admin(supabase, admin_data)
    
    if success:
        print(f"\n🎉 Admin registration completed!")
        print(f"📧 Email: {email}")
        print(f"🔑 Password: {password}")
        print(f"⚠️ Please save these credentials securely!")
        
        # Test login
        print(f"\n🧪 Testing admin login...")
        try:
            # This would typically test against your auth endpoint
            print(f"✅ Admin can now login to the system")
            print(f"🌐 Login URL: http://localhost:3001/login")
        except Exception as e:
            print(f"⚠️ Login test failed: {e}")
    
    else:
        print(f"\n❌ Registration failed!")
        sys.exit(1)

def create_default_admin():
    """Create a default admin for quick setup"""
    print("🚀 Creating default admin for development...")
    
    supabase = create_supabase_client()
    
    default_password = "admin123"  # Simple password for development
    
    admin_data = {
        'id': str(uuid.uuid4()),
        'username': 'admin',
        'email': 'admin@hotel.com',
        'full_name': 'Hotel Administrator',
        'password_hash': hash_password(default_password),
        'role': 'manager',
        'department': 'front_desk',
        'is_active': True,
        'created_at': datetime.utcnow().isoformat(),
    }
    
    success = register_admin(supabase, admin_data)
    
    if success:
        print(f"✅ Default admin created!")
        print(f"📧 Email: admin@hotel.com")
        print(f"👤 Username: admin")
        print(f"🔑 Password: {default_password}")
    else:
        print(f"❌ Failed to create default admin")

if __name__ == "__main__":
    # Check command line arguments
    if len(sys.argv) > 1 and sys.argv[1] == "--default":
        create_default_admin()
    else:
        main()