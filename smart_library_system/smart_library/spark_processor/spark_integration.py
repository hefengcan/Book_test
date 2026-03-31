from django.db.models import Model
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType, DateType
from spark_processor.spark_init import get_spark_session
from spark_processor.data_cleaning import clean_book_data, clean_borrow_record_data, clean_user_data
from spark_processor.data_analysis import analyze_borrowing_trends, analyze_user_behavior, analyze_book_value, analyze_category_distribution, generate_dashboard_data

class SparkIntegrationService:
    def __init__(self):
        self.spark = get_spark_session()
    
    def django_to_spark_dataframe(self, queryset, model_class):
        """
        将Django查询集转换为Spark DataFrame
        
        Args:
            queryset: Django查询集
            model_class: Django模型类
        
        Returns:
            DataFrame: Spark DataFrame
        """
        # 获取模型字段
        fields = model_class._meta.fields
        field_names = [field.name for field in fields]
        
        # 构建Schema
        schema_fields = []
        for field in fields:
            field_type = field.get_internal_type()
            if field_type in ['CharField', 'TextField', 'EmailField', 'URLField']:
                spark_type = StringType()
            elif field_type in ['IntegerField', 'PositiveIntegerField', 'SmallIntegerField']:
                spark_type = IntegerType()
            elif field_type in ['FloatField', 'DoubleField', 'DecimalField']:
                spark_type = DoubleType()
            elif field_type in ['DateField', 'DateTimeField']:
                spark_type = DateType()
            else:
                spark_type = StringType()
            schema_fields.append(StructField(field.name, spark_type, True))
        
        schema = StructType(schema_fields)
        
        # 转换数据
        data = []
        for obj in queryset:
            row = []
            for field_name in field_names:
                value = getattr(obj, field_name)
                row.append(value)
            data.append(row)
        
        # 创建DataFrame
        df = self.spark.createDataFrame(data, schema)
        return df
    
    def get_books_dataframe(self):
        """
        获取图书数据的Spark DataFrame
        
        Returns:
            DataFrame: 清洗后的图书数据
        """
        from library.models import Book
        books = Book.objects.all()
        df = self.django_to_spark_dataframe(books, Book)
        cleaned_df = clean_book_data(self.spark, df)
        return cleaned_df
    
    def get_borrow_records_dataframe(self):
        """
        获取借阅记录数据的Spark DataFrame
        
        Returns:
            DataFrame: 清洗后的借阅记录数据
        """
        from library.models import BorrowRecord
        borrow_records = BorrowRecord.objects.all()
        df = self.django_to_spark_dataframe(borrow_records, BorrowRecord)
        cleaned_df = clean_borrow_record_data(self.spark, df)
        return cleaned_df
    
    def get_users_dataframe(self):
        """
        获取用户数据的Spark DataFrame
        
        Returns:
            DataFrame: 清洗后的用户数据
        """
        from library.models import User
        users = User.objects.all()
        df = self.django_to_spark_dataframe(users, User)
        cleaned_df = clean_user_data(self.spark, df)
        return cleaned_df
    
    def analyze_borrowing_trends(self):
        """
        分析借阅趋势
        
        Returns:
            dict: 借阅趋势分析结果
        """
        borrow_df = self.get_borrow_records_dataframe()
        trends = analyze_borrowing_trends(self.spark, borrow_df)
        
        # 转换为可序列化的格式
        result = {}
        for key, df in trends.items():
            result[key] = df.toPandas().to_dict('records')
        
        return result
    
    def analyze_user_behavior(self):
        """
        分析用户行为
        
        Returns:
            dict: 用户行为分析结果
        """
        user_df = self.get_users_dataframe()
        borrow_df = self.get_borrow_records_dataframe()
        behavior = analyze_user_behavior(self.spark, user_df, borrow_df)
        
        # 转换为可序列化的格式
        result = {}
        for key, df in behavior.items():
            result[key] = df.toPandas().to_dict('records')
        
        return result
    
    def analyze_book_value(self):
        """
        分析图书价值
        
        Returns:
            dict: 图书价值分析结果
        """
        book_df = self.get_books_dataframe()
        borrow_df = self.get_borrow_records_dataframe()
        value = analyze_book_value(self.spark, book_df, borrow_df)
        
        # 转换为可序列化的格式
        result = {}
        for key, df in value.items():
            result[key] = df.toPandas().to_dict('records')
        
        return result
    
    def analyze_category_distribution(self):
        """
        分析分类分布
        
        Returns:
            dict: 分类分布分析结果
        """
        book_df = self.get_books_dataframe()
        borrow_df = self.get_borrow_records_dataframe()
        distribution = analyze_category_distribution(self.spark, book_df, borrow_df)
        
        # 转换为可序列化的格式
        result = {}
        for key, df in distribution.items():
            result[key] = df.toPandas().to_dict('records')
        
        return result
    
    def get_dashboard_data(self):
        """
        获取仪表盘数据
        
        Returns:
            dict: 仪表盘数据
        """
        book_df = self.get_books_dataframe()
        borrow_df = self.get_borrow_records_dataframe()
        user_df = self.get_users_dataframe()
        dashboard_data = generate_dashboard_data(self.spark, book_df, borrow_df, user_df)
        
        # 转换hot_books为可序列化的格式
        if 'hot_books' in dashboard_data:
            dashboard_data['hot_books'] = dashboard_data['hot_books'].toPandas().to_dict('records')
        
        return dashboard_data
    
    def close(self):
        """
        关闭Spark会话
        """
        from spark_processor.spark_init import stop_spark_session
        stop_spark_session(self.spark)
