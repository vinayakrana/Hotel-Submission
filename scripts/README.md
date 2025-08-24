# Admin Registration Script

This script registers admin users directly in the Supabase database for the Hotel AI Concierge system.

## Quick Setup (Default Admin)

```bash
cd scripts
pip install -r requirements.txt
python register_admin.py --default
```

**Default Admin Credentials:**
- Email: `admin@hotel.com`
- Username: `admin`
- Password: `admin123`

## Custom Admin Registration

```bash
python register_admin.py
```

Follow the prompts to create a custom admin account with your preferred credentials.

## Features

- ✅ Secure password generation
- ✅ Password hashing (PBKDF2)
- ✅ Duplicate email checking
- ✅ Admin update capability
- ✅ Connection testing
- ✅ Input validation

## Usage Examples

### Create Default Admin
```bash
python register_admin.py --default
```

### Interactive Admin Creation
```bash
python register_admin.py
# Follow prompts to enter admin details
```

## Database Table Structure

The script creates records in the `admin_users` table with:
- `id` (UUID)
- `username` (unique)
- `email` (unique)
- `full_name`
- `password_hash` (PBKDF2 with salt)
- `role` (e.g., "manager", "supervisor")
- `department` (e.g., "front_desk", "housekeeping")
- `is_active` (boolean)
- `created_at` / `updated_at` (timestamps)