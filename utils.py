from prettytable import PrettyTable
import random, time, os


F = 1.68


def read_file(file: str, input_class) -> list:
    with open(file, 'r', encoding='utf-8') as f:
        if input_class.__name__ == "Student" or input_class.__name__ == "Examiner":
            output_list = list(map(lambda line: input_class(*line.strip().split()), f))
        elif input_class.__name__ == "Question":
            output_list = list(map(lambda line: input_class(line), f))
    
    return output_list


def direct_golden_ratio(count_elements: int):
    rand_num = random.random()
    tmp_prob = 0
    
    for i in range(count_elements):
        probability = (1-tmp_prob)/F

        tmp_prob += probability

        if (i == count_elements - 1) or (rand_num <= tmp_prob):
            return i


def inverse_golden_ratio(count_elements: int):
    rand_num = random.random()
    tmp_prob = 0
    
    for i in range(count_elements-1, -1, -1):
        probability = (1-tmp_prob)/F

        tmp_prob += probability

        if (i == 0) or (rand_num <= tmp_prob):
            return i


def sort_students_by_status(students):
    queue_students = []
    passed_students = []
    failed_students = []

    for student, status in students.items():
        if status == "Очередь":
            queue_students.append(student)
        elif status == "Сдал":
            passed_students.append(student)
        else:
            failed_students.append(student)

    return queue_students + passed_students + failed_students


def table_students(ns):
    table_students = PrettyTable()
    table_students.field_names = ["Студент", "Статус"]
    
    sorted_student_status = sort_students_by_status(ns.student_status)

    for student in sorted_student_status:
        table_students.add_row([student, ns.student_status[student]])
    
    return table_students


def table_working_examiners(ns, list_examiners: list):
    table_examiners = PrettyTable()
    table_examiners.field_names = ["Экзаменатор", "Текущий студент", "Всего студентов", "Завалил", "Время работы"]

    for examiner in list_examiners:
        if ns.examiner_curr_student[examiner.name] == '-':
            work_time = ns.time_work[examiner.name]
        else:
            work_time = ns.time_work[examiner.name] + time.time() - ns.start_time_taking_exam_curr_student[examiner.name]

        table_examiners.add_row([
            examiner.name, 
            ns.examiner_curr_student[examiner.name],
            ns.examiner_total_students[examiner.name],
            ns.examiner_failed_students[examiner.name],
            "{:.2f}".format(work_time)
        ])
            
    return table_examiners


def table_finished_examiners(ns, list_examiners: list):
    table_examiners = PrettyTable()
    table_examiners.field_names = ["Экзаменатор", "Всего студентов", "Завалил", "Время работы"]

    for examiner in list_examiners:
        work_time = ns.time_work[examiner.name]
        
        table_examiners.add_row([
            examiner.name,
            ns.examiner_total_students[examiner.name],
            ns.examiner_failed_students[examiner.name],
            "{:.2f}".format(work_time)
        ])
            
    return table_examiners