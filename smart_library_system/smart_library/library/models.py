from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

# 扩展用户模型
class User(AbstractUser):
    ROLE_CHOICES = [
        ('user', '普通用户'),
        ('admin', '管理员'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user', verbose_name='角色')
    email = models.EmailField(unique=True, verbose_name='邮箱')
    phone = models.CharField(max_length=20, null=True, blank=True, verbose_name='手机号')
    avatar = models.URLField(null=True, blank=True, verbose_name='头像')
    
    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户管理'

# 图书分类模型
class BookCategory(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='分类名称')
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='父分类')
    description = models.TextField(null=True, blank=True, verbose_name='分类描述')
    
    class Meta:
        verbose_name = '图书分类'
        verbose_name_plural = '分类管理'

# 图书模型
class Book(models.Model):
    title = models.CharField(max_length=200, verbose_name='书名')
    author = models.CharField(max_length=100, verbose_name='作者')
    cover_image = models.URLField(null=True, blank=True, verbose_name='封面图片')
    category = models.ForeignKey(BookCategory, on_delete=models.SET_NULL, null=True, verbose_name='分类')
    isbn = models.CharField(max_length=20, unique=True, verbose_name='ISBN')
    summary = models.TextField(null=True, blank=True, verbose_name='简介')
    publisher = models.CharField(max_length=100, null=True, blank=True, verbose_name='出版社')
    publish_date = models.DateField(null=True, blank=True, verbose_name='出版日期')
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='价格')
    pages = models.IntegerField(null=True, blank=True, verbose_name='页数')
    language = models.CharField(max_length=50, null=True, blank=True, verbose_name='语言')
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0, verbose_name='平均评分')
    rating_count = models.IntegerField(default=0, verbose_name='评分数量')
    borrow_count = models.IntegerField(default=0, verbose_name='借阅次数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '图书'
        verbose_name_plural = '图书管理'

# 借阅记录模型
class BorrowRecord(models.Model):
    STATUS_CHOICES = [
        ('borrowed', '已借阅'),
        ('returned', '已归还'),
        ('overdue', '逾期'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name='图书')
    borrow_date = models.DateTimeField(default=timezone.now, verbose_name='借阅日期')
    return_date = models.DateTimeField(null=True, blank=True, verbose_name='归还日期')
    due_date = models.DateTimeField(verbose_name='应还日期')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='borrowed', verbose_name='状态')
    fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='罚款金额')
    
    class Meta:
        verbose_name = '借阅记录'
        verbose_name_plural = '借阅管理'

# 评分/收藏记录模型
class Rating(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name='图书')
    score = models.IntegerField(choices=[(1, '1分'), (2, '2分'), (3, '3分'), (4, '4分'), (5, '5分')], null=True, blank=True, verbose_name='评分')
    is_collected = models.BooleanField(default=False, verbose_name='是否收藏')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        unique_together = ('user', 'book')
        verbose_name = '评分/收藏记录'
        verbose_name_plural = '评分管理'

# 外部爬取数据模型
class ExternalBookData(models.Model):
    book = models.ForeignKey(Book, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='关联图书')
    source = models.CharField(max_length=50, verbose_name='数据源')
    external_id = models.CharField(max_length=100, verbose_name='外部ID')
    title = models.CharField(max_length=200, verbose_name='书名')
    author = models.CharField(max_length=100, verbose_name='作者')
    external_rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True, verbose_name='外部评分')
    review_count = models.IntegerField(null=True, blank=True, verbose_name='评论数量')
    read_count = models.IntegerField(null=True, blank=True, verbose_name='读过人数')
    want_read_count = models.IntegerField(null=True, blank=True, verbose_name='想读人数')
    reading_count = models.IntegerField(null=True, blank=True, verbose_name='在读人数')
    tags = models.TextField(null=True, blank=True, verbose_name='标签')
    cover_url = models.URLField(null=True, blank=True, verbose_name='封面URL')
    local_cover_path = models.CharField(max_length=255, null=True, blank=True, verbose_name='本地封面路径')
    detail_url = models.URLField(null=True, blank=True, verbose_name='详情URL')
    price = models.CharField(max_length=50, null=True, blank=True, verbose_name='价格')
    publisher = models.CharField(max_length=100, null=True, blank=True, verbose_name='出版社')
    publish_date = models.CharField(max_length=50, null=True, blank=True, verbose_name='出版日期')
    crawl_date = models.DateField(default=timezone.now, verbose_name='爬取日期')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        unique_together = ('source', 'external_id')
        verbose_name = '外部爬取数据'
        verbose_name_plural = '外部数据管理'
