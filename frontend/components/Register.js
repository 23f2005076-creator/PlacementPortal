// Register Component

const Register = {
    data() {
        return {
            role: 'student',
            email: '',
            password: '',
            name: '',
            // Student fields
            student_id: '',
            phone: '',
            course: '',
            year: '',
            cgpa: '',
            // Company fields (Company Profile)
            company_name: '',
            company_address: '',
            company_website: '',
            company_description: '',
            hr_contact_name: '',
            hr_contact_phone: '',
            hr_contact_email: '',
            industry: '',
            company_size: '',
            error: '',
            loading: false
        };
    },
    methods: {
        async register() {
            this.error = '';
            
            // Validation
            if (!this.email || !this.password || !this.name) {
                this.error = 'Please fill in all required fields';
                return;
            }
            
            // Email validation
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!emailRegex.test(this.email)) {
                this.error = 'Please enter a valid email address';
                return;
            }
            
            // Password validation
            if (this.password.length < 6) {
                this.error = 'Password must be at least 6 characters long';
                return;
            }
            
            if (this.role === 'student' && !this.student_id) {
                this.error = 'Student ID is required';
                return;
            }
            
            if (this.role === 'company' && !this.company_name) {
                this.error = 'Company name is required';
                return;
            }
            
            // CGPA validation
            if (this.role === 'student' && this.cgpa) {
                const cgpa = parseFloat(this.cgpa);
                if (isNaN(cgpa) || cgpa < 0 || cgpa > 10) {
                    this.error = 'CGPA must be between 0 and 10';
                    return;
                }
            }
            
            this.loading = true;
            try {
                const data = {
                    email: this.email,
                    password: this.password,
                    name: this.name,
                    role: this.role
                };
                
                if (this.role === 'student') {
                    data.student_id = this.student_id;
                    data.phone = this.phone;
                    data.course = this.course;
                    data.year = this.year;
                    data.cgpa = this.cgpa ? parseFloat(this.cgpa) : null;
                } else {
                    data.company_name = this.company_name;
                    data.company_address = this.company_address;
                    data.company_website = this.company_website;
                    data.company_description = this.company_description;
                    data.hr_contact_name = this.hr_contact_name || this.name;
                    data.hr_contact_phone = this.hr_contact_phone;
                    data.hr_contact_email = this.hr_contact_email || this.email;
                    data.industry = this.industry;
                    data.company_size = this.company_size;
                }
                
                await api.post('/register', data);
                alert('Registration successful! Please login.');
                this.$emit('registered');
            } catch (error) {
                this.error = error.response?.data?.error || 'Registration failed';
            } finally {
                this.loading = false;
            }
        }
    },
    template: `
        <div class="login-container">
            <div class="card login-card">
                <div class="card-header text-center">
                    <h3>Register</h3>
                </div>
                <div class="card-body">
                    <div v-if="error" class="alert alert-danger">{{ error }}</div>
                    <form @submit.prevent="register">
                        <div class="mb-3">
                            <label class="form-label">Role</label>
                            <select class="form-select" v-model="role" required>
                                <option value="student">Student</option>
                                <option value="company">Company</option>
                            </select>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Name</label>
                            <input type="text" class="form-control" v-model="name" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Email</label>
                            <input type="email" class="form-control" v-model="email" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Password</label>
                            <input type="password" class="form-control" v-model="password" required minlength="6">
                        </div>
                        
                        <!-- Student Fields -->
                        <div v-if="role === 'student'">
                            <div class="mb-3">
                                <label class="form-label">Student ID *</label>
                                <input type="text" class="form-control" v-model="student_id" required>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Phone</label>
                                <input type="tel" class="form-control" v-model="phone">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Course</label>
                                <input type="text" class="form-control" v-model="course">
                            </div>
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Year</label>
                                    <input type="text" class="form-control" v-model="year">
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">CGPA</label>
                                    <input type="number" step="0.01" min="0" max="10" class="form-control" v-model="cgpa">
                                </div>
                            </div>
                        </div>
                        
                        <!-- Company Fields (Company Profile) -->
                        <div v-if="role === 'company'">
                            <div class="mb-3">
                                <label class="form-label">Company Name *</label>
                                <input type="text" class="form-control" v-model="company_name" required>
                            </div>
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">HR Contact Name</label>
                                    <input type="text" class="form-control" v-model="hr_contact_name" :placeholder="name">
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">HR Contact Phone</label>
                                    <input type="tel" class="form-control" v-model="hr_contact_phone">
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">HR Contact Email</label>
                                <input type="email" class="form-control" v-model="hr_contact_email" :placeholder="email">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Website</label>
                                <input type="url" class="form-control" v-model="company_website">
                            </div>
                            <div class="row">
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Industry</label>
                                    <input type="text" class="form-control" v-model="industry" placeholder="e.g. IT, Finance">
                                </div>
                                <div class="col-md-6 mb-3">
                                    <label class="form-label">Company Size</label>
                                    <select class="form-select" v-model="company_size">
                                        <option value="">Select size</option>
                                        <option value="1-50">1-50</option>
                                        <option value="51-200">51-200</option>
                                        <option value="201-500">201-500</option>
                                        <option value="500+">500+</option>
                                    </select>
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Company Address</label>
                                <textarea class="form-control" v-model="company_address" rows="2"></textarea>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Description</label>
                                <textarea class="form-control" v-model="company_description" rows="3"></textarea>
                            </div>
                        </div>
                        
                        <button type="submit" class="btn btn-primary w-100" :disabled="loading">
                            {{ loading ? 'Registering...' : 'Register' }}
                        </button>
                    </form>
                    <div class="mt-3 text-center">
                        <a href="#" @click.prevent="$emit('registered')">Already have an account? Login</a>
                    </div>
                </div>
            </div>
        </div>
    `
};
