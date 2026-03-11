from rest_framework import serializers
from django.conf import settings

from students.models import Course


class CourseSerializer(serializers.ModelSerializer):

    class Meta:
        model = Course
        fields = ("id", "name", "students")

    def validate_students(self, value):
        """ Валидация количества студентов на курсе """

        # Получаем максимальное количество из настроек
        max_students = settings.MAX_STUDENTS_PER_COURSE

        # Проверяем количество студентов
        if len(value) > max_students:
            raise serializers.ValidationError(
                f"На курсе не может быть больше {max_students} студентов. "
                f"Вы пытаетесь добавить {len(value)} студентов."
            )

        return value

    def validate(self, data):
        """ Дополнительная валидация для обновления существующего курса """

        if self.instance:
            # Проверяем количество студентов при обновлении
            if 'students' in data:
                student_count = len(data['students'])
            else:
                student_count = self.instance.students.count()

            max_students = settings.MAX_STUDENTS_PER_COURSE

            if student_count > max_students:
                raise serializers.ValidationError({
                    'students': f"На курсе не может быть больше {max_students} студентов. "
                                f"Текущее количество: {student_count}"
                })

        return data