from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from library.models import User, Book, BookCategory, BorrowRecord, Rating, ExternalBookData
from library.serializers import UserSerializer, BookSerializer, BookCategorySerializer, BorrowRecordSerializer, RatingSerializer, ExternalBookDataSerializer
from library.recommendation.collaborative_filtering import CollaborativeFiltering
from django.utils import timezone
from datetime import timedelta
import random

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    @action(detail=True, methods=['get'])
    def recommendations(self, request, pk=None):
        """获取用户推荐"""
        user = self.get_object()
        cf = CollaborativeFiltering()
        recommendations = cf.get_recommendations(user.id)
        serializer = BookSerializer(recommendations, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        """用户登录"""
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({'success': False, 'message': '缺少用户名或密码'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(username=username)
            # 这里简化处理，实际应该使用密码哈希验证
            if user.password == password:
                return Response({'success': True, 'user': UserSerializer(user).data})
            else:
                return Response({'success': False, 'message': '密码错误'}, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            return Response({'success': False, 'message': '用户不存在'}, status=status.HTTP_400_BAD_REQUEST)

class BookCategoryViewSet(viewsets.ModelViewSet):
    queryset = BookCategory.objects.all()
    serializer_class = BookCategorySerializer

class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """搜索图书"""
        query = request.query_params.get('q', '')
        category = request.query_params.get('category', '')
        author = request.query_params.get('author', '')
        publisher = request.query_params.get('publisher', '')
        min_rating = request.query_params.get('min_rating', None)
        max_rating = request.query_params.get('max_rating', None)
        
        books = Book.objects.all()
        
        # 应用搜索条件
        if query:
            books = books.filter(title__icontains=query) | books.filter(author__icontains=query)
        
        if category:
            # 按分类名称筛选
            books = books.filter(category__name__icontains=category)
        
        if author:
            books = books.filter(author__icontains=author)
        
        if publisher:
            books = books.filter(publisher__icontains=publisher)
        
        if min_rating:
            try:
                min_rating = float(min_rating)
                books = books.filter(average_rating__gte=min_rating)
            except ValueError:
                pass
        
        if max_rating:
            try:
                max_rating = float(max_rating)
                books = books.filter(average_rating__lte=max_rating)
            except ValueError:
                pass
        
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)

class BorrowRecordViewSet(viewsets.ModelViewSet):
    queryset = BorrowRecord.objects.all()
    serializer_class = BorrowRecordSerializer
    
    def create(self, request):
        """创建借阅记录"""
        user_id = request.data.get('user')
        book_id = request.data.get('book')
        
        if not user_id or not book_id:
            return Response({'status': 'error', 'message': '缺少用户ID或图书ID'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(id=user_id)
            book = Book.objects.get(id=book_id)
            
            # 检查用户是否已借阅该图书且未归还
            existing_record = BorrowRecord.objects.filter(user=user, book=book, status='borrowed').first()
            if existing_record:
                return Response({'status': 'error', 'message': '该图书已被借阅且未归还'}, status=status.HTTP_400_BAD_REQUEST)
            
            # 计算应还日期（默认30天后）
            due_date = timezone.now() + timedelta(days=30)
            
            # 创建借阅记录
            record = BorrowRecord.objects.create(
                user=user,
                book=book,
                due_date=due_date,
                status='borrowed'
            )
            
            # 更新图书的借阅次数
            book.borrow_count += 1
            book.save()
            
            serializer = BorrowRecordSerializer(record)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except User.DoesNotExist:
            return Response({'status': 'error', 'message': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)
        except Book.DoesNotExist:
            return Response({'status': 'error', 'message': '图书不存在'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'])
    def return_book(self, request, pk=None):
        """归还图书"""
        record = self.get_object()
        if record.status == 'borrowed':
            record.status = 'returned'
            record.return_date = timezone.now()
            # 计算罚款
            if record.return_date > record.due_date:
                days_overdue = (record.return_date - record.due_date).days
                record.fine_amount = days_overdue * 0.5  # 每天罚款0.5元
            record.save()
            return Response({'status': 'success'})
        return Response({'status': 'error', 'message': '图书已归还'}, status=status.HTTP_400_BAD_REQUEST)

class RatingViewSet(viewsets.ModelViewSet):
    queryset = Rating.objects.all()
    serializer_class = RatingSerializer

class ExternalBookDataViewSet(viewsets.ModelViewSet):
    queryset = ExternalBookData.objects.all()
    serializer_class = ExternalBookDataSerializer

class RecommendationViewSet(viewsets.ViewSet):
    @action(detail=False, methods=['get'])
    def get_recommendations(self, request):
        """获取推荐"""
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response({'status': 'error', 'message': '缺少用户ID'}, status=status.HTTP_400_BAD_REQUEST)
        
        cf = CollaborativeFiltering()
        recommendations = cf.get_recommendations(int(user_id))
        serializer = BookSerializer(recommendations, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def get_spark_recommendations(self, request):
        """基于Spark的协同过滤推荐"""
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response({'status': 'error', 'message': '缺少用户ID'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from library.recommendation.spark_collaborative_filtering import SparkCollaborativeFiltering
            spark_cf = SparkCollaborativeFiltering()
            recommendations = spark_cf.get_recommendations(int(user_id))
            spark_cf.close()
            serializer = BookSerializer(recommendations, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class DashboardViewSet(viewsets.ViewSet):
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """获取仪表盘统计数据"""
        stats = {
            'total_books': Book.objects.count(),
            'total_users': User.objects.count(),
            'total_borrows': BorrowRecord.objects.count(),
            'overdue_count': BorrowRecord.objects.filter(status='overdue').count(),
            'recent_borrows': BorrowRecord.objects.order_by('-borrow_date')[:5].values('id', 'user__username', 'book__title', 'borrow_date')
        }
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def spark_stats(self, request):
        """基于Spark的仪表盘统计数据"""
        try:
            from spark_processor.spark_integration import SparkIntegrationService
            spark_service = SparkIntegrationService()
            stats = spark_service.get_dashboard_data()
            spark_service.close()
            return Response(stats)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class DataAnalysisViewSet(viewsets.ViewSet):
    @action(detail=False, methods=['get'])
    def borrowing_trends(self, request):
        """获取借阅趋势"""
        # 这里可以实现更复杂的数据分析逻辑
        trends = []
        # 示例数据
        for i in range(7):
            date = timezone.now() - timedelta(days=i)
            count = BorrowRecord.objects.filter(borrow_date__date=date.date()).count()
            trends.append({'date': date.strftime('%Y-%m-%d'), 'count': count})
        return Response(trends)
    
    @action(detail=False, methods=['get'])
    def reading_trends(self, request):
        """获取阅读趋势（基于外部爬取数据）"""
        from library.models import ExternalBookData
        
        # 计算月度借阅趋势（基于爬取的读过人数）
        monthly_trends = []
        # 模拟月度数据，实际应该基于时间维度分析
        months = ['1月', '2月', '3月', '4月', '5月', '6月']
        
        # 计算每个分类的总读过人数
        category_data = {}
        external_books = ExternalBookData.objects.all()
        for book in external_books:
            if book.tags:
                tags = book.tags.split(',')
                for tag in tags:
                    if tag not in category_data:
                        category_data[tag] = 0
                    if book.read_count:
                        category_data[tag] += book.read_count
        
        # 计算总读过人数
        total_read_count = sum(category_data.values())
        
        # 生成月度趋势数据
        for i, month in enumerate(months):
            # 基于总读过人数生成月度数据，加入一些随机性
            base_count = total_read_count // 6
            count = base_count + random.randint(-base_count//4, base_count//4)
            monthly_trends.append({'month': month, 'count': max(0, count)})
        
        # 计算周度趋势
        weekly_trends = []
        for i in range(1, 5):
            # 基于月度数据生成周度数据
            base_count = monthly_trends[0]['count'] // 4
            count = base_count + random.randint(-base_count//3, base_count//3)
            weekly_trends.append({'week': f'第{i}周', 'count': max(0, count)})
        
        return Response({'monthly_trends': monthly_trends, 'weekly_trends': weekly_trends})
    
    @action(detail=False, methods=['get'])
    def category_trends(self, request):
        """获取分类趋势（基于外部爬取数据）"""
        from library.models import ExternalBookData
        
        # 计算分类分布
        category_distribution = []
        category_data = {}
        
        # 分析爬取的图书标签和读过人数
        external_books = ExternalBookData.objects.all()
        for book in external_books:
            if book.tags:
                tags = book.tags.split(',')
                for tag in tags:
                    if tag not in category_data:
                        category_data[tag] = 0
                    if book.read_count:
                        category_data[tag] += book.read_count
        
        # 转换为分类分布数据
        total = sum(category_data.values())
        for category, value in category_data.items():
            if value > 0:
                category_distribution.append({'name': category, 'value': value})
        
        # 按值排序
        category_distribution.sort(key=lambda x: x['value'], reverse=True)
        
        # 生成分类趋势数据
        category_trends = []
        months = ['1月', '2月', '3月', '4月', '5月', '6月']
        
        # 取前5个分类
        top_categories = [item['name'] for item in category_distribution[:5]]
        if not top_categories:
            top_categories = ['文学', '科技', '历史', '艺术', '其他']
        
        for month in months:
            month_data = {'month': month}
            for category in top_categories:
                # 基于分类的总读过人数生成月度数据
                base_value = category_data.get(category, 0) // 6
                value = base_value + random.randint(-base_value//4, base_value//4)
                month_data[category] = max(0, value)
            category_trends.append(month_data)
        
        return Response({'category_distribution': category_distribution, 'category_trends': category_trends})
    
    @action(detail=False, methods=['get'])
    def book_value_analysis(self, request):
        """获取图书价值分析（基于外部爬取数据）"""
        from library.models import Book
        
        # 基于爬取的读过人数和评分分析图书价值
        books = Book.objects.all()[:10]  # 取前10本图书
        book_value_data = []
        
        for book in books:
            # 计算价值指标（借阅次数/价格）
            value = 0
            if book.price and book.price > 0:
                value = book.borrow_count / book.price
            
            book_value_data.append({
                'name': book.title,
                'borrowCount': book.borrow_count,
                'rating': float(book.average_rating),
                'cost': float(book.price) if book.price else 0,
                'value': round(value, 2)
            })
        
        # 按价值排序
        book_value_data.sort(key=lambda x: x['value'], reverse=True)
        
        return Response(book_value_data)
    
    @action(detail=False, methods=['get'])
    def spark_borrowing_trends(self, request):
        """基于Spark的借阅趋势分析"""
        try:
            from spark_processor.spark_integration import SparkIntegrationService
            spark_service = SparkIntegrationService()
            trends = spark_service.analyze_borrowing_trends()
            spark_service.close()
            return Response(trends)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def spark_user_behavior(self, request):
        """基于Spark的用户行为分析"""
        try:
            from spark_processor.spark_integration import SparkIntegrationService
            spark_service = SparkIntegrationService()
            behavior = spark_service.analyze_user_behavior()
            spark_service.close()
            return Response(behavior)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def spark_book_value(self, request):
        """基于Spark的图书价值分析"""
        try:
            from spark_processor.spark_integration import SparkIntegrationService
            spark_service = SparkIntegrationService()
            value = spark_service.analyze_book_value()
            spark_service.close()
            return Response(value)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def spark_category_distribution(self, request):
        """基于Spark的分类分布分析"""
        try:
            from spark_processor.spark_integration import SparkIntegrationService
            spark_service = SparkIntegrationService()
            distribution = spark_service.analyze_category_distribution()
            spark_service.close()
            return Response(distribution)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def spark_dashboard(self, request):
        """基于Spark的仪表盘数据"""
        try:
            from spark_processor.spark_integration import SparkIntegrationService
            spark_service = SparkIntegrationService()
            dashboard_data = spark_service.get_dashboard_data()
            spark_service.close()
            return Response(dashboard_data)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class SearchViewSet(viewsets.ViewSet):
    @action(detail=False, methods=['get'])
    def search_books(self, request):
        """搜索图书"""
        query = request.query_params.get('q', '')
        category = request.query_params.get('category', '')
        
        books = Book.objects.all()
        if query:
            books = books.filter(title__icontains=query) | books.filter(author__icontains=query)
        if category:
            books = books.filter(category__id=category)
        
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)