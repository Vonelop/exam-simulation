from multiprocessing import Process, Manager
import random, time, os, utils


class Student:
    def __init__(self, name, gender):
        self.name = name
        self.gender = gender
    
    def choose_answer(self, list_words: list) -> str:
        count_words = len(list_words)

        if self.gender == 'Ж':
            choosed_index = utils.inverse_golden_ratio(count_words)
        elif self.gender == 'М':
            choosed_index = utils.direct_golden_ratio(count_words)
            
        return list_words[choosed_index]


class Examiner(Student):
    BAD, GOOD, NEUTRAL = 0, 1, 2

    def __init__(self, name, gender):
        super().__init__(name, gender)
        self.mood = self.__change_mood()

    def __change_mood(self):
        num = random.randint(1, 8)
        
        if num <= 1:
            mood = self.BAD
        elif num <= 3:
            mood = self.GOOD
        elif num <= 8:
            mood = self.NEUTRAL

        return mood

    def left_to_dinner(self):
        time.sleep(random.randint(12, 18))

    def take_exam_student(self, ns, student: Student, questions: list['Question']) -> int:
        """
        0 - экзамен не сдан
        1 - экзамен сдан
        """
        start_i = random.randint(0, len(questions)-3-1)

        right_answer = 0
        wrong_answer = 0

        for i in range(start_i, start_i + 3):
            list_answers = self.ask_question(questions[i])
            student_answer = student.choose_answer(questions[i].list_words)

            if student_answer in list_answers:
                right_answer += 1
                ns.count_correct_answer[questions[i].question_str] += 1
            else:
                wrong_answer += 1

        if right_answer > wrong_answer:
            result = 1
        else:
            result = 0
    
        return result
    
    def ask_question(self, question: 'Question') -> list:
        tmp_list_words = question.list_words.copy()
        list_answers = []
        one_more = 1
        index = 0

        while one_more == 1:
            list_answers.append(self.choose_answer(tmp_list_words))
            tmp_list_words.remove(list_answers[index])
            index += 1
            
            if tmp_list_words:
                one_more = random.randint(1,3)
            else:
                one_more = 0

        return list_answers


class Question:
    def __init__(self, question_str: str):
        self.question_str = question_str.strip()
        self.list_words = question_str.strip().split(' ')
    

