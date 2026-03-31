"""
Spark配置优化模块

提供详细的Spark性能优化配置和不同场景下的配置建议
"""

class SparkConfigOptimizer:
    """
    Spark配置优化器
    """
    
    @staticmethod
    def get_basic_config():
        """
        获取基本Spark配置
        
        Returns:
            dict: 基本配置参数
        """
        return {
            # 应用配置
            "spark.app.name": "BookBorrowingSystem",
            "spark.master": "local[*]",  # 根据实际环境调整
            
            # 内存配置
            "spark.executor.memory": "2g",
            "spark.driver.memory": "1g",
            "spark.driver.maxResultSize": "1g",
            
            # CPU配置
            "spark.executor.cores": "2",
            "spark.cores.max": "4",
            
            #  shuffle配置
            "spark.sql.shuffle.partitions": "200",
            "spark.default.parallelism": "200",
            
            # 缓存配置
            "spark.serializer": "org.apache.spark.serializer.KryoSerializer",
            "spark.kryoserializer.buffer.max": "128m",
            
            # IO配置
            "spark.hadoop.fs.file.impl": "org.apache.hadoop.fs.LocalFileSystem",
            "spark.hadoop.fs.defaultFS": "file:///",
            
            # 网络配置
            "spark.network.timeout": "600s",
            "spark.executor.heartbeatInterval": "100s",
            
            # 动态资源分配（可选）
            "spark.dynamicAllocation.enabled": "false",
            "spark.shuffle.service.enabled": "false"
        }
    
    @staticmethod
    def get_memory_optimized_config():
        """
        获取内存优化配置（适合处理大规模数据）
        
        Returns:
            dict: 内存优化配置参数
        """
        config = SparkConfigOptimizer.get_basic_config()
        
        # 内存优化
        config.update({
            "spark.executor.memory": "4g",
            "spark.driver.memory": "2g",
            "spark.driver.maxResultSize": "2g",
            
            # 内存管理
            "spark.memory.fraction": "0.8",
            "spark.memory.storageFraction": "0.3",
            "spark.executor.memoryOverhead": "1g",
            "spark.driver.memoryOverhead": "512m",
            
            # 垃圾回收
            "spark.executor.extraJavaOptions": "-XX:+UseG1GC -XX:InitiatingHeapOccupancyPercent=35",
            "spark.driver.extraJavaOptions": "-XX:+UseG1GC -XX:InitiatingHeapOccupancyPercent=35",
            
            # 序列化
            "spark.serializer": "org.apache.spark.serializer.KryoSerializer",
            "spark.kryoserializer.buffer": "64k",
            "spark.kryoserializer.buffer.max": "128m",
            "spark.kryo.registrationRequired": "false"
        })
        
        return config
    
    @staticmethod
    def get_cpu_optimized_config():
        """
        获取CPU优化配置（适合计算密集型任务）
        
        Returns:
            dict: CPU优化配置参数
        """
        config = SparkConfigOptimizer.get_basic_config()
        
        # CPU优化
        config.update({
            "spark.executor.cores": "4",
            "spark.cores.max": "8",
            "spark.default.parallelism": "400",
            "spark.sql.shuffle.partitions": "400",
            
            # 并行度
            "spark.task.cpus": "1",
            "spark.executor.instances": "2",
            
            # 调度
            "spark.scheduler.mode": "FAIR",
            "spark.speculation": "true",
            "spark.speculation.interval": "100ms",
            "spark.speculation.multiplier": "1.5",
            "spark.speculation.quantile": "0.9"
        })
        
        return config
    
    @staticmethod
    def get_io_optimized_config():
        """
        获取IO优化配置（适合IO密集型任务）
        
        Returns:
            dict: IO优化配置参数
        """
        config = SparkConfigOptimizer.get_basic_config()
        
        # IO优化
        config.update({
            # 并行度
            "spark.default.parallelism": "300",
            "spark.sql.shuffle.partitions": "300",
            
            # IO缓存
            "spark.hadoop.fs.local.block.size": "134217728",  # 128MB
            "spark.hadoop.io.compression.codec": "org.apache.hadoop.io.compress.SnappyCodec",
            
            # 批量读取
            "spark.sql.files.maxPartitionBytes": "134217728",  # 128MB
            "spark.sql.files.openCostInBytes": "4194304",  # 4MB
            
            # 序列化
            "spark.serializer": "org.apache.spark.serializer.KryoSerializer",
            "spark.kryoserializer.buffer": "64k",
            "spark.kryoserializer.buffer.max": "128m"
        })
        
        return config
    
    @staticmethod
    def get_recommendation_optimized_config():
        """
        获取推荐系统优化配置（适合ALS等机器学习任务）
        
        Returns:
            dict: 推荐系统优化配置参数
        """
        config = SparkConfigOptimizer.get_basic_config()
        
        # 推荐系统优化
        config.update({
            # 内存配置
            "spark.executor.memory": "3g",
            "spark.driver.memory": "2g",
            "spark.driver.maxResultSize": "2g",
            
            # 并行度
            "spark.default.parallelism": "200",
            "spark.sql.shuffle.partitions": "200",
            
            # 缓存
            "spark.serializer": "org.apache.spark.serializer.KryoSerializer",
            "spark.kryoserializer.buffer.max": "128m",
            
            # ALS特定配置
            "spark.ml.als.implicitPrefs": "false",
            "spark.ml.als.alpha": "1.0",
            "spark.ml.als.maxIter": "10",
            "spark.ml.als.regParam": "0.01",
            "spark.ml.als.rank": "10"
        })
        
        return config
    
    @staticmethod
    def get_data_analysis_optimized_config():
        """
        获取数据分析优化配置（适合SQL和DataFrame操作）
        
        Returns:
            dict: 数据分析优化配置参数
        """
        config = SparkConfigOptimizer.get_basic_config()
        
        # 数据分析优化
        config.update({
            # SQL优化
            "spark.sql.codegen": "true",
            "spark.sql.codegen.wholeStage": "true",
            "spark.sql.inMemoryColumnarStorage.compressed": "true",
            "spark.sql.inMemoryColumnarStorage.batchSize": "10000",
            "spark.sql.parquet.mergeSchema": "false",
            "spark.sql.parquet.filterPushdown": "true",
            "spark.sql.caseSensitive": "false",
            
            # 缓存
            "spark.sql.cache.serializer": "org.apache.spark.serializer.KryoSerializer",
            
            # 并行度
            "spark.sql.shuffle.partitions": "200",
            "spark.default.parallelism": "200"
        })
        
        return config
    
    @staticmethod
    def get_small_data_config():
        """
        获取小数据量配置（适合开发和测试环境）
        
        Returns:
            dict: 小数据量配置参数
        """
        return {
            # 应用配置
            "spark.app.name": "BookBorrowingSystem-Test",
            "spark.master": "local[1]",  # 只使用一个核心
            
            # 内存配置
            "spark.executor.memory": "512m",
            "spark.driver.memory": "512m",
            "spark.driver.maxResultSize": "512m",
            
            # CPU配置
            "spark.executor.cores": "1",
            "spark.cores.max": "1",
            
            #  shuffle配置
            "spark.sql.shuffle.partitions": "2",
            "spark.default.parallelism": "2",
            
            # 缓存配置
            "spark.serializer": "org.apache.spark.serializer.JavaSerializer",
            
            # 网络配置
            "spark.network.timeout": "600s",
            "spark.executor.heartbeatInterval": "100s"
        }
    
    @staticmethod
    def optimize_spark_session(spark_builder, config_type="basic"):
        """
        优化Spark会话配置
        
        Args:
            spark_builder: SparkSession.builder对象
            config_type: 配置类型，可选值：basic, memory, cpu, io, recommendation, analysis, small
        
        Returns:
            SparkSession.Builder: 优化后的builder对象
        """
        # 根据配置类型获取配置
        config_map = {
            "basic": SparkConfigOptimizer.get_basic_config(),
            "memory": SparkConfigOptimizer.get_memory_optimized_config(),
            "cpu": SparkConfigOptimizer.get_cpu_optimized_config(),
            "io": SparkConfigOptimizer.get_io_optimized_config(),
            "recommendation": SparkConfigOptimizer.get_recommendation_optimized_config(),
            "analysis": SparkConfigOptimizer.get_data_analysis_optimized_config(),
            "small": SparkConfigOptimizer.get_small_data_config()
        }
        
        config = config_map.get(config_type, SparkConfigOptimizer.get_basic_config())
        
        # 应用配置
        for key, value in config.items():
            spark_builder = spark_builder.config(key, value)
        
        return spark_builder
    
    @staticmethod
    def get_config_by_environment(environment):
        """
        根据环境获取配置
        
        Args:
            environment: 环境类型，可选值：development, testing, production
        
        Returns:
            dict: 对应环境的配置
        """
        config_map = {
            "development": SparkConfigOptimizer.get_small_data_config(),
            "testing": SparkConfigOptimizer.get_basic_config(),
            "production": SparkConfigOptimizer.get_memory_optimized_config()
        }
        
        return config_map.get(environment, SparkConfigOptimizer.get_basic_config())
    
    @staticmethod
    def print_config_summary(config):
        """
        打印配置摘要
        
        Args:
            config: 配置字典
        """
        print("\n=== Spark配置摘要 ===")
        print(f"应用名称: {config.get('spark.app.name')}")
        print(f"Master: {config.get('spark.master')}")
        print(f"Executor内存: {config.get('spark.executor.memory')}")
        print(f"Driver内存: {config.get('spark.driver.memory')}")
        print(f"Executor核心数: {config.get('spark.executor.cores')}")
        print(f"最大核心数: {config.get('spark.cores.max')}")
        print(f"Shuffle分区数: {config.get('spark.sql.shuffle.partitions')}")
        print(f"序列化器: {config.get('spark.serializer')}")
        print("==================\n")

# 配置示例
if __name__ == "__main__":
    print("Spark配置优化示例")
    
    # 打印基本配置
    basic_config = SparkConfigOptimizer.get_basic_config()
    print("基本配置:")
    SparkConfigOptimizer.print_config_summary(basic_config)
    
    # 打印开发环境配置
    dev_config = SparkConfigOptimizer.get_config_by_environment("development")
    print("开发环境配置:")
    SparkConfigOptimizer.print_config_summary(dev_config)
    
    # 打印生产环境配置
    prod_config = SparkConfigOptimizer.get_config_by_environment("production")
    print("生产环境配置:")
    SparkConfigOptimizer.print_config_summary(prod_config)
    
    # 打印推荐系统配置
    rec_config = SparkConfigOptimizer.get_recommendation_optimized_config()
    print("推荐系统配置:")
    SparkConfigOptimizer.print_config_summary(rec_config)
