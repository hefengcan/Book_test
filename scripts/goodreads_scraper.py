import requests
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime

class GoodreadsScraper:
    def __init__(self):
        self.base_url = "https://www.goodreads.com"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        # 设置超时
        self.timeout = 5
    
    def check_robots_txt(self):
        """检查robots.txt规则"""
        try:
            response = self.session.get(f"{self.base_url}/robots.txt")
            if response.status_code == 200:
                print("=== Robots.txt 内容 ===")
                print(response.text)
                print("=====================")
                return True
            else:
                print("无法获取robots.txt")
                return False
        except Exception as e:
            print(f"检查robots.txt时出错: {e}")
            return False
    
    def scrape_user_profile(self, username):
        """抓取用户个人资料"""
        try:
            url = f"{self.base_url}/user/show/{username}"
            response = self.session.get(url)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, "html.parser")
                
                # 提取用户基本信息
                user_info = {
                    "username": username,
                    "name": "",
                    "profile_url": url
                }
                
                # 尝试获取用户名称
                name_elem = soup.find("h1", class_="userProfileName")
                if name_elem:
                    user_info["name"] = name_elem.text.strip()
                
                return user_info
            else:
                print(f"无法访问用户页面，状态码: {response.status_code}")
                return None
        except Exception as e:
            print(f"抓取用户资料时出错: {e}")
            return None
    
    def scrape_user_reviews(self, username, max_reviews=10):
        """抓取用户的评论和笔记"""
        try:
            url = f"{self.base_url}/review/list/{username}?shelf=read&sort=review&view=reviews"
            print(f"正在访问: {url}")
            response = self.session.get(url, timeout=10)
            print(f"响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, "html.parser")
                reviews = []
                
                # 查找评论列表
                review_items = soup.find_all("tr", class_="review")
                
                for i, item in enumerate(review_items):
                    if i >= max_reviews:
                        break
                    
                    # 提取图书信息
                    book_title_elem = item.find("td", class_="field title").find("a", class_="bookTitle")
                    book_title = book_title_elem.text.strip() if book_title_elem else ""
                    book_url = book_title_elem.get("href") if book_title_elem else ""
                    
                    # 提取评论内容
                    review_elem = item.find("td", class_="field review")
                    review_content = ""
                    if review_elem:
                        review_text = review_elem.find("span", class_="readable")
                        if review_text:
                            review_content = review_text.text.strip()
                    
                    # 提取评分
                    rating_elem = item.find("td", class_="field rating").find("span", class_="staticStars")
                    rating = 0
                    if rating_elem:
                        full_stars = rating_elem.find_all("span", class_="staticStar p10")
                        rating = len(full_stars)
                    
                    # 提取日期
                    date_elem = item.find("td", class_="field date_added")
                    date_added = ""
                    if date_elem:
                        date_added = date_elem.text.strip()
                    
                    review = {
                        "book_title": book_title,
                        "book_url": f"{self.base_url}{book_url}" if book_url else "",
                        "content": review_content,
                        "rating": rating,
                        "date_added": date_added
                    }
                    
                    reviews.append(review)
                
                return reviews
            else:
                print(f"无法访问评论页面，状态码: {response.status_code}")
                return []
        except Exception as e:
            print(f"抓取评论时出错: {e}")
            return []
    
    def scrape_user_groups(self, username, max_groups=5):
        """抓取用户加入的小组"""
        try:
            url = f"{self.base_url}/user/show/{username}?tab=groups"
            response = self.session.get(url)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, "html.parser")
                groups = []
                
                # 查找小组列表
                group_items = soup.find_all("div", class_="groupListElement")
                
                for i, item in enumerate(group_items):
                    if i >= max_groups:
                        break
                    
                    # 提取小组信息
                    group_name_elem = item.find("a", class_="groupName")
                    group_name = group_name_elem.text.strip() if group_name_elem else ""
                    group_url = group_name_elem.get("href") if group_name_elem else ""
                    
                    # 提取成员数量
                    members_elem = item.find("div", class_="groupMembers")
                    members = ""
                    if members_elem:
                        members = members_elem.text.strip()
                    
                    group = {
                        "name": group_name,
                        "url": f"{self.base_url}{group_url}" if group_url else "",
                        "members": members
                    }
                    
                    groups.append(group)
                
                return groups
            else:
                print(f"无法访问小组页面，状态码: {response.status_code}")
                return []
        except Exception as e:
            print(f"抓取小组时出错: {e}")
            return []
    
    def scrape_group_discussions(self, group_url, max_discussions=10):
        """抓取小组讨论"""
        try:
            response = self.session.get(group_url)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, "html.parser")
                discussions = []
                
                # 查找讨论列表
                discussion_items = soup.find_all("div", class_="topicListItem")
                
                for i, item in enumerate(discussion_items):
                    if i >= max_discussions:
                        break
                    
                    # 提取讨论信息
                    title_elem = item.find("a", class_="topicTitle")
                    title = title_elem.text.strip() if title_elem else ""
                    discussion_url = title_elem.get("href") if title_elem else ""
                    
                    # 提取作者
                    author_elem = item.find("span", class_="topicByLine")
                    author = ""
                    if author_elem:
                        author = author_elem.text.strip().replace("by ", "")
                    
                    # 提取回复数
                    replies_elem = item.find("span", class_="topicNumReplies")
                    replies = ""
                    if replies_elem:
                        replies = replies_elem.text.strip()
                    
                    discussion = {
                        "title": title,
                        "url": f"{self.base_url}{discussion_url}" if discussion_url else "",
                        "author": author,
                        "replies": replies
                    }
                    
                    discussions.append(discussion)
                
                return discussions
            else:
                print(f"无法访问小组讨论页面，状态码: {response.status_code}")
                return []
        except Exception as e:
            print(f"抓取小组讨论时出错: {e}")
            return []
    
    def save_to_json(self, data, filename):
        """保存数据到JSON文件"""
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"数据已保存到 {filename}")
        except Exception as e:
            print(f"保存数据时出错: {e}")

if __name__ == "__main__":
    scraper = GoodreadsScraper()
    
    # 检查robots.txt
    scraper.check_robots_txt()
    
    # 抓取示例用户数据
    username = "1"  # 使用ID为1的用户，这是Goodreads的默认测试用户
    
    print(f"\n=== 抓取用户 {username} 的数据 ===")
    
    # 抓取用户资料
    user_profile = scraper.scrape_user_profile(username)
    print(f"用户资料: {user_profile}")
    
    # 抓取用户评论和笔记
    print("\n=== 抓取用户评论和笔记 ===")
    reviews = scraper.scrape_user_reviews(username, max_reviews=5)
    for i, review in enumerate(reviews):
        print(f"\n评论 {i+1}:")
        print(f"图书: {review['book_title']}")
        print(f"评分: {review['rating']}星")
        print(f"内容: {review['content'][:100]}...")
    
    # 抓取用户加入的小组
    print("\n=== 抓取用户加入的小组 ===")
    groups = scraper.scrape_user_groups(username, max_groups=3)
    for i, group in enumerate(groups):
        print(f"\n小组 {i+1}:")
        print(f"名称: {group['name']}")
        print(f"成员: {group['members']}")
        
        # 抓取小组讨论
        if group['url']:
            print(f"\n  小组讨论:")
            discussions = scraper.scrape_group_discussions(group['url'], max_discussions=3)
            for j, discussion in enumerate(discussions):
                print(f"  讨论 {j+1}: {discussion['title']} (by {discussion['author']})")
    
    # 保存所有数据到JSON文件
    all_data = {
        "user_profile": user_profile,
        "reviews": reviews,
        "groups": groups,
        "timestamp": datetime.now().isoformat()
    }
    
    scraper.save_to_json(all_data, f"goodreads_{username}_data.json")
    print("\n抓取完成！")
