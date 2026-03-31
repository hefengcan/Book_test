from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from spark_processor.job_scheduler import global_scheduler, init_scheduler

class SparkJobViewSet(viewsets.ViewSet):
    """
    Spark作业管理视图集
    """
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 初始化调度器
        try:
            init_scheduler()
        except Exception as e:
            print(f"初始化调度器时出错: {e}")
    
    @action(detail=False, methods=['get'])
    def list_jobs(self, request):
        """
        获取所有作业列表
        """
        try:
            jobs_status = global_scheduler.get_all_jobs_status()
            return Response(jobs_status)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def job_status(self, request):
        """
        获取指定作业状态
        """
        job_name = request.query_params.get('job_name')
        if not job_name:
            return Response({'status': 'error', 'message': '缺少作业名称'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            status_info = global_scheduler.get_job_status(job_name)
            if not status_info:
                return Response({'status': 'error', 'message': '作业不存在'}, status=status.HTTP_404_NOT_FOUND)
            return Response(status_info)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def run_job(self, request):
        """
        运行指定作业
        """
        job_name = request.data.get('job_name')
        if not job_name:
            return Response({'status': 'error', 'message': '缺少作业名称'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            success = global_scheduler.run_job(job_name)
            return Response({'status': 'success' if success else 'error', 'message': '作业执行成功' if success else '作业执行失败'})
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def run_all_jobs(self, request):
        """
        运行所有作业
        """
        try:
            results = global_scheduler.run_all_jobs()
            return Response({'status': 'success', 'results': results})
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def schedule_job(self, request):
        """
        调度作业
        """
        job_name = request.data.get('job_name')
        schedule_time = request.data.get('schedule_time')
        
        if not job_name or not schedule_time:
            return Response({'status': 'error', 'message': '缺少作业名称或调度时间'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            success = global_scheduler.schedule_job(job_name, schedule_time)
            return Response({'status': 'success' if success else 'error', 'message': '作业调度成功' if success else '作业调度失败'})
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def scheduler_status(self, request):
        """
        获取调度器状态
        """
        try:
            status_info = {
                'running': global_scheduler.running,
                'scheduled_jobs': global_scheduler.scheduled_jobs,
                'job_count': len(global_scheduler.jobs)
            }
            return Response(status_info)
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def start_scheduler(self, request):
        """
        启动调度器
        """
        try:
            global_scheduler.start_scheduler()
            return Response({'status': 'success', 'message': '调度器启动成功'})
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def stop_scheduler(self, request):
        """
        停止调度器
        """
        try:
            global_scheduler.stop_scheduler()
            return Response({'status': 'success', 'message': '调度器停止成功'})
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
