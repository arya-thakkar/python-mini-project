from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from .models import Student, Course, Department, Enrollment, Grade, Attendance
from .forms import StudentForm, CourseForm, EnrollmentForm, GradeForm, AttendanceForm

def dashboard(request):
    total_students = Student.objects.filter(status='active').count()
    total_courses = Course.objects.count()
    total_departments = Department.objects.count()
    recent_students = Student.objects.order_by('-created_at')[:5]
    
    context = {
        'total_students': total_students,
        'total_courses': total_courses,
        'total_departments': total_departments,
        'recent_students': recent_students,
    }
    return render(request, 'core/dashboard.html', context)

def student_list(request):
    query = request.GET.get('q', '')
    department = request.GET.get('department', '')
    status = request.GET.get('status', '')
    
    students = Student.objects.all()
    
    if query:
        students = students.filter(
            Q(student_id__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        )
    
    if department:
        students = students.filter(department_id=department)
    
    if status:
        students = students.filter(status=status)
    
    departments = Department.objects.all()
    
    context = {
        'students': students,
        'departments': departments,
        'query': query,
    }
    return render(request, 'core/student_list.html', context)

def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    enrollments = student.enrollments.all()
    grades = student.grades.all()
    attendances = student.attendances.all()[:10]
    
    context = {
        'student': student,
        'enrollments': enrollments,
        'grades': grades,
        'attendances': attendances,
    }
    return render(request, 'core/student_detail.html', context)

def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student created successfully!')
            return redirect('student_list')
    else:
        form = StudentForm()
    
    return render(request, 'core/student_form.html', {'form': form, 'title': 'Add Student'})

def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully!')
            return redirect('student_detail', pk=pk)
    else:
        form = StudentForm(instance=student)
    
    return render(request, 'core/student_form.html', {'form': form, 'title': 'Edit Student'})

def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully!')
        return redirect('student_list')
    
    return render(request, 'core/student_confirm_delete.html', {'student': student})

def course_list(request):
    courses = Course.objects.all()
    return render(request, 'core/course_list.html', {'courses': courses})

def attendance_view(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Attendance recorded successfully!')
            return redirect('attendance')
    else:
        form = AttendanceForm()
    
    recent_attendance = Attendance.objects.all()[:20]
    
    return render(request, 'core/attendance.html', {'form': form, 'attendances': recent_attendance})

def grade_report(request):
    students = Student.objects.filter(status='active')
    student_data = []
    
    for student in students:
        student_data.append({
            'student': student,
            'gpa': student.gpa,
            'grades': student.grades.all()
        })
    
    return render(request, 'core/grade_report.html', {'student_data': student_data})