from models import Student, Examiner, Question, Exam
from utils import read_file


FILE_STUDENTS = "/home/vonelop/Desktop/s21/projects/AP1_Py_T02.ID_1375363-1/src/exercise0/data/students.txt"
FILE_EXAMINERS = "/home/vonelop/Desktop/s21/projects/AP1_Py_T02.ID_1375363-1/src/exercise0/data/examiners.txt"
FILE_QUESTIONS = "/home/vonelop/Desktop/s21/projects/AP1_Py_T02.ID_1375363-1/src/exercise0/data/questions.txt"


def main():
    list_sudents = read_file(FILE_STUDENTS, Student)
    list_examiners = read_file(FILE_EXAMINERS, Examiner)
    list_questions = read_file(FILE_QUESTIONS, Question)

    exam = Exam(list_sudents, list_examiners, list_questions)

    exam.start()


main()