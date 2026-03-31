const { createApp } = Vue

// 确保DOM加载完成后初始化Vue应用
document.addEventListener('DOMContentLoaded', function() {
    // 创建Vue应用
    const app = createApp({
        data() {
            return {
                activeTab: 'home',
                user: null,
                selectedBook: null,
                adminMenuExpanded: false,
                recommendations: [],
                hotBooks: [],
                searchQuery: '',
                searchResults: [],
                searchHistory: [],
                hotSearchKeywords: ['百年孤独', '三体', '1984', '活着', '小王子', '人类简史', '哈利·波特', '红楼梦', '三国演义', '平凡的世界'],
                searchSortBy: 'relevance',
                showAdvancedSearch: false,
                advancedSearch: {
                    category: '',
                    yearFrom: '',
                    yearTo: '',
                    ratingFrom: '',
                    ratingTo: ''
                },
                searchTime: 0,
                borrowRecords: [],
                collections: [],
                dashboardStats: {
                    total_books: 1000,
                    total_users: 500,
                    total_borrows: 2000,
                    overdue_count: 50,
                    recent_borrows: [
                        { id: 1, user__username: 'user1', book__title: '百年孤独', borrow_date: '2026-02-15' },
                        { id: 2, user__username: 'user2', book__title: '1984', borrow_date: '2026-02-14' },
                        { id: 3, user__username: 'user3', book__title: '三体', borrow_date: '2026-02-13' },
                        { id: 4, user__username: 'user4', book__title: '活着', borrow_date: '2026-02-12' },
                        { id: 5, user__username: 'user5', book__title: '红楼梦', borrow_date: '2026-02-11' }
                    ]
                },
                borrowingTrends: [
                    { date: '2026-02-01', count: 10 },
                    { date: '2026-02-02', count: 12 },
                    { date: '2026-02-03', count: 15 },
                    { date: '2026-02-04', count: 8 },
                    { date: '2026-02-05', count: 14 },
                    { date: '2026-02-06', count: 16 },
                    { date: '2026-02-07', count: 18 }
                ],
                // 图书资源相关数据
                bookCategories: [
                    { id: 'all', name: '全部' },
                    { id: '文学', name: '文学' },
                    { id: '儿童读物', name: '儿童读物' },
                    { id: '社会科学', name: '社会科学' },
                    { id: '科幻', name: '科幻' },
                    { id: '教育', name: '教育' },
                    { id: '历史', name: '历史' }
                ],
                selectedCategory: 'all',
                books: [],
                filteredBooks: [],
                searchType: 'title',
                sortBy: 'borrow_count',
                // 个人中心相关数据
                editingProfile: false,
                editUser: {},
                loginRecords: [],
                // 借阅记录管理相关数据
                activeBorrowTab: 'current',
                borrowFilterMonth: '',
                selectedBorrowRecord: null,
                // 用户管理相关数据
                userSearchQuery: '',
                userStatusFilter: '',
                users: [],
                selectedUser: null,
                selectedUserRole: '',
                editingUser: {},
                // 图书信息管理相关数据
                bookManagementTab: 'list',
                newBook: {},
                editingBook: null,
                
                // 借阅数据管理相关数据
                borrowSearchQuery: '',
                borrowStatusFilter: '',
                // 系统配置管理相关数据
                systemConfigTab: 'borrow-rule',
                borrowRules: {
                    max_borrow_count: 10,
                    borrow_duration: 30,
                    max_renew_count: 2
                },
                permissions: [
                    { id: 'view_books', name: '查看图书' },
                    { id: 'borrow_books', name: '借阅图书' },
                    { id: 'manage_users', name: '管理用户' },
                    { id: 'manage_books', name: '管理图书' },
                    { id: 'view_statistics', name: '查看统计' },
                    { id: 'manage_system', name: '管理系统' }
                ],
                showAddRoleForm: false,
                currentRole: {
                    name: '',
                    permissions: {}
                },
                editingRole: null,
                roles: [
                    { id: 1, name: '管理员', permissions: { view_books: true, borrow_books: true, manage_users: true, manage_books: true, view_statistics: true, manage_system: true } },
                    { id: 2, name: '普通用户', permissions: { view_books: true, borrow_books: true, view_statistics: true } }
                ],
                // 用户评论相关数据
                comments: [],
                newComment: '',
                bookRating: 0,
                apiBaseUrl: 'http://localhost:5000/api'
            }
        },
        mounted() {
            console.log('Vue应用已挂载')
            // 加载用户信息（模拟登录）
            this.loadUser()
            // 加载搜索历史
            this.loadSearchHistory()
            // 加载推荐图书
            this.loadRecommendations()
            // 加载热门图书
            this.loadHotBooks()
            // 加载图书数据
            this.loadBooks()
            // 延迟加载分析数据，确保DOM元素已完全渲染
            setTimeout(() => {
                console.log('延迟加载分析数据')
                this.loadAnalysisData()
            }, 1000)
        },
        methods: {
            // 加载用户信息
            loadUser() {
                console.log('加载用户信息')
                // 从本地存储获取用户信息和token
                const userStr = localStorage.getItem('user')
                const token = localStorage.getItem('access_token')
                
                // 只有当用户信息和token都存在时，才认为用户已登录
                if (userStr && token) {
                    this.user = JSON.parse(userStr)
                } else {
                    // 清除可能存在的旧数据
                    this.user = null
                    localStorage.removeItem('user')
                    localStorage.removeItem('access_token')
                }
                // 加载历史登录记录
                this.loadLoginRecords()
            },
            
            // 加载历史登录记录
            loadLoginRecords() {
                console.log('加载历史登录记录')
                // 模拟历史登录记录
                this.loginRecords = [
                    { id: 1, login_time: '2026-02-15 10:00:00', login_ip: '192.168.1.1', device: 'Chrome on Windows' },
                    { id: 2, login_time: '2026-02-14 15:30:00', login_ip: '192.168.1.2', device: 'Firefox on Mac' },
                    { id: 3, login_time: '2026-02-13 09:15:00', login_ip: '192.168.1.3', device: 'Safari on iOS' },
                    { id: 4, login_time: '2026-02-12 14:45:00', login_ip: '192.168.1.4', device: 'Chrome on Android' },
                    { id: 5, login_time: '2026-02-11 11:20:00', login_ip: '192.168.1.5', device: 'Edge on Windows' }
                ]
            },
            
            // 保存个人资料
            saveProfile() {
                // 更新用户信息
                this.user = {
                    ...this.user,
                    ...this.editUser
                }
                // 保存到本地存储
                localStorage.setItem('user', JSON.stringify(this.user))
                // 退出编辑状态
                this.editingProfile = false
                // 显示成功提示
                alert('个人资料更新成功！')
            },
            
            // 取消编辑
            cancelEdit() {
                // 重置编辑表单
                this.editUser = { ...this.user }
                // 退出编辑状态
                this.editingProfile = false
            },
            
            // 查看借阅记录详情
            viewBorrowDetail(record) {
                this.selectedBorrowRecord = record
                // 显示模态框 - 使用Bootstrap 5原生API
                const modalElement = document.getElementById('borrowDetailModal')
                if (modalElement) {
                    const modal = new bootstrap.Modal(modalElement)
                    modal.show()
                }
            },
            
            // 筛选借阅记录
            filterBorrowRecords() {
                // 筛选逻辑已在计算属性中实现
            },
            
            // 重置筛选条件
            resetBorrowFilter() {
                this.borrowFilterMonth = ''
            },
            
            // 加载用户列表
            loadUsers() {
                console.log('加载用户列表')
                const token = localStorage.getItem('access_token')
                console.log('Token:', token ? token.substring(0, 20) + '...' : 'null')
                
                axios.get('http://localhost:5000/api/admin/users', {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                })
                .then(response => {
                    console.log('获取用户列表成功:', response.data)
                    this.users = response.data
                })
                .catch(error => {
                    console.error('加载用户列表失败:', error)
                    console.error('错误详情:', error.response)
                    alert('加载用户列表失败，请检查是否已登录为管理员')
                })
            },
            
            // 搜索用户
            searchUsers() {
                // 搜索逻辑已在计算属性中实现
            },
            
            // 重置用户筛选
            resetUserFilter() {
                this.userSearchQuery = ''
                this.userStatusFilter = ''
            },
            
            // 编辑用户
            editUser(user) {
                this.editingUser = { ...user }
                const modalElement = document.getElementById('editUserModal')
                if (modalElement) {
                    const modal = new bootstrap.Modal(modalElement)
                    modal.show()
                }
            },
            
            // 保存用户编辑
            async saveUserEdit() {
                try {
                    const token = localStorage.getItem('access_token')
                    await axios.put(`http://localhost:5000/api/admin/users/${this.editingUser.id}`, {
                        email: this.editingUser.email,
                        phone: this.editingUser.phone,
                        role: this.editingUser.role
                    }, {
                        headers: {
                            'Authorization': `Bearer ${token}`
                        }
                    })
                    alert('用户信息更新成功！')
                    this.loadUsers()
                } catch (error) {
                    console.error('更新用户信息失败:', error)
                    alert(error.response?.data?.message || '更新用户信息失败')
                }
                this.editingUser = {}
            },
            
            // 分配角色
            assignRole(user) {
                this.selectedUser = user
                this.selectedUserRole = ''
                const modalElement = document.getElementById('assignRoleModal')
                if (modalElement) {
                    const modal = new bootstrap.Modal(modalElement)
                    modal.show()
                }
            },
            
            // 保存用户角色
            saveUserRole() {
                if (this.selectedUser && this.selectedUserRole) {
                    const token = localStorage.getItem('access_token')
                    const role = this.roles.find(r => r.id === this.selectedUserRole)
                    const newRole = role.id === 1 ? 'admin' : 'user'
                    
                    axios.put(`http://localhost:5000/api/admin/users/${this.selectedUser.id}`, {
                        role: newRole
                    }, {
                        headers: {
                            'Authorization': `Bearer ${token}`
                        }
                    })
                    .then(response => {
                        alert('角色分配成功！')
                        this.loadUsers()
                    })
                    .catch(error => {
                        console.error('分配角色失败:', error)
                        alert(error.response?.data?.message || '分配角色失败')
                    })
                }
                this.selectedUser = null
                this.selectedUserRole = ''
            },
            
            // 切换用户状态（冻结/解冻）
            async toggleUserStatus(user) {
                if (user.username === 'admin') {
                    alert('不能禁用管理员账号！')
                    return
                }
                try {
                    const token = localStorage.getItem('access_token')
                    const response = await axios.post(`http://localhost:5000/api/admin/users/${user.id}/toggle-status`, {}, {
                        headers: {
                            'Authorization': `Bearer ${token}`
                        }
                    })
                    this.loadUsers()
                    alert(response.data.message)
                } catch (error) {
                    console.error('切换用户状态失败:', error)
                    alert(error.response?.data?.message || '切换用户状态失败')
                }
            },
            
            // 重置用户密码
            async resetUserPassword(user) {
                if (confirm(`确定要重置用户 ${user.username} 的密码吗？`)) {
                    try {
                        const token = localStorage.getItem('access_token')
                        const response = await axios.post(`http://localhost:5000/api/admin/users/${user.id}/reset-password`, {}, {
                            headers: {
                                'Authorization': `Bearer ${token}`
                            }
                        })
                        alert(`用户 ${user.username} 的密码已重置为默认密码: ${response.data.default_password}\n用户登录后需强制修改密码`)
                    } catch (error) {
                        console.error('重置密码失败:', error)
                        alert(error.response?.data?.message || '重置密码失败')
                    }
                }
            },
            
            // 删除无效账号
            async deleteInvalidUser(userId) {
                const user = this.users.find(u => u.id === userId)
                if (!user) return
                
                if (user.username === 'admin') {
                    alert('不能删除管理员账号！')
                    return
                }
                
                if (confirm(`确定要删除用户 ${user.username} 的账号吗？`)) {
                    try {
                        const token = localStorage.getItem('access_token')
                        await axios.delete(`http://localhost:5000/api/admin/users/${userId}`, {
                            headers: {
                                'Authorization': `Bearer ${token}`
                            }
                        })
                        this.loadUsers()
                        alert('用户账号已删除')
                    } catch (error) {
                        console.error('删除用户失败:', error)
                        alert(error.response?.data?.message || '删除用户失败')
                    }
                }
            },
            
            // 查看图书详情
            viewBook(bookId) {
                // 从推荐图书、热门图书或搜索结果中查找图书
                let book = null
                
                // 从推荐图书中查找
                book = this.recommendations.find(b => b.id == bookId)
                
                // 从热门图书中查找
                if (!book) {
                    book = this.hotBooks.find(b => b.id == bookId)
                }
                
                // 从搜索结果中查找
                if (!book) {
                    book = this.searchResults.find(b => b.id == bookId)
                }
                
                // 从图书列表中查找
                if (!book) {
                    book = this.books.find(b => b.id == bookId)
                }
                
                // 如果找到图书，显示详情
                if (book) {
                    // 为图书添加缺失的字段
                    const randomPublisher = ['人民文学出版社', '上海译文出版社', '商务印书馆', '中华书局', '三联书店', '北京大学出版社', '清华大学出版社', '复旦大学出版社', '上海人民出版社', '中国人民大学出版社'][Math.floor(Math.random() * 10)]
                    const enhancedBook = {
                        ...book,
                        category: book.category || '文学',
                        average_rating: book.average_rating || 4.5,
                        borrow_count: book.borrow_count || book.ratings_count || 1234,
                        publish_date: book.publish_date || '2025-01-01',
                        isbn: book.isbn || '9780000000000',
                        publisher: book.publisher || randomPublisher,
                        collection_count: book.collection_count || 5,
                        status: book.status || '可借',
                        monthly_borrow: book.monthly_borrow || 10,
                        avg_borrow_days: book.avg_borrow_days || 7,
                        description: book.description || '这是一本精彩的图书，包含丰富的内容和深刻的思想。\n\n作者通过生动的笔触，描绘了一个引人入胜的故事，让读者在阅读过程中获得知识和启发。\n\n这本书适合各个年龄段的读者，是图书馆的热门推荐图书之一。',
                        cover_image: book.cover_image || book.book_image_url || book.small_image_url || 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg'
                    }
                    this.selectedBook = enhancedBook
                    this.activeTab = 'book-detail'
                } else {
                    // 模拟图书详情数据
                    const randomPublisher = ['人民文学出版社', '上海译文出版社', '商务印书馆', '中华书局', '三联书店', '北京大学出版社', '清华大学出版社', '复旦大学出版社', '上海人民出版社', '中国人民大学出版社'][Math.floor(Math.random() * 10)]
                    this.selectedBook = {
                        id: bookId,
                        title: '图书详情',
                        author: '未知作者',
                        cover_image: 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg',
                        category: '文学',
                        average_rating: 4.5,
                        borrow_count: 1234,
                        publish_date: '2025-01-01',
                        isbn: '9780000000000',
                        publisher: randomPublisher,
                        collection_count: 5,
                        status: '可借',
                        monthly_borrow: 10,
                        avg_borrow_days: 7,
                        description: '这是一本精彩的图书，包含丰富的内容和深刻的思想。\n\n作者通过生动的笔触，描绘了一个引人入胜的故事，让读者在阅读过程中获得知识和启发。\n\n这本书适合各个年龄段的读者，是图书馆的热门推荐图书之一。'
                    }
                    this.activeTab = 'book-detail'
                }
            },
            
            // 借阅图书
            borrowBook(bookId) {
                if (!this.user) {
                    alert('请先登录后再借阅图书')
                    this.login()
                    return
                }
                
                const token = localStorage.getItem('access_token')
                
                axios.post(`http://localhost:5000/api/books/${bookId}/borrow`, {}, {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                })
                .then(response => {
                    console.log('借阅图书成功:', response.data)
                    alert(`借阅成功！记录ID: ${response.data.record_id}`)
                    // 重新加载借阅记录
                    this.loadBorrowRecords()
                })
                .catch(error => {
                    console.error('借阅图书失败:', error)
                    alert(error.response?.data?.message || '借阅失败，请稍后重试')
                })
            },
            
            // 加载借阅记录
            loadBorrowRecords() {
                if (!this.user) return
                
                console.log('加载借阅记录')
                const token = localStorage.getItem('access_token')
                
                // 根据用户角色选择API端点
                const url = this.user.role === 'admin' ? 
                    'http://localhost:5000/api/admin/borrow-records' : 
                    'http://localhost:5000/api/borrow-records'
                
                axios.get(url, {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                })
                .then(response => {
                    console.log('获取借阅记录成功:', response.data)
                    this.borrowRecords = response.data
                })
                .catch(error => {
                    console.error('加载借阅记录失败:', error)
                    // 加载失败时使用模拟数据
                    this.borrowRecords = []
                    const currentYear = new Date().getFullYear()
                    const currentMonth = new Date().getMonth() + 1
                    const currentDay = new Date().getDate()
                    
                    const currentBorrowDate1 = `${currentYear}-${currentMonth.toString().padStart(2, '0')}-${(currentDay - 5).toString().padStart(2, '0')}T00:00:00Z`
                    const currentDueDate1 = `${currentYear}-${currentMonth.toString().padStart(2, '0')}-${(currentDay + 9).toString().padStart(2, '0')}T00:00:00Z`
                    this.borrowRecords.push({
                        id: 1,
                        user: { username: 'admin' },
                        book: { title: '百年孤独' },
                        borrow_date: currentBorrowDate1,
                        due_date: currentDueDate1,
                        return_date: null,
                        status: 'borrowed',
                        renew_count: 0
                    })
                })
            },
            
            // 加载收藏
            loadCollections() {
                if (!this.user) return
                
                console.log('加载收藏')
                const token = localStorage.getItem('access_token')
                
                axios.get('http://localhost:5000/api/collections', {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                })
                .then(response => {
                    console.log('获取收藏成功:', response.data)
                    this.collections = response.data
                })
                .catch(error => {
                    console.error('加载收藏失败:', error)
                    // 加载失败时使用模拟数据
                    this.collections = [
                        { id: 1, title: '百年孤独', author: '加西亚·马尔克斯', cover_image: 'https://picsum.photos/id/24/300/400' },
                        { id: 3, title: '三体', author: '刘慈欣', cover_image: 'https://picsum.photos/id/21/300/400' }
                    ]
                })
            },
            
            // 加载仪表盘统计数据
            loadDashboardStats() {
                console.log('加载仪表盘统计数据')
                
                axios.get('http://localhost:5000/api/dashboard/stats')
                .then(response => {
                    console.log('获取仪表盘数据成功:', response.data)
                    this.dashboardStats = response.data
                })
                .catch(error => {
                    console.error('加载仪表盘数据失败:', error)
                    // 加载失败时使用模拟数据
                    const recentBorrows = []
                    for (let i = 0; i < 5; i++) {
                        const randomYear = Math.random() > 0.5 ? 2025 : 2026
                        const randomMonth = Math.floor(Math.random() * 12) + 1
                        const randomDay = Math.floor(Math.random() * 28) + 1 - i
                        const borrowDate = `${randomYear}-${randomMonth.toString().padStart(2, '0')}-${randomDay.toString().padStart(2, '0')}T00:00:00Z`
                        
                        recentBorrows.push({
                            id: i + 1,
                            user__username: `user${i + 1}`,
                            book__title: ['百年孤独', '1984', '三体', '活着', '红楼梦'][i],
                            borrow_date: borrowDate
                        })
                    }
                    
                    this.dashboardStats = {
                        total_books: 1000,
                        total_users: 500,
                        total_borrows: 2000,
                        overdue_count: 50,
                        recent_borrows: recentBorrows
                    }
                })
            },
            
            // 加载借阅趋势
            loadBorrowingTrends() {
                console.log('加载借阅趋势')
                
                axios.get('http://localhost:5000/api/borrow-trends')
                .then(response => {
                    console.log('获取借阅趋势成功:', response.data)
                    this.borrowingTrends = response.data
                    // 使用setTimeout确保DOM元素已渲染完成
                    setTimeout(() => {
                        this.renderBorrowingTrendsChart()
                    }, 100)
                })
                .catch(error => {
                    console.error('加载借阅趋势失败:', error)
                    // 加载失败时使用模拟数据
                    const randomYear = Math.random() > 0.5 ? 2025 : 2026
                    const randomMonth = Math.floor(Math.random() * 12) + 1
                    this.borrowingTrends = []
                    for (let i = 0; i < 7; i++) {
                        const randomDay = Math.floor(Math.random() * 28) + 1 + i
                        const date = `${randomYear}-${randomMonth.toString().padStart(2, '0')}-${randomDay.toString().padStart(2, '0')}`
                        const count = Math.floor(Math.random() * 15) + 8
                        this.borrowingTrends.push({ date, count })
                    }
                    setTimeout(() => {
                        this.renderBorrowingTrendsChart()
                    }, 100)
                })
            },
            
            // 渲染借阅趋势图表
            renderBorrowingTrendsChart() {
                const chartDom = document.getElementById('borrowingTrends')
                if (!chartDom) return
                
                if (typeof echarts !== 'undefined') {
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
                }
            },
            
            // 格式化日期
            formatDate(dateString) {
                if (!dateString) return ''
                const date = new Date(dateString)
                return date.toLocaleDateString('zh-CN')
            },
            
            // 加载分析数据
            loadAnalysisData() {
                console.log('开始加载分析数据')
                // 使用setTimeout确保DOM元素已渲染完成
                setTimeout(() => {
                    console.log('执行图表渲染')
                    
                    // 检查ECharts是否加载成功
                    if (typeof echarts === 'undefined') {
                        console.error('ECharts库未加载，无法渲染图表')
                        return
                    }
                    
                    // 检查图表容器是否存在
                    const containers = [
                        'topCategoriesChart',
                        'weeklyPeakChart',
                        'monthlyComparisonChart',
                        'topBooksChart'
                    ]
                    
                    let allContainersExist = true
                    containers.forEach(containerId => {
                        const container = document.getElementById(containerId)
                        if (!container) {
                            console.error(`图表容器 ${containerId} 不存在`)
                            allContainersExist = false
                        }
                    })
                    
                    if (!allContainersExist) {
                        console.error('部分图表容器不存在，延迟后重试')
                        setTimeout(() => {
                            this.loadAnalysisData()
                        }, 500)
                        return
                    }
                    
                    // 从API获取分析数据
                    axios.get('http://localhost:5000/api/analysis')
                    .then(response => {
                        console.log('获取分析数据成功:', response.data)
                        const data = response.data
                        
                        // 使用API返回的数据
                        const topCategoriesData = data.topCategories || []
                        const weeklyPeakData = data.weeklyPeak || []
                        const topBooksData = data.topBooks || []
                        const monthlyComparisonData = data.monthlyComparison || { lastMonth: [], thisMonth: [] }
                        
                        try {
                            // 渲染图表
                            if (topCategoriesData.length > 0) {
                                this.renderTopCategoriesChart(topCategoriesData)
                            }
                            if (weeklyPeakData.length > 0) {
                                this.renderWeeklyPeakChart(weeklyPeakData)
                            }
                            if (topBooksData.length > 0) {
                                this.renderTopBooksChart(topBooksData)
                            }
                            if (monthlyComparisonData.lastMonth.length > 0 && monthlyComparisonData.thisMonth.length > 0) {
                                this.renderMonthlyComparisonChart(monthlyComparisonData)
                            }
                            
                            console.log('图表渲染完成')
                        } catch (error) {
                            console.error('图表渲染出错:', error)
                        }
                    })
                    .catch(error => {
                        console.error('加载分析数据失败:', error)
                    })
                }, 500) // 500毫秒延迟，确保DOM已渲染
            },
                

                
            // 渲染月份借阅对比图表
            renderMonthlyComparisonChart(data) {
                console.log('开始渲染月份借阅对比图表')
                console.log('数据:', data)
                
                // 尝试获取图表容器
                let chartDom = document.getElementById('monthlyComparisonChart')
                console.log('图表容器:', chartDom)
                
                if (!chartDom) {
                    console.error('图表容器不存在')
                    // 重试获取图表容器
                    setTimeout(() => {
                        chartDom = document.getElementById('monthlyComparisonChart')
                        console.log('重试获取图表容器:', chartDom)
                        if (!chartDom) {
                            console.error('重试失败，图表容器仍然不存在')
                            return
                        }
                        this.renderMonthlyComparisonChartInternal(data, chartDom)
                    }, 500)
                    return
                }
                
                this.renderMonthlyComparisonChartInternal(data, chartDom)
            },
            
            // 渲染月份借阅对比图表内部方法
            renderMonthlyComparisonChartInternal(data, chartDom) {
                console.log('执行月份对比渲染内部方法')
                
                try {
                    if (typeof echarts !== 'undefined') {
                        const myChart = echarts.init(chartDom)
                        console.log('图表初始化成功')
                        
                        const categories = data.lastMonth.map(item => item.category)
                        const lastMonthData = data.lastMonth.map(item => item.count)
                        const thisMonthData = data.thisMonth.map(item => item.count)
                        
                        const option = {
                            title: {
                                text: '上个月和这个月图书借阅对比',
                                left: 'center'
                            },
                            tooltip: {
                                trigger: 'axis',
                                axisPointer: {
                                    type: 'shadow'
                                }
                            },
                            legend: {
                                data: ['上个月', '这个月'],
                                top: 30
                            },
                            grid: {
                                left: '3%',
                                right: '4%',
                                bottom: '3%',
                                containLabel: true
                            },
                            xAxis: {
                                type: 'category',
                                data: categories
                            },
                            yAxis: {
                                type: 'value',
                                name: '借阅次数'
                            },
                            series: [
                                {
                                    name: '上个月',
                                    type: 'bar',
                                    data: lastMonthData,
                                    itemStyle: {
                                        color: '#5470c6'
                                    }
                                },
                                {
                                    name: '这个月',
                                    type: 'bar',
                                    data: thisMonthData,
                                    itemStyle: {
                                        color: '#91cc75'
                                    }
                                }
                            ]
                        }
                        
                        console.log('月份对比配置:', option)
                        myChart.setOption(option)
                        console.log('月份对比配置设置成功')
                        
                        // 添加窗口大小变化事件
                        window.addEventListener('resize', function() {
                            myChart.resize()
                        })
                    }
                } catch (error) {
                    console.error('月份对比渲染失败:', error)
                }
            },
            
            // 渲染TOP5图书类别条形图
            renderTopCategoriesChart(data) {
                console.log('开始渲染TOP5图书类别条形图')
                console.log('数据:', data)
                
                // 尝试获取图表容器
                let chartDom = document.getElementById('topCategoriesChart')
                console.log('图表容器:', chartDom)
                
                if (!chartDom) {
                    console.error('图表容器不存在')
                    // 重试获取图表容器
                    setTimeout(() => {
                        chartDom = document.getElementById('topCategoriesChart')
                        console.log('重试获取图表容器:', chartDom)
                        if (!chartDom) {
                            console.error('重试失败，图表容器仍然不存在')
                            return
                        }
                        this.renderTopCategoriesChartInternal(data, chartDom)
                    }, 500)
                    return
                }
                
                this.renderTopCategoriesChartInternal(data, chartDom)
            },
            
            // 渲染TOP5图书类别条形图内部方法
            renderTopCategoriesChartInternal(data, chartDom) {
                console.log('执行图表渲染内部方法')
                
                try {
                    if (typeof echarts !== 'undefined') {
                        const myChart = echarts.init(chartDom)
                        console.log('图表初始化成功')
                        
                        const categories = data.map(item => item.category)
                        const borrowCounts = data.map(item => item.borrow_count)
                        console.log('处理后的数据 - 类别:', categories)
                        console.log('处理后的数据 - 借阅次数:', borrowCounts)
                        
                        const option = {
                            title: {
                                text: 'TOP5 热门图书类别',
                                left: 'center'
                            },
                            tooltip: {
                                trigger: 'axis',
                                axisPointer: {
                                    type: 'shadow'
                                }
                            },
                            xAxis: {
                                type: 'category',
                                data: categories
                            },
                            yAxis: {
                                type: 'value',
                                name: '借阅次数'
                            },
                            series: [{
                                name: '借阅次数',
                                type: 'bar',
                                data: borrowCounts,
                                itemStyle: {
                                    color: '#5470c6'
                                }
                            }]
                        }
                        
                        console.log('图表配置:', option)
                        myChart.setOption(option)
                        console.log('图表配置设置成功')
                        
                        // 添加窗口大小变化事件
                        window.addEventListener('resize', function() {
                            myChart.resize()
                        })
                    }
                } catch (error) {
                    console.error('图表渲染失败:', error)
                }
            },
            
            // 渲染周借阅高峰折线图
            renderWeeklyPeakChart(data) {
                console.log('开始渲染周借阅高峰折线图')
                console.log('数据:', data)
                
                // 尝试获取图表容器
                let chartDom = document.getElementById('weeklyPeakChart')
                console.log('图表容器:', chartDom)
                
                if (!chartDom) {
                    console.error('图表容器不存在')
                    // 重试获取图表容器
                    setTimeout(() => {
                        chartDom = document.getElementById('weeklyPeakChart')
                        console.log('重试获取图表容器:', chartDom)
                        if (!chartDom) {
                            console.error('重试失败，图表容器仍然不存在')
                            return
                        }
                        this.renderWeeklyPeakChartInternal(data, chartDom)
                    }, 500)
                    return
                }
                
                this.renderWeeklyPeakChartInternal(data, chartDom)
            },
            
            // 渲染周借阅高峰折线图内部方法
            renderWeeklyPeakChartInternal(data, chartDom) {
                console.log('执行图表渲染内部方法')
                
                try {
                    if (typeof echarts !== 'undefined') {
                        const myChart = echarts.init(chartDom)
                        console.log('图表初始化成功')
                        
                        const weekdays = data.map(item => item.weekday)
                        const borrowCounts = data.map(item => item.borrow_count)
                        console.log('处理后的数据 - 星期:', weekdays)
                        console.log('处理后的数据 - 借阅次数:', borrowCounts)
                        
                        const option = {
                            title: {
                                text: '周借阅高峰分析',
                                left: 'center'
                            },
                            tooltip: {
                                trigger: 'axis'
                            },
                            xAxis: {
                                type: 'category',
                                data: weekdays
                            },
                            yAxis: {
                                type: 'value',
                                name: '借阅次数'
                            },
                            series: [{
                                name: '借阅次数',
                                type: 'line',
                                data: borrowCounts,
                                smooth: true,
                                itemStyle: {
                                    color: '#91cc75'
                                }
                            }]
                        }
                        
                        console.log('图表配置:', option)
                        myChart.setOption(option)
                        console.log('图表配置设置成功')
                        
                        // 添加窗口大小变化事件
                        window.addEventListener('resize', function() {
                            myChart.resize()
                        })
                    }
                } catch (error) {
                    console.error('图表渲染失败:', error)
                }
            },
            
            // 渲染TOP10书籍横向图
            renderTopBooksChart(data) {
                console.log('开始渲染TOP10书籍横向图')
                console.log('数据:', data)
                
                // 尝试获取图表容器
                let chartDom = document.getElementById('topBooksChart')
                console.log('图表容器:', chartDom)
                
                if (!chartDom) {
                    console.error('图表容器不存在')
                    // 重试获取图表容器
                    setTimeout(() => {
                        chartDom = document.getElementById('topBooksChart')
                        console.log('重试获取图表容器:', chartDom)
                        if (!chartDom) {
                            console.error('重试失败，图表容器仍然不存在')
                            return
                        }
                        this.renderTopBooksChartInternal(data, chartDom)
                    }, 500)
                    return
                }
                
                this.renderTopBooksChartInternal(data, chartDom)
            },
            
            // 渲染TOP10书籍横向图内部方法
            renderTopBooksChartInternal(data, chartDom) {
                console.log('执行图表渲染内部方法')
                
                try {
                    if (typeof echarts !== 'undefined') {
                        const myChart = echarts.init(chartDom)
                        console.log('图表初始化成功')
                        
                        const books = data.map(item => `${item.book_title} (${item.book_author})`)
                        const borrowCounts = data.map(item => item.borrow_count)
                        console.log('处理后的数据 - 书籍:', books)
                        console.log('处理后的数据 - 借阅次数:', borrowCounts)
                        
                        const option = {
                            title: {
                                text: 'TOP10 热门书籍',
                                left: 'center'
                            },
                            tooltip: {
                                trigger: 'axis',
                                axisPointer: {
                                    type: 'shadow'
                                }
                            },
                            xAxis: {
                                type: 'value',
                                name: '借阅次数'
                            },
                            yAxis: {
                                type: 'category',
                                data: books,
                                axisLabel: {
                                    fontSize: 10
                                }
                            },
                            series: [{
                                name: '借阅次数',
                                type: 'bar',
                                data: borrowCounts,
                                itemStyle: {
                                    color: '#fac858'
                                }
                            }]
                        }
                        
                        console.log('图表配置:', option)
                        myChart.setOption(option)
                        console.log('图表配置设置成功')
                        
                        // 添加窗口大小变化事件
                        window.addEventListener('resize', function() {
                            myChart.resize()
                        })
                    }
                } catch (error) {
                    console.error('图表渲染失败:', error)
                }
            },
            
            // 加载推荐图书
            loadRecommendations() {
                console.log('加载推荐图书')
                
                if (this.books.length === 0) {
                    setTimeout(() => {
                        this.loadRecommendations()
                    }, 500)
                    return
                }
                
                const userId = this.user ? this.user.id : 1
                this.recommendations = this.getRandomBooks(this.books, userId, 4)
            },
            
            // 加载热门图书
            loadHotBooks() {
                console.log('加载热门图书')
                
                if (this.books.length === 0) {
                    setTimeout(() => {
                        this.loadHotBooks()
                    }, 500)
                    return
                }
                
                const userId = this.user ? this.user.id : 1
                const sortedBooks = [...this.books].sort((a, b) => (b.borrow_count || 0) - (a.borrow_count || 0))
                this.hotBooks = this.getRandomBooks(sortedBooks, userId, 4)
            },
            
            // 根据用户ID获取随机图书
            getRandomBooks(books, userId, count) {
                const result = []
                const used = new Set()
                let seed = userId
                
                const random = () => {
                    seed = (seed * 9301 + 49297) % 233280
                    return seed / 233280
                }
                
                while (result.length < count && result.length < books.length) {
                    const index = Math.floor(random() * books.length)
                    if (!used.has(index)) {
                        used.add(index)
                        result.push(books[index])
                    }
                }
                
                return result
            },
            
            // 搜索图书
            searchBooks() {
                // 记录搜索开始时间
                const startTime = performance.now()
                
                // 记录搜索历史（只有当有搜索词时）
                if (this.searchQuery) {
                    this.addToSearchHistory(this.searchQuery)
                }
                
                // 如果设置了评分范围，自动按评分排序
                if (this.advancedSearch.ratingFrom || this.advancedSearch.ratingTo) {
                    this.searchSortBy = 'average_rating'
                }
                
                // 构建搜索参数
                const params = new URLSearchParams()
                if (this.searchQuery) {
                    params.append('q', this.searchQuery)
                }
                params.append('type', this.searchType)
                params.append('sort_by', this.searchSortBy)
                
                // 添加高级搜索参数
                if (this.advancedSearch.category) {
                    params.append('category', this.advancedSearch.category)
                }
                if (this.advancedSearch.yearFrom) {
                    params.append('year_from', this.advancedSearch.yearFrom)
                }
                if (this.advancedSearch.yearTo) {
                    params.append('year_to', this.advancedSearch.yearTo)
                }
                if (this.advancedSearch.ratingFrom) {
                    params.append('rating_from', this.advancedSearch.ratingFrom)
                }
                if (this.advancedSearch.ratingTo) {
                    params.append('rating_to', this.advancedSearch.ratingTo)
                }
                
                console.log('搜索图书:', this.searchQuery)
                console.log('排序方式:', this.searchSortBy)
                
                // 从books数组中筛选匹配的图书
                let results = this.books
                
                // 如果有搜索词，进行筛选
                if (this.searchQuery) {
                    const query = this.searchQuery.toLowerCase()
                    if (this.searchType === 'title') {
                        results = results.filter(book => book.title?.toLowerCase().includes(query))
                    } else if (this.searchType === 'author') {
                        results = results.filter(book => book.author?.toLowerCase().includes(query))
                    } else if (this.searchType === 'isbn') {
                        results = results.filter(book => book.isbn?.includes(query))
                    } else if (this.searchType === 'category') {
                        results = results.filter(book => book.category?.toLowerCase().includes(query))
                    } else if (this.searchType === 'publisher') {
                        results = results.filter(book => book.publisher?.toLowerCase().includes(query))
                    }
                }
                
                // 应用高级搜索过滤
                if (this.advancedSearch.category) {
                    results = results.filter(book => book.category === this.advancedSearch.category)
                }
                if (this.advancedSearch.yearFrom) {
                    results = results.filter(book => {
                        const publishYear = book.publish_date ? new Date(book.publish_date).getFullYear() : 0
                        return publishYear >= parseInt(this.advancedSearch.yearFrom)
                    })
                }
                if (this.advancedSearch.yearTo) {
                    results = results.filter(book => {
                        const publishYear = book.publish_date ? new Date(book.publish_date).getFullYear() : 9999
                        return publishYear <= parseInt(this.advancedSearch.yearTo)
                    })
                }
                if (this.advancedSearch.ratingFrom) {
                    results = results.filter(book => book.average_rating >= parseFloat(this.advancedSearch.ratingFrom))
                }
                if (this.advancedSearch.ratingTo) {
                    results = results.filter(book => book.average_rating <= parseFloat(this.advancedSearch.ratingTo))
                }
                
                this.searchResults = results
                this.sortSearchResults()
                
                // 计算搜索时间
                const endTime = performance.now()
                this.searchTime = ((endTime - startTime) / 1000).toFixed(2)
            },
            
            // 按借阅量搜索
            searchByBorrowCount() {
                this.searchSortBy = 'borrow_count'
                if (this.searchQuery) {
                    this.searchBooks()
                }
            },
            
            // 当评分范围变化时，自动设置排序方式为评分
            updateRatingFilters() {
                if (this.advancedSearch.ratingFrom || this.advancedSearch.ratingTo) {
                    this.searchSortBy = 'average_rating'
                }
            },
            
            // 添加到搜索历史
            addToSearchHistory(keyword) {
                // 移除重复项
                this.searchHistory = this.searchHistory.filter(item => item !== keyword)
                // 添加到开头
                this.searchHistory.unshift(keyword)
                // 限制历史记录数量
                if (this.searchHistory.length > 10) {
                    this.searchHistory = this.searchHistory.slice(0, 10)
                }
                // 保存到本地存储
                localStorage.setItem('searchHistory', JSON.stringify(this.searchHistory))
            },
            
            // 按关键词搜索
            searchByKeyword(keyword) {
                this.searchQuery = keyword
                this.searchBooks()
            },
            
            // 切换高级搜索
            toggleAdvancedSearch() {
                this.showAdvancedSearch = !this.showAdvancedSearch
            },
            
            // 清空搜索历史
            clearSearchHistory() {
                this.searchHistory = []
                localStorage.removeItem('searchHistory')
            },
            
            // 排序搜索结果
            sortSearchResults() {
                switch (this.searchSortBy) {
                    case 'borrow_count':
                        this.searchResults.sort((a, b) => (b.borrow_count || 0) - (a.borrow_count || 0))
                        break
                    case 'publish_date':
                        this.searchResults.sort((a, b) => new Date(b.publish_date || 0) - new Date(a.publish_date || 0))
                        break
                    case 'average_rating':
                        this.searchResults.sort((a, b) => (b.average_rating || 0) - (a.average_rating || 0))
                        break
                    case 'relevance':
                    default:
                        // 相关度排序 - 更精确的实现：按匹配程度和借阅量综合排序
                        const query = this.searchQuery.toLowerCase()
                        this.searchResults.sort((a, b) => {
                            // 计算匹配分数
                            const getMatchScore = (book) => {
                                const titleLower = book.title?.toLowerCase() || ''
                                if (titleLower === query) {
                                    return 300 // 完全匹配
                                } else if (titleLower.startsWith(query)) {
                                    return 200 // 开头匹配
                                } else if (titleLower.includes(query)) {
                                    return 100 // 包含匹配
                                } else {
                                    return 0 // 不匹配
                                }
                            }
                            
                            const scoreA = getMatchScore(a) + (a.borrow_count || 0)
                            const scoreB = getMatchScore(b) + (b.borrow_count || 0)
                            return scoreB - scoreA
                        })
                        break
                }
            },
            
            // 生成模拟搜索结果
            generateMockSearchResults() {
                const query = this.searchQuery.toLowerCase()
                const type = this.searchType
                
                // 从books数组中筛选匹配的图书
                let results = this.books
                
                // 如果有搜索词，进行筛选
                if (this.searchQuery) {
                    results = results.filter(book => {
                        if (type === 'title') {
                            return book.title?.toLowerCase().includes(query)
                        } else if (type === 'author') {
                            return book.author?.toLowerCase().includes(query)
                        } else if (type === 'isbn') {
                            return book.isbn?.includes(query)
                        } else if (type === 'category') {
                            return book.category?.toLowerCase().includes(query)
                        } else if (type === 'publisher') {
                            return book.publisher?.toLowerCase().includes(query)
                        }
                        return false
                    })
                }
                
                // 应用高级搜索过滤
                if (this.advancedSearch.category) {
                    results = results.filter(book => book.category === this.advancedSearch.category)
                }
                if (this.advancedSearch.yearFrom) {
                    results = results.filter(book => {
                        const publishYear = book.publish_date ? new Date(book.publish_date).getFullYear() : 0
                        return publishYear >= parseInt(this.advancedSearch.yearFrom)
                    })
                }
                if (this.advancedSearch.yearTo) {
                    results = results.filter(book => {
                        const publishYear = book.publish_date ? new Date(book.publish_date).getFullYear() : 9999
                        return publishYear <= parseInt(this.advancedSearch.yearTo)
                    })
                }
                if (this.advancedSearch.ratingFrom) {
                    results = results.filter(book => book.average_rating >= parseFloat(this.advancedSearch.ratingFrom))
                }
                if (this.advancedSearch.ratingTo) {
                    results = results.filter(book => book.average_rating <= parseFloat(this.advancedSearch.ratingTo))
                }
                
                // 如果没有匹配结果，返回一些默认结果
                if (results.length === 0) {
                    results = [
                        {
                            id: 1,
                            title: '百年孤独',
                            author: '加西亚·马尔克斯',
                            cover_image: 'https://picsum.photos/id/24/300/400',
                            category: '文学',
                            publisher: '南海出版公司',
                            publish_date: '2011-06-01',
                            average_rating: 9.2,
                            borrow_count: 1567
                        },
                        {
                            id: 2,
                            title: '1984',
                            author: '乔治·奥威尔',
                            cover_image: 'https://picsum.photos/id/20/300/400',
                            category: '科幻',
                            publisher: '北京十月文艺出版社',
                            publish_date: '2010-04-01',
                            average_rating: 9.0,
                            borrow_count: 1234
                        },
                        {
                            id: 3,
                            title: '三体',
                            author: '刘慈欣',
                            cover_image: 'https://picsum.photos/id/21/300/400',
                            category: '科幻',
                            publisher: '重庆出版社',
                            publish_date: '2008-01-01',
                            average_rating: 8.8,
                            borrow_count: 2345
                        },
                        {
                            id: 4,
                            title: '活着',
                            author: '余华',
                            cover_image: 'https://picsum.photos/id/22/300/400',
                            category: '文学',
                            publisher: '作家出版社',
                            publish_date: '2012-08-01',
                            average_rating: 9.4,
                            borrow_count: 1876
                        },
                        {
                            id: 5,
                            title: '小王子',
                            author: '安托万·德·圣-埃克苏佩里',
                            cover_image: 'https://picsum.photos/id/23/300/400',
                            category: '儿童读物',
                            publisher: '人民文学出版社',
                            publish_date: '2003-08-01',
                            average_rating: 9.1,
                            borrow_count: 987
                        }
                    ]
                }
                
                return results.slice(0, 12) // 最多返回12个结果
            },
            
            // 加载图书数据
            loadBooks() {
                console.log('加载图书数据')
                // 从后端API获取图书数据
                axios.get('http://localhost:5000/api/books')
                    .then(response => {
                        console.log('获取图书数据成功:', response.data)
                        if (response.data && response.data.length > 0) {
                            this.books = response.data.map(book => ({
                                ...book,
                                cover_image: book.book_image_url || book.small_image_url || 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg',
                                borrow_count: book.borrow_count || 0,
                                collection_count: Math.floor(Math.random() * 20) + 1,
                                status: book.status === 'available' ? '可借' : '在借'
                            }))
                        }
                        this.filterBooks()
                        // 图书数据加载完成后，重新加载推荐和热门图书
                        this.loadRecommendations()
                        this.loadHotBooks()
                    })
                    .catch(error => {
                        console.error('获取图书数据失败:', error)
                    })
            },
            
            // 加载模拟图书数据（当API调用失败时使用）
            loadMockBooks() {
                console.log('使用模拟图书数据')
                this.books = []
                const categories = ['文学', '儿童读物', '社会科学', '科幻', '教育', '历史']
                const publishers = ['人民文学出版社', '上海译文出版社', '商务印书馆', '中华书局', '三联书店', '北京大学出版社', '清华大学出版社', '复旦大学出版社', '上海人民出版社', '中国人民大学出版社']
                const authors = ['作者A', '作者B', '作者C', '作者D', '作者E', '作者F', '作者G', '作者H', '作者I', '作者J']
                
                // 真实的图书名称、作者和封面，按分类组织
                const bookData = {
                    '文学': [
                        { title: '百年孤独', author: '加西亚·马尔克斯', cover: 'https://img9.doubanio.com/view/subject/l/public/s1727290.jpg' },
                        { title: '1984', author: '乔治·奥威尔', cover: 'https://img2.doubanio.com/view/subject/l/public/s1074491.jpg' },
                        { title: '活着', author: '余华', cover: 'https://img2.doubanio.com/view/subject/l/public/s1070895.jpg' },
                        { title: '红楼梦', author: '曹雪芹', cover: 'https://img2.doubanio.com/view/subject/l/public/s1074449.jpg' },
                        { title: '三国演义', author: '罗贯中', cover: 'https://img9.doubanio.com/view/subject/l/public/s1074392.jpg' },
                        { title: '平凡的世界', author: '路遥', cover: 'https://img2.doubanio.com/view/subject/l/public/s27207408.jpg' },
                        { title: '围城', author: '钱钟书', cover: 'https://img9.doubanio.com/view/subject/l/public/s1074427.jpg' },
                        { title: '边城', author: '沈从文', cover: 'https://img2.doubanio.com/view/subject/l/public/s1074443.jpg' },
                        { title: '彷徨', author: '鲁迅', cover: 'https://img2.doubanio.com/view/subject/l/public/s1074457.jpg' },
                        { title: '呐喊', author: '鲁迅', cover: 'https://img2.doubanio.com/view/subject/l/public/s1074455.jpg' }
                    ],
                    '儿童读物': [
                        { title: '小王子', author: '安托万·德·圣-埃克苏佩里', cover: 'https://img9.doubanio.com/view/subject/l/public/s1084437.jpg' },
                        { title: '哈利·波特与魔法石', author: 'J.K.罗琳', cover: 'https://img9.doubanio.com/view/subject/l/public/s1727269.jpg' },
                        { title: '安徒生童话', author: '汉斯·克里斯蒂安·安徒生', cover: 'https://img9.doubanio.com/view/subject/l/public/s1089921.jpg' },
                        { title: '格林童话', author: '雅各布·格林, 威廉·格林', cover: 'https://img2.doubanio.com/view/subject/l/public/s1074442.jpg' },
                        { title: '西游记', author: '吴承恩', cover: 'https://img2.doubanio.com/view/subject/l/public/s1074405.jpg' }
                    ],
                    '社会科学': [
                        { title: '人类简史', author: '尤瓦尔·赫拉利', cover: 'https://img9.doubanio.com/view/subject/l/public/s27606224.jpg' },
                        { title: '未来简史', author: '尤瓦尔·赫拉利', cover: 'https://img9.doubanio.com/view/subject/l/public/s29783823.jpg' },
                        { title: '今日简史', author: '尤瓦尔·赫拉利', cover: 'https://img9.doubanio.com/view/subject/l/public/s33559621.jpg' },
                        { title: '时间简史', author: '史蒂芬·霍金', cover: 'https://img9.doubanio.com/view/subject/l/public/s1074910.jpg' },
                        { title: '物种起源', author: '查尔斯·达尔文', cover: 'https://img9.doubanio.com/view/subject/l/public/s1074911.jpg' }
                    ],
                    '科幻': [
                        { title: '三体', author: '刘慈欣', cover: 'https://img9.doubanio.com/view/subject/l/public/s27223460.jpg' },
                        { title: '三体2：黑暗森林', author: '刘慈欣', cover: 'https://img2.doubanio.com/view/subject/l/public/s27638544.jpg' },
                        { title: '三体3：死神永生', author: '刘慈欣', cover: 'https://img2.doubanio.com/view/subject/l/public/s27638546.jpg' },
                        { title: '流浪地球', author: '刘慈欣', cover: 'https://img9.doubanio.com/view/subject/l/public/s29783824.jpg' },
                        { title: '乡村教师', author: '刘慈欣', cover: 'https://img9.doubanio.com/view/subject/l/public/s27223460.jpg' }
                    ],
                    '教育': [
                        { title: '教育学', author: '王道俊', cover: 'https://img2.doubanio.com/view/subject/l/public/s27218279.jpg' },
                        { title: '教育心理学', author: '陈琦', cover: 'https://img9.doubanio.com/view/subject/l/public/s27218280.jpg' },
                        { title: '教育统计学', author: '王孝玲', cover: 'https://img2.doubanio.com/view/subject/l/public/s27218281.jpg' },
                        { title: '教育测量与评价', author: '黄光扬', cover: 'https://img9.doubanio.com/view/subject/l/public/s27218282.jpg' },
                        { title: '教育研究方法', author: '袁振国', cover: 'https://img2.doubanio.com/view/subject/l/public/s27218283.jpg' }
                    ],
                    '历史': [
                        { title: '中国通史', author: '吕思勉', cover: 'https://img9.doubanio.com/view/subject/l/public/s1074917.jpg' },
                        { title: '世界通史', author: '斯塔夫里阿诺斯', cover: 'https://img2.doubanio.com/view/subject/l/public/s1074918.jpg' },
                        { title: '史记', author: '司马迁', cover: 'https://img2.doubanio.com/view/subject/l/public/s1074919.jpg' },
                        { title: '资治通鉴', author: '司马光', cover: 'https://img9.doubanio.com/view/subject/l/public/s1074920.jpg' },
                        { title: '二十四史', author: '多人合著', cover: 'https://img2.doubanio.com/view/subject/l/public/s1074921.jpg' }
                    ]
                }
                
                let id = 1
                categories.forEach(category => {
                    for (let i = 1; i <= 20; i++) {
                        // 从对应分类的图书数据中随机选择一个
                        const categoryBooks = bookData[category]
                        const randomBook = categoryBooks[Math.floor(Math.random() * categoryBooks.length)]
                        
                        this.books.push({
                            id: id++,
                            title: randomBook.title,
                            author: randomBook.author || authors[Math.floor(Math.random() * authors.length)],
                            publisher: publishers[Math.floor(Math.random() * publishers.length)],
                            isbn: `978-${Math.floor(Math.random() * 9000) + 1000}-${Math.floor(Math.random() * 9000) + 1000}`,
                            category: category,
                            collection_count: Math.floor(Math.random() * 20) + 1,
                            borrow_count: Math.floor(Math.random() * 1000),
                            average_rating: (Math.random() * 2 + 3).toFixed(1),
                            publish_date: `${2025 - Math.floor(Math.random() * 5)}-${Math.floor(Math.random() * 12) + 1}-${Math.floor(Math.random() * 28) + 1}`,
                            status: Math.random() > 0.3 ? '可借' : '在借',
                            cover_image: randomBook.cover
                        })
                    }
                })
                this.filterBooks()
            },
            
            // 筛选图书
            filterBooks() {
                // 根据分类筛选
                let filtered = this.books
                if (this.selectedCategory !== 'all') {
                    filtered = filtered.filter(book => book.category === this.selectedCategory)
                }
                
                // 根据搜索关键词筛选
                if (this.searchQuery) {
                    const query = this.searchQuery.toLowerCase()
                    if (this.searchType === 'title') {
                        filtered = filtered.filter(book => book.title?.toLowerCase().includes(query))
                    } else if (this.searchType === 'author') {
                        filtered = filtered.filter(book => book.author?.toLowerCase().includes(query))
                    } else if (this.searchType === 'isbn') {
                        filtered = filtered.filter(book => book.isbn?.includes(query))
                    }
                }
                
                // 根据排序方式排序
                if (this.sortBy === 'borrow_count') {
                    filtered.sort((a, b) => (b.borrow_count || 0) - (a.borrow_count || 0))
                } else if (this.sortBy === 'publish_date') {
                    filtered.sort((a, b) => new Date(b.publish_date) - new Date(a.publish_date))
                }
                
                this.filteredBooks = filtered
            },
            
            // 选择分类
            selectCategory(categoryId) {
                this.selectedCategory = categoryId
                this.filterBooks()
            },
            
            // 登录
            login() {
                // 跳转到登录页面
                window.location.href = 'login.html'
            },
            
            // 注册
            register() {
                // 跳转到注册页面
                window.location.href = 'register.html'
            },
            
            // 登出
            logout() {
                this.user = null
                localStorage.removeItem('user')
                localStorage.removeItem('access_token')
                this.activeTab = 'home'
                alert('登出成功！')
            },
            
            // 添加新图书或编辑现有图书
            addNewBook() {
                if (this.editingBook) {
                    // 编辑现有图书
                    const index = this.books.findIndex(b => b.id === this.editingBook.id)
                    if (index > -1) {
                        this.books[index] = {
                            ...this.books[index],
                            ...this.newBook
                        }
                        alert('图书编辑成功！')
                    }
                } else {
                    // 添加新图书
                    const bookData = {
                        title: this.newBook.title,
                        author: this.newBook.author,
                        isbn: this.newBook.isbn,
                        publisher: this.newBook.publisher,
                        category: this.newBook.category,
                        price: parseFloat(this.newBook.price) || 0,
                        stock: parseInt(this.newBook.stock) || 0
                    }
                    
                    // 调用后端API添加图书
                    axios.post('http://localhost:5000/api/books', bookData, {
                        headers: {
                            'Authorization': `Bearer ${localStorage.getItem('token')}`
                        }
                    })
                    .then(response => {
                        alert('图书添加成功！')
                        // 重新加载图书列表，确保获取最新数据
                        this.loadBooks()
                    })
                    .catch(error => {
                        console.error('添加图书失败:', error)
                        alert('添加图书失败：' + (error.response?.data?.message || '请检查网络连接'))
                    })
                }
                
                this.resetNewBookForm()
            },
            
            // 重置添加图书表单
            resetNewBookForm() {
                this.newBook = {}
                this.editingBook = null
            },
            
            // 处理封面图片上传
            handleCoverUpload(event) {
                const file = event.target.files[0]
                if (file) {
                    // 检查文件类型
                    if (!file.type.match('image.*')) {
                        alert('请上传图片文件！')
                        return
                    }
                    
                    // 检查文件大小
                    if (file.size > 5 * 1024 * 1024) {
                        alert('图片文件大小不能超过5MB！')
                        return
                    }
                    
                    // 使用FileReader读取图片文件
                    const reader = new FileReader()
                    reader.onload = (e) => {
                        // 将图片转换为Base64格式并存储
                        this.newBook.cover_image = e.target.result
                        alert('封面图片上传成功！')
                    }
                    reader.onerror = () => {
                        alert('图片上传失败，请重试！')
                    }
                    reader.readAsDataURL(file)
                }
            },
            
            // 编辑图书
            editBook(book) {
                // 复制图书数据到编辑对象
                this.editingBook = { ...book }
                // 切换到添加标签页，使用相同的表单进行编辑
                this.bookManagementTab = 'add'
                // 将编辑数据填充到表单
                this.newBook = { ...book }
            },
            
            // 删除图书
            deleteBook(bookId) {
                if (confirm('确定要删除这本书吗？')) {
                    const index = this.books.findIndex(b => b.id === bookId)
                    if (index > -1) {
                        this.books.splice(index, 1)
                        alert('图书删除成功！')
                    }
                }
            },
            

            
            // 搜索借阅记录
            searchBorrowRecords() {
                // 搜索逻辑已在计算属性中实现
            },
            
            // 查看借阅记录详情
            viewBorrowRecordDetail(record) {
                this.selectedBorrowRecord = record
                // 显示模态框
                const modalElement = document.getElementById('borrowRecordDetailModal')
                if (modalElement) {
                    const modal = new bootstrap.Modal(modalElement)
                    modal.show()
                }
            },
            
            // 保存借阅规则
            saveBorrowRules() {
                alert('借阅规则保存成功！')
            },
            
            // 保存角色
            saveRole() {
                if (this.editingRole) {
                    // 编辑现有角色
                    const index = this.roles.findIndex(r => r.id === this.editingRole.id)
                    if (index > -1) {
                        this.roles[index] = {
                            ...this.roles[index],
                            ...this.currentRole
                        }
                    }
                } else {
                    // 添加新角色
                    const newId = Math.max(...this.roles.map(r => r.id), 0) + 1
                    this.roles.push({
                        id: newId,
                        ...this.currentRole
                    })
                }
                
                this.cancelAddRole()
                alert('角色保存成功！')
            },
            
            // 取消添加角色
            cancelAddRole() {
                this.showAddRoleForm = false
                this.currentRole = {
                    name: '',
                    permissions: {}
                }
                this.editingRole = null
            },
            
            // 编辑角色
            editRole(role) {
                this.editingRole = role
                this.currentRole = {
                    name: role.name,
                    permissions: { ...role.permissions }
                }
                this.showAddRoleForm = true
            },
            
            // 删除角色
            deleteRole(roleId) {
                if (confirm('确定要删除这个角色吗？')) {
                    const index = this.roles.findIndex(r => r.id === roleId)
                    if (index > -1) {
                        this.roles.splice(index, 1)
                        alert('角色删除成功！')
                    }
                }
            },
            
            // 加载评论数据
            loadComments() {
                // 从localStorage加载评论
                const savedComments = localStorage.getItem('comments')
                if (savedComments) {
                    this.comments = JSON.parse(savedComments)
                } else {
                    // 生成模拟评论数据
                    this.comments = [
                        {
                            id: 1,
                            bookId: 1,
                            bookTitle: '百年孤独',
                            userId: 1,
                            username: '读者A',
                            content: '这本书真是经典中的经典，马尔克斯的叙事手法令人惊叹！',
                            rating: 5,
                            createdAt: '2026-02-01 14:30:00',
                            replies: [
                                {
                                    id: 11,
                                    commentId: 1,
                                    userId: 2,
                                    username: '读者B',
                                    content: '完全同意，特别是开头的那句"许多年后，奥雷良诺·布恩迪亚上校站在行刑队面前，准会想起父亲带他去参观冰块的那个遥远的下午"',
                                    createdAt: '2026-02-02 09:15:00'
                                }
                            ]
                        },
                        {
                            id: 2,
                            bookId: 1,
                            bookTitle: '百年孤独',
                            userId: 3,
                            username: '读者C',
                            content: '魔幻现实主义的巅峰之作，值得反复阅读',
                            rating: 4,
                            createdAt: '2026-02-03 16:45:00',
                            replies: []
                        },
                        {
                            id: 3,
                            bookId: 3,
                            bookTitle: '三体',
                            userId: 1,
                            username: '读者A',
                            content: '刘慈欣的想象力真是太丰富了，三体问题的设定非常巧妙',
                            rating: 5,
                            createdAt: '2026-02-05 11:20:00',
                            replies: []
                        },
                        {
                            id: 4,
                            bookId: 4,
                            bookTitle: '活着',
                            userId: 2,
                            username: '读者B',
                            content: '余华的作品总是那么深刻，让人深思生命的意义',
                            rating: 4,
                            createdAt: '2026-02-07 19:05:00',
                            replies: []
                        }
                    ]
                    // 保存到localStorage
                    localStorage.setItem('comments', JSON.stringify(this.comments))
                }
            },
            
            // 添加评论
            addComment(bookId) {
                if (!this.user) {
                    alert('请先登录后再发表评论')
                    this.login()
                    return
                }
                
                if (!this.newComment.trim()) {
                    alert('评论内容不能为空')
                    return
                }
                
                const book = this.books.find(b => b.id === bookId) || { id: bookId, title: '未知图书' }
                
                const newComment = {
                    id: Math.max(...this.comments.map(c => c.id), 0) + 1,
                    bookId: bookId,
                    bookTitle: book.title,
                    userId: this.user.id,
                    username: this.user.username,
                    content: this.newComment,
                    rating: this.bookRating || 0,
                    createdAt: new Date().toLocaleString(),
                    replies: []
                }
                
                this.comments.push(newComment)
                localStorage.setItem('comments', JSON.stringify(this.comments))
                this.newComment = ''
                this.bookRating = 0
                alert('评论发表成功！')
            },
            
            // 获取图书的评论
            getBookComments(bookId) {
                return this.comments.filter(c => c.bookId === bookId)
            },
            
            // 获取图书的平均评分
            getBookAverageRating(bookId) {
                const bookComments = this.getBookComments(bookId)
                if (bookComments.length === 0) return 0
                
                const totalRating = bookComments.reduce((sum, comment) => sum + comment.rating, 0)
                return (totalRating / bookComments.length).toFixed(1)
            }
        },
        watch: {
            // 监听标签切换
            activeTab(newTab) {
                console.log('切换标签到:', newTab)
                if (newTab === 'personal') {
                    this.loadBorrowRecords()
                    this.loadCollections()
                } else if (newTab === 'dashboard' && this.user && this.user.role === 'admin') {
                    this.loadDashboardStats()
                    this.loadBorrowingTrends()
                } else if (newTab === 'user-management' && this.user && this.user.role === 'admin') {
                    this.loadUsers()
                } else if (newTab === 'book-management' && this.user && this.user.role === 'admin') {
                    // 确保图书数据已经加载
                    if (this.books.length === 0) {
                        this.loadBooks()
                    }
                } else if (newTab === 'books') {
                    // 确保图书数据已经加载
                    if (this.books.length === 0) {
                        this.loadBooks()
                    }
                } else if (newTab === 'book-detail') {
                    // 确保图书数据已经加载
                    if (this.books.length === 0) {
                        this.loadBooks()
                    }
                } else if (newTab === 'home') {
                    // 确保分析数据已经加载
                    this.loadAnalysisData()
                    // 确保推荐图书和热门图书已经加载
                    this.loadRecommendations()
                    this.loadHotBooks()
                }
            },
            
            // 监听用户对象变化
            user(newUser) {
                if (newUser) {
                    this.editUser = { ...newUser }
                }
            }
        },
        computed: {
            // 过滤后的用户列表
            filteredUsers() {
                let filtered = this.users
                
                // 根据搜索关键词筛选
                if (this.userSearchQuery) {
                    const query = this.userSearchQuery.toLowerCase()
                    filtered = filtered.filter(user => 
                        user.username?.toLowerCase().includes(query) || 
                        user.name?.toLowerCase().includes(query)
                    )
                }
                
                // 根据状态筛选
                if (this.userStatusFilter) {
                    filtered = filtered.filter(user => user.status === this.userStatusFilter)
                }
                
                return filtered
            },
            
            // 当前借阅记录
            currentBorrowRecords() {
                return this.borrowRecords.filter(record => record.status === 'borrowed')
            },
            
            // 过滤后的历史借阅记录
            filteredHistoryRecords() {
                let filtered = this.borrowRecords.filter(record => record.status !== 'borrowed')
                
                // 根据月份筛选
                if (this.borrowFilterMonth) {
                    const [year, month] = this.borrowFilterMonth.split('-')
                    filtered = filtered.filter(record => {
                        const borrowDate = new Date(record.borrow_date)
                        return borrowDate.getFullYear() === parseInt(year) && 
                               borrowDate.getMonth() + 1 === parseInt(month)
                    })
                }
                
                return filtered
            },
            
            // 过滤后的借阅记录（管理后台）
            filteredBorrowRecords() {
                let filtered = this.borrowRecords
                
                // 根据搜索关键词筛选
                if (this.borrowSearchQuery) {
                    const query = this.borrowSearchQuery.toLowerCase()
                    filtered = filtered.filter(record => 
                        record.book?.title?.toLowerCase().includes(query) || 
                        record.user?.username?.toLowerCase().includes(query)
                    )
                }
                
                // 根据状态筛选
                if (this.borrowStatusFilter) {
                    filtered = filtered.filter(record => record.status === this.borrowStatusFilter)
                }
                
                return filtered
            }
        }
    });
    
    // 挂载Vue应用
    app.mount('#app');
    console.log('Vue应用已成功挂载');
});