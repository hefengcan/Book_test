import sqlite3
import csv
import random

# 连接数据库
conn = sqlite3.connect('a:\\Book_test\\backend\\library.db')
cursor = conn.cursor()

# 图书分类映射规则
def get_book_category(title, author):
    # 转换为小写以便匹配
    title_lower = title.lower()
    author_lower = author.lower()
    
    # 儿童读物
    children_keywords = [
        'children', 'child', 'kids', '青少年', 'juvenile', 'picture book', 
        '童话', 'fairy tale', 'bedtime', 'board book', 'chapter book', 
        'middle grade', 'young adult', 'ya', 'harry potter', 'percy jackson', 
        'diary of a wimpy kid', 'captain underpants', 'where the wild things are', 
        'green eggs and ham', 'the cat in the hat', 'charlotte\'s web', 
        'winnie the pooh', 'peter pan', 'alice in wonderland', 'the little prince', 
        'matilda', 'charlie and the chocolate factory', 'the very hungry caterpillar', 
        'goodnight moon', 'brown bear'
    ]
    for keyword in children_keywords:
        if keyword in title_lower:
            return '儿童读物'
    
    # 教育类
    education_keywords = [
        'education', '教育', 'textbook', 'guide', 'manual', 'self-help', 
        'psychology', 'how to', 'learn', 'study', 'teach', 'educational', 
        'reference', 'dictionary', 'encyclopedia', 'grammar', 'vocabulary', 
        'math', 'science', 'history', 'biology', 'physics', 'chemistry', 
        'programming', 'coding', 'computer science', 'philosophy', 'logic', 'critical thinking',
        'self help', 'personal development', 'self improvement', 'motivation',
        'inspiration', 'success', 'happiness', 'mindfulness', 'meditation',
        'leadership', 'management', 'business', 'finance', 'investing',
        'communication', 'relationships', 'health', 'nutrition', 'fitness'
    ]
    for keyword in education_keywords:
        if keyword in title_lower:
            return '教育'
    
    # 社会科学
    social_science_keywords = [
        'society', 'social', 'politics', 'economy', 'sociology', 'anthropology', 
        'philosophy', 'psychology', 'history', 'political', 'economic', 'government', 
        'democracy', 'capitalism', 'socialism', 'culture', 'anthropological', 
        'sociological', 'psychological', 'historical', 'civics', 'law', 'justice', 
        'equality', 'diversity', 'globalization', 'environment', 'sustainability',
        'freakonomics', 'economist', 'economics', 'social science', 'political science',
        'social studies', 'public policy', 'international relations', 'geography',
        'anthropology', 'sociology', 'psychology', 'philosophy', 'ethics', 'morality'
    ]
    for keyword in social_science_keywords:
        if keyword in title_lower:
            return '社会科学'
    
    # 科幻类
    scifi_keywords = [
        'sci-fi', 'science fiction', '科幻', 'space', 'star', 'galaxy', 'alien', 
        'future', 'dystopian', 'cyberpunk', 'robot', 'artificial intelligence', 
        'time travel', 'interstellar', 'post-apocalyptic', 'space opera', 
        'hard science fiction', 'soft science fiction', 'the hunger games', 
        'divergent', 'the maze runner', '1984', 'brave new world', 'fahrenheit 451', 
        'the giver', 'enders game', 'the martian', 'ready player one', 'neuromancer', 
        'foundation', 'the hitchhiker\'s guide to the galaxy'
    ]
    for keyword in scifi_keywords:
        if keyword in title_lower:
            return '科幻'
    
    # 奇幻类
    fantasy_keywords = [
        'fantasy', '奇幻', 'magic', 'wizard', 'dragon', 'kingdom', 'myth', 
        'legend', 'fairy tale', 'sword and sorcery', 'high fantasy', 'epic fantasy', 
        'urban fantasy', 'magical realism', 'twilight', 'game of thrones', 
        'a song of ice and fire', 'the lord of the rings', 'the hobbit', 
        'harry potter', 'the chronicles of narnia', 'the wheel of time', 
        'the inheritance cycle', 'the kingkiller chronicle', 'a court of thorns and roses', 
        'throne of glass'
    ]
    for keyword in fantasy_keywords:
        if keyword in title_lower:
            return '奇幻'
    
    # 历史类
    history_keywords = [
        'history', '历史', 'historical', 'ancient', 'war', 'battle', 'revolution', 
        'civil war', 'world war', 'ancient history', 'medieval', 'renaissance', 
        'industrial revolution', 'world history', 'american history', 'european history', 
        'asian history', 'african history', 'middle east history', 'ancient egypt', 
        'roman empire', 'greek mythology', 'viking', 'knight', 'castle', 'dynasty', 'empire'
    ]
    for keyword in history_keywords:
        if keyword in title_lower:
            return '历史'
    
    # 特定作者的分类
    author_categories = {
        # 儿童读物作者
        'dr. seuss': '儿童读物',
        'roald dahl': '儿童读物',
        'j.k. rowling': '儿童读物',
        'rick riordan': '儿童读物',
        'jeff kinney': '儿童读物',
        'dav pilkey': '儿童读物',
        'maurice sendak': '儿童读物',
        'eric carle': '儿童读物',
        'l.m. montgomery': '儿童读物',
        'beverly cleary': '儿童读物',
        'judy blume': '儿童读物',
        'shel silverstein': '儿童读物',
        'c.s. lewis': '儿童读物',
        'lewis carroll': '儿童读物',
        'a.a. milne': '儿童读物',
        'robert munsch': '儿童读物',
        'p.d. eastman': '儿童读物',
        
        # 教育类作者
        'stephen covey': '教育',
        'dale carnegie': '教育',
        'tony robbins': '教育',
        'brian tracy': '教育',
        'napoleon hill': '教育',
        'malcolm gladwell': '教育',
        'daniel goleman': '教育',
        'stephen hawking': '教育',
        'richard dawkins': '教育',
        'neil degrasse tyson': '教育',
        'bill nye': '教育',
        'michio kaku': '教育',
        'carol dweck': '教育',
        'angela duckworth': '教育',
        'tim ferriss': '教育',
        'james clear': '教育',
        'atomic habits': '教育',
        'deep work': '教育',
        
        # 社会科学作者
        'noam chomsky': '社会科学',
        'yuval noah harari': '社会科学',
        'thomas piketty': '社会科学',
        'naomi klein': '社会科学',
        'chomsky': '社会科学',
        'harari': '社会科学',
        'piketty': '社会科学',
        'klein': '社会科学',
        'stephen pinker': '社会科学',
        'jared diamond': '社会科学',
        'robert putnam': '社会科学',
        'richard florida': '社会科学',
        'anthony giddens': '社会科学',
        'zygmunt bauman': '社会科学',
        'bruno latour': '社会科学',
        'michel foucault': '社会科学',
        'jurgen habermas': '社会科学',
        'erik erikson': '社会科学',
        'sigmund freud': '社会科学',
        'carl jung': '社会科学',
        'steven d. levitt': '社会科学',
        'stephen j. dubner': '社会科学',
        'levitt': '社会科学',
        'dubner': '社会科学',
        'malcolm gladwell': '社会科学',
        'gladwell': '社会科学',
        'daniel kahneman': '社会科学',
        'kahneman': '社会科学',
        'richard thaler': '社会科学',
        'thaler': '社会科学',
        'nassim nicholas taleb': '社会科学',
        'taleb': '社会科学',
        
        # 科幻作者
        'suzanne collins': '科幻',
        'george orwell': '科幻',
        'ray bradbury': '科幻',
        'aldous huxley': '科幻',
        'isaac asimov': '科幻',
        'arthur c. clarke': '科幻',
        'robert a. heinlein': '科幻',
        'philip k. dick': '科幻',
        'william gibson': '科幻',
        'neil gaiman': '科幻',
        'douglas adams': '科幻',
        'andy weir': '科幻',
        'ernest cline': '科幻',
        'octavia e. butler': '科幻',
        
        # 奇幻作者
        'j.r.r. tolkien': '奇幻',
        'stephenie meyer': '奇幻',
        'george r.r. martin': '奇幻',
        'brandon sanderson': '奇幻',
        'patrick rothfuss': '奇幻',
        'terry pratchett': '奇幻',
        'robert jordan': '奇幻',
        'guy gavriel kay': '奇幻',
        'ursula k. le guin': '奇幻',
        'neil gaiman': '奇幻',
        
        # 文学作者
        'james patterson': '文学',
        'nicholas sparks': '文学',
        'john green': '文学',
        'harper lee': '文学',
        'f. scott fitzgerald': '文学',
        'charles dickens': '文学',
        'jane austen': '文学',
        'william shakespeare': '文学',
        'mark twain': '文学',
        'erica jong': '文学',
        'dan brown': '文学',
        'stephen king': '文学',
        'james joyce': '文学',
        'virginia woolf': '文学',
        'dante alighieri': '文学',
        'miguel de cervantes': '文学',
        'homer': '文学',
        'leo tolstoy': '文学',
        'fyodor dostoevsky': '文学',
        'gabriel garcía márquez': '文学',
        'paulo coelho': '文学',
        '村上春树': '文学',
        '余华': '文学',
        '刘慈欣': '科幻'
    }
    
    # 检查作者
    for author_name, category in author_categories.items():
        if author_name in author_lower:
            return category
    
    # 特定系列的分类
    series_categories = {
        # 儿童读物系列
        'harry potter': '儿童读物',
        'percy jackson': '儿童读物',
        'diary of a wimpy kid': '儿童读物',
        'captain underpants': '儿童读物',
        'charlie and the chocolate factory': '儿童读物',
        'charlotte\'s web': '儿童读物',
        'winnie the pooh': '儿童读物',
        'peter pan': '儿童读物',
        'alice in wonderland': '儿童读物',
        'the little prince': '儿童读物',
        'matilda': '儿童读物',
        'the chronicles of narnia': '儿童读物',
        
        # 教育类系列
        'for dummies': '教育',
        'complete guide': '教育',
        'essential guide': '教育',
        'practical guide': '教育',
        'handbook': '教育',
        'textbook': '教育',
        'study guide': '教育',
        'workbook': '教育',
        'practice book': '教育',
        
        # 社会科学系列
        'guns germs and steel': '社会科学',
        'sapiens': '社会科学',
        'homo deus': '社会科学',
        '21 lessons for the 21st century': '社会科学',
        'capital in the 21st century': '社会科学',
        'the shock doctrine': '社会科学',
        'manufacturing consent': '社会科学',
        'the better angels of our nature': '社会科学',
        'collapse': '社会科学',
        'bowling alone': '社会科学',
        
        # 科幻系列
        'the hunger games': '科幻',
        'divergent': '科幻',
        'the maze runner': '科幻',
        '1984': '科幻',
        'brave new world': '科幻',
        'fahrenheit 451': '科幻',
        'the giver': '科幻',
        'enders game': '科幻',
        'the martian': '科幻',
        'ready player one': '科幻',
        'foundation': '科幻',
        'the hitchhiker\'s guide to the galaxy': '科幻',
        
        # 奇幻系列
        'twilight': '奇幻',
        'game of thrones': '奇幻',
        'a song of ice and fire': '奇幻',
        'the lord of the rings': '奇幻',
        'the hobbit': '奇幻',
        'the wheel of time': '奇幻',
        'the inheritance cycle': '奇幻',
        'the kingkiller chronicle': '奇幻',
        'a court of thorns and roses': '奇幻',
        'throne of glass': '奇幻'
    }
    
    # 检查系列
    for series_name, category in series_categories.items():
        if series_name in title_lower:
            return category
    
    # 默认分类
    return '文学'

# 从goodbooks-10k数据集中添加更多图书
def add_more_books():
    print("开始从goodbooks-10k数据集中添加更多图书...")
    
    # 读取goodbooks-10k数据集
    books_csv_path = 'a:\\Book_test\\library_system\\data\\goodbooks-10k\\books.csv'
    
    # 存储需要添加的图书
    books_to_add = []
    
    # 读取CSV文件
    with open(books_csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        # 跳过前100本书（已经在数据库中）
        for i, row in enumerate(reader):
            if i < 100:
                continue
            
            # 获取图书信息
            title = row['title']
            author = row['authors']
            isbn = row['isbn']
            if not isbn:
                isbn = f"978{random.randint(1000000000, 9999999999)}"
            
            # 获取分类
            category = get_book_category(title, author)
            
            # 只添加儿童读物、教育类和社会科学类图书
            if category in ['儿童读物', '教育', '社会科学']:
                books_to_add.append((title, author, isbn, category))
            
            # 最多添加50本
            if len(books_to_add) >= 50:
                break
    
    # 添加图书到数据库
    added_count = 0
    for title, author, isbn, category in books_to_add:
        try:
            # 生成唯一的ISBN
            unique_isbn = f"{isbn}{random.randint(100, 999)}"
            
            # 生成图书封面URL
            cover_url = f"https://picsum.photos/seed/{hash(title)}/200/300"
            
            # 插入图书
            cursor.execute("""
                INSERT INTO book (title, author, isbn, category, book_image_url, stock, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (title, author, unique_isbn, category, cover_url, 5, 'available'))
            added_count += 1
        except Exception as e:
            print(f"添加图书失败: {title}, 错误: {e}")
            continue
    
    # 提交更改
    conn.commit()
    print(f"成功添加 {added_count} 本图书")

# 检查更新后的分类分布
def check_category_distribution():
    print("\n更新后的分类分布:")
    cursor.execute("SELECT category, COUNT(*) as count FROM book GROUP BY category ORDER BY count DESC")
    categories = cursor.fetchall()
    
    for category, count in categories:
        print(f"{category}: {count} 本")

# 主函数
def main():
    print("开始添加更多图书...")
    add_more_books()
    check_category_distribution()
    print("\n操作完成！")

if __name__ == '__main__':
    main()
    conn.close()