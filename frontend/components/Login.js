// Login Component

const Login = {
    data() {
        return {
            email: '',
            password: '',
            error: '',
            loading: false
        };
    },
    methods: {
        async login() {
            this.error = '';
            if (!this.email || !this.password) {
                this.error = 'Please fill in all fields';
                return;
            }
            
            this.loading = true;
            try {
                const response = await api.post('/login', {
                    email: this.email,
                    password: this.password
                });
                
                this.$emit('login', response.data.user, response.data.access_token);
            } catch (error) {
                this.error = error.response?.data?.error || 'Login failed';
            } finally {
                this.loading = false;
            }
        }
    },
    template: `
        <div class="login-container">
            <div class="login-card card">
                <div class="card-header text-center">
                    <h3>Placement Portal</h3>
                    <p class="mb-0">Login</p>
                </div>
                <div class="card-body">
                    <div v-if="error" class="alert alert-danger">{{ error }}</div>
                    <form @submit.prevent="login">
                        <div class="mb-3">
                            <label class="form-label">Email</label>
                            <input type="email" class="form-control" v-model="email" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Password</label>
                            <input type="password" class="form-control" v-model="password" required>
                        </div>
                        <button type="submit" class="btn btn-primary w-100" :disabled="loading">
                            {{ loading ? 'Logging in...' : 'Login' }}
                        </button>
                    </form>
                    <div class="mt-3 text-center">
                        <a href="#" @click.prevent="$emit('register')">Don't have an account? Register</a>
                    </div>
                    <div class="mt-2 text-center text-muted small">
                        <p>Admin: admin@placementportal.com / Admin@123</p>
                    </div>
                </div>
            </div>
        </div>
    `
};