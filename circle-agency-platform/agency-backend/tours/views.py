from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.core.serializers.json import DjangoJSONEncoder
import json

from .models import Tour, TourProgram, TourProgramDay, TourProgramActivity
from .program_templates import get_category_template, get_activities_for_category, ACTIVITY_EXTRA_FIELDS


@staff_member_required
def edit_tour_program(request, tour_id):
    """Красивая страница редактирования программы тура"""
    tour = get_object_or_404(Tour, id=tour_id)
    
    # Проверяем права доступа
    if hasattr(request.user, 'agency_profile'):
        if tour.agency != request.user.agency_profile.agency:
            messages.error(request, 'У вас нет прав на редактирование этого тура')
            return redirect('admin:tours_tour_changelist')
    
    # Создаем программу если её нет
    program, created = TourProgram.objects.get_or_create(
        tour=tour,
        defaults={
            'overview': f'Программа тура "{tour.title}"',
            'important_notes': 'Детали уточняются'
        }
    )
    
    # Получаем или создаем дни программы
    days = []
    for day_num in range(1, tour.duration_days + 1):
        day, day_created = TourProgramDay.objects.get_or_create(
            program=program,
            day_number=day_num,
            defaults={
                'title': f'День {day_num}',
                'description': f'Программа {day_num}-го дня'
            }
        )
        
        # Получаем активности для этого дня
        activities = day.activities.all().order_by('order')
        days.append({
            'day': day,
            'activities': activities,
            'day_created': day_created
        })
    
    if request.method == 'POST':
        # Обработка сохранения программы
        return handle_program_save(request, tour, program, days)
    
    # Получаем шаблон категории
    category_template = get_category_template(tour.type.name if tour.type else "")
    activities_for_category = get_activities_for_category(tour.type.name if tour.type else "")
    
    context = {
        'tour': tour,
        'program': program,
        'days': days,
        'title': f'Программа тура: {tour.title}',
        'opts': Tour._meta,
        'category_template': category_template,
        'activities_for_category': json.dumps(activities_for_category, cls=DjangoJSONEncoder),
        'activity_extra_fields': json.dumps(ACTIVITY_EXTRA_FIELDS, cls=DjangoJSONEncoder),
    }
    
    return render(request, 'admin/tours/edit_program.html', context)


def handle_program_save(request, tour, program, days):
    """Обработка сохранения программы тура"""
    try:
        # Обрабатываем удаление активностей
        delete_activity_ids = request.POST.getlist('delete_activity_ids')
        if delete_activity_ids:
            deleted_count = TourProgramActivity.objects.filter(
                id__in=delete_activity_ids,
                day__program=program
            ).delete()[0]
            messages.success(request, f'🗑️ Удалено {deleted_count} активностей')
        
        # Сохраняем общую информацию программы
        program.overview = request.POST.get('overview', program.overview)
        program.important_notes = request.POST.get('important_notes', program.important_notes)
        program.save()
        
        # Сохраняем дни и активности
        for day_info in days:
            day = day_info['day']
            day_num = day.day_number
            
            # Обновляем информацию о дне
            day.title = request.POST.get(f'day_{day_num}_title', day.title)
            day.description = request.POST.get(f'day_{day_num}_description', day.description)
            
            start_time = request.POST.get(f'day_{day_num}_start_time')
            if start_time:
                day.start_time = start_time
                
            end_time = request.POST.get(f'day_{day_num}_end_time') 
            if end_time:
                day.end_time = end_time
                
            day.starting_location = request.POST.get(f'day_{day_num}_starting_location', day.starting_location)
            day.ending_location = request.POST.get(f'day_{day_num}_ending_location', day.ending_location)
            day.meals_included = request.POST.get(f'day_{day_num}_meals_included', day.meals_included)
            
            difficulty = request.POST.get(f'day_{day_num}_difficulty_level')
            if difficulty:
                day.difficulty_level = int(difficulty)
                
            day.save()
            
            # Обрабатываем активности для этого дня
            handle_day_activities(request, day, day_num)
        
        messages.success(request, '✅ Программа тура успешно сохранена!')
        return redirect('tours:edit_program', tour_id=tour.id)
        
    except Exception as e:
        messages.error(request, f'❌ Ошибка сохранения: {str(e)}')
        return redirect('tours:edit_program', tour_id=tour.id)


def handle_day_activities(request, day, day_num):
    """Обработка активностей для дня"""
    # Получаем количество активностей для этого дня
    activity_count = 0
    for key in request.POST.keys():
        if key.startswith(f'day_{day_num}_activity_') and key.endswith('_title'):
            activity_count += 1
    
    # Обрабатываем каждую активность
    for i in range(1, activity_count + 1):
        title = request.POST.get(f'day_{day_num}_activity_{i}_title')
        if title:  # Создаем активность только если есть название
            activity, created = TourProgramActivity.objects.get_or_create(
                day=day,
                order=i,
                defaults={'title': title}
            )
            
            # Обновляем поля активности
            activity.title = title
            activity.description = request.POST.get(f'day_{day_num}_activity_{i}_description', '')
            activity.location = request.POST.get(f'day_{day_num}_activity_{i}_location', '')
            
            time_str = request.POST.get(f'day_{day_num}_activity_{i}_time')
            if time_str:
                activity.time = time_str
                
            duration = request.POST.get(f'day_{day_num}_activity_{i}_duration')
            if duration:
                try:
                    activity.duration_minutes = int(duration)
                except ValueError:
                    pass
                    
            activity.activity_type = request.POST.get(f'day_{day_num}_activity_{i}_type', 'sightseeing')
            activity.save()


@method_decorator(csrf_exempt, name='dispatch')
class AddActivityView(View):
    """AJAX view для добавления активности"""
    
    def post(self, request):
        try:
            data = json.loads(request.body)
            day_id = data.get('day_id')
            
            day = get_object_or_404(TourProgramDay, id=day_id)
            
            # Получаем следующий порядковый номер
            next_order = day.activities.count() + 1
            
            # Создаем новую активность
            activity = TourProgramActivity.objects.create(
                day=day,
                order=next_order,
                title=f'Активность {next_order}',
                description='Описание активности'
            )
            
            return JsonResponse({
                'success': True,
                'activity_id': activity.id,
                'order': activity.order,
                'title': activity.title
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
