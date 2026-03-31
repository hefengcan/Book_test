#!/usr/bin/env python3
"""
检查数据库中的图书分类情况
"""

import os
import django

# 初始化Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_library.settings')
django.setup()

from library.models import Book, BookCategory

print('图书分类:')
categories = BookCategory.objects.all()
for category in categories:
    count = Book.objects.filter(category=category).count()
    print(f'- {category.name}: {count}本')

print('\n图书总数:', Book.objects.count())

# 检查是否有图书没有分类
no_category_count = Book.objects.filter(category__isnull=True).count()
print(f'没有分类的图书: {no_category_count}本')
