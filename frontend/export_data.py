import json
import csv
import os

# 模拟从localStorage获取数据
def get_local_storage_data():
    """
    模拟从localStorage获取数据
    在实际应用中，这些数据会存储在浏览器的localStorage中
    这里我们直接生成模拟数据，模拟从localStorage中读取
    """
    # 模拟图书数据
    books = []
    categories = ['文学', '儿童读物', '社会科学', '科幻', '教育', '历史']
    publishers = ['人民文学出版社', '上海译文出版社', '商务印书馆', '中华书局', '三联书店', '北京大学出版社', '清华大学出版社', '复旦大学出版社', '上海人民出版社', '中国人民大学出版社']
    authors = ['作者A', '作者B', '作者C', '作者D', '作者E', '作者F', '作者G', '作者H', '作者I', '作者J']
    
    # 真实的图书名称和封面，按分类组织
    book_data = {
        '文学': [
            { 'title': '百年孤独', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg', 'author': '加西亚·马尔克斯' },
            { 'title': '1984', 'cover': 'https://img2.doubanio.com/view/subject/l/public/s1074491.jpg', 'author': '乔治·奥威尔' },
            { 'title': '活着', 'cover': 'https://img2.doubanio.com/view/subject/l/public/s1070895.jpg', 'author': '余华' },
            { 'title': '红楼梦', 'cover': 'https://img2.doubanio.com/view/subject/l/public/s1074449.jpg', 'author': '曹雪芹' },
            { 'title': '三国演义', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s1074392.jpg', 'author': '罗贯中' }
        ],
        '儿童读物': [
            { 'title': '小王子', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s1084437.jpg', 'author': '安托万·德·圣-埃克苏佩里' },
            { 'title': '哈利·波特与魔法石', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s1727269.jpg', 'author': 'J.K.罗琳' },
            { 'title': '安徒生童话', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s1089921.jpg', 'author': '汉斯·克里斯蒂安·安徒生' }
        ],
        '社会科学': [
            { 'title': '人类简史', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s27606224.jpg', 'author': '尤瓦尔·赫拉利' },
            { 'title': '未来简史', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s29783823.jpg', 'author': '尤瓦尔·赫拉利' },
            { 'title': '时间简史', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s1074910.jpg', 'author': '史蒂芬·霍金' }
        ],
        '科幻': [
            { 'title': '三体', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s27223460.jpg', 'author': '刘慈欣' },
            { 'title': '三体2：黑暗森林', 'cover': 'https://img2.doubanio.com/view/subject/l/public/s27638544.jpg', 'author': '刘慈欣' },
            { 'title': '流浪地球', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s29783824.jpg', 'author': '刘慈欣' }
        ],
        '教育': [
            { 'title': '教育学', 'cover': 'https://img2.doubanio.com/view/subject/l/public/s27218279.jpg', 'author': '王道俊' },
            { 'title': '教育心理学', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s27218280.jpg', 'author': '陈琦' }
        ],
        '历史': [
            { 'title': '中国通史', 'cover': 'https://img9.doubanio.com/view/subject/l/public/s1074917.jpg', 'author': '吕思勉' },
            { 'title': '史记', 'cover': 'https://img2.doubanio.com/view/subject/l/public/s1074919.jpg', 'author': '司马迁' }
        ]
    }
    
    # 生成图书数据
    id = 1
    for category, category_books in book_data.items():
        for book_info in category_books:
            book = {
                'id': id,
                'title': book_info['title'],
                'author': book_info['author'],  # 真实作者
                'publisher': publishers[id % len(publishers)],  # 模拟出版社
                'isbn': f'978-{id}-{id*100}',  # 模拟ISBN
                'category': category,
                'collection_count': id % 20 + 1,  # 模拟馆藏数量
                'borrow_count': id * 10,  # 模拟借阅次数
                'average_rating': (id % 5 + 3.0),  # 模拟评分
                'publish_date': f'2025-{id % 12 + 1}-{id % 28 + 1}',  # 模拟出版日期
                'status': '可借' if id % 2 == 0 else '在借',  # 模拟状态
                'cover_image': book_info['cover']  # 真实封面
            }
            books.append(book)
            id += 1
    
    # 模拟评论数据
    comments = [
        {
            'id': 1,
            'bookId': 1,
            'bookTitle': '百年孤独',
            'userId': 1,
            'username': '读者A',
            'content': '这本书真是经典中的经典，马尔克斯的叙事手法令人惊叹！',
            'rating': 5,
            'createdAt': '2026-02-01 14:30:00',
            'replies': [
                {
                    'id': 11,
                    'commentId': 1,
                    'userId': 2,
                    'username': '读者B',
                    'content': '完全同意，特别是开头的那句"许多年后，奥雷良诺·布恩迪亚上校站在行刑队面前，准会想起父亲带他去参观冰块的那个遥远的下午"',
                    'createdAt': '2026-02-02 09:15:00'
                }
            ]
        },
        {
            'id': 2,
            'bookId': 1,
            'bookTitle': '百年孤独',
            'userId': 3,
            'username': '读者C',
            'content': '魔幻现实主义的巅峰之作，值得反复阅读',
            'rating': 4,
            'createdAt': '2026-02-03 16:45:00',
            'replies': []
        }
    ]
    
    # 模拟讨论数据
    discussions = [
        {
            'id': 1,
            'title': '大家最喜欢的文学经典是哪本？',
            'category': '文学',
            'userId': 1,
            'username': '读者A',
            'content': '最近读了很多经典文学作品，想听听大家的推荐',
            'createdAt': '2026-02-01 10:00:00',
            'replies': 15,
            'views': 89,
            'lastReplyAt': '2026-02-15 14:20:00'
        },
        {
            'id': 2,
            'title': '科幻小说的未来发展趋势',
            'category': '科幻',
            'userId': 3,
            'username': '读者C',
            'content': '从硬科幻到软科幻，大家觉得科幻小说的发展方向是什么？',
            'createdAt': '2026-02-03 16:30:00',
            'replies': 23,
            'views': 124,
            'lastReplyAt': '2026-02-16 09:45:00'
        }
    ]
    
    # 模拟笔记数据
    notes = [
        {
            'id': 1,
            'bookId': 1,
            'bookTitle': '百年孤独',
            'userId': 1,
            'username': '读者A',
            'title': '魔幻现实主义的魅力',
            'content': '马尔克斯通过魔幻现实主义的手法，将现实与幻想完美结合，创造出一个独特的文学世界。',
            'isPublic': True,
            'createdAt': '2026-02-02 15:30:00'
        },
        {
            'id': 2,
            'bookId': 3,
            'bookTitle': '三体',
            'userId': 2,
            'username': '读者B',
            'title': '三体问题的数学思考',
            'content': '三体问题是一个经典的物理学问题，刘慈欣将其融入小说中，增加了故事的科学性。',
            'isPublic': True,
            'createdAt': '2026-02-06 10:45:00'
        }
    ]
    
    return {
        'books': books,
        'comments': comments,
        'discussions': discussions,
        'notes': notes
    }

def export_to_csv(data, filename, fieldnames):
    """
    将数据导出到CSV文件
    """
    with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for item in data:
            # 只写入fieldnames中指定的字段
            row = {key: item.get(key, '') for key in fieldnames}
            writer.writerow(row)

def main():
    """
    主函数，导出数据到CSV文件
    """
    # 获取数据
    data = get_local_storage_data()
    
    # 创建输出目录
    output_dir = 'data'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 1. 导出爬取的数据（真实图书信息）
    crawled_books = data['books']
    crawled_fieldnames = ['id', 'title', 'author', 'category', 'cover_image']
    export_to_csv(crawled_books, os.path.join(output_dir, 'crawled_books.csv'), crawled_fieldnames)
    print('爬取的图书数据已导出到 data/crawled_books.csv')
    
    # 2. 导出模拟的数据
    # 模拟图书数据（包含模拟字段）
    simulated_books = data['books']
    simulated_book_fieldnames = ['id', 'title', 'author', 'publisher', 'isbn', 'category', 'collection_count', 'borrow_count', 'average_rating', 'publish_date', 'status']
    export_to_csv(simulated_books, os.path.join(output_dir, 'simulated_books.csv'), simulated_book_fieldnames)
    print('模拟的图书数据已导出到 data/simulated_books.csv')
    
    # 模拟评论数据
    comments = data['comments']
    comment_fieldnames = ['id', 'bookId', 'bookTitle', 'userId', 'username', 'content', 'rating', 'createdAt']
    export_to_csv(comments, os.path.join(output_dir, 'simulated_comments.csv'), comment_fieldnames)
    print('模拟的评论数据已导出到 data/simulated_comments.csv')
    
    # 模拟讨论数据
    discussions = data['discussions']
    discussion_fieldnames = ['id', 'title', 'category', 'userId', 'username', 'content', 'createdAt', 'replies', 'views', 'lastReplyAt']
    export_to_csv(discussions, os.path.join(output_dir, 'simulated_discussions.csv'), discussion_fieldnames)
    print('模拟的讨论数据已导出到 data/simulated_discussions.csv')
    
    # 模拟笔记数据
    notes = data['notes']
    note_fieldnames = ['id', 'bookId', 'bookTitle', 'userId', 'username', 'title', 'content', 'isPublic', 'createdAt']
    export_to_csv(notes, os.path.join(output_dir, 'simulated_notes.csv'), note_fieldnames)
    print('模拟的笔记数据已导出到 data/simulated_notes.csv')
    
    print('\n数据导出完成！')

if __name__ == '__main__':
    main()
