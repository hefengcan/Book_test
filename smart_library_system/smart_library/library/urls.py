from django.urls import path, include
from rest_framework.routers import DefaultRouter
from library.views import UserViewSet, BookViewSet, BookCategoryViewSet, BorrowRecordViewSet, RatingViewSet, ExternalBookDataViewSet, RecommendationViewSet, DashboardViewSet, DataAnalysisViewSet, SearchViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'books', BookViewSet)
router.register(r'categories', BookCategoryViewSet)
router.register(r'borrow-records', BorrowRecordViewSet)
router.register(r'ratings', RatingViewSet)
router.register(r'external-data', ExternalBookDataViewSet)
router.register(r'recommendations', RecommendationViewSet, basename='recommendations')
router.register(r'dashboard', DashboardViewSet, basename='dashboard')
router.register(r'analytics', DataAnalysisViewSet, basename='analytics')
router.register(r'search', SearchViewSet, basename='search')

urlpatterns = [
    path('', include(router.urls)),
]