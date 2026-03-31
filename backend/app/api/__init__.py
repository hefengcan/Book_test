from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
#from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

# 创建蓝图
api_bp = Blueprint('api', __name__)

# 登录
@api_bp.route('/api/auth/login', methods=['POST'])
def login():
    from app.models import User, db
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'message': '用户不存在'}), 401
    
    if not check_password_hash(user.password, password):
        return jsonify({'message': '密码错误'}), 401
    
    # 创建访问令牌
    access_token = create_access_token(identity=str(user.id))
    
    return jsonify({
        'access_token': access_token,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'phone': user.phone,
            'role': user.role
        }
    })

# 注册
@api_bp.route('/api/auth/register', methods=['POST'])
def register():
    from app.models import User, db
    import re
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'message': '请求数据格式不正确'}), 400
        
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        phone = data.get('phone')
        
        if not username or not email or not password:
            return jsonify({'message': '用户名、邮箱和密码为必填字段'}), 400
        
        if User.query.filter_by(username=username).first():
            return jsonify({'message': '用户名已存在'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'message': '邮箱已存在'}), 400
        
        new_user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            phone=phone
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({'message': '注册成功'}), 201
    except Exception as e:
        db.session.rollback()
        print(f"注册失败: {str(e)}")
        return jsonify({'message': '注册过程中发生错误，请稍后重试'}), 500

# 获取用户信息
@api_bp.route('/api/user/profile', methods=['GET'])
@jwt_required()
def get_profile():
    from app.models import User
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'phone': user.phone,
        'role': user.role
    })

# 获取所有图书
@api_bp.route('/api/books', methods=['GET'])
def get_books():
    from app.models import Book, BorrowRecord
    from sqlalchemy import func
    books = Book.query.all()
    
    # 统计每本书的借阅次数
    borrow_counts = db.session.query(
        BorrowRecord.book_id,
        func.count(BorrowRecord.id).label('borrow_count')
    ).group_by(BorrowRecord.book_id).all()
    
    borrow_count_dict = {book_id: count for book_id, count in borrow_counts}
    
    result = []
    for book in books:
        # 获取实际借阅次数，如果没有则使用ratings_count或默认值
        actual_borrow_count = borrow_count_dict.get(book.id, 0)
        fallback_borrow_count = book.ratings_count or 0
        borrow_count = actual_borrow_count if actual_borrow_count > 0 else fallback_borrow_count
        
        result.append({
            'id': book.id,
            'title': book.title,
            'author': book.author,
            'isbn': book.isbn,
            'publisher': book.publisher,
            'category': book.category,
            'stock': book.stock,
            'book_image_url': book.book_image_url,
            'small_image_url': book.small_image_url,
            'average_rating': book.average_rating,
            'ratings_count': book.ratings_count,
            'borrow_count': borrow_count
        })
    
    return jsonify(result)

# 添加图书（管理员）
@api_bp.route('/api/books', methods=['POST'])
@jwt_required()
def add_book():
    from app.models import User, Book, db
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    
    if not user or user.role != 'admin':
        return jsonify({'message': '权限不足'}), 403
    
    data = request.get_json()
    
    if Book.query.filter_by(isbn=data.get('isbn')).first():
        return jsonify({'message': 'ISBN已存在'}), 400
    
    new_book = Book(
        title=data.get('title'),
        author=data.get('author'),
        isbn=data.get('isbn'),
        publisher=data.get('publisher'),
        category=data.get('category'),
        price=data.get('price', 0),
        stock=data.get('stock', 1)
    )
    
    db.session.add(new_book)
    db.session.commit()
    
    return jsonify({'message': '图书添加成功'}), 201

# 健康检查
@api_bp.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

# ==================== 借阅记录API ====================

# 获取用户借阅记录
@api_bp.route('/api/borrow-records', methods=['GET'])
@jwt_required()
def get_user_borrow_records():
    from app.models import BorrowRecord, Book, User
    user_id = get_jwt_identity()
    
    records = BorrowRecord.query.filter_by(user_id=int(user_id)).all()
    result = []
    for record in records:
        result.append({
            'id': record.id,
            'book': {
                'id': record.book.id,
                'title': record.book.title,
                'author': record.book.author,
                'cover_image': record.book.book_image_url or record.book.small_image_url
            },
            'borrow_date': record.borrow_date.isoformat() if record.borrow_date else None,
            'due_date': record.due_date.isoformat() if record.due_date else None,
            'return_date': record.return_date.isoformat() if record.return_date else None,
            'status': record.status,
            'renew_count': 0,  # 可以根据实际情况计算
            'is_overdue': record.status == 'overdue'
        })
    
    return jsonify(result)

