from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import gradio as gr

app = FastAPI()

# Pydantic Model
class Student(BaseModel):
    name: str
    age: int
    email: str


# Temporary student database
students = {
    1: {"name": "John", "age": 22, "email": "john@gmail.com"},
    2: {"name": "David", "age": 23, "email": "david@gmail.com"},
    3: {"name": "Smith", "age": 24, "email": "smith@gmail.com"}
}


# HOME
@app.get("/")
def home():
    return {"message": "Welcome to FastAPI"}


# GET - Get all students
@app.get("/students")
def get_students():
    return students


# GET - Get student by ID
@app.get("/students/{student_id}")
def get_student(student_id: int):

    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    return {
        "student_id": student_id,
        "student_details": students[student_id]
    }


# POST - Add new student
@app.post("/students")
def add_student(student_id: int, student: Student):

    if student_id in students:
        raise HTTPException(status_code=409, detail="Student already exists")

    students[student_id] = student.model_dump()

    return {
        "message": "Student added successfully",
        "student_id": student_id,
        "student_details": student
    }


# PUT - Update student
@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):

    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    students[student_id] = student.model_dump()

    return {
        "message": "Student updated successfully",
        "student_id": student_id,
        "student_details": student
    }


# DELETE - Delete student
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    del students[student_id]

    return {
        "message": "Student deleted successfully",
        "student_id": student_id
    }
# PATCH - Partially Update student
@app.patch("/students/{student_id}")
def patch_student(student_id: int, student: dict):

    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    students[student_id].update(student)

    return {
        "message": "Student partially updated successfully",
        "student_id": student_id,
        "student_details": students[student_id]
    }


# Gradio interface
def get_all_students():
    return students


def get_one_student(student_id: int):
    if student_id not in students:
        return {"error": "Student not found"}
    return {"student_id": student_id, "student_details": students[student_id]}


def add_student_ui(student_id: int, name: str, age: int, email: str):
    if student_id in students:
        return {"error": "Student already exists"}
    students[student_id] = {"name": name, "age": age, "email": email}
    return {"message": "Student added successfully", "student_id": student_id}


def update_student_ui(student_id: int, name: str, age: int, email: str):
    if student_id not in students:
        return {"error": "Student not found"}
    students[student_id] = {"name": name, "age": age, "email": email}
    return {"message": "Student updated successfully", "student_id": student_id}


def delete_student_ui(student_id: int):
    if student_id not in students:
        return {"error": "Student not found"}
    del students[student_id]
    return {"message": "Student deleted successfully", "student_id": student_id}


with gr.Blocks(title="Student API") as gradio_app:
    gr.Markdown("# Student Management")

    with gr.Tab("View Students"):
        get_all_button = gr.Button("Get all students")
        get_all_output = gr.JSON(label="Students")
        get_all_button.click(get_all_students, outputs=get_all_output)

        student_id_get = gr.Number(label="Student ID", precision=0)
        get_one_button = gr.Button("Get student")
        get_one_output = gr.JSON(label="Student")
        get_one_button.click(get_one_student, inputs=student_id_get, outputs=get_one_output)

    with gr.Tab("Add Student"):
        student_id_add = gr.Number(label="Student ID", precision=0)
        name_add = gr.Textbox(label="Name")
        age_add = gr.Number(label="Age", precision=0)
        email_add = gr.Textbox(label="Email")
        add_button = gr.Button("Add")
        add_output = gr.JSON(label="Result")
        add_button.click(
            add_student_ui,
            inputs=[student_id_add, name_add, age_add, email_add],
            outputs=add_output,
        )

    with gr.Tab("Update Student"):
        student_id_update = gr.Number(label="Student ID", precision=0)
        name_update = gr.Textbox(label="Name")
        age_update = gr.Number(label="Age", precision=0)
        email_update = gr.Textbox(label="Email")
        update_button = gr.Button("Update")
        update_output = gr.JSON(label="Result")
        update_button.click(
            update_student_ui,
            inputs=[student_id_update, name_update, age_update, email_update],
            outputs=update_output,
        )

    with gr.Tab("Delete Student"):
        student_id_delete = gr.Number(label="Student ID", precision=0)
        delete_button = gr.Button("Delete", variant="stop")
        delete_output = gr.JSON(label="Result")
        delete_button.click(
            delete_student_ui,
            inputs=student_id_delete,
            outputs=delete_output,
        )


app = gr.mount_gradio_app(app, gradio_app, path="/gradio")
