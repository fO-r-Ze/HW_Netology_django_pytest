from django_filters import rest_framework as filters

from students.models import Course


class CourseFilter(filters.FilterSet):
    # Явно указываем фильтр с поиском по содержанию
    name = filters.CharFilter(lookup_expr='icontains')

    id = filters.ModelMultipleChoiceFilter(
        field_name="id",
        to_field_name="id",
        queryset=Course.objects.all(),
    )

    class Meta:
        model = Course
        fields = ("id", "name", )