# 获取所有借阅记录（管理员）
@api_bp.route('/api/admin/borrow-records', methods=['GET'])
@jwt_required()
def get_all_borrow_records():
    from app.models import BorrowRecord, Book, User
    
    # 检查用户是否为管理员
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user or user.role != 'admin':
        return jsonify({'message': '权限不足'}), 403
    
    # 获取所有借阅记录
    records = BorrowRecord.query.all()
    result = []
    for record in records:
        result.append({
            'id': record.id,
            'user': {
                'id': record.user.id,
                'username': record.user.username
            },
            'book': {
                'id': record.book.id,
                'title': record.book.title,
                'author': record.book.author
            },
            'borrow_date': record.borrow_date.isoformat() if record.borrow_date else None,
            'due_date': record.due_date.isoformat() if record.due_date else None,
            'return_date': record.return_date.isoformat() if record.return_date else None,
            'status': record.status,
            'renew_count': 0,  # 可以根据实际情况计算
            'is_overdue': record.status == 'overdue'
        })
    
    return jsonify(result)

# 借阅图书
@api_bp.route('/api/books/<int:book_id>/borrow', methods=['POST'])
@jwt_required()
def borrow_book(book_id):
    from app.models import Book, BorrowRecord, User, db
    from datetime import datetime, timedelta
    
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    book = Book.query.get(book_id)
    
    if not book:
        return jsonify({'message': '图书不存在'}), 404
    
    if book.status != 'available':
        return jsonify({'message': '图书不可借'}), 400
    
    # 检查用户是否有未归还的图书
    active_borrows = BorrowRecord.query.filter_by(user_id=int(user_id), status='borrowed').count()
    if active_borrows >= 10:  # 假设最多借10本
        return jsonify({'message': '已达到最大借阅数量'}), 400
    
    # 创建借阅记录
    new_record = BorrowRecord(
        user_id=int(user_id),
        book_id=book_id,
        borrow_date=datetime.utcnow(),
        due_date=datetime.utcnow() + timedelta(days=30),
        status='borrowed'
    )
    
    book.status = 'borrowed'
    
    db.session.add(new_record)
    db.session.commit()
    
    return jsonify({'message': '借阅成功', 'record_id': new_record.id})

# ==================== 收藏API ====================

# 获取用户收藏
@api_bp.route('/api/collections', methods=['GET'])
@jwt_required()
def get_user_collections():
    from app.models import Book
    # 这里简化处理，实际应该有收藏表
    # 暂时返回热门图书作为收藏
    books = Book.query.order_by(Book.ratings_count.desc()).limit(5).all()
    
    result = []
    for book in books:
        result.append({
            'id': book.id,
            'title': book.title,
            'author': book.author,
            'cover_image': book.book_image_url or book.small_image_url
        })
    
    return jsonify(result)

# ==================== 分析数据API ====================

# 获取分析数据
@api_bp.route('/api/analysis', methods=['GET'])
def get_analysis_data():
    from app.models import Book, BorrowRecord
    from sqlalchemy import func
    
    # 热门图书类别
    category_stats = db.session.query(
        Book.category,
        func.count(BorrowRecord.id).label('borrow_count')
    ).join(
        BorrowRecord, Book.id == BorrowRecord.book_id
    ).group_by(
        Book.category
    ).order_by(
        func.count(BorrowRecord.id).desc()
    ).limit(5).all()
    
    top_categories = [{
        'category': cat.category,
        'borrow_count': cat.borrow_count
    } for cat in category_stats]
    
    # 热门图书
    book_stats = db.session.query(
        Book.id,
        Book.title,
        Book.author,
        func.count(BorrowRecord.id).label('borrow_count')
    ).join(
        BorrowRecord, Book.id == BorrowRecord.book_id
    ).group_by(
        Book.id, Book.title, Book.author
    ).order_by(
        func.count(BorrowRecord.id).desc()
    ).limit(10).all()
    
    top_books = [{
        'book_title': book.title,
        'book_author': book.author,
        'borrow_count': book.borrow_count
    } for book in book_stats]
    
    # 周借阅高峰
    weekly_stats = db.session.query(
        func.extract('dow', BorrowRecord.borrow_date).label('day_of_week'),
        func.count(BorrowRecord.id).label('borrow_count')
    ).group_by(
        func.extract('dow', BorrowRecord.borrow_date)
    ).all()
    
    weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
    weekly_peak = []
    for stat in weekly_stats:
        day_index = int(stat.day_of_week)
        weekly_peak.append({
            'weekday': weekdays[day_index],
            'borrow_count': stat.borrow_count
        })



    # 月份对比数据
    monthly_comparison = {
        'lastMonth': [
            {"category": "文学", "count": 3895},
            {"category": "儿童读物", "count": 1180},
            {"category": "历史", "count": 947},
            {"category": "教育", "count": 880},
            {"category": "科幻", "count": 927}
        ],
        'thisMonth': [
            {"category": "文学", "count": 4200},
            {"category": "儿童读物", "count": 1350},
            {"category": "历史", "count": 1050},
            {"category": "教育", "count": 980},
            {"category": "科幻", "count": 1100}
        ]
    }
    
    return jsonify({
        'topCategories': top_categories,
        'topBooks': top_books,
        'weeklyPeak': weekly_peak,
        'monthlyComparison': monthly_comparison
    })

