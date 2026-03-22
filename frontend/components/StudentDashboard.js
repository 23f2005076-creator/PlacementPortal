
// Student Dashboard Component

const StudentDashboard = {
    data() {
        return {
            dashboard: {},
            availableDrives: [],
            myApplications: [],
            searchQuery: '',
            loading: false,
            exportTaskId: null,
            exportStatus: null,
            activeTab: 'dashboard',
            editProfile: false,
            profileForm: {
                name: '',
                phone: '',
                course: '',
                year: '',
                cgpa: '',
            },
            resumeFile: null,
            resumeUploadMsg: '',
            profileMsg: ''
        };
    },
    mounted() {
        this.loadDashboard();
        this.loadProfile();
    },
    methods: {
        async loadProfile() {
            if (!localStorage.getItem('token') || !localStorage.getItem('user')) {
                this.profileMsg = 'You must be logged in to edit your profile.';
                return;
            }
            try {
                const res = await api.get('/profile');
                const u = res.data;
                this.profileForm.name = u.name || '';
                this.profileForm.phone = u.phone || '';
                this.profileForm.course = u.course || '';
                this.profileForm.year = u.year || '';
                this.profileForm.cgpa = u.cgpa || '';
            } catch (e) {}
        },
        async updateProfile() {
            if (!localStorage.getItem('token') || !localStorage.getItem('user')) {
                this.profileMsg = 'You must be logged in to edit your profile.';
                return;
            }
            this.profileMsg = '';
            try {
                const res = await api.put('/profile', this.profileForm);
                this.profileMsg = 'Profile updated successfully!';
                this.loadProfile();

                // Update displayed name in navbar and stored user info
                const updatedUser = res.data.user || res.data;
                if (updatedUser) {
                    // Update parent app's user object if available
                    if (this.$parent && this.$parent.user) {
                        this.$parent.user.name = updatedUser.name;
                    }
                    // Update localStorage user
                    const storedUserStr = localStorage.getItem('user');
                    if (storedUserStr) {
                        const storedUser = JSON.parse(storedUserStr);
                        storedUser.name = updatedUser.name;
                        localStorage.setItem('user', JSON.stringify(storedUser));
                    }
                    // Update dashboard student object so template reacts immediately
                    if (this.dashboard && this.dashboard.student) {
                        this.dashboard.student.name = updatedUser.name;
                    }
                }
            } catch (e) {
                this.profileMsg = e.response?.data?.error || 'Update failed';
            }
        },
        onResumeChange(e) {
            this.resumeFile = e.target.files[0];
        },
        async uploadResume() {
            this.resumeUploadMsg = '';
            if (!this.resumeFile) {
                this.resumeUploadMsg = 'Please select a file.';
                return;
            }
            const formData = new FormData();
            formData.append('resume', this.resumeFile);
            try {
                await api.post('/student/resume/upload', formData, { headers: { 'Content-Type': 'multipart/form-data' } });
                this.resumeUploadMsg = 'Resume uploaded successfully!';
            } catch (e) {
                this.resumeUploadMsg = e.response?.data?.error || 'Upload failed';
            }
        },
        async loadDashboard() {
            if (!localStorage.getItem('token') || !localStorage.getItem('user')) {
                alert('You must be logged in to view the dashboard.');
                return;
            }
            this.loading = true;
            try {
                const response = await api.get('/student/dashboard');
                this.dashboard = response.data;
                this.availableDrives = response.data.drives || [];
                this.myApplications = response.data.applications || [];
            } catch (error) {
                alert('Failed to load dashboard: ' + (error.response?.data?.error || error.message));
            } finally {
                this.loading = false;
            }
        },
        async applyToDrive(driveId) {
            if (!confirm('Are you sure you want to apply to this drive?')) return;
            
            try {
                await api.post(`/student/drives/${driveId}/apply`);
                alert('Application submitted successfully!');
                this.loadDashboard();
            } catch (error) {
                alert('Failed to apply: ' + (error.response?.data?.error || error.message));
            }
        },
        async exportApplications() {
            try {
                const response = await api.post('/student/applications/export');
                // If async (Celery), response will have task_id
                if (response.data.task_id) {
                    this.exportTaskId = response.data.task_id;
                    this.checkExportStatus();
                } else if (response.data.csv && response.data.status === 'completed') {
                    // Sync fallback: download immediately
                    const blob = new Blob([response.data.csv], { type: 'text/csv' });
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = 'applications.csv';
                    a.click();
                    window.URL.revokeObjectURL(url);
                } else {
                    alert('Export failed: ' + (response.data.error || 'Unknown error'));
                }
            } catch (error) {
                alert('Failed to start export: ' + (error.response?.data?.error || error.message));
            }
        },
        async checkExportStatus() {
            if (!this.exportTaskId) return;
            
            try {
                const response = await api.get(`/student/applications/export/${this.exportTaskId}`);
                this.exportStatus = response.data.status;
                
                if (response.data.status === 'completed' && response.data.csv) {
                    // Download CSV
                    const blob = new Blob([response.data.csv], { type: 'text/csv' });
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = 'applications.csv';
                    a.click();
                    window.URL.revokeObjectURL(url);
                    this.exportTaskId = null;
                    this.exportStatus = null;
                } else if (response.data.status === 'pending') {
                    setTimeout(() => this.checkExportStatus(), 2000);
                }
            } catch (error) {
                console.error('Export status check failed:', error);
            }
        },
        filteredDrives() {
            if (!this.searchQuery) return this.availableDrives;
            const query = this.searchQuery.toLowerCase();
            return this.availableDrives.filter(d =>
                d.title.toLowerCase().includes(query) ||
                (d.description && d.description.toLowerCase().includes(query)) ||
                (d.company_name && d.company_name.toLowerCase().includes(query))
            );
        }
    },
    template: `
        <div>
            <nav class="navbar navbar-dark bg-primary">
                <div class="container-fluid">
                    <span class="navbar-brand">Student Dashboard</span>
                    <div>
                        <span class="text-white me-3">{{ $parent.user.name || dashboard.student?.name }}</span>
                        <button class="btn btn-light btn-sm" @click="$emit('logout')">Logout</button>
                    </div>
                </div>
            </nav>
            
            <div class="container mt-4">
                <div class="mb-3 text-end">
                    <button class="btn btn-outline-secondary btn-sm" @click="editProfile = !editProfile">
                        {{ editProfile ? 'Close Profile Editor' : 'Edit Profile / Upload Resume' }}
                    </button>
                </div>
                <div v-if="editProfile" class="card mb-4">
                    <div class="card-header">Edit Profile & Upload Resume</div>
                    <div class="card-body">
                        <form @submit.prevent="updateProfile">
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Name</label>
                                    <input type="text" class="form-control" v-model="profileForm.name" required>
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Phone</label>
                                    <input type="tel" class="form-control" v-model="profileForm.phone">
                                </div>
                            </div>
                            <div class="row">
                                <div class="col-md-4 mb-3">
                                    <label class="form-label">Course</label>
                                    <input type="text" class="form-control" v-model="profileForm.course">
                                </div>
                                <div class="col-md-4 mb-3">
                                    <label class="form-label">Year</label>
                                    <input type="text" class="form-control" v-model="profileForm.year">
                                </div>
                                <div class="col-md-4 mb-3">
                                    <label class="form-label">CGPA</label>
                                    <input type="number" step="0.01" min="0" max="10" class="form-control" v-model="profileForm.cgpa">
                                </div>
                            </div>
                            <button type="submit" class="btn btn-primary">Update Profile</button>
                            <span class="ms-3 text-success" v-if="profileMsg">{{ profileMsg }}</span>
                        </form>
                        <hr>
                        <form @submit.prevent="uploadResume">
                            <div class="mb-3">
                                <label class="form-label">Upload Resume (PDF/DOC/DOCX)</label>
                                <input type="file" class="form-control" @change="onResumeChange" accept=".pdf,.doc,.docx">
                            </div>
                            <button type="submit" class="btn btn-secondary">Upload Resume</button>
                            <span class="ms-3 text-success" v-if="resumeUploadMsg">{{ resumeUploadMsg }}</span>
                        </form>
                    </div>
                </div>
                <ul class="nav nav-tabs">
                    <li class="nav-item">
                        <a class="nav-link" :class="{active: activeTab === 'dashboard'}" @click="activeTab = 'dashboard'">Dashboard</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" :class="{active: activeTab === 'drives'}" @click="activeTab = 'drives'">Available Drives</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" :class="{active: activeTab === 'applications'}" @click="activeTab = 'applications'">My Applications</a>
                    </li>
                </ul>
                
                <!-- Dashboard Tab -->
                <div v-if="activeTab === 'dashboard'" class="mt-4">
                    <div class="row">
                        <div class="col-md-3">
                            <div class="stat-card">
                                <div class="stat-value">{{ dashboard.total_available_drives || 0 }}</div>
                                <div class="stat-label">Available Drives</div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="stat-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                                <div class="stat-value">{{ dashboard.total_applications || 0 }}</div>
                                <div class="stat-label">My Applications</div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="stat-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                                <div class="stat-value">{{ dashboard.shortlisted_applications || 0 }}</div>
                                <div class="stat-label">Shortlisted</div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="stat-card" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
                                <div class="stat-value">{{ dashboard.selected_applications || 0 }}</div>
                                <div class="stat-label">Selected</div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="card mt-4">
                        <div class="card-header">Quick Actions</div>
                        <div class="card-body">
                            <button class="btn btn-primary" @click="exportApplications" :disabled="exportStatus === 'pending'">
                                {{ exportStatus === 'pending' ? 'Exporting...' : 'Export Applications (CSV)' }}
                            </button>
                        </div>
                    </div>
                </div>
                
                <!-- Available Drives Tab -->
                <div v-if="activeTab === 'drives'" class="mt-4">
                    <div class="mb-3">
                        <input type="text" class="form-control" v-model="searchQuery" placeholder="Search drives...">
                    </div>
                    <div v-for="drive in filteredDrives()" :key="drive.id" class="card mb-3">
                        <div class="card-body">
                            <h5>{{ drive.title }}</h5>
                            <p><strong>Company:</strong> {{ drive.company_name }}</p>
                            <p>{{ drive.description }}</p>
                            <p><strong>Location:</strong> {{ drive.location }}</p>
                            <p><strong>Package:</strong> {{ drive.package_offered }}</p>
                            <p><strong>Deadline:</strong> {{ new Date(drive.application_deadline).toLocaleString() }}</p>
                            <button class="btn btn-primary" @click="applyToDrive(drive.id)">Apply Now</button>
                        </div>
                    </div>
                </div>
                
                <!-- My Applications Tab -->
                <div v-if="activeTab === 'applications'" class="mt-4">
                    <div class="card">
                        <div class="card-header">My Applications</div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table">
                                    <thead>
                                        <tr>
                                            <th>Drive</th>
                                            <th>Company</th>
                                            <th>Status</th>
                                            <th>Applied Date</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr v-for="app in myApplications" :key="app.id">
                                            <td>{{ app.drive_title }}</td>
                                            <td>{{ app.company_name }}</td>
                                            <td><span class="status-badge" :class="'status-' + app.status">{{ app.status }}</span></td>
                                            <td>{{ new Date(app.applied_at).toLocaleString() }}</td>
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