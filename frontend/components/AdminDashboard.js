
// Admin Dashboard Component

const AdminDashboard = {
    data() {
        return {
            stats: {},
            companies: [],
            drives: [],
            applications: [],
            students: [],
            searchQuery: '',
            loading: false,
            activeTab: 'dashboard'
        };
    },
    mounted() {
        this.loadDashboard();
    },
    methods: {
        async loadDashboard() {
            if (!localStorage.getItem('token') || !localStorage.getItem('user')) {
                alert('You must be logged in to view the dashboard.');
                return;
            }
            this.loading = true;
            try {
                const [statsRes, companiesRes, drivesRes, appsRes, studentsRes] = await Promise.all([
                    api.get('/admin/dashboard'),
                    api.get('/admin/companies'),
                    api.get('/admin/drives'),
                    api.get('/admin/applications'),
                    api.get('/admin/students')
                ]);
                this.stats = statsRes.data;
                this.companies = companiesRes.data;
                this.drives = drivesRes.data;
                this.applications = appsRes.data;
                this.students = studentsRes.data;
            } catch (error) {
                alert('Failed to load dashboard: ' + (error.response?.data?.error || error.message));
            } finally {
                this.loading = false;
            }
        },
        async approveCompany(companyId) {
            try {
                await api.post(`/admin/companies/${companyId}/approve`);
                this.loadDashboard();
            } catch (error) {
                alert('Failed to approve company: ' + (error.response?.data?.error || error.message));
            }
        },
        async rejectCompany(companyId) {
            try {
                await api.post(`/admin/companies/${companyId}/reject`);
                this.loadDashboard();
            } catch (error) {
                alert('Failed to reject company: ' + (error.response?.data?.error || error.message));
            }
        },
        async approveDrive(driveId) {
            try {
                await api.post(`/admin/drives/${driveId}/approve`);
                this.loadDashboard();
            } catch (error) {
                alert('Failed to approve drive: ' + (error.response?.data?.error || error.message));
            }
        },
        async rejectDrive(driveId) {
            try {
                await api.post(`/admin/drives/${driveId}/reject`);
                this.loadDashboard();
            } catch (error) {
                alert('Failed to reject drive: ' + (error.response?.data?.error || error.message));
            }
        },
        async blacklistUser(userId) {
            if (!confirm('Are you sure you want to blacklist this user?')) return;
            try {
                await api.post(`/admin/users/${userId}/blacklist`, { blacklist: true });
                this.loadDashboard();
            } catch (error) {
                alert('Failed to blacklist user: ' + (error.response?.data?.error || error.message));
            }
        },
        filteredCompanies() {
            if (!this.searchQuery) return this.companies;
            const query = this.searchQuery.toLowerCase();
            return this.companies.filter(c => 
                (c.company_name && c.company_name.toLowerCase().includes(query)) ||
                c.email.toLowerCase().includes(query) ||
                c.name.toLowerCase().includes(query)
            );
        },
        filteredStudents() {
            if (!this.searchQuery) return this.students;
            const query = this.searchQuery.toLowerCase();
            return this.students.filter(s =>
                s.name.toLowerCase().includes(query) ||
                s.email.toLowerCase().includes(query) ||
                (s.student_id && s.student_id.toLowerCase().includes(query))
            );
        }
    },
    template: `
        <div>
            <nav class="navbar navbar-dark bg-primary">
                <div class="container-fluid">
                    <span class="navbar-brand">Admin Dashboard</span>
                    <div>
                        <span class="text-white me-3">{{ $parent.user.name }}</span>
                        <button class="btn btn-light btn-sm" @click="$emit('logout')">Logout</button>
                    </div>
                </div>
            </nav>
            
            <div class="container mt-4">
                <ul class="nav nav-tabs">
                    <li class="nav-item">
                        <a class="nav-link" :class="{active: activeTab === 'dashboard'}" @click="activeTab = 'dashboard'">Dashboard</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" :class="{active: activeTab === 'companies'}" @click="activeTab = 'companies'">Companies</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" :class="{active: activeTab === 'drives'}" @click="activeTab = 'drives'">Drives</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" :class="{active: activeTab === 'applications'}" @click="activeTab = 'applications'">Applications</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" :class="{active: activeTab === 'students'}" @click="activeTab = 'students'">Students</a>
                    </li>
                </ul>
                
                <!-- Dashboard Tab -->
                <div v-if="activeTab === 'dashboard'" class="mt-4">
                    <div class="row">
                        <div class="col-md-3">
                            <div class="stat-card">
                                <div class="stat-value">{{ stats.total_students || 0 }}</div>
                                <div class="stat-label">Total Students</div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="stat-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                                <div class="stat-value">{{ stats.total_companies || 0 }}</div>
                                <div class="stat-label">Total Companies</div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="stat-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                                <div class="stat-value">{{ stats.total_drives || 0 }}</div>
                                <div class="stat-label">Total Drives</div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="stat-card" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
                                <div class="stat-value">{{ stats.total_applications || 0 }}</div>
                                <div class="stat-label">Total Applications</div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="row mt-4">
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-header">Pending Approvals</div>
                                <div class="card-body">
                                    <p><strong>Companies:</strong> {{ stats.pending_company_approvals || 0 }}</p>
                                    <p><strong>Drives:</strong> {{ stats.pending_drive_approvals || 0 }}</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Companies Tab -->
                <div v-if="activeTab === 'companies'" class="mt-4">
                    <div class="mb-3">
                        <input type="text" class="form-control" v-model="searchQuery" placeholder="Search companies...">
                    </div>
                    <div class="card">
                        <div class="card-header">Companies</div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table">
                                    <thead>
                                        <tr>
                                            <th>Name</th>
                                            <th>Email</th>
                                            <th>Company</th>
                                            <th>Status</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr v-for="company in filteredCompanies()" :key="company.id">
                                            <td>{{ company.name }}</td>
                                            <td>{{ company.email }}</td>
                                            <td>{{ company.company_name }}</td>
                                            <td>
                                                <span class="badge" :class="company.is_approved ? 'bg-success' : 'bg-warning'">
                                                    {{ company.is_approved ? 'Approved' : 'Pending' }}
                                                </span>
                                            </td>
                                            <td>
                                                <button v-if="!company.is_approved" class="btn btn-sm btn-success" @click="approveCompany(company.id)">Approve</button>
                                                <button v-if="!company.is_approved" class="btn btn-sm btn-danger" @click="rejectCompany(company.id)">Reject</button>
                                                <button class="btn btn-sm btn-dark" @click="blacklistUser(company.id)">Blacklist</button>
                                            </td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Drives Tab -->
                <div v-if="activeTab === 'drives'" class="mt-4">
                    <div class="card">
                        <div class="card-header">Placement Drives</div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table">
                                    <thead>
                                        <tr>
                                            <th>Title</th>
                                            <th>Company</th>
                                            <th>Deadline</th>
                                            <th>Status</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr v-for="drive in drives" :key="drive.id">
                                            <td>{{ drive.title }}</td>
                                            <td>{{ drive.company_name }}</td>
                                            <td>{{ new Date(drive.application_deadline).toLocaleDateString() }}</td>
                                            <td>
                                                <span class="badge" :class="drive.is_approved ? 'bg-success' : 'bg-warning'">
                                                    {{ drive.is_approved ? 'Approved' : 'Pending' }}
                                                </span>
                                            </td>
                                            <td>
                                                <button v-if="!drive.is_approved" class="btn btn-sm btn-success" @click="approveDrive(drive.id)">Approve</button>
                                                <button v-if="!drive.is_approved" class="btn btn-sm btn-danger" @click="rejectDrive(drive.id)">Reject</button>
                                            </td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Applications Tab -->
                <div v-if="activeTab === 'applications'" class="mt-4">
                    <div class="card">
                        <div class="card-header">All Applications</div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table">
                                    <thead>
                                        <tr>
                                            <th>Student</th>
                                            <th>Drive</th>
                                            <th>Company</th>
                                            <th>Status</th>
                                            <th>Applied Date</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr v-for="app in applications" :key="app.id">
                                            <td>{{ app.student_name }} ({{ app.student_id_number }})</td>
                                            <td>{{ app.drive_title }}</td>
                                            <td>{{ app.company_name }}</td>
                                            <td><span class="status-badge" :class="'status-' + app.status">{{ app.status }}</span></td>
                                            <td>{{ new Date(app.applied_at).toLocaleDateString() }}</td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Students Tab -->
                <div v-if="activeTab === 'students'" class="mt-4">
                    <div class="mb-3">
                        <input type="text" class="form-control" v-model="searchQuery" placeholder="Search students...">
                    </div>
                    <div class="card">
                        <div class="card-header">Students</div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table">
                                    <thead>
                                        <tr>
                                            <th>Name</th>
                                            <th>Email</th>
                                            <th>Student ID</th>
                                            <th>Course</th>
                                            <th>CGPA</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr v-for="student in filteredStudents()" :key="student.id">
                                            <td>{{ student.name }}</td>
                                            <td>{{ student.email }}</td>
                                            <td>{{ student.student_id }}</td>
                                            <td>{{ student.course }}</td>
                                            <td>{{ student.cgpa }}</td>
                                            <td>
                                                <button class="btn btn-sm btn-dark" @click="blacklistUser(student.id)">Blacklist</button>
                                            </td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `
};