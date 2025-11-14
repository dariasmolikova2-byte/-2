import time
import sys


class Teacher:
   def __init__(self, last_name, first_name, classroom):
       self.last_name = last_name.strip()
       self.first_name = first_name.strip()
       self.classroom = int(classroom.strip())  # Номер класу як int




class Student:
   def __init__(self, last_name, first_name, grade, classroom, bus):
       self.last_name = last_name.strip()
       self.first_name = first_name.strip()
       self.grade = int(grade.strip())
       self.classroom = int(classroom.strip())
       self.bus = int(bus.strip())
       self.teacher_last_name = "N/A"
       self.teacher_first_name = "N/A"


   def get_full_info(self):
       return f"{self.last_name}, {self.first_name}, {self.grade}, {self.classroom}, {self.bus}, {self.teacher_last_name}, {self.teacher_first_name}"


   def get_classroom_info(self):
       return f"{self.last_name}, {self.first_name} (G: {self.grade})"


   def get_bus_info(self):
       return f"{self.last_name}, {self.first_name}, {self.grade}, {self.classroom}"


   def get_teacher_info(self):
       return f"{self.last_name}, {self.first_name}"
class SchoolSearch:
   def __init__(self, list_file, teachers_file):
       self.class_to_teacher = {}
       self.class_to_students = {}
       self.grade_to_classrooms = {}
       self.student_by_lastname = {}
       self.bus_route_to_students = {}
       self.load_data(list_file, teachers_file)


   def load_data(self, list_file, teachers_file):
       try:
           with open(teachers_file, 'r', encoding='utf-8') as f:
               for line in f:
                   try:
                       parts = line.strip().split(', ')
                       if len(parts) < 3: continue
                       teacher = Teacher(parts[0], parts[1], parts[2])
                       self.class_to_teacher[teacher.classroom] = teacher
                   except Exception as e:
                       print(f"Помилка обробки teachers.txt: {line.strip()}. {e}", file=sys.stderr)
       except FileNotFoundError:
           print(f"Помилка: файл {teachers_file} не знайдено. Переконайтеся, що він у корені проєкту.",
                 file=sys.stderr)
           sys.exit(1)


       try:
           with open(list_file, 'r', encoding='utf-8') as f:
               for line in f:
                   try:
                       parts = line.strip().split(', ')
                       if len(parts) < 5: continue
                       student = Student(parts[0], parts[1], parts[2], parts[3], parts[4])
                       if student.classroom in self.class_to_teacher:
                           teacher = self.class_to_teacher[student.classroom]
                           student.teacher_last_name = teacher.last_name
                           student.teacher_first_name = teacher.first_name
                       if student.classroom not in self.class_to_students:
                           self.class_to_students[student.classroom] = []
                       self.class_to_students[student.classroom].append(student)
                       if student.grade not in self.grade_to_classrooms:
                           self.grade_to_classrooms[student.grade] = set()
                       self.grade_to_classrooms[student.grade].add(student.classroom)
                       if student.last_name not in self.student_by_lastname:
                           self.student_by_lastname[student.last_name] = []
                       self.student_by_lastname[student.last_name].append(student)
                       if student.bus not in self.bus_route_to_students:
                           self.bus_route_to_students[student.bus] = []
                       self.bus_route_to_students[student.bus].append(student)


                   except Exception as e:
                       print(f"Помилка обробки list.txt: {line.strip()}. {e}", file=sys.stderr)
       except FileNotFoundError:
           print(f"Помилка: файл {list_file} не знайдено. Переконайтеся, що він у корені проєкту.", file=sys.stderr)
           sys.exit(1)


   def execute_query(self, query):
       start_time = time.time() * 1000
       output_lines = []


       parts = query.split()
       command = parts[0].upper()


       if command == "C:":
           try:
               classroom = int(parts[1])
               if len(parts) == 2:
                   if classroom in self.class_to_students:
                       students = sorted(self.class_to_students[classroom], key=lambda s: (s.last_name, s.first_name))
                       output_lines.extend(s.get_classroom_info() for s in students)
               elif len(parts) == 3 and parts[2].upper() == "T":
                   if classroom in self.class_to_teacher:
                       t = self.class_to_teacher[classroom]
                       output_lines.append(f"{t.last_name}, {t.first_name}")
           except (IndexError, ValueError):
               output_lines.append(
                   "Некоректний формат C: запиту. Використовуйте 'C: <Classroom>' або 'C: <Classroom> T'")


       elif command == "G:":
           if len(parts) == 3 and parts[2].upper() == "T":
               try:
                   grade = int(parts[1])
                   if grade in self.grade_to_classrooms:
                       classrooms = sorted(list(self.grade_to_classrooms[grade]))


                       teachers_output_data = set()
                       for cl in classrooms:
                           if cl in self.class_to_teacher:
                               t = self.class_to_teacher[cl]
                               teachers_output_data.add((t.last_name, t.first_name, cl))
                       sorted_teachers = sorted(list(teachers_output_data))
                       output_lines.extend(f"{t[0]}, {t[1]} (C: {t[2]})" for t in sorted_teachers)


               except (IndexError, ValueError):
                   output_lines.append("Некоректний формат G: запиту. Використовуйте 'G: <Grade> T'")
           else:
               output_lines.append("Некоректний формат G: запиту. Використовуйте 'G: <Grade> T'")


       elif command == "STUDENT:":
           try:
               last_name = parts[1].upper()
               if last_name in self.student_by_lastname:
                   students = sorted(self.student_by_lastname[last_name], key=lambda s: s.first_name)
                   output_lines.extend(s.get_full_info() for s in students)
           except IndexError:
               output_lines.append("Некоректний формат Student: запиту. Використовуйте 'Student: <StLastName>'")


       elif command == "BUS:":
           try:
               bus_route = int(parts[1])
               if bus_route in self.bus_route_to_students:
                   students = sorted(self.bus_route_to_students[bus_route], key=lambda s: (s.last_name, s.first_name))
                   output_lines.extend(s.get_bus_info() for s in students)
           except (IndexError, ValueError):
               output_lines.append("Некоректний формат Bus: запиту. Використовуйте 'Bus: <BusRoute>'")


       elif command == "T:":
           try:
               last_name = parts[1].upper()
               teacher_classroom = None
               for t in self.class_to_teacher.values():
                   if t.last_name.upper() == last_name:
                       teacher_classroom = t.classroom
                       break


               if teacher_classroom is not None and teacher_classroom in self.class_to_students:
                   students = sorted(self.class_to_students[teacher_classroom],
                                     key=lambda s: (s.last_name, s.first_name))
                   output_lines.extend(s.get_teacher_info() for s in students)
               else:
                   output_lines.append("Вчителя з таким прізвищем або його класу не знайдено.")


           except IndexError:
               output_lines.append("Некоректний формат T: запиту. Використовуйте 'T: <TLastName>'")


       else:
           output_lines.append("Невідома команда.")


       for line in output_lines:
           print(line)


       end_time = time.time() * 1000
       elapsed_time = int(end_time - start_time)
       print(f"{elapsed_time}ms")


def main():
   list_file = 'list.txt'
   teachers_file = 'teachers.txt'


   print("Завантаження даних...")


   search_app = SchoolSearch(list_file, teachers_file)
   print("Дані завантажено. Введіть команду (наприклад, C: 104, G: 6 T, Quit):")


   while True:
       try:
           query = input().strip()
       except EOFError:
           query = "Quit"


       if query.upper() == "QUIT":
           print("bye!")
           break


       if query:
           search_app.execute_query(query)




if __name__ == "__main__":
   main()