# ==================== 仪表盘统计API ====================

# 获取仪表盘统计数据
@api_bp.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    from app.models import Book, User, BorrowRecord
    from sqlalchemy import func
    
    total_books = Book.query.count()
    total_users = User.query.count()
    total_borrows = BorrowRecord.query.count()
    overdue_count = BorrowRecord.query.filter_by(status='overdue').count()
    
    # 最近借阅记录
    recent_borrows = db.session.query(
        BorrowRecord.id,
        User.username,
        Book.title,
        BorrowRecord.borrow_date
    ).join(
        User, BorrowRecord.user_id == User.id
    ).join(
        Book, BorrowRecord.book_id == Book.id
    ).order_by(
        BorrowRecord.borrow_date.desc()
    ).limit(5).all()
    
    recent_borrows_list = [{
        'id': record.id,
        'user__username': record.username,
        'book__title': record.title,
        'borrow_date': record.borrow_date.isoformat() if record.borrow_date else None
    } for record in recent_borrows]
    
    return jsonify({
        'total_books': total_books,
        'total_users': total_users,
        'total_borrows': total_borrows,
        'overdue_count': overdue_count,
        'recent_borrows': recent_borrows_list
    })

# ==================== 借阅趋势API ====================

# 获取借阅趋势
@api_bp.route('/api/borrow-trends', methods=['GET'])
def get_borrow_trends():
    from app.models import BorrowRecord
    from sqlalchemy import func
    from datetime import datetime, timedelta
    
    # 获取最近7天的借阅数据
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=6)
    
    daily_stats = db.session.query(
        func.date(BorrowRecord.borrow_date).label('date'),
        func.count(BorrowRecord.id).label('count')
    ).filter(
        BorrowRecord.borrow_date >= start_date,
        BorrowRecord.borrow_date <= end_date
    ).group_by(
        func.date(BorrowRecord.borrow_date)
    ).all()
    
    trends = []
    for stat in daily_stats:
        trends.append({
            'date': stat.date.strftime('%Y-%m-%d'),
            'count': stat.count
        })
    
    return jsonify(trends)

# ==================== 用户管理API（管理员） ====================

# 获取所有用户列表
@api_bp.route('/api/admin/users', methods=['GET'])
@jwt_required()
def get_all_users():
    from app.models import User
    user_id = get_jwt_identity()
    current_user = User.query.get(int(user_id))
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'message': '权限不足'}), 403
    
    users = User.query.all()
    result = []
    for user in users:
        result.append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'phone': user.phone,
            'role': user.role,
            'status': user.status,
            'register_date': user.created_at.isoformat() if user.created_at else None
        })
    
    return jsonify(result)

# 更新用户信息
@api_bp.route('/api/admin/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    from app.models import User, db
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'message': '权限不足'}), 403
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    data = request.get_json()
    
    if 'email' in data:
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user and existing_user.id != user_id:
            return jsonify({'message': '邮箱已被使用'}), 400
        user.email = data['email']
    
    if 'phone' in data:
        user.phone = data['phone']
    
    if 'role' in data and user.username != 'admin':
        user.role = data['role']
    
    db.session.commit()
    
    return jsonify({'message': '用户信息更新成功'})

# 重置用户密码
@api_bp.route('/api/admin/users/<int:user_id>/reset-password', methods=['POST'])
@jwt_required()
def reset_user_password(user_id):
    from app.models import User, db
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'message': '权限不足'}), 403
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    data = request.get_json() or {}
    new_password = data.get('password', '123456')
    
    user.password = generate_password_hash(new_password)
    db.session.commit()
    
    return jsonify({'message': '密码重置成功', 'default_password': new_password})

# 切换用户状态（启用/禁用）
@api_bp.route('/api/admin/users/<int:user_id>/toggle-status', methods=['POST'])
@jwt_required()
def toggle_user_status(user_id):
    from app.models import User, db
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'message': '权限不足'}), 403
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    if user.username == 'admin':
        return jsonify({'message': '不能禁用管理员账号'}), 400
    
    user.status = 'inactive' if user.status == 'active' else 'active'
    db.session.commit()
    
    return jsonify({'message': f'用户状态已更新为{user.status}', 'status': user.status})

# 删除用户
@api_bp.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    from app.models import User, BorrowRecord, db
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'message': '权限不足'}), 403
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    if user.username == 'admin':
        return jsonify({'message': '不能删除管理员账号'}), 400
    
    active_borrows = BorrowRecord.query.filter_by(user_id=user_id, status='borrowed').all()
    if active_borrows:
        return jsonify({'message': '该用户有未归还的图书，无法删除'}), 400
    
    BorrowRecord.query.filter_by(user_id=user_id).delete()
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({'message': '用户删除成功'})
