// Import StudentDashboard component
//= require ./components/StudentDashboard.js


// Vue.js Application
const { createApp } = Vue;

// Import components
// eslint-disable-next-line no-undef
// These should be loaded before this script or via <script> tags in index.html
// If not, load them here:
//= require('./components/Login.js')
//= require('./components/Register.js')
//= require('./components/AdminDashboard.js')
//= require('./components/CompanyDashboard.js')
//= require('./components/StudentDashboard.js')

// If using <script> tags in index.html, ensure:
// <script src="js/components/Login.js"></script>
// <script src="js/components/Register.js"></script>
// <script src="js/components/AdminDashboard.js"></script>
// <script src="js/components/CompanyDashboard.js"></script>
// <script src="js/components/StudentDashboard.js"></script>

// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// Axios instance with interceptors
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json'
    }
});

// Add token to requests
api.interceptors.request.use(config => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// Handle 401 errors
api.interceptors.response.use(
    response => response,
    error => {
        if (error.response && error.response.status === 401) {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '#/login';
        }
        return Promise.reject(error);
    }
);

// Main App Component
const App = {
    data() {
        return {
            currentView: 'login',
            user: null,
            token: null
        };
    },
    mounted() {
        // Check if user is logged in
        const token = localStorage.getItem('token');
        const userStr = localStorage.getItem('user');
        
        if (token && userStr) {
            this.token = token;
            this.user = JSON.parse(userStr);
            this.navigateToDashboard();
        } else {
            this.currentView = 'login';
        }
    },
    methods: {
        navigateToDashboard() {
            if (!this.user) return;
            
            if (this.user.role === 'admin') {
                this.currentView = 'admin-dashboard';
            } else if (this.user.role === 'company') {
                this.currentView = 'company-dashboard';
            } else if (this.user.role === 'student') {
                this.currentView = 'student-dashboard';
            }
        },
        logout() {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            this.token = null;
            this.user = null;
            this.currentView = 'login';
        },
        setUser(user, token) {
            this.user = user;
            this.token = token;
            localStorage.setItem('token', token);
            localStorage.setItem('user', JSON.stringify(user));
            this.navigateToDashboard();
        }
    },
    template: `
        <div>
            <Login v-if="currentView === 'login'" @login="setUser" @register="currentView = 'register'" />
            <Register v-if="currentView === 'register'" @registered="currentView = 'login'" />
            <AdminDashboard v-if="currentView === 'admin-dashboard' && user && user.role === 'admin'" @logout="logout" />
            <CompanyDashboard v-if="currentView === 'company-dashboard' && user && user.role === 'company'" @logout="logout" />
            <StudentDashboard v-if="currentView === 'student-dashboard' && user && user.role === 'student'" @logout="logout" />
        </div>
    `
};


const vueApp = createApp(App);
vueApp.component('Login', Login);
vueApp.component('Register', Register);
vueApp.component('AdminDashboard', AdminDashboard);
vueApp.component('CompanyDashboard', CompanyDashboard);
vueApp.component('StudentDashboard', StudentDashboard);
vueApp.mount('#app');












// Initialize Vue App - register components before mount
