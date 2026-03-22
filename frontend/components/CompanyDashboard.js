// Company Dashboard Component

const CompanyDashboard = {
    data() {
        return {
            dashboard: {},
            drives: [],
            selectedDrive: null,
            applications: [],
            newDrive: {
                title: '',
                description: '',
                location: '',
                package_offered: '',
                application_deadline: '',
                drive_date: '',
                eligibility_criteria: {}
            },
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
                const response = await api.get('/company/dashboard');
                this.dashboard = response.data;
                this.drives = response.data.drives || [];
            } catch (error) {
                alert('Failed to load dashboard: ' + (error.response?.data?.error || error.message));
            } finally {
                this.loading = false;
            }
        },
        async createDrive() {
            if (!this.newDrive.title || !this.newDrive.application_deadline || !this.newDrive.drive_date) {
                alert('Please fill in all required fields');
                return;
            }
            
            this.loading = true;
            try {
                await api.post('/company/drives', this.newDrive);
                alert('Drive created successfully! Pending admin approval.');
                this.newDrive = {
                    title: '',
                    description: '',
                    location: '',
                    package_offered: '',
                    application_deadline: '',
                    drive_date: '',
                    eligibility_criteria: {}
                };
                this.loadDashboard();
            } catch (error) {
                alert('Failed to create drive: ' + (error.response?.data?.error || error.message));
            } finally {
                this.loading = false;
            }
        },
        async loadApplications(driveId) {
            try {
                const response = await api.get(`/company/drives/${driveId}/applications`);
                this.applications = response.data;
                this.selectedDrive = driveId;
            } catch (error) {
                alert('Failed to load applications: ' + (error.response?.data?.error || error.message));
            }
        },
        async updateApplicationStatus(appId, status) {
            try {
                await api.put(`/company/applications/${appId}/update`, { status });
                this.loadApplications(this.selectedDrive);
            } catch (error) {
                alert('Failed to update status: ' + (error.response?.data?.error || error.message));
            }
        }
    },
    template: `
        <div>
            <nav class="navbar navbar-dark bg-primary">
                <div class="container-fluid">
                    <span class="navbar-brand">Company Dashboard</span>
                    <div>
                        <span class="text-white me-3">{{ dashboard.company?.company_name || $parent.user.name }}</span>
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
                        <a class="nav-link" :class="{active: activeTab === 'profile'}" @click="activeTab = 'profile'">Company Profile</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" :class="{active: activeTab === 'drives'}" @click="activeTab = 'drives'">My Drives</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" :class="{active: activeTab === 'create'}" @click="activeTab = 'create'">Create Drive</a>
                    </li>
                </ul>
                
                <!-- Company Profile Tab -->
                <div v-if="activeTab === 'profile'" class="mt-4">
                    <div class="card">
                        <div class="card-header">Company Profile</div>
                        <div class="card-body">
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label class="text-muted small">Company ID</label>
                                    <p class="mb-0">{{ dashboard.company?.company_id || dashboard.company?.id }}</p>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="text-muted small">Approval Status</label>
                                    <p class="mb-0">
                                        <span class="badge" :class="dashboard.company?.is_approved ? 'bg-success' : 'bg-warning'">
                                            {{ dashboard.company?.approval_status || (dashboard.company?.is_approved ? 'Approved' : 'Pending') }}
                                        </span>
                                    </p>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="text-muted small">Company Name</label>
                                    <p class="mb-0">{{ dashboard.company?.company_name || '-' }}</p>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="text-muted small">Website</label>
                                    <p class="mb-0">
                                        <a v-if="dashboard.company?.company_website" :href="dashboard.company.company_website" target="_blank">{{ dashboard.company.company_website }}</a>
                                        <span v-else>-</span>
                                    </p>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="text-muted small">HR Contact</label>
                                    <p class="mb-0">{{ dashboard.company?.hr_contact_name || dashboard.company?.name || '-' }}</p>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="text-muted small">HR Contact Phone</label>
                                    <p class="mb-0">{{ dashboard.company?.hr_contact_phone || '-' }}</p>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="text-muted small">HR Contact Email</label>
                                    <p class="mb-0">{{ dashboard.company?.hr_contact_email || dashboard.company?.email || '-' }}</p>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="text-muted small">Industry</label>
                                    <p class="mb-0">{{ dashboard.company?.industry || '-' }}</p>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="text-muted small">Company Size</label>
                                    <p class="mb-0">{{ dashboard.company?.company_size || '-' }}</p>
                                </div>
                                <div class="col-12 mb-3">
                                    <label class="text-muted small">Address</label>
                                    <p class="mb-0">{{ dashboard.company?.company_address || '-' }}</p>
                                </div>
                                <div class="col-12 mb-3">
                                    <label class="text-muted small">Description</label>
                                    <p class="mb-0">{{ dashboard.company?.company_description || '-' }}</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Dashboard Tab -->
                <div v-if="activeTab === 'dashboard'" class="mt-4">
                    <div class="row">
                        <div class="col-md-4">
                            <div class="stat-card">
                                <div class="stat-value">{{ dashboard.total_drives || 0 }}</div>
                                <div class="stat-label">Total Drives</div>
                            </div>
                        </div>
                        <div class="col-md-4">
                            <div class="stat-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                                <div class="stat-value">{{ dashboard.approved_drives || 0 }}</div>
                                <div class="stat-label">Approved Drives</div>
                            </div>
                        </div>
                        <div class="col-md-4">
                            <div class="stat-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                                <div class="stat-value">{{ dashboard.total_applications || 0 }}</div>
                                <div class="stat-label">Total Applications</div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- My Drives Tab -->
                <div v-if="activeTab === 'drives'" class="mt-4">
                    <div class="card">
                        <div class="card-header">My Placement Drives</div>
                        <div class="card-body">
                            <div v-for="drive in drives" :key="drive.id" class="card mb-3">
                                <div class="card-body">
                                    <h5>{{ drive.title }}
                                        <span class="badge ms-2" :class="drive.is_approved ? 'bg-success' : 'bg-warning'">
                                            {{ drive.is_approved ? 'Approved' : 'Pending Approval' }}
                                        </span>
                                    </h5>
                                    <p>{{ drive.description }}</p>
                                    <p><strong>Deadline:</strong> {{ new Date(drive.application_deadline).toLocaleString() }}</p>
                                    <p><strong>Drive Date:</strong> {{ new Date(drive.drive_date).toLocaleString() }}</p>
                                    <p><strong>Applicants:</strong> {{ drive.applicant_count || 0 }}</p>
                                    <button class="btn btn-primary" @click="loadApplications(drive.id)">View Applications</button>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Applications Modal -->
                    <div v-if="selectedDrive" class="card mt-4">
                        <div class="card-header">Applications for Drive</div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table">
                                    <thead>
                                        <tr>
                                            <th>Student</th>
                                            <th>Student ID</th>
                                            <th>Email</th>
                                            <th>Status</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr v-for="app in applications" :key="app.id">
                                            <td>{{ app.student_name }}</td>
                                            <td>{{ app.student_id_number }}</td>
                                            <td>{{ app.student_email }}</td>
                                            <td><span class="status-badge" :class="'status-' + app.status">{{ app.status }}</span></td>
                                            <td>
                                                <button class="btn btn-sm btn-info" @click="updateApplicationStatus(app.id, 'shortlisted')">Shortlist</button>
                                                <button class="btn btn-sm btn-success" @click="updateApplicationStatus(app.id, 'selected')">Select</button>
                                                <button class="btn btn-sm btn-danger" @click="updateApplicationStatus(app.id, 'rejected')">Reject</button>
                                            </td>
                                        </tr>
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Create Drive Tab -->
                <div v-if="activeTab === 'create'" class="mt-4">
                    <div class="card">
                        <div class="card-header">Create New Placement Drive</div>
                        <div class="card-body">
                            <form @submit.prevent="createDrive">
                                <div class="mb-3">
                                    <label class="form-label">Title *</label>
                                    <input type="text" class="form-control" v-model="newDrive.title" required>
                                </div>
                                <div class="mb-3">
                                    <label class="form-label">Description</label>
                                    <textarea class="form-control" v-model="newDrive.description" rows="3"></textarea>
                                </div>
                                <div class="row">
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Location</label>
                                        <input type="text" class="form-control" v-model="newDrive.location">
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Package Offered</label>
                                        <input type="text" class="form-control" v-model="newDrive.package_offered">
                                    </div>
                                </div>
                                <div class="row">
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Application Deadline *</label>
                                        <input type="datetime-local" class="form-control" v-model="newDrive.application_deadline" required>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Drive Date *</label>
                                        <input type="datetime-local" class="form-control" v-model="newDrive.drive_date" required>
                                    </div>
                                </div>
                                <button type="submit" class="btn btn-primary" :disabled="loading">
                                    {{ loading ? 'Creating...' : 'Create Drive' }}
                                </button>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `
};
