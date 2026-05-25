import json
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI(title="수강기록 관리 API 서버")

DATA_FILE = "courses.json"

# 1. Request Body로 받을 데이터 구조 정의 (Pydantic Model)
class Course(BaseModel):
    course_name: str
    year: str
    semester: str
    grade: str

# 2. JSON 파일 읽기 헬퍼 함수
def load_courses() -> List[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

# 3. JSON 파일 쓰기 헬퍼 함수
def save_courses(courses: List[dict]):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(courses, f, ensure_ascii=False, indent=2)


# [GET] 전체 수강기록 조회
@app.get("/courses", response_model=List[Course])
def get_all_courses():
    return load_courses()


# [POST] 새로운 수강기록 추가
@app.post("/courses", status_code=201)
def add_course(course: Course):
    courses = load_courses()
    
    # 중복 방지 로직 (선택 사항: 동일 연도/학기에 같은 과목이 있는지 체크)
    for c in courses:
        if c["course_name"] == course.course_name and c["year"] == course.year and c["semester"] == course.semester:
            raise HTTPException(status_code=400, detail="이미 해당 학기에 동일한 과목의 수강기록이 존재합니다.")
    
    # 받은 데이터를 딕셔너리로 변환 후 추가
    new_course_dict = course.model_dump()
    courses.append(new_course_dict)
    
    # 파일에 영구 저장
    save_courses(courses)
    
    return {"message": "수강기록이 성공적으로 등록되었습니다.", "data": new_course_dict}