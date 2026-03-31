from rest_framework import serializers
from library.models import User, Book, BookCategory, BorrowRecord, Rating, ExternalBookData

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'phone', 'avatar']

class BookCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BookCategory
        fields = ['id', 'name', 'parent', 'description']

class BookSerializer(serializers.ModelSerializer):
    # 为category字段指定序列化方式，返回分类的名称
    category = serializers.SerializerMethodField()
    
    def get_category(self, obj):
        """获取分类的名称"""
        if obj.category:
            return {'name': obj.category.name}
        return {'name': '文学'}
    
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'cover_image', 'category', 'isbn', 'summary', 'publisher', 'publish_date', 'price', 'pages', 'language', 'average_rating', 'rating_count', 'borrow_count']

class BorrowRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = BorrowRecord
        fields = ['id', 'user', 'book', 'borrow_date', 'return_date', 'due_date', 'status', 'fine_amount']

class RatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rating
        fields = ['id', 'user', 'book', 'score', 'is_collected', 'created_at']

class ExternalBookDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalBookData
        fields = ['id', 'book', 'source', 'external_id', 'title', 'author', 'external_rating', 'review_count', 'tags', 'cover_url', 'detail_url', 'price', 'publisher', 'publish_date', 'crawl_date']