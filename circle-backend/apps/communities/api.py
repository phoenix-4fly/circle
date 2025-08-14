from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count
from .models import Community, CommunityMembership, CommunityPopularTour
from .serializers import CommunitySerializer, CommunityDetailSerializer
from apps.users.models import Sphere
from apps.users.serializers import SphereSerializer
from apps.tours.models import Tour
from apps.tours.serializers import TourListSerializer


class CommunityViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API для работы с сообществами
    """
    queryset = Community.objects.filter(is_active=True)
    permission_classes = [permissions.AllowAny]
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CommunityDetailSerializer
        return CommunitySerializer

    def get_queryset(self):
        queryset = Community.objects.filter(is_active=True)
        
        # Фильтр по сфере
        sphere_id = self.request.query_params.get('sphere')
        if sphere_id:
            queryset = queryset.filter(sphere_id=sphere_id)
        
        return queryset.select_related('sphere', 'specialization').prefetch_related('members')

    @action(detail=False, methods=['get'])
    def by_spheres(self, request):
        """
        Получить сообщества, сгруппированные по сферам деятельности
        """
        spheres = Sphere.objects.filter(is_active=True).prefetch_related('community_set')
        sphere_data = []
        
        for sphere in spheres:
            communities = sphere.community_set.filter(is_active=True)
            
            # Если нет сообщества для этой сферы - создаем виртуальное
            if not communities.exists():
                virtual_community = {
                    'id': f'sphere_{sphere.id}',
                    'name': sphere.name,
                    'description': sphere.description,
                    'sphere': SphereSerializer(sphere).data,
                    'members_count': 0,
                    'active_chats': 0,
                    'is_virtual': True
                }
            else:
                # Берем первое сообщество для сферы
                community = communities.first()
                virtual_community = CommunitySerializer(community).data
                virtual_community['is_virtual'] = False
            
            sphere_data.append(virtual_community)
        
        return Response(sphere_data)

    @action(detail=True, methods=['get'])
    def popular_tours(self, request, pk=None):
        """
        Получить популярные туры для сообщества
        """
        community = self.get_object()
        
        # Сначала пробуем получить туры из CommunityPopularTour
        popular_tours_qs = CommunityPopularTour.objects.filter(
            community=community
        ).select_related('tour').order_by('rank')
        
        if popular_tours_qs.exists():
            tours = [pt.tour for pt in popular_tours_qs[:5]]
        else:
            # Если нет специально отмеченных популярных туров,
            # ищем туры с участниками из этого сообщества
            community_members = community.members.all()
            
            tours = Tour.objects.filter(
                is_active=True,
                participants__in=community_members
            ).annotate(
                community_participants_count=Count('participants')
            ).order_by('-community_participants_count')[:5]
        
        serializer = TourListSerializer(tours, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def join(self, request, pk=None):
        """
        Присоединиться к сообществу
        """
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Требуется авторизация'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        community = self.get_object()
        
        membership, created = CommunityMembership.objects.get_or_create(
            user=request.user,
            community=community,
            defaults={'role': 'member'}
        )
        
        if created:
            return Response({
                'message': f'Вы присоединились к сообществу {community.name}',
                'joined': True
            })
        else:
            return Response({
                'message': f'Вы уже состоите в сообществе {community.name}',
                'joined': False
            })

    @action(detail=True, methods=['post'])
    def leave(self, request, pk=None):
        """
        Покинуть сообщество
        """
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Требуется авторизация'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        community = self.get_object()
        
        try:
            membership = CommunityMembership.objects.get(
                user=request.user,
                community=community
            )
            membership.delete()
            
            return Response({
                'message': f'Вы покинули сообщество {community.name}',
                'left': True
            })
        except CommunityMembership.DoesNotExist:
            return Response({
                'message': f'Вы не состоите в сообществе {community.name}',
                'left': False
            })
