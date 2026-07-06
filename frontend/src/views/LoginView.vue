<template>
  <div class="container-fluid min-vh-100 bg-light p-4 m-0">
<div class="login-container mb-5">
  <h1 style="font-family: 'Trebuchet MS'; margin-bottom: 0; text-align: center;">Zentry</h1>
  <p style="margin-top: 30px;">Please login to access your personalized dashboard.</p>
    <div>
        <div class="form-group mb-3">
            <label for="username" class="mb-1">Username:</label>
            <input type="text" class="form-control" v-model="username" required>
        </div>
        
        <div class="form-group mb-4">
            <label for="password" class="mb-1">Password:</label>
            <div class="input-group">
            <input  :type="isPasswordVisible ? 'text' : 'password'" class="form-control" v-model="password" @input="validPassword" required>
             <button class="btn btn-outline-light" type="button" @click="togglePasswordVisibility">
            <i :class="isPasswordVisible ? 'bi bi-eye-slash' : 'bi bi-eye'"></i>
        </button>
            </div>
        <div v-if="passwordError" class="text-danger mt-1">{{ passwordError }}</div>
        </div>

        <button type="button" class="btn btn-primary w-100 py-2 fw-bold" @click="login">Login</button>
      </div>
    <br>
</div>
</div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router'; 
import { useAuthStore } from '@/stores/auth';
import { toast } from 'vue3-toastify';

const authStore = useAuthStore();
const validPassword = () => {
  if (password.value.length < 6) {
    passwordError.value = 'Password must be at least 6 characters long.';
    return false;
  } else {
    passwordError.value = '';
    return true;
  }
};

const username = ref('');
const password = ref('');
const passwordError = ref('');
const router = useRouter();

const isPasswordVisible = ref(false);

const togglePasswordVisibility = () => {
  isPasswordVisible.value = !isPasswordVisible.value;
};

async function login(){
  if (!validPassword()) {
    passwordError.value = 'Password must be at least 6 characters long.';
  }
  else if (username.value === '' || password.value === '') {
    passwordError.value = 'Please fill in all fields.';
    return;
  }
  else{
  const user={
  username: username.value,
  password: password.value
}
authStore.startLoading();
try{
  const response = await fetch('http://127.0.0.1:5000/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(user)
  });
  console.log('Login status code:', response.status);
    
    if (response.ok) {
      const data = await response.json();
      toast.success('Login successful!');
      authStore.setUser(data.access_token, data.role , data.approval_status,data.blacklisted);
      if (data.role === 'admin') {
        router.push('/admin-dashboard');
      } else if (data.role === 'company') {
        router.push('/company-dashboard');
      } else if (data.role === 'student') {
        router.push('/student-dashboard');
      }
    } else {
      passwordError.value = 'Invalid username or password.';
    }

  } catch (error) {
    console.error('Network error reaching backend:', error);
    alert('Could not connect to the server.');
  }
authStore.stopLoading();
}};

</script>

<style scoped>
 body {
        background-color: #f8f9fa;
    }
    .header {
        color: rgb(0, 0, 0);
        padding: 15px;
        text-align: center;
        font-size: 45px;
        font-weight: bold;
        font-family: 'Trebuchet MS';
        border-radius: 5px;
    }
    .login-container {
        background-color: rgb(35, 35, 35);
        color: white;
        height: auto;
        max-width: 500px;
        width: 95%;
        margin: 0 auto;
        padding: 30px;
        border-radius: 10px;
        box-shadow: 0 0 10px rgba(0,0,0,0.1);
    }
</style>