# 📅 Appointment Booking System

A full-stack appointment booking system built with FastAPI, MongoDB, and Jinja2 templates. Features user authentication, role-based access control, and an admin approval workflow with robust double-booking prevention.

## ✨ Features

### User Features
- 👤 User registration and login
- 📅 View available time slots
- 📝 Book appointments (pending admin approval)
- 📊 View appointment history and status

### Admin Features
- 🎛️ Admin dashboard with statistics
- ⏰ Create, edit, and delete availability slots
- ✅ Approve or reject appointment requests
- 🚫 Automatic double-booking prevention
- 👥 View all appointments with user details

### Security & Data Integrity
- 🔒 Password hashing with bcrypt
- 🍪 Session-based authentication
- 🔐 Role-based access control (user/admin)
- 🛡️ MongoDB unique indexes prevent double booking
- ✔️ Application-level validation

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: MongoDB with Motor (async driver)
- **Templates**: Jinja2
- **Authentication**: Passlib (bcrypt)
- **Styling**: Custom CSS with gradient design

## 📋 Prerequisites

- Python 3.8+
- MongoDB (local installation or MongoDB Atlas)

## 🚀 Installation & Setup

### 1. Clone or navigate to the project directory

```bash
cd c:\Users\parag\Desktop\FastAPI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Set up MongoDB

**Option A: Local MongoDB**
- Install MongoDB from https://www.mongodb.com/try/download/community
- Start MongoDB service:
  ```bash
  mongod --dbpath C:\data\db
  ```

**Option B: MongoDB Atlas (Cloud)**
- Create a free cluster at https://www.mongodb.com/cloud/atlas
- Get your connection string
- Update `MONGODB_URL` in `.env` file

### 6. Configure environment variables

Copy `.env.example` to `.env`:
```bash
copy .env.example .env
```

Edit `.env` and update if needed:
```
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=appointment_booking
SECRET_KEY=your-secret-key-here-change-in-production
DEBUG=True
```

### 7. Seed the database

```bash
python seed.py
```

This creates:
- Admin user: `admin@example.com` / `admin123`
- Test user: `user@example.com` / `user123`
- Sample availability slots for the next 7 days

### 8. Run the application

```bash
uvicorn app.main:app --reload
```

The application will be available at: **http://localhost:8000**

## 👥 Default Login Credentials

### Admin Account
- **Email**: admin@example.com
- **Password**: admin123

### Test User Account
- **Email**: user@example.com
- **Password**: user123

⚠️ **Important**: Change these credentials in production!

## 📱 Usage Guide

### For Users

1. **Register**: Create a new account at `/register`
2. **Login**: Sign in at `/login`
3. **Browse Slots**: View available time slots at `/slots`
4. **Book Appointment**: Click "Book" on any available slot
5. **Check Status**: View your appointments at `/my-appointments`

### For Admins

1. **Login**: Sign in with admin credentials
2. **Dashboard**: View statistics at `/admin/dashboard`
3. **Manage Slots**: 
   - Create new slots at `/admin/slots/new`
   - Edit or delete existing slots at `/admin/slots`
4. **Manage Appointments**:
   - View all appointments at `/admin/appointments`
   - Approve or reject pending appointments

## 🏗️ Project Structure

```
FastAPI/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── database.py             # MongoDB connection & indexes
│   ├── config.py               # Configuration settings
│   ├── models/                 # Pydantic models
│   │   ├── user.py
│   │   ├── availability.py
│   │   └── appointment.py
│   ├── routes/                 # API endpoints
│   │   ├── auth.py            # Login, logout, register
│   │   ├── appointments.py    # User booking
│   │   └── admin.py           # Admin management
│   ├── utils/                  # Utilities
│   │   ├── auth.py            # Password hashing
│   │   └── dependencies.py    # Auth dependencies
│   ├── templates/              # Jinja2 templates
│   └── static/                 # CSS files
├── requirements.txt
├── seed.py                     # Database seeding script
├── .env.example
└── README.md
```

## 🔒 Double-Booking Prevention

The system prevents double booking at multiple levels:

1. **Database Level**: MongoDB partial unique index on `slot_id` where `status="approved"`
2. **Application Level**: Validation before booking and approval
3. **UI Level**: Only shows available slots without approved appointments

## 🎨 API Endpoints

### Authentication
- `GET /` - Home (redirects based on role)
- `GET /login` - Login page
- `POST /login` - Process login
- `GET /register` - Registration page
- `POST /register` - Process registration
- `POST /logout` - Logout

### User Endpoints
- `GET /slots` - View available slots
- `POST /book/{slot_id}` - Book appointment
- `GET /my-appointments` - View user's appointments

### Admin Endpoints
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/slots` - List all slots
- `GET /admin/slots/new` - Create slot form
- `POST /admin/slots` - Create slot
- `GET /admin/slots/{id}/edit` - Edit slot form
- `POST /admin/slots/{id}/edit` - Update slot
- `POST /admin/slots/{id}/delete` - Delete slot
- `GET /admin/appointments` - List all appointments
- `POST /admin/appointments/{id}/approve` - Approve appointment
- `POST /admin/appointments/{id}/reject` - Reject appointment

## 🧪 Testing

### Manual Testing Checklist

1. ✅ User registration and login
2. ✅ View available slots
3. ✅ Book an appointment
4. ✅ Admin approval workflow
5. ✅ Double-booking prevention
6. ✅ Slot management (create/edit/delete)
7. ✅ Role-based access control

## 🐛 Troubleshooting

### MongoDB Connection Error
- Ensure MongoDB is running
- Check `MONGODB_URL` in `.env` file
- Verify network connectivity (for Atlas)

### Import Errors
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

### Session Issues
- Clear browser cookies
- Check `SECRET_KEY` in `.env`

## 📝 License

This project is open source and available for educational purposes.

## 👨‍💻 Development

Built with ❤️ using FastAPI and MongoDB.
