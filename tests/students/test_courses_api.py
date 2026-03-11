import pytest
from django.conf import settings
from django.urls import reverse
from students.models import Course

@pytest.mark.django_db
class TestCoursesViewSet:
    """Тесты для CoursesViewSet"""

    def test_get_course_detail(self, api_client, course_factory):
        """ Проверка получения первого курса (retrieve-логика) """
        # Создаем курс через фабрику
        course = course_factory(name="Тестовый курс")

        # Строим URL для детального просмотра конкретного курса
        url = reverse('courses-detail', args=[course.id])

        # Делаем запрос через тестовый клиент
        response = api_client.get(url)

        # Проверяем код ответа
        assert response.status_code == 200

        # Проверяем, что вернулся именно тот курс
        assert response.data['id'] == course.id
        assert response.data['name'] == course.name
        assert 'students' in response.data

    def test_get_courses_list(self, api_client, course_factory):
        """ Проверка получения списка курсов (list-логика) """

        # Создаем несколько курсов через фабрику
        courses = course_factory(_quantity=5)

        # Строим URL для списка: /api/v1/courses/
        url = reverse('courses-list')

        # Делаем запрос через тестовый клиент
        response = api_client.get(url)

        # Проверяем код ответа
        assert response.status_code == 200

        # Проверяем количество курсов в ответе
        assert len(response.data) == len(courses)

        # Проверяем ID всех созданных курсов
        response_id = [item['id'] for item in response.data]
        for course in courses:
            assert course.id in response_id

    def test_filter_courses_by_id(self, api_client, course_factory):
        """ Проверка фильтрации списка курсов по id """

        # Создаем несколько курсов
        courses = course_factory(_quantity=10)

        # Выбираем один курс для фильтрации
        target_course = courses[3]

        # Строим URL с фильтром по id
        url = reverse('courses-list')

        # Делаем запрос с фильтром
        response = api_client.get(url, {'id': target_course.id})

        # Проверяем код ответа
        assert response.status_code == 200

        # Проверяем, что вернулся только один курс
        assert len(response.data) == 1

        # Проверяем, что это именно тот курс
        assert response.data[0]['id'] == target_course.id
        assert response.data[0]['name'] == target_course.name

    def test_filter_courses_by_name(self, api_client, course_factory):
        """ Проверка фильтрации списка курсов по name """

        # Создаем курсы с разными названиями
        course_factory(name="Python для начинающих")
        course_factory(name="Python для продвинутых")
        course_factory(name="Java для начинающих")
        course_factory(name="JavaScript и с чем его готовить")

        # Строим URL с фильтром по названию
        url = reverse('courses-list')

        # Фильтруем по части названия "Python"
        response = api_client.get(url, {'name': 'Python'})

        # Проверяем код ответа
        assert response.status_code == 200

        # Проверяем, что вернулись только курсы с Python в названии
        assert len(response.data) == 2
        for course_data in response.data:
            assert 'Python' in course_data['name']

    def test_create_course_success(self, api_client, student_factory, settings):
        """ Тест успешного создания курса с допустимым количеством студентов """

        # Создаем студентов для добавления в курс
        students = student_factory(_quantity=3)

        # Готовим JSON-данные для создания курса
        course_data = {
            'name': 'Новый курс по Django',
            'students': [student.id for student in students]
        }

        # Строим URL для создания:
        url = reverse('courses-list')

        # Делаем POST запрос
        response = api_client.post(url, course_data)

        # Проверяем код ответа
        assert response.status_code == 201

        # Проверяем, что курс создался в БД
        assert Course.objects.count() == 1

        # Проверяем данные созданного курса
        created_course = Course.objects.first()
        assert created_course.name == course_data['name']
        assert created_course.students.count() <= settings.MAX_STUDENTS_PER_COURSE
        assert created_course.students.count() == len(students)

    def test_update_course_success(self, api_client, course_factory, student_factory):
        """ Тест успешного обновления курса """

        # Создаем курс через фабрику
        course = course_factory(name="Старое название")

        # Создаем новых студентов для обновления
        new_students = student_factory(_quantity=2)

        # Готовим JSON-данные для обновления
        update_data = {
            'name': 'Новое название курса',
            'students': [student.id for student in new_students]
        }

        # Строим URL для обновления конкретного курса
        url = reverse('courses-detail', args=[course.id])

        # Делаем PUT запрос
        response = api_client.put(url, update_data)

        # Проверяем код ответа
        assert response.status_code == 200

        # Обновляем курс из БД и проверяем изменения
        course.refresh_from_db()
        assert course.name == update_data['name']
        assert course.students.count() == len(new_students)

    def test_partial_update_course(self, api_client, course_factory):
        """ Тест частичного обновления курса (PATCH) """

        # Создаем курс через фабрику
        course = course_factory(name="Старое название")

        # Готовим данные для частичного обновления (только имя)
        update_data = {
            'name': 'Обновленное название'
        }

        # Строим URL для частичного обновления конкретного курса
        url = reverse('courses-detail', args=[course.id])

        # Делаем PATCH запрос
        response = api_client.patch(url, update_data)

        # Проверяем код ответа
        assert response.status_code == 200

        # Проверяем, что имя обновилось
        course.refresh_from_db()
        assert course.name == update_data['name']

    def test_delete_course_success(self, api_client, course_factory):
        """ Тест успешного удаления курса """

        # Создаем курс через фабрику
        course = course_factory()

        # Проверяем, что курс есть в БД
        assert Course.objects.count() == 1

        # Строим URL для удаления конкретного курса
        url = reverse('courses-detail', args=[course.id])

        # Делаем DELETE запрос
        response = api_client.delete(url)

        # Проверяем код ответа
        assert response.status_code == 204

        # Проверяем, что курс удален из БД
        assert Course.objects.count() == 0

    def test_get_nonexistent_course(self, api_client):
        """ Тест запроса несуществующего курса """

        url = reverse('courses-detail', args=[999])
        response = api_client.get(url)

        assert response.status_code == 404

    def test_filter_courses_by_multiple_ids(self, api_client, course_factory):
        """ Проверка фильтрации по нескольким ID """

        courses = course_factory(_quantity=5)
        target_id = [courses[0].id, courses[2].id, courses[4].id]

        url = reverse('courses-list')

        # Фильтр по нескольким ID
        response = api_client.get(url, {'id': target_id})

        assert response.status_code == 200
        assert len(response.data) == len(target_id)

        response_id = [item['id'] for item in response.data]
        for target_id in target_id:
            assert target_id in response_id


    @pytest.mark.parametrize('students_count, max_limit', [
        (5, 3),  # 5 студентов при лимите 3
        (10, 5),  # 10 студентов при лимите 5
        (21, 20),  # 21 студент при лимите 20 (стандартный)
    ])
    def test_create_course_with_too_many_students(
            self, api_client, student_factory, settings, students_count, max_limit
    ):
        """ Попытка создания курса с превышением лимита студентов """

        # Устанавливаем максимальное количество
        settings.MAX_STUDENTS_PER_COURSE = max_limit

        # Создаем студентов больше лимита
        students = student_factory(_quantity=students_count)

        course_data = {
            'name': 'Курс с переполнением',
            'students': [s.id for s in students]
        }

        url = reverse('courses-list')
        response = api_client.post(url, course_data, format='json')

        assert response.status_code == 400
        assert 'students' in response.data
        assert f"больше {max_limit}" in str(response.data)

        # Проверяем, что курс не создался в БД
        from students.models import Course
        assert Course.objects.count() == 0