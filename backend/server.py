from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import bcrypt
import jwt
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Settings
SECRET_KEY = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
security = HTTPBearer()

# Create the main app without a prefix
app = FastAPI(title="Student Information System API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class StudentStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    GRADUATED = "graduated"
    SUSPENDED = "suspended"

class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

# Models
class Admin(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    email: EmailStr
    password_hash: str
    full_name: str
    role: str = "admin"
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_login: Optional[datetime] = None

class AdminCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: str

class AdminLogin(BaseModel):
    username: str
    password: str

class AdminResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None

class Program(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    code: str
    name: str
    description: Optional[str] = None
    duration_years: int
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProgramCreate(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    duration_years: int

class Course(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    code: str
    name: str
    description: Optional[str] = None
    credits: int
    program_id: str
    semester: int
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CourseCreate(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    credits: int
    program_id: str
    semester: int

class Guardian(BaseModel):
    name: str
    relationship: str
    phone: str
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    occupation: Optional[str] = None

class Student(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_id: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    date_of_birth: str  # ISO date string
    gender: Gender
    address: str
    program_id: str
    admission_date: str  # ISO date string
    status: StudentStatus = StudentStatus.ACTIVE
    guardian: Guardian
    emergency_contact: str
    blood_group: Optional[str] = None
    medical_conditions: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StudentCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    date_of_birth: str
    gender: Gender
    address: str
    program_id: str
    admission_date: str
    guardian: Guardian
    emergency_contact: str
    blood_group: Optional[str] = None
    medical_conditions: Optional[str] = None

class StudentUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    status: Optional[StudentStatus] = None
    guardian: Optional[Guardian] = None
    emergency_contact: Optional[str] = None
    blood_group: Optional[str] = None
    medical_conditions: Optional[str] = None

class DashboardStats(BaseModel):
    total_students: int
    active_students: int
    total_programs: int
    recent_admissions: int

# Authentication utilities
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_access_token(data: dict) -> str:
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        admin_id: str = payload.get("sub")
        if admin_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    admin = await db.admins.find_one({"id": admin_id})
    if admin is None:
        raise HTTPException(status_code=401, detail="Admin not found")
    return AdminResponse(**admin)

# Generate student ID
async def generate_student_id() -> str:
    year = datetime.now().year
    count = await db.students.count_documents({}) + 1
    return f"ST{year}{count:04d}"

# Authentication endpoints
@api_router.post("/auth/register", response_model=AdminResponse)
async def register_admin(admin_data: AdminCreate):
    # Check if admin already exists
    existing_admin = await db.admins.find_one({"$or": [{"username": admin_data.username}, {"email": admin_data.email}]})
    if existing_admin:
        raise HTTPException(status_code=400, detail="Admin with this username or email already exists")
    
    # Create admin
    admin_dict = admin_data.dict()
    admin_dict["password_hash"] = hash_password(admin_data.password)
    del admin_dict["password"]
    
    admin = Admin(**admin_dict)
    await db.admins.insert_one(admin.dict())
    return AdminResponse(**admin.dict())

@api_router.post("/auth/login")
async def login_admin(login_data: AdminLogin):
    admin = await db.admins.find_one({"username": login_data.username})
    if not admin or not verify_password(login_data.password, admin["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not admin["is_active"]:
        raise HTTPException(status_code=401, detail="Admin account is inactive")
    
    # Update last login
    await db.admins.update_one(
        {"id": admin["id"]}, 
        {"$set": {"last_login": datetime.now(timezone.utc)}}
    )
    
    # Create access token
    access_token = create_access_token(data={"sub": admin["id"]})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "admin": AdminResponse(**admin)
    }

@api_router.get("/auth/me", response_model=AdminResponse)
async def get_current_admin_info(current_admin: AdminResponse = Depends(get_current_admin)):
    return current_admin

# Program endpoints
@api_router.post("/programs", response_model=Program)
async def create_program(program_data: ProgramCreate, current_admin: AdminResponse = Depends(get_current_admin)):
    # Check if program code already exists
    existing_program = await db.programs.find_one({"code": program_data.code})
    if existing_program:
        raise HTTPException(status_code=400, detail="Program with this code already exists")
    
    program = Program(**program_data.dict())
    await db.programs.insert_one(program.dict())
    return program

@api_router.get("/programs", response_model=List[Program])
async def get_programs(current_admin: AdminResponse = Depends(get_current_admin)):
    programs = await db.programs.find({"is_active": True}).to_list(1000)
    return [Program(**program) for program in programs]

@api_router.get("/programs/{program_id}", response_model=Program)
async def get_program(program_id: str, current_admin: AdminResponse = Depends(get_current_admin)):
    program = await db.programs.find_one({"id": program_id})
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    return Program(**program)

# Course endpoints
@api_router.post("/courses", response_model=Course)
async def create_course(course_data: CourseCreate, current_admin: AdminResponse = Depends(get_current_admin)):
    # Check if program exists
    program = await db.programs.find_one({"id": course_data.program_id})
    if not program:
        raise HTTPException(status_code=400, detail="Program not found")
    
    # Check if course code already exists
    existing_course = await db.courses.find_one({"code": course_data.code})
    if existing_course:
        raise HTTPException(status_code=400, detail="Course with this code already exists")
    
    course = Course(**course_data.dict())
    await db.courses.insert_one(course.dict())
    return course

@api_router.get("/courses", response_model=List[Course])
async def get_courses(program_id: Optional[str] = None, current_admin: AdminResponse = Depends(get_current_admin)):
    query = {"is_active": True}
    if program_id:
        query["program_id"] = program_id
    
    courses = await db.courses.find(query).to_list(1000)
    return [Course(**course) for course in courses]

# Student endpoints
@api_router.post("/students", response_model=Student)
async def create_student(student_data: StudentCreate, current_admin: AdminResponse = Depends(get_current_admin)):
    # Check if program exists
    program = await db.programs.find_one({"id": student_data.program_id})
    if not program:
        raise HTTPException(status_code=400, detail="Program not found")
    
    # Check if email already exists
    existing_student = await db.students.find_one({"email": student_data.email})
    if existing_student:
        raise HTTPException(status_code=400, detail="Student with this email already exists")
    
    # Generate student ID
    student_id = await generate_student_id()
    
    # Create student
    student_dict = student_data.dict()
    student_dict["student_id"] = student_id
    
    student = Student(**student_dict)
    await db.students.insert_one(student.dict())
    return student

@api_router.get("/students", response_model=List[Student])
async def get_students(
    skip: int = 0, 
    limit: int = 100, 
    status: Optional[StudentStatus] = None,
    program_id: Optional[str] = None,
    search: Optional[str] = None,
    current_admin: AdminResponse = Depends(get_current_admin)
):
    query = {}
    
    if status:
        query["status"] = status
    if program_id:
        query["program_id"] = program_id
    if search:
        query["$or"] = [
            {"first_name": {"$regex": search, "$options": "i"}},
            {"last_name": {"$regex": search, "$options": "i"}},
            {"student_id": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}}
        ]
    
    students = await db.students.find(query).skip(skip).limit(limit).to_list(limit)
    return [Student(**student) for student in students]

@api_router.get("/students/{student_id}", response_model=Student)
async def get_student(student_id: str, current_admin: AdminResponse = Depends(get_current_admin)):
    student = await db.students.find_one({"id": student_id})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return Student(**student)

@api_router.put("/students/{student_id}", response_model=Student)
async def update_student(
    student_id: str, 
    student_data: StudentUpdate, 
    current_admin: AdminResponse = Depends(get_current_admin)
):
    student = await db.students.find_one({"id": student_id})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Update student
    update_data = {k: v for k, v in student_data.dict().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc)
    
    await db.students.update_one({"id": student_id}, {"$set": update_data})
    
    updated_student = await db.students.find_one({"id": student_id})
    return Student(**updated_student)

@api_router.delete("/students/{student_id}")
async def delete_student(student_id: str, current_admin: AdminResponse = Depends(get_current_admin)):
    student = await db.students.find_one({"id": student_id})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    await db.students.delete_one({"id": student_id})
    return {"message": "Student deleted successfully"}

# Dashboard endpoints
@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(current_admin: AdminResponse = Depends(get_current_admin)):
    total_students = await db.students.count_documents({})
    active_students = await db.students.count_documents({"status": "active"})
    total_programs = await db.programs.count_documents({"is_active": True})
    
    # Recent admissions (last 30 days)
    thirty_days_ago = datetime.now(timezone.utc).replace(day=1)  # Simplified for demo
    recent_admissions = await db.students.count_documents({
        "created_at": {"$gte": thirty_days_ago}
    })
    
    return DashboardStats(
        total_students=total_students,
        active_students=active_students,
        total_programs=total_programs,
        recent_admissions=recent_admissions
    )

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()