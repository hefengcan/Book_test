import time
import threading
import schedule
import logging
from datetime import datetime
from spark_processor.spark_init import get_spark_session, stop_spark_session

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='spark_job.log'
)
logger = logging.getLogger('SparkJobScheduler')

class SparkJob:
    """
    Spark作业基类
    """
    def __init__(self, name, description=""):
        self.name = name
        self.description = description
        self.status = "pending"
        self.start_time = None
        self.end_time = None
        self.execution_time = None
        self.logs = []
    
    def run(self, spark):
        """
        运行作业
        
        Args:
            spark: SparkSession对象
        
        Returns:
            bool: 作业是否成功执行
        """
        raise NotImplementedError("Subclasses must implement run method")
    
    def log(self, message):
        """
        记录作业日志
        
        Args:
            message: 日志消息
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] {message}"
        self.logs.append(log_message)
        logger.info(f"[{self.name}] {message}")
    
    def start(self):
        """
        开始作业
        """
        self.status = "running"
        self.start_time = datetime.now()
        self.log(f"作业开始执行")
    
    def complete(self, success=True):
        """
        完成作业
        
        Args:
            success: 作业是否成功
        """
        self.status = "completed" if success else "failed"
        self.end_time = datetime.now()
        if self.start_time:
            self.execution_time = (self.end_time - self.start_time).total_seconds()
        self.log(f"作业执行{'成功' if success else '失败'}，执行时间: {self.execution_time:.2f}秒")

class DataCleaningJob(SparkJob):
    """
    数据清洗作业
    """
    def __init__(self):
        super().__init__("data_cleaning", "清洗和预处理图书借阅数据")
    
    def run(self, spark):
        """
        运行数据清洗作业
        
        Args:
            spark: SparkSession对象
        
        Returns:
            bool: 作业是否成功执行
        """
        try:
            from spark_processor.data_cleaning import preprocess_data
            from library.models import Book, BorrowRecord, User
            
            self.start()
            self.log("开始数据清洗作业")
            
            # 获取数据
            books = Book.objects.all()
            borrow_records = BorrowRecord.objects.all()
            users = User.objects.all()
            
            self.log(f"获取到 {len(books)} 本图书，{len(borrow_records)} 条借阅记录，{len(users)} 个用户")
            
            # 转换为Spark DataFrame
            from spark_processor.spark_integration import SparkIntegrationService
            integration_service = SparkIntegrationService()
            
            book_df = integration_service.django_to_spark_dataframe(books, Book)
            borrow_df = integration_service.django_to_spark_dataframe(borrow_records, BorrowRecord)
            user_df = integration_service.django_to_spark_dataframe(users, User)
            
            # 预处理数据
            cleaned_books, cleaned_borrows, cleaned_users = preprocess_data(spark, book_df, borrow_df, user_df)
            
            # 统计清洗结果
            self.log(f"清洗后图书数量: {cleaned_books.count()}")
            self.log(f"清洗后借阅记录数量: {cleaned_borrows.count()}")
            self.log(f"清洗后用户数量: {cleaned_users.count()}")
            
            # 保存清洗结果（这里可以扩展为保存到数据库或文件）
            # 例如：cleaned_books.write.parquet("cleaned_books.parquet")
            
            self.complete(True)
            return True
        except Exception as e:
            self.log(f"数据清洗作业失败: {str(e)}")
            self.complete(False)
            return False

class DataAnalysisJob(SparkJob):
    """
    数据分析作业
    """
    def __init__(self):
        super().__init__("data_analysis", "分析图书借阅数据")
    
    def run(self, spark):
        """
        运行数据分析作业
        
        Args:
            spark: SparkSession对象
        
        Returns:
            bool: 作业是否成功执行
        """
        try:
            from spark_processor.data_analysis import analyze_borrowing_trends, analyze_user_behavior, analyze_book_value, analyze_category_distribution
            from library.models import Book, BorrowRecord, User
            
            self.start()
            self.log("开始数据分析作业")
            
            # 获取数据
            from spark_processor.spark_integration import SparkIntegrationService
            integration_service = SparkIntegrationService()
            
            book_df = integration_service.get_books_dataframe()
            borrow_df = integration_service.get_borrow_records_dataframe()
            user_df = integration_service.get_users_dataframe()
            
            self.log(f"获取到 {book_df.count()} 本图书，{borrow_df.count()} 条借阅记录，{user_df.count()} 个用户")
            
            # 执行各种分析
            self.log("执行借阅趋势分析")
            borrowing_trends = analyze_borrowing_trends(spark, borrow_df)
            
            self.log("执行用户行为分析")
            user_behavior = analyze_user_behavior(spark, user_df, borrow_df)
            
            self.log("执行图书价值分析")
            book_value = analyze_book_value(spark, book_df, borrow_df)
            
            self.log("执行分类分布分析")
            category_distribution = analyze_category_distribution(spark, book_df, borrow_df)
            
            # 统计分析结果
            self.log(f"借阅趋势分析完成，月度趋势数据: {len(borrowing_trends['monthly_trends'].collect())} 条")
            self.log(f"用户行为分析完成，用户行为数据: {len(user_behavior['user_behavior'].collect())} 条")
            self.log(f"图书价值分析完成，图书价值数据: {len(book_value['book_value_ranking'].collect())} 条")
            self.log(f"分类分布分析完成，分类分布数据: {len(category_distribution['category_analysis'].collect())} 条")
            
            # 保存分析结果（这里可以扩展为保存到数据库或文件）
            # 例如：borrowing_trends['monthly_trends'].write.parquet("monthly_trends.parquet")
            
            self.complete(True)
            return True
        except Exception as e:
            self.log(f"数据分析作业失败: {str(e)}")
            self.complete(False)
            return False

class RecommendationJob(SparkJob):
    """
    推荐系统更新作业
    """
    def __init__(self):
        super().__init__("recommendation_update", "更新推荐系统模型")
    
    def run(self, spark):
        """
        运行推荐系统更新作业
        
        Args:
            spark: SparkSession对象
        
        Returns:
            bool: 作业是否成功执行
        """
        try:
            from library.recommendation.spark_collaborative_filtering import SparkCollaborativeFiltering
            
            self.start()
            self.log("开始推荐系统更新作业")
            
            # 初始化并训练推荐模型
            spark_cf = SparkCollaborativeFiltering()
            
            self.log("训练ALS推荐模型")
            model = spark_cf.train_model()
            
            if model:
                self.log("推荐模型训练成功")
                # 可以在这里保存模型
                # 例如：model.save("recommendation_model")
            else:
                self.log("推荐模型训练失败")
                self.complete(False)
                return False
            
            spark_cf.close()
            self.complete(True)
            return True
        except Exception as e:
            self.log(f"推荐系统更新作业失败: {str(e)}")
            self.complete(False)
            return False

class SparkJobScheduler:
    """
    Spark作业调度器
    """
    def __init__(self):
        self.jobs = []
        self.scheduled_jobs = {}
        self.running = False
        self.thread = None
    
    def add_job(self, job):
        """
        添加作业
        
        Args:
            job: SparkJob对象
        """
        self.jobs.append(job)
        logger.info(f"添加作业: {job.name}")
    
    def run_job(self, job_name):
        """
        运行指定作业
        
        Args:
            job_name: 作业名称
        
        Returns:
            bool: 作业是否成功执行
        """
        # 查找作业
        job = next((j for j in self.jobs if j.name == job_name), None)
        if not job:
            logger.error(f"作业不存在: {job_name}")
            return False
        
        # 初始化Spark会话
        spark = get_spark_session(app_name=f"Job_{job_name}")
        if not spark:
            logger.error(f"无法初始化Spark会话")
            return False
        
        try:
            # 运行作业
            success = job.run(spark)
            return success
        finally:
            # 停止Spark会话
            stop_spark_session(spark)
    
    def run_all_jobs(self):
        """
        运行所有作业
        
        Returns:
            dict: 作业执行结果
        """
        results = {}
        for job in self.jobs:
            success = self.run_job(job.name)
            results[job.name] = success
        return results
    
    def schedule_job(self, job_name, schedule_time):
        """
        调度作业
        
        Args:
            job_name: 作业名称
            schedule_time: 调度时间（cron表达式或时间描述）
        """
        # 检查作业是否存在
        job = next((j for j in self.jobs if j.name == job_name), None)
        if not job:
            logger.error(f"作业不存在: {job_name}")
            return False
        
        # 调度作业
        def job_wrapper():
            self.run_job(job_name)
        
        # 根据schedule_time类型进行调度
        if schedule_time == "daily":
            # 每天执行
            schedule.every().day.at("00:00").do(job_wrapper)
        elif schedule_time == "weekly":
            # 每周执行
            schedule.every().monday.at("00:00").do(job_wrapper)
        elif schedule_time == "monthly":
            # 每月执行（简化为每月1日）
            schedule.every().month.at("00:00").do(job_wrapper)
        else:
            # 尝试解析cron表达式
            try:
                # 这里可以扩展为支持完整的cron表达式
                pass
            except Exception as e:
                logger.error(f"调度时间格式错误: {e}")
                return False
        
        self.scheduled_jobs[job_name] = schedule_time
        logger.info(f"调度作业 {job_name}，执行时间: {schedule_time}")
        return True
    
    def start_scheduler(self):
        """
        开始调度器
        """
        if self.running:
            logger.info("调度器已经在运行")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.thread.start()
        logger.info("调度器开始运行")
    
    def stop_scheduler(self):
        """
        停止调度器
        """
        self.running = False
        if self.thread:
            self.thread.join()
        logger.info("调度器停止运行")
    
    def _run_scheduler(self):
        """
        运行调度器的内部方法
        """
        while self.running:
            schedule.run_pending()
            time.sleep(60)  # 每分钟检查一次
    
    def get_job_status(self, job_name):
        """
        获取作业状态
        
        Args:
            job_name: 作业名称
        
        Returns:
            dict: 作业状态信息
        """
        job = next((j for j in self.jobs if j.name == job_name), None)
        if not job:
            return None
        
        return {
            "name": job.name,
            "description": job.description,
            "status": job.status,
            "start_time": job.start_time.isoformat() if job.start_time else None,
            "end_time": job.end_time.isoformat() if job.end_time else None,
            "execution_time": job.execution_time,
            "logs": job.logs
        }
    
    def get_all_jobs_status(self):
        """
        获取所有作业状态
        
        Returns:
            list: 作业状态信息列表
        """
        status_list = []
        for job in self.jobs:
            status_list.append(self.get_job_status(job.name))
        return status_list

# 全局调度器实例
global_scheduler = SparkJobScheduler()

# 初始化调度器
def init_scheduler():
    """
    初始化调度器
    """
    # 添加默认作业
    global_scheduler.add_job(DataCleaningJob())
    global_scheduler.add_job(DataAnalysisJob())
    global_scheduler.add_job(RecommendationJob())
    
    # 调度默认作业
    global_scheduler.schedule_job("data_cleaning", "daily")
    global_scheduler.schedule_job("data_analysis", "weekly")
    global_scheduler.schedule_job("recommendation_update", "weekly")
    
    # 开始调度器
    global_scheduler.start_scheduler()
    logger.info("调度器初始化完成")

if __name__ == "__main__":
    # 初始化Django环境
    import os
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_library.settings')
    django.setup()
    
    # 初始化调度器
    init_scheduler()
    
    # 测试运行作业
    print("测试运行数据清洗作业...")
    global_scheduler.run_job("data_cleaning")
    
    print("测试运行数据分析作业...")
    global_scheduler.run_job("data_analysis")
    
    print("测试运行推荐系统更新作业...")
    global_scheduler.run_job("recommendation_update")
    
    # 查看作业状态
    print("\n作业状态:")
    for status in global_scheduler.get_all_jobs_status():
        print(f"{status['name']}: {status['status']} (执行时间: {status['execution_time']:.2f}秒)")
    
    # 保持运行以测试调度功能
    print("\n调度器已启动，按Ctrl+C退出...")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        global_scheduler.stop_scheduler()
        print("调度器已停止")