class Exam:
    def __init__(self, students: list, examiners: list, questions: list):
        self._list_students: list[Student] = students
        self._list_examiners: list[Examiner] = examiners
        self._list_questions: list[Question] = questions

        self._manager = Manager()
        self._ns = self._manager.Namespace()
        
        # count working process
        self._ns.run = len(self._list_examiners)
        
        # queue
        self._ns.student_queue = self._manager.list()

        # students_data
        self._ns.student_status = self._manager.dict()

        # examiners data
        self._ns.examiner_curr_student = self._manager.dict()
        self._ns.examiner_total_students = self._manager.dict()
        self._ns.examiner_failed_students = self._manager.dict()

        # questions data
        self._ns.count_correct_answer = self._manager.dict()

        # time data
        self._ns.time_start_exam = time.time()
        self._ns.time_dinner = self._ns.time_start_exam + 30
        self._ns.time_work = self._manager.dict()
        self._ns.start_time_taking_exam_curr_student = self._manager.dict()
        self._ns.time_taking_exam = self._manager.dict()

        for examiner in self._list_examiners:
            self._ns.examiner_curr_student[examiner.name] = '-'
            self._ns.examiner_total_students[examiner.name] = 0
            self._ns.examiner_failed_students[examiner.name] = 0
            self._ns.time_work[examiner.name] = 0
            self._ns.start_time_taking_exam_curr_student[examiner.name] = 0

        for student in self._list_students:
            self._ns.student_queue.append(student)
            self._ns.student_status[student.name] = "Очередь"
            self._ns.time_taking_exam[student.name] = 0

        for question in self._list_questions:
            self._ns.count_correct_answer[question.question_str] = 0
    
    def start(self):
        processes: list[Process] = []
        
        for examiner in self._list_examiners:
            p = Process(
                target=self._examiner_worker,
                args=(examiner, self._ns, self._list_questions)
            )
            p.start()
            processes.append(p)

        os.system('cls' if os.name == 'nt' else 'clear')

        while self._ns.run:
            time.sleep(0.05)
            table_students = utils.table_students(self._ns)
            table_examiners = utils.table_working_examiners(self._ns, self._list_examiners)
            all_time = self.info_exam_all_time()
            left_in_queue = self.info_exam_left_in_queue()
            len_queue = len(self._list_students)

            os.system('cls' if os.name == 'nt' else 'clear')

            print(f"{table_students}\n\n{table_examiners}\n")
            print(f"Осталось в очереди: {left_in_queue} из {len_queue}")
            print(f"Время с момента начала экзамена: {all_time}")


        for p in processes:
            p.join()

        os.system('cls' if os.name == 'nt' else 'clear')

        table_students = utils.table_students(self._ns)
        table_examiners = utils.table_finished_examiners(self._ns, self._list_examiners)
        best_students = self.info_exam_best_students()
        best_examiners = self.info_exam_best_examiners()
        worst_students = self.info_exam_worst_students()
        best_questions = self.info_exam_best_questions()
        is_exam_succesed = self.is_exam_succesed()

        # print(self._ns.count_correct_answer)

        print(f"{table_students}\n\n{table_examiners}\n")
        print(f"Время с момента начала экзамена и до момента и его завершения: {all_time}")
        print(f"Имена лучших студентов: {', '.join(best_students)}")
        print(f"Имена лучших экзаменаторов: {', '.join(best_examiners)}")
        print(f"Имена студентов, которых после экзамена отчислят: {', '.join(worst_students)}")
        print(f"Лучшие вопросы: {','.join(best_questions)}")
        if is_exam_succesed:
            print(f"Вывод: экзамен удался")
        else:
            print(f"Вывод: экзамен не удался")


    def _examiner_worker(self, examiner: Examiner, ns, questions: list['Question']):
        time.sleep(random.uniform(0, 0.1))
        exam_time = random.randint(len(examiner.name)-1, len(examiner.name)+1)
        was_dinner = 0

        while True:
            if not was_dinner and time.time() >= ns.time_dinner and ns.student_queue:
                ns.examiner_curr_student[examiner.name] = '-'
                examiner.left_to_dinner()
                was_dinner = 1

            try:
                ns.start_time_taking_exam_curr_student[examiner.name] = time.time()
                student: Student = ns.student_queue.pop(0)
                ns.examiner_curr_student[examiner.name] = student.name
                
                if examiner.mood == examiner.BAD:
                    exam_passed = 0
                elif examiner.mood == examiner.GOOD:
                    exam_passed = 1
                else:
                    exam_passed = examiner.take_exam_student(self._ns, student, questions)

                time.sleep(exam_time)
                
                if exam_passed:
                    ns.student_status[student.name] = 'Сдал'
                else:
                    ns.student_status[student.name] = 'Провалил'
                    ns.examiner_failed_students[examiner.name] += 1

                ns.time_work[examiner.name] += time.time() - ns.start_time_taking_exam_curr_student[examiner.name]
                ns.time_taking_exam[student.name] = time.time() - ns.start_time_taking_exam_curr_student[examiner.name]
                ns.start_time_taking_exam_curr_student[examiner.name] = 0
                ns.examiner_total_students[examiner.name] += 1
                ns.examiner_curr_student[examiner.name] = '-'
            except IndexError:
                ns.run -= 1
                break

    def info_exam_left_in_queue(self):
        count_students_taking_exam = 0

        for examiner in self._list_examiners:
            if self._ns.examiner_curr_student[examiner.name] != '-':
                count_students_taking_exam += 1

        left_in_queue = len(self._ns.student_queue) + count_students_taking_exam

        return left_in_queue

    def info_exam_all_time(self):
        all_time_exam = time.time() - self._ns.time_start_exam
        all_time_exam = "{:.2f}".format(all_time_exam)

        return all_time_exam
    
    def info_exam_best_students(self):
        list_best_students = []
        best_time = 10**10

        for student in self._list_students:
            if self._ns.student_status[student.name] == "Сдал" and self._ns.time_taking_exam[student.name] < best_time:
                best_time = self._ns.time_taking_exam[student.name]
                list_best_students = [student.name]
            elif self._ns.student_status[student.name] == "Сдал" and self._ns.time_taking_exam[student.name] == best_time:
                list_best_students.append(student.name)

        return list_best_students
    
    def info_exam_best_examiners(self):
        list_best_examiners = []
        best_percent = 10**10

        for examiner in self._list_examiners:
            tmp_percent = self._ns.examiner_failed_students[examiner.name] / self._ns.examiner_total_students[examiner.name]

            if tmp_percent < best_percent:
                best_percent = tmp_percent
                list_best_examiners = [examiner.name]
            elif tmp_percent == best_percent:
                list_best_examiners.append(examiner.name)

        return list_best_examiners
    
    def info_exam_worst_students(self):
        list_best_students = []
        best_time = 10**10

        for student in self._list_students:
            if self._ns.student_status[student.name] == "Провалил" and self._ns.time_taking_exam[student.name] < best_time:
                best_time = self._ns.time_taking_exam[student.name]
                list_best_students = [student.name]
            elif self._ns.student_status[student.name] == "Провалил" and self._ns.time_taking_exam[student.name] == best_time:
                list_best_students.append(student.name)

        return list_best_students
    
    def info_exam_best_questions(self):
        list_best_questions = []
        best_count_correct_answer = 0

        for question in self._list_questions:
            if best_count_correct_answer < self._ns.count_correct_answer[question.question_str]:
                list_best_questions = [question.question_str]
                best_count_correct_answer = self._ns.count_correct_answer[question.question_str]
            elif best_count_correct_answer == self._ns.count_correct_answer[question.question_str]:
                 list_best_questions.append(question.question_str)

        return list_best_questions
    
    def is_exam_succesed(self):
        is_exam_succesed = 0
        count_succesed = 0
        count_students = 0

        for student, status in self._ns.student_status.items():
            if status == "Сдал":
                count_succesed += 1
            
            count_students += 1

        if count_succesed / count_students > 0.85:
            is_exam_succesed = 1

        return is_exam_succesed    