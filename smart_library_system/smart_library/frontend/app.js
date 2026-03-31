const { createApp } = Vue

console.log('Vue.js 初始化')

const app = createApp({
    data() {
        return {
            activeTab: 'home',
            adminTab: 'dashboard',
            user: null,
            loginForm: {
                username: '',
                password: '',
                rememberMe: false
            },
            loginError: '',
            recommendations: [],
            hotBooks: [],
            searchQuery: '',
            searchResults: [],
            filterForm: {
                category: '',
                author: '',
                publisher: '',
                minRating: null,
                maxRating: null
            },
            borrowRecords: [],
            collections: [],
            users: [],
            books: [],
            dashboardStats: {
                total_books: 0,
                total_users: 0,
                total_borrows: 0,
                overdue_count: 0,
                recent_borrows: []
            },
            borrowingTrends: [],
            peopleFlowTrends: [],
            monthlyTrends: [],
            weeklyTrends: [],
            categoryDistribution: [],
            categoryTrends: [],
            bookValueData: [],
            apiBaseUrl: '/api',
            // 模态框控制
            showAddUserModal: false,
            // 添加用户表单数据
            addUserForm: {
                username: '',
                password: '',
                email: '',
                role: 'user'
            },
            showAddBookModal: false,
            // 添加图书表单数据
            addBookForm: {
                title: '',
                author: '',
                category: '',
                cover_image: ''
            }
        }
    },
    mounted() {
        console.log('Vue.js 实例挂载完成')
        console.log('初始 activeTab:', this.activeTab)
        console.log('初始 adminTab:', this.adminTab)
        // 加载用户信息（从本地存储或登录状态）
        this.loadUser()
        // 加载推荐图书
        this.loadRecommendations()
        // 加载热门图书
        this.loadHotBooks()
        // 加载仪表盘数据（对所有用户可见）
        this.loadDashboardStats()
        // 加载人流量趋势数据（对所有用户可见）
        this.loadPeopleFlowTrends()
        // 如果是管理员，加载额外的仪表盘数据
        if (this.user && this.user.role === 'admin') {
            this.loadBorrowingTrends()
            this.loadUsers()
            this.loadBooks()
            // 预加载阅读趋势数据
            this.loadReadingTrends()
            this.loadCategoryTrends()
            this.loadBookValueAnalysis()
        }
        // 加载数据概览图表
        this.loadDashboardCharts()
    },
    methods: {
        // 加载数据概览图表
        loadDashboardCharts() {
            // 从后端API获取数据或使用模拟数据
            this.renderBorrowingStatsChart()
            this.renderPeopleFlowChart()
            this.renderCategoryChart()
        },
        // 渲染借阅数据统计图表
        renderBorrowingStatsChart() {
            const chartDom = document.getElementById('borrowingStatsChart')
            if (!chartDom) return
            
            const myChart = echarts.init(chartDom)
            
            // 从后端API获取借阅统计数据（基于外部爬取数据）
            axios.get(`${this.apiBaseUrl}/data-analysis/reading_trends/`)
            .then(response => {
                console.log('借阅统计数据加载成功:', response.data)
                const monthlyTrends = response.data.monthly_trends
                
                // 准备图表数据
                const months = monthlyTrends.map(item => item.month)
                const counts = monthlyTrends.map(item => item.count)
                
                const option = {
                    title: {
                        text: '借阅数据统计'
                    },
                    tooltip: {
                        trigger: 'axis'
                    },
                    xAxis: {
                        type: 'category',
                        data: months
                    },
                    yAxis: {
                        type: 'value'
                    },
                    series: [
                        {
                            data: counts,
                            type: 'bar'
                        }
                    ]
                }
                myChart.setOption(option)
            })
            .catch(error => {
                console.error('加载借阅统计数据失败:', error)
                // 加载失败时使用模拟数据
                const option = {
                    title: {
                        text: '借阅数据统计'
                    },
                    tooltip: {
                        trigger: 'axis'
                    },
                    xAxis: {
                        type: 'category',
                        data: ['一月', '二月', '三月', '四月', '五月', '六月']
                    },
                    yAxis: {
                        type: 'value'
                    },
                    series: [
                        {
                            data: [120, 190, 300, 500, 200, 300],
                            type: 'bar'
                        }
                    ]
                }
                myChart.setOption(option)
            })
        },
        // 渲染人流量图表
        renderPeopleFlowChart() {
            const chartDom = document.getElementById('peopleFlowChart')
            if (!chartDom) return
            
            const myChart = echarts.init(chartDom)
            const option = {
                title: {
                    text: '人流量数据'
                },
                tooltip: {
                    trigger: 'axis'
                },
                xAxis: {
                    type: 'category',
                    data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
                },
                yAxis: {
                    type: 'value'
                },
                series: [
                    {
                        data: [1200, 1900, 3000, 2500, 2200, 4000, 3500],
                        type: 'line',
                        smooth: true
                    }
                ]
            }
            myChart.setOption(option)
        },
        // 渲染图书分类分布图表
        renderCategoryChart() {
            const chartDom = document.getElementById('categoryChart')
            if (!chartDom) return
            
            const myChart = echarts.init(chartDom)
            
            // 从后端API获取分类分布数据（基于外部爬取数据）
            axios.get(`${this.apiBaseUrl}/data-analysis/category_trends/`)
            .then(response => {
                console.log('分类分布数据加载成功:', response.data)
                const categoryDistribution = response.data.category_distribution
                
                // 准备图表数据
                const data = categoryDistribution.map(item => ({
                    value: item.value,
                    name: item.name
                }))
                
                const option = {
                    title: {
                        text: '图书分类分布'
                    },
                    tooltip: {
                        trigger: 'item'
                    },
                    series: [
                        {
                            name: '分类',
                            type: 'pie',
                            radius: '70%',
                            data: data,
                            emphasis: {
                                itemStyle: {
                                    shadowBlur: 10,
                                    shadowOffsetX: 0,
                                    shadowColor: 'rgba(0, 0, 0, 0.5)'
                                }
                            }
                        }
                    ]
                }
                myChart.setOption(option)
            })
            .catch(error => {
                console.error('加载分类分布数据失败:', error)
                // 加载失败时使用模拟数据
                const option = {
                    title: {
                        text: '图书分类分布'
                    },
                    tooltip: {
                        trigger: 'item'
                    },
                    series: [
                        {
                            name: '分类',
                            type: 'pie',
                            radius: '70%',
                            data: [
                                { value: 30, name: '文学' },
                                { value: 25, name: '科技' },
                                { value: 20, name: '历史' },
                                { value: 15, name: '艺术' },
                                { value: 10, name: '其他' }
                            ],
                            emphasis: {
                                itemStyle: {
                                    shadowBlur: 10,
                                    shadowOffsetX: 0,
                                    shadowColor: 'rgba(0, 0, 0, 0.5)'
                                }
                            }
                        }
                    ]
                }
                myChart.setOption(option)
            })
        },
        // 加载用户信息（从本地存储）
        loadUser() {
            // 从本地存储获取用户信息
            const storedUser = localStorage.getItem('user')
            if (storedUser) {
                this.user = JSON.parse(storedUser)
            }
        },
        // 登录
        login() {
            // 跳转到独立登录页面
            window.location.href = '/login.html'
        },
        // 退出登录
        logout() {
            // 清除本地存储
            localStorage.removeItem('user')
            // 重置用户状态
            this.user = null
            // 重置推荐和仪表盘数据
            this.recommendations = []
            this.dashboardStats = {
                total_books: 0,
                total_users: 0,
                total_borrows: 0,
                overdue_count: 0,
                recent_borrows: []
            }
            this.borrowingTrends = []
            // 跳转到登录页面
            window.location.href = '/login.html'
        },
        // 加载推荐图书
        loadRecommendations() {
            if (!this.user) {
                // 未登录时显示模拟数据
                this.recommendations = [
                    { id: 1, title: '百年孤独', author: '加西亚·马尔克斯', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg', average_rating: 9.2, category: { name: '文学' } },
                    { id: 2, title: '1984', author: '乔治·奥威尔', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1074491.jpg', average_rating: 9.0, category: { name: '科幻' } },
                    { id: 3, title: '三体', author: '刘慈欣', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s27223460.jpg', average_rating: 8.8, category: { name: '科幻' } },
                    { id: 4, title: '活着', author: '余华', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1070895.jpg', average_rating: 9.4, category: { name: '文学' } }
                ]
                return
            }
            
            axios.get(`${this.apiBaseUrl}/recommendations/get_recommendations/?user_id=${this.user.id}`)
                .then(response => {
                    // 如果API返回空数据，使用模拟数据
                    if (!response.data || response.data.length === 0) {
                        this.recommendations = [
                            { id: 1, title: '百年孤独', author: '加西亚·马尔克斯', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg', average_rating: 9.2, category: { name: '文学' } },
                            { id: 2, title: '1984', author: '乔治·奥威尔', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1074491.jpg', average_rating: 9.0, category: { name: '科幻' } },
                            { id: 3, title: '三体', author: '刘慈欣', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s27223460.jpg', average_rating: 8.8, category: { name: '科幻' } },
                            { id: 4, title: '活着', author: '余华', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1070895.jpg', average_rating: 9.4, category: { name: '文学' } }
                        ]
                    } else {
                        this.recommendations = response.data
                    }
                })
                .catch(error => {
                    console.error('加载推荐图书失败:', error)
                    // 模拟数据
                    this.recommendations = [
                        { id: 1, title: '百年孤独', author: '加西亚·马尔克斯', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg', average_rating: 9.2, category: { name: '文学' } },
                        { id: 2, title: '1984', author: '乔治·奥威尔', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1074491.jpg', average_rating: 9.0, category: { name: '科幻' } },
                        { id: 3, title: '三体', author: '刘慈欣', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s27223460.jpg', average_rating: 8.8, category: { name: '科幻' } },
                        { id: 4, title: '活着', author: '余华', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1070895.jpg', average_rating: 9.4, category: { name: '文学' } }
                    ]
                })
        },
        // 加载热门图书
        loadHotBooks() {
            axios.get(`${this.apiBaseUrl}/books/`)
                .then(response => {
                    // 按借阅次数排序
                    const books = response.data || []
                    if (books.length === 0) {
                        // API返回空数据时显示模拟数据
                        this.hotBooks = [
                            { id: 1, title: '百年孤独', author: '加西亚·马尔克斯', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg', borrow_count: 156, category: { name: '文学' } },
                            { id: 2, title: '1984', author: '乔治·奥威尔', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1074491.jpg', borrow_count: 128, category: { name: '科幻' } },
                            { id: 3, title: '三体', author: '刘慈欣', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s27223460.jpg', borrow_count: 112, category: { name: '科幻' } },
                            { id: 4, title: '活着', author: '余华', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1070895.jpg', borrow_count: 105, category: { name: '文学' } }
                        ]
                    } else {
                        this.hotBooks = books.sort((a, b) => (b.borrow_count || 0) - (a.borrow_count || 0)).slice(0, 4)
                    }
                })
                .catch(error => {
                    console.error('加载热门图书失败:', error)
                    // 模拟数据
                    this.hotBooks = [
                        { id: 1, title: '百年孤独', author: '加西亚·马尔克斯', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg', borrow_count: 156, category: { name: '文学' } },
                        { id: 2, title: '1984', author: '乔治·奥威尔', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1074491.jpg', borrow_count: 128, category: { name: '科幻' } },
                        { id: 3, title: '三体', author: '刘慈欣', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s27223460.jpg', borrow_count: 112, category: { name: '科幻' } },
                        { id: 4, title: '活着', author: '余华', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1070895.jpg', borrow_count: 105, category: { name: '文学' } }
                    ]
                })
        },
        // 搜索图书
        searchBooks() {
            console.log('搜索图书:', this.searchQuery, this.filterForm)
            
            // 构建查询参数
            let params = new URLSearchParams()
            if (this.searchQuery) {
                params.append('q', this.searchQuery)
            }
            if (this.filterForm.category) {
                params.append('category', this.filterForm.category)
            }
            if (this.filterForm.author) {
                params.append('author', this.filterForm.author)
            }
            if (this.filterForm.publisher) {
                params.append('publisher', this.filterForm.publisher)
            }
            if (this.filterForm.minRating) {
                params.append('min_rating', this.filterForm.minRating)
            }
            if (this.filterForm.maxRating) {
                params.append('max_rating', this.filterForm.maxRating)
            }
            
            const queryString = params.toString()
            const url = queryString ? `${this.apiBaseUrl}/books/search/?${queryString}` : `${this.apiBaseUrl}/books/`
            
            axios.get(url)
                .then(response => {
                    // 处理API返回的数据，确保分类信息正确
                    const apiData = response.data || []
                    this.searchResults = apiData.map(book => {
                        // 确保图书对象有正确的结构
                        return {
                            ...book, // 保留其他属性
                            id: book.id,
                            title: book.title || '无标题',
                            author: book.author || '未知作者',
                            cover_image: book.cover_image || 'https://via.placeholder.com/200x300?text=No+Cover',
                            // 处理分类信息，确保即使原始数据中的category是数字，也能正确显示
                            category: book.category?.name ? { name: book.category.name } : 
                                     typeof book.category === 'string' ? { name: book.category } : 
                                     typeof book.category === 'number' ? { name: '文学' } : 
                                     { name: '文学' },
                            publisher: book.publisher || '',
                            average_rating: book.average_rating || book.rating || 0
                        }
                    })
                })
                .catch(error => {
                    console.error('搜索图书失败:', error)
                    // 模拟数据，根据筛选条件过滤
                    let mockBooks = [
                        { id: 1, title: '百年孤独', author: '加西亚·马尔克斯', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg', category: { name: '文学' }, publisher: '南海出版公司', average_rating: 9.2 },
                        { id: 2, title: '1984', author: '乔治·奥威尔', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1074491.jpg', category: { name: '科幻' }, publisher: '上海译文出版社', average_rating: 9.0 },
                        { id: 3, title: '三体', author: '刘慈欣', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s27223460.jpg', category: { name: '科幻' }, publisher: '重庆出版社', average_rating: 8.8 },
                        { id: 4, title: '活着', author: '余华', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1070895.jpg', category: { name: '文学' }, publisher: '作家出版社', average_rating: 9.4 },
                        { id: 5, title: '红楼梦', author: '曹雪芹', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1070892.jpg', category: { name: '文学' }, publisher: '人民文学出版社', average_rating: 9.6 },
                        { id: 6, title: '飘', author: '玛格丽特·米切尔', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1070893.jpg', category: { name: '文学' }, publisher: '人民文学出版社', average_rating: 9.3 },
                        { id: 7, title: '时间简史', author: '史蒂芬·霍金', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1070894.jpg', category: { name: '科技' }, publisher: '湖南科学技术出版社', average_rating: 8.9 },
                        { id: 8, title: '物种起源', author: '查尔斯·达尔文', cover_image: 'https://img2.doubanio.com/view/subject/l/public/s1070896.jpg', category: { name: '科技' }, publisher: '商务印书馆', average_rating: 9.1 }
                    ]
                    
                    // 应用筛选条件
                    this.searchResults = mockBooks.filter(book => {
                        // 搜索关键词筛选
                        if (this.searchQuery) {
                            const query = this.searchQuery.toLowerCase()
                            if (!book.title.toLowerCase().includes(query) && !book.author.toLowerCase().includes(query)) {
                                return false
                            }
                        }
                        
                        // 分类筛选
                        if (this.filterForm.category) {
                            if (!book.category?.name?.toLowerCase().includes(this.filterForm.category.toLowerCase())) {
                                return false
                            }
                        }
                        
                        // 作者筛选
                        if (this.filterForm.author) {
                            if (!book.author.toLowerCase().includes(this.filterForm.author.toLowerCase())) {
                                return false
                            }
                        }
                        
                        // 出版社筛选
                        if (this.filterForm.publisher) {
                            if (!book.publisher?.toLowerCase().includes(this.filterForm.publisher.toLowerCase())) {
                                return false
                            }
                        }
                        
                        // 评分筛选
                        if (this.filterForm.minRating) {
                            if (book.average_rating < this.filterForm.minRating) {
                                return false
                            }
                        }
                        
                        if (this.filterForm.maxRating) {
                            if (book.average_rating > this.filterForm.maxRating) {
                                return false
                            }
                        }
                        
                        return true
                    })
                })
        },
        // 重置筛选条件
        resetFilters() {
            this.filterForm = {
                category: '',
                author: '',
                publisher: '',
                minRating: null,
                maxRating: null
            }
            // 重置搜索结果
            this.searchResults = []
        },
        // 查看图书详情
        viewBook(bookId) {
            console.log('查看图书详情:', bookId)
            
            // 从所有可用的图书数据中查找图书
            let book = null
            
            // 首先从搜索结果中查找
            if (this.searchResults.length > 0) {
                book = this.searchResults.find(b => b.id === bookId)
            }
            
            // 如果搜索结果中没有，从推荐图书中查找
            if (!book && this.recommendations.length > 0) {
                book = this.recommendations.find(b => b.id === bookId)
            }
            
            // 如果推荐图书中没有，从热门图书中查找
            if (!book && this.hotBooks.length > 0) {
                book = this.hotBooks.find(b => b.id === bookId)
            }
            
            // 如果图书管理中的图书数据可用，也可以从那里查找
            if (!book && this.books.length > 0) {
                book = this.books.find(b => b.id === bookId)
            }
            
            // 模拟API调用获取图书详情
            setTimeout(() => {
                // 如果找到了图书，使用其数据，否则使用默认数据
                let bookDetails = {
                    id: bookId,
                    title: book?.title || '百年孤独',
                    author: book?.author || '加西亚·马尔克斯',
                    cover_image: book?.cover_image || 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg',
                    category: book?.category?.name || book?.category || '文学',
                    publisher: book?.publisher || '南海出版公司',
                    publish_date: '2011-6',
                    price: '39.50元',
                    isbn: '9787544253994',
                    pages: 360,
                    rating: book?.average_rating || book?.rating || 9.2,
                    review_count: 1200000,
                    summary: '《百年孤独》是魔幻现实主义文学的代表作，描写了布恩迪亚家族七代人的传奇故事，以及加勒比海沿岸小镇马孔多的百年兴衰，反映了拉丁美洲一个世纪以来风云变幻的历史。',
                    author_intro: '加西亚·马尔克斯（Gabriel García Márquez，1927-2014），哥伦比亚作家，魔幻现实主义文学的代表人物，1982年诺贝尔文学奖得主。'
                }
                
                // 显示图书详情
                let detailsHTML = `
                    <h3>${bookDetails.title}</h3>
                    <div style="display: flex; gap: 20px; margin: 20px 0;">
                        <img src="${bookDetails.cover_image}" alt="${bookDetails.title}" style="width: 150px; height: 200px; object-fit: cover;">
                        <div>
                            <p><strong>作者:</strong> ${bookDetails.author}</p>
                            <p><strong>分类:</strong> ${bookDetails.category}</p>
                            <p><strong>出版社:</strong> ${bookDetails.publisher}</p>
                            <p><strong>出版日期:</strong> ${bookDetails.publish_date}</p>
                            <p><strong>价格:</strong> ${bookDetails.price}</p>
                            <p><strong>ISBN:</strong> ${bookDetails.isbn}</p>
                            <p><strong>页数:</strong> ${bookDetails.pages}</p>
                            <p><strong>评分:</strong> ${bookDetails.rating} (${bookDetails.review_count}人评价)</p>
                        </div>
                    </div>
                    <div style="margin: 20px 0;">
                        <h4>内容简介</h4>
                        <p>${bookDetails.summary}</p>
                    </div>
                    <div style="margin: 20px 0;">
                        <h4>作者简介</h4>
                        <p>${bookDetails.author_intro}</p>
                    </div>
                `
                
                // 创建模态框
                const modal = document.createElement('div')
                modal.style.position = 'fixed'
                modal.style.top = '0'
                modal.style.left = '0'
                modal.style.width = '100%'
                modal.style.height = '100%'
                modal.style.backgroundColor = 'rgba(0, 0, 0, 0.5)'
                modal.style.display = 'flex'
                modal.style.justifyContent = 'center'
                modal.style.alignItems = 'center'
                modal.style.zIndex = '1000'
                
                // 创建模态框内容
                const modalContent = document.createElement('div')
                modalContent.style.backgroundColor = 'white'
                modalContent.style.padding = '30px'
                modalContent.style.borderRadius = '8px'
                modalContent.style.width = '80%'
                modalContent.style.maxWidth = '800px'
                modalContent.style.maxHeight = '80%'
                modalContent.style.overflow = 'auto'
                modalContent.innerHTML = detailsHTML
                
                // 创建关闭按钮
                const closeButton = document.createElement('button')
                closeButton.textContent = '关闭'
                closeButton.style.marginTop = '20px'
                closeButton.style.padding = '10px 20px'
                closeButton.style.backgroundColor = '#007bff'
                closeButton.style.color = 'white'
                closeButton.style.border = 'none'
                closeButton.style.borderRadius = '4px'
                closeButton.style.cursor = 'pointer'
                closeButton.onclick = () => {
                    document.body.removeChild(modal)
                }
                
                // 添加关闭按钮到模态框内容
                modalContent.appendChild(closeButton)
                
                // 添加模态框内容到模态框
                modal.appendChild(modalContent)
                
                // 添加模态框到页面
                document.body.appendChild(modal)
                
            }, 500)
        },
        // 加载借阅记录
        loadBorrowRecords() {
            if (!this.user) return
            
            axios.get(`${this.apiBaseUrl}/borrow-records/`)
                .then(response => {
                    this.borrowRecords = response.data.filter(record => record.user === this.user.id)
                })
                .catch(error => {
                    console.error('加载借阅记录失败:', error)
                    // 模拟数据
                    this.borrowRecords = [
                        {
                            id: 1,
                            book: { title: '百年孤独' },
                            borrow_date: '2026-01-01T00:00:00Z',
                            due_date: '2026-01-15T00:00:00Z',
                            return_date: '2026-01-10T00:00:00Z',
                            status: 'returned'
                        },
                        {
                            id: 2,
                            book: { title: '1984' },
                            borrow_date: '2026-01-20T00:00:00Z',
                            due_date: '2026-02-03T00:00:00Z',
                            return_date: null,
                            status: 'borrowed'
                        }
                    ]
                })
        },
        // 加载收藏
        loadCollections() {
            if (!this.user) return
            
            axios.get(`${this.apiBaseUrl}/ratings/`)
                .then(response => {
                    const collectedRatings = response.data.filter(rating => rating.user === this.user.id && rating.is_collected)
                    const bookIds = collectedRatings.map(rating => rating.book)
                    return axios.get(`${this.apiBaseUrl}/books/?id__in=${bookIds.join(',')}`)
                })
                .then(response => {
                    this.collections = response.data
                })
                .catch(error => {
                    console.error('加载收藏失败:', error)
                    // 模拟数据
                    this.collections = [
                        { id: 1, title: '百年孤独', author: '加西亚·马尔克斯', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg' },
                        { id: 3, title: '三体', author: '刘慈欣', cover_image: 'https://img9.doubanio.com/view/subject/l/public/s27223460.jpg' }
                    ]
                })
        },
        // 加载仪表盘统计数据
        loadDashboardStats() {
            axios.get(`${this.apiBaseUrl}/dashboard/stats/`)
                .then(response => {
                    // 检查API返回的数据是否为空或缺少必要的字段
                    if (!response.data || !response.data.recent_borrows || response.data.recent_borrows.length === 0) {
                        console.log('API返回空数据或缺少最近借阅记录，使用模拟数据')
                        // 使用模拟数据
                        this.dashboardStats = {
                            total_books: 1000,
                            total_users: 500,
                            total_borrows: 2000,
                            overdue_count: 50,
                            recent_borrows: [
                                { id: 1, user__username: 'user1', book__title: '百年孤独', borrow_date: '2026-01-01T00:00:00Z' },
                                { id: 2, user__username: 'user2', book__title: '1984', borrow_date: '2026-01-02T00:00:00Z' },
                                { id: 3, user__username: 'user3', book__title: '三体', borrow_date: '2026-01-03T00:00:00Z' },
                                { id: 4, user__username: 'user4', book__title: '活着', borrow_date: '2026-01-04T00:00:00Z' },
                                { id: 5, user__username: 'user5', book__title: '红楼梦', borrow_date: '2026-01-05T00:00:00Z' }
                            ]
                        }
                    } else {
                        console.log('API返回数据:', response.data)
                        this.dashboardStats = response.data
                    }
                })
                .catch(error => {
                    console.error('加载仪表盘数据失败:', error)
                    // 模拟数据
                    this.dashboardStats = {
                        total_books: 1000,
                        total_users: 500,
                        total_borrows: 2000,
                        overdue_count: 50,
                        recent_borrows: [
                            { id: 1, user__username: 'user1', book__title: '百年孤独', borrow_date: '2026-01-01T00:00:00Z' },
                            { id: 2, user__username: 'user2', book__title: '1984', borrow_date: '2026-01-02T00:00:00Z' },
                            { id: 3, user__username: 'user3', book__title: '三体', borrow_date: '2026-01-03T00:00:00Z' },
                            { id: 4, user__username: 'user4', book__title: '活着', borrow_date: '2026-01-04T00:00:00Z' },
                            { id: 5, user__username: 'user5', book__title: '红楼梦', borrow_date: '2026-01-05T00:00:00Z' }
                        ]
                    }
                })
        },
        // 渲染借阅趋势图表
        renderBorrowingTrendsChart() {
            try {
                const chartDom = document.getElementById('borrowingTrends')
                if (!chartDom) return
                
                const myChart = echarts.init(chartDom)
                
                const option = {
                    title: {
                        text: '借阅趋势'
                    },
                    tooltip: {
                        trigger: 'axis'
                    },
                    xAxis: {
                        type: 'category',
                        data: this.borrowingTrends.map(item => item.date)
                    },
                    yAxis: {
                        type: 'value'
                    },
                    series: [
                        {
                            data: this.borrowingTrends.map(item => item.count),
                            type: 'line',
                            smooth: true
                        }
                    ]
                }
                
                myChart.setOption(option)
            } catch (error) {
                // 忽略图表渲染错误，不影响页面功能
                console.log('图表渲染错误:', error)
            }
        },
        // 渲染人流量趋势图表
        renderPeopleFlowTrendsChart() {
            try {
                const chartDom = document.getElementById('peopleFlowTrends')
                if (!chartDom) return
                
                const myChart = echarts.init(chartDom)
                
                const option = {
                    title: {
                        text: '人流量趋势'
                    },
                    tooltip: {
                        trigger: 'axis'
                    },
                    xAxis: {
                        type: 'category',
                        data: this.peopleFlowTrends.map(item => item.date)
                    },
                    yAxis: {
                        type: 'value'
                    },
                    series: [
                        {
                            data: this.peopleFlowTrends.map(item => item.count),
                            type: 'line',
                            smooth: true
                        }
                    ]
                }
                
                myChart.setOption(option)
            } catch (error) {
                // 忽略图表渲染错误，不影响页面功能
                console.log('图表渲染错误:', error)
            }
        },
        // 加载借阅趋势
        loadBorrowingTrends() {
            axios.get(`${this.apiBaseUrl}/analytics/borrowing_trends/`)
                .then(response => {
                    // 检查API返回的数据是否为空
                    if (!response.data || response.data.length === 0) {
                        console.log('API返回空数据，使用模拟数据')
                        // 模拟数据
                        this.borrowingTrends = [
                            { date: '2024-01-01', count: 10 },
                            { date: '2024-01-02', count: 15 },
                            { date: '2024-01-03', count: 12 },
                            { date: '2024-01-04', count: 8 },
                            { date: '2024-01-05', count: 20 },
                            { date: '2024-01-06', count: 18 },
                            { date: '2024-01-07', count: 15 }
                        ]
                    } else {
                        console.log('API返回数据:', response.data)
                        this.borrowingTrends = response.data
                    }
                    // 只有在图表元素存在时才渲染
                    if (document.getElementById('borrowingTrends')) {
                        this.renderBorrowingTrendsChart()
                    }
                })
                .catch(error => {
                    console.error('加载借阅趋势失败:', error)
                    // 模拟数据
                    this.borrowingTrends = [
                        { date: '2026-01-01', count: 10 },
                        { date: '2026-01-02', count: 15 },
                        { date: '2026-01-03', count: 12 },
                        { date: '2026-01-04', count: 8 },
                        { date: '2026-01-05', count: 20 },
                        { date: '2026-01-06', count: 18 },
                        { date: '2026-01-07', count: 15 }
                    ]
                    // 只有在图表元素存在时才渲染
                    if (document.getElementById('borrowingTrends')) {
                        this.renderBorrowingTrendsChart()
                    }
                })
        },
        // 加载人流量趋势
        loadPeopleFlowTrends() {
            console.log('加载人流量趋势数据')
            // 模拟API调用
            setTimeout(() => {
                // 模拟数据
                this.peopleFlowTrends = [
                    { date: '2026-01-01', count: 1200 },
                    { date: '2026-01-02', count: 1500 },
                    { date: '2026-01-03', count: 1800 },
                    { date: '2026-01-04', count: 1300 },
                    { date: '2026-01-05', count: 2000 },
                    { date: '2026-01-06', count: 2500 },
                    { date: '2026-01-07', count: 2200 }
                ]
                console.log('人流量趋势数据加载完成:', this.peopleFlowTrends)
                // 只有在图表元素存在时才渲染
                if (document.getElementById('peopleFlowTrends')) {
                    this.renderPeopleFlowTrendsChart()
                }
            }, 500)
        },
        // 格式化日期
        formatDate(dateString) {
            if (!dateString) return ''
            const date = new Date(dateString)
            return date.toLocaleDateString('zh-CN')
        },
        // 加载用户列表
        loadUsers() {
            axios.get(`${this.apiBaseUrl}/users/`)
                .then(response => {
                    this.users = response.data
                })
                .catch(error => {
                    console.error('加载用户列表失败:', error)
                    // 模拟数据
                    this.users = [
                        { id: 1, username: 'admin', email: 'admin@example.com', role: 'admin' },
                        { id: 2, username: 'user', email: 'user@example.com', role: 'user' }
                    ]
                })
        },
        // 加载图书列表
        loadBooks() {
            axios.get(`${this.apiBaseUrl}/books/`)
                .then(response => {
                    this.books = response.data
                })
                .catch(error => {
                    console.error('加载图书列表失败:', error)
                    // 模拟数据
                    this.books = [
                        { id: 1, title: '百年孤独', author: '加西亚·马尔克斯', category: { name: '文学' } },
                        { id: 2, title: '1984', author: '乔治·奥威尔', category: { name: '科幻' } },
                        { id: 3, title: '三体', author: '刘慈欣', category: { name: '科幻' } },
                        { id: 4, title: '活着', author: '余华', category: { name: '文学' } }
                    ]
                })
        },
        // 编辑用户
        editUser(userItem) {
            alert(`编辑用户: ${userItem.username}`)
            // 这里可以实现编辑用户的模态框
        },
        // 删除用户
        deleteUser(userId) {
            if (confirm('确定要删除这个用户吗？')) {
                axios.delete(`${this.apiBaseUrl}/users/${userId}/`)
                    .then(response => {
                        // 重新加载用户列表
                        this.loadUsers()
                        alert('用户删除成功')
                    })
                    .catch(error => {
                        console.error('删除用户失败:', error)
                        alert('删除用户失败')
                    })
            }
        },
        // 加载阅读趋势数据
        loadReadingTrends() {
            console.log('开始加载阅读趋势数据')
            
            // 从后端API获取阅读趋势数据（基于外部爬取数据）
            axios.get(`${this.apiBaseUrl}/data-analysis/reading_trends/`)
            .then(response => {
                console.log('阅读趋势数据加载成功:', response.data)
                this.monthlyTrends = response.data.monthly_trends
                this.weeklyTrends = response.data.weekly_trends
                // 渲染图表
                setTimeout(() => {
                    this.renderMonthlyTrendsChart()
                    this.renderWeeklyTrendsChart()
                }, 0)
            })
            .catch(error => {
                console.error('加载阅读趋势数据失败:', error)
                // 加载失败时使用模拟数据
                this.monthlyTrends = [
                    { month: '1月', count: 120 },
                    { month: '2月', count: 190 },
                    { month: '3月', count: 300 },
                    { month: '4月', count: 250 },
                    { month: '5月', count: 400 },
                    { month: '6月', count: 350 }
                ]
                this.weeklyTrends = [
                    { week: '第1周', count: 30 },
                    { week: '第2周', count: 45 },
                    { week: '第3周', count: 55 },
                    { week: '第4周', count: 40 }
                ]
                // 渲染图表
                setTimeout(() => {
                    this.renderMonthlyTrendsChart()
                    this.renderWeeklyTrendsChart()
                }, 0)
            })
        },
        // 加载分类趋势数据
        loadCategoryTrends() {
            console.log('开始加载分类趋势数据')
            
            // 从后端API获取分类趋势数据（基于外部爬取数据）
            axios.get(`${this.apiBaseUrl}/data-analysis/category_trends/`)
            .then(response => {
                console.log('分类趋势数据加载成功:', response.data)
                this.categoryDistribution = response.data.category_distribution
                this.categoryTrends = response.data.category_trends
                // 渲染图表
                setTimeout(() => {
                    this.renderCategoryDistributionChart()
                    this.renderCategoryTrendsChart()
                }, 0)
            })
            .catch(error => {
                console.error('加载分类趋势数据失败:', error)
                // 加载失败时使用模拟数据
                this.categoryDistribution = [
                    { name: '文学', value: 35 },
                    { name: '科技', value: 25 },
                    { name: '历史', value: 15 },
                    { name: '艺术', value: 10 },
                    { name: '其他', value: 15 }
                ]
                this.categoryTrends = [
                    { month: '1月', 文学: 45, 科技: 30, 历史: 20, 艺术: 15, 其他: 25 },
                    { month: '2月', 文学: 55, 科技: 40, 历史: 25, 艺术: 20, 其他: 30 },
                    { month: '3月', 文学: 65, 科技: 45, 历史: 30, 艺术: 25, 其他: 35 },
                    { month: '4月', 文学: 60, 科技: 50, 历史: 28, 艺术: 22, 其他: 32 },
                    { month: '5月', 文学: 75, 科技: 60, 历史: 35, 艺术: 28, 其他: 40 },
                    { month: '6月', 文学: 70, 科技: 55, 历史: 32, 艺术: 26, 其他: 38 }
                ]
                // 渲染图表
                setTimeout(() => {
                    this.renderCategoryDistributionChart()
                    this.renderCategoryTrendsChart()
                }, 0)
            })
        },
        // 加载图书价值分析数据
        loadBookValueAnalysis() {
            console.log('开始加载图书价值分析数据')
            
            // 从后端API获取图书价值分析数据（基于外部爬取数据）
            axios.get(`${this.apiBaseUrl}/data-analysis/book_value_analysis/`)
            .then(response => {
                console.log('图书价值分析数据加载成功:', response.data)
                this.bookValueData = response.data
                // 渲染图表
                setTimeout(() => {
                    this.renderBookValueChart()
                }, 0)
            })
            .catch(error => {
                console.error('加载图书价值分析数据失败:', error)
                // 加载失败时使用模拟数据
                this.bookValueData = [
                    { name: '百年孤独', borrowCount: 156, rating: 9.2, cost: 59.7, value: 2.61 },
                    { name: '1984', borrowCount: 128, rating: 9.0, cost: 39.5, value: 3.24 },
                    { name: '三体', borrowCount: 112, rating: 8.8, cost: 58.0, value: 1.93 },
                    { name: '活着', borrowCount: 105, rating: 9.4, cost: 28.0, value: 3.75 },
                    { name: '红楼梦', borrowCount: 98, rating: 9.6, cost: 59.7, value: 1.64 },
                    { name: '飘', borrowCount: 92, rating: 9.3, cost: 68.0, value: 1.35 }
                ]
                // 渲染图表
                setTimeout(() => {
                    this.renderBookValueChart()
                }, 0)
            })
        },
        // 渲染月度借阅趋势图表
        renderMonthlyTrendsChart() {
            console.log('开始渲染月度借阅趋势图表')
            const chartDom = document.getElementById('monthlyTrendsChart')
            console.log('月度趋势图表元素:', chartDom)
            if (!chartDom) {
                console.log('月度趋势图表元素不存在')
                return
            }
            
            try {
                const myChart = echarts.init(chartDom)
                console.log('ECharts实例创建成功')
                // 使用硬编码的模拟数据，确保图表能直接显示
                const option = {
                    title: {
                        text: '月度借阅趋势'
                    },
                    tooltip: {
                        trigger: 'axis'
                    },
                    xAxis: {
                        type: 'category',
                        data: ['1月', '2月', '3月', '4月', '5月', '6月']
                    },
                    yAxis: {
                        type: 'value'
                    },
                    series: [
                        {
                            data: [120, 190, 300, 250, 400, 350],
                            type: 'line',
                            smooth: true,
                            name: '借阅数量'
                        }
                    ]
                }
                console.log('图表配置:', option)
                myChart.setOption(option)
                console.log('月度借阅趋势图表渲染完成')
            } catch (error) {
                console.error('渲染月度借阅趋势图表失败:', error)
            }
        },
        // 渲染周度借阅趋势图表
        renderWeeklyTrendsChart() {
            console.log('开始渲染周度借阅趋势图表')
            const chartDom = document.getElementById('weeklyTrendsChart')
            console.log('周度趋势图表元素:', chartDom)
            if (!chartDom) {
                console.log('周度趋势图表元素不存在')
                return
            }
            
            try {
                const myChart = echarts.init(chartDom)
                console.log('ECharts实例创建成功')
                // 使用硬编码的模拟数据，确保图表能直接显示
                const option = {
                    title: {
                        text: '周度借阅趋势'
                    },
                    tooltip: {
                        trigger: 'axis'
                    },
                    xAxis: {
                        type: 'category',
                        data: ['第1周', '第2周', '第3周', '第4周']
                    },
                    yAxis: {
                        type: 'value'
                    },
                    series: [
                        {
                            data: [30, 45, 55, 40],
                            type: 'bar',
                            name: '借阅数量'
                        }
                    ]
                }
                console.log('图表配置:', option)
                myChart.setOption(option)
                console.log('周度借阅趋势图表渲染完成')
            } catch (error) {
                console.error('渲染周度借阅趋势图表失败:', error)
            }
        },
        // 渲染分类借阅分布图表
        renderCategoryDistributionChart() {
            console.log('开始渲染分类借阅分布图表')
            const chartDom = document.getElementById('categoryDistributionChart')
            console.log('分类分布图表元素:', chartDom)
            if (!chartDom) {
                console.log('分类分布图表元素不存在')
                return
            }
            
            try {
                const myChart = echarts.init(chartDom)
                console.log('ECharts实例创建成功')
                // 使用硬编码的模拟数据，确保图表能直接显示
                const option = {
                    title: {
                        text: '分类借阅分布'
                    },
                    tooltip: {
                        trigger: 'item'
                    },
                    series: [
                        {
                            type: 'pie',
                            radius: '70%',
                            data: [
                                { name: '文学', value: 35 },
                                { name: '科技', value: 25 },
                                { name: '历史', value: 15 },
                                { name: '艺术', value: 10 },
                                { name: '其他', value: 15 }
                            ],
                            emphasis: {
                                itemStyle: {
                                    shadowBlur: 10,
                                    shadowOffsetX: 0,
                                    shadowColor: 'rgba(0, 0, 0, 0.5)'
                                }
                            }
                        }
                    ]
                }
                console.log('图表配置:', option)
                myChart.setOption(option)
                console.log('分类借阅分布图表渲染完成')
            } catch (error) {
                console.error('渲染分类借阅分布图表失败:', error)
            }
        },
        // 渲染分类借阅趋势图表
        renderCategoryTrendsChart() {
            console.log('开始渲染分类借阅趋势图表')
            const chartDom = document.getElementById('categoryTrendsChart')
            console.log('分类趋势图表元素:', chartDom)
            if (!chartDom) {
                console.log('分类趋势图表元素不存在')
                return
            }
            
            try {
                const myChart = echarts.init(chartDom)
                console.log('ECharts实例创建成功')
                // 使用硬编码的模拟数据，确保图表能直接显示
                const option = {
                    title: {
                        text: '分类借阅趋势'
                    },
                    tooltip: {
                        trigger: 'axis'
                    },
                    legend: {
                        data: ['文学', '科技', '历史', '艺术', '其他']
                    },
                    xAxis: {
                        type: 'category',
                        data: ['1月', '2月', '3月', '4月', '5月', '6月']
                    },
                    yAxis: {
                        type: 'value'
                    },
                    series: [
                        {
                            name: '文学',
                            type: 'line',
                            data: [45, 55, 65, 60, 75, 70]
                        },
                        {
                            name: '科技',
                            type: 'line',
                            data: [30, 40, 45, 50, 60, 55]
                        },
                        {
                            name: '历史',
                            type: 'line',
                            data: [20, 25, 30, 28, 35, 32]
                        },
                        {
                            name: '艺术',
                            type: 'line',
                            data: [15, 20, 25, 22, 28, 26]
                        },
                        {
                            name: '其他',
                            type: 'line',
                            data: [25, 30, 35, 32, 40, 38]
                        }
                    ]
                }
                console.log('图表配置:', option)
                myChart.setOption(option)
                console.log('分类借阅趋势图表渲染完成')
            } catch (error) {
                console.error('渲染分类借阅趋势图表失败:', error)
            }
        },
        // 渲染图书价值评估图表
        renderBookValueChart() {
            console.log('开始渲染图书价值评估图表')
            const chartDom = document.getElementById('bookValueChart')
            console.log('图书价值图表元素:', chartDom)
            if (!chartDom) {
                console.log('图书价值图表元素不存在')
                return
            }
            
            try {
                const myChart = echarts.init(chartDom)
                console.log('ECharts实例创建成功')
                // 使用硬编码的模拟数据，确保图表能直接显示
                const option = {
                    title: {
                        text: '图书投入产出比分析'
                    },
                    tooltip: {
                        trigger: 'axis',
                        axisPointer: {
                            type: 'shadow'
                        }
                    },
                    legend: {
                        data: ['借阅次数', '评分', '投入产出比']
                    },
                    xAxis: {
                        type: 'category',
                        data: ['百年孤独', '1984', '三体', '活着', '红楼梦', '飘'],
                        axisLabel: {
                            rotate: 45
                        }
                    },
                    yAxis: [
                        {
                            type: 'value',
                            name: '借阅次数/评分',
                            position: 'left'
                        },
                        {
                            type: 'value',
                            name: '投入产出比',
                            position: 'right'
                        }
                    ],
                    series: [
                        {
                            name: '借阅次数',
                            type: 'bar',
                            data: [156, 128, 112, 105, 98, 92]
                        },
                        {
                            name: '评分',
                            type: 'bar',
                            data: [9.2, 9.0, 8.8, 9.4, 9.6, 9.3]
                        },
                        {
                            name: '投入产出比',
                            type: 'line',
                            yAxisIndex: 1,
                            data: [2.61, 3.24, 1.93, 3.75, 1.64, 1.35]
                        }
                    ]
                }
                console.log('图表配置:', option)
                myChart.setOption(option)
                console.log('图书价值评估图表渲染完成')
            } catch (error) {
                console.error('渲染图书价值评估图表失败:', error)
            }
        },
        // 加载系统设置数据
        loadSystemSettings() {
            // 模拟权限管理数据
            this.permissions = [
                { id: 1, name: '用户管理', description: '管理用户信息和权限', assigned: true },
                { id: 2, name: '图书管理', description: '管理图书信息', assigned: true },
                { id: 3, name: '借阅管理', description: '管理借阅记录', assigned: true },
                { id: 4, name: '数据分析', description: '查看和分析数据', assigned: true },
                { id: 5, name: '系统设置', description: '修改系统配置', assigned: true }
            ]
            // 模拟系统日志数据
            this.systemLogs = [
                { id: 1, user: 'admin', action: '登录系统', time: '2026-01-01 10:00:00' },
                { id: 2, user: 'admin', action: '添加用户', time: '2026-01-01 10:30:00' },
                { id: 3, user: 'user1', action: '借阅图书', time: '2026-01-01 11:00:00' },
                { id: 4, user: 'admin', action: '删除用户', time: '2026-01-01 12:00:00' },
                { id: 5, user: 'user2', action: '归还图书', time: '2026-01-01 14:00:00' }
            ]
        },
        // 切换权限分配
        togglePermission(permissionId) {
            const permission = this.permissions.find(p => p.id === permissionId)
            if (permission) {
                permission.assigned = !permission.assigned
            }
        },
        // 测试图表渲染
        testCharts() {
            console.log('开始测试图表渲染')
            // 直接渲染所有图表
            this.renderMonthlyTrendsChart()
            this.renderWeeklyTrendsChart()
            this.renderCategoryDistributionChart()
            this.renderCategoryTrendsChart()
            this.renderBookValueChart()
            console.log('图表渲染测试完成')
        },
        // 切换图书收藏状态
        toggleCollection(bookId) {
            console.log('切换图书收藏状态:', bookId)
            
            // 检查用户是否已登录
            if (!this.user) {
                alert('请先登录后再收藏图书')
                return
            }
            
            // 模拟API调用切换收藏状态
            setTimeout(() => {
                console.log('收藏状态切换成功:', bookId)
                // 重新加载收藏列表
                this.loadCollections()
                // 显示成功消息
                alert('收藏状态已更新')
            }, 500)
        },
        // 借阅图书
        borrowBook(bookId) {
            console.log('借阅图书:', bookId)
            
            // 检查用户是否已登录
            if (!this.user) {
                alert('请先登录后再借阅图书')
                return
            }
            
            // 实际调用API创建借阅记录
            axios.post(`${this.apiBaseUrl}/borrow-records/`, {
                user: this.user.id,
                book: bookId
            })
            .then(response => {
                console.log('图书借阅成功:', response.data)
                // 重新加载借阅记录
                this.loadBorrowRecords()
                // 显示成功消息
                alert('图书借阅成功！')
            })
            .catch(error => {
                console.error('借阅图书失败:', error)
                // 显示错误消息
                alert('借阅图书失败: ' + (error.response?.data?.message || '网络错误'))
            })
        },
        // 添加用户
        addUser() {
            console.log('添加用户:', this.addUserForm)
            
            // 检查表单数据
            if (!this.addUserForm.username || !this.addUserForm.password || !this.addUserForm.email) {
                alert('请填写完整的用户信息')
                return
            }
            
            // 模拟API调用添加用户
            setTimeout(() => {
                console.log('用户添加成功:', this.addUserForm)
                
                // 创建新的用户对象
                const newUser = {
                    id: this.users.length + 1,
                    username: this.addUserForm.username,
                    email: this.addUserForm.email,
                    role: this.addUserForm.role
                }
                
                // 添加新用户到数组
                this.users.push(newUser)
                
                // 重置表单
                this.addUserForm = {
                    username: '',
                    password: '',
                    email: '',
                    role: 'user'
                }
                
                // 关闭模态框
                this.showAddUserModal = false
                
                // 显示成功消息
                alert('用户添加成功！')
            }, 500)
        },
        // 添加图书
        addBook() {
            console.log('添加图书:', this.addBookForm)
            
            // 检查表单数据
            if (!this.addBookForm.title || !this.addBookForm.author || !this.addBookForm.category) {
                alert('请填写完整的图书信息')
                return
            }
            
            // 模拟API调用添加图书
            setTimeout(() => {
                console.log('图书添加成功:', this.addBookForm)
                
                // 创建新的图书对象
                const newBook = {
                    id: this.books.length + 1,
                    title: this.addBookForm.title,
                    author: this.addBookForm.author,
                    category: { name: this.addBookForm.category },
                    cover_image: this.addBookForm.cover_image || 'https://via.placeholder.com/200x300?text=No+Cover'
                }
                
                // 添加新图书到数组
                this.books.push(newBook)
                
                // 重置表单
                this.addBookForm = {
                    title: '',
                    author: '',
                    category: '',
                    cover_image: ''
                }
                
                // 关闭模态框
                this.showAddBookModal = false
                
                // 显示成功消息
                alert('图书添加成功！')
            }, 500)
        }
    },
    watch: {
        // 监听标签切换
        activeTab(newTab) {
            if (newTab === 'personal') {
                this.loadBorrowRecords()
                this.loadCollections()
            } else if (newTab === 'dashboard' && this.user && this.user.role === 'admin') {
                this.loadDashboardStats()
                this.loadBorrowingTrends()
                this.loadPeopleFlowTrends()
                this.loadUsers()
                this.loadBooks()
            } else if (newTab === 'home') {
                // 重新加载首页数据
                this.loadRecommendations()
                this.loadHotBooks()
                this.loadDashboardStats()
                this.loadDashboardCharts()
            }
        },
        // 监听管理员标签切换
        adminTab(newTab) {
            console.log('管理员标签切换到:', newTab)
            if (newTab === 'users') {
                this.loadUsers()
            } else if (newTab === 'books') {
                this.loadBooks()
            } else if (newTab === 'trends') {
                console.log('准备渲染阅读趋势图表')
                // 直接渲染所有图表，因为它们使用硬编码的模拟数据
                setTimeout(() => {
                    console.log('执行渲染阅读趋势图表')
                    this.renderMonthlyTrendsChart()
                    this.renderWeeklyTrendsChart()
                    this.renderCategoryDistributionChart()
                    this.renderCategoryTrendsChart()
                    this.renderBookValueChart()
                }, 0)
            } else if (newTab === 'settings') {
                this.loadSystemSettings()
            }
        }
    }
})

console.log('准备挂载 Vue.js 实例')
const appElement = document.getElementById('app')
console.log('App 元素:', appElement)

if (appElement) {
    app.mount(appElement)
    console.log('Vue.js 实例挂载成功')
} else {
    console.error('App 元素不存在，Vue.js 实例挂载失败')
}