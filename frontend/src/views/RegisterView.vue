<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/store';
import {toast} from'vue3-toastify';

const router = useRouter();
const selectedRole = ref('0');
const username = ref('');
const fname = ref('');
const lname = ref('');
const contact = ref('');
const dob = ref('');
const email = ref('');
const cemail=ref('');
const website = ref('');
const companyName = ref('');
const industry = ref('');
const hrname = ref('');
const password = ref('');
const passwordError = ref('');
const usernameError = ref('');
const dobError = ref('');
const emailError = ref('');
const cemailError = ref('');
const contactError = ref('');
const websiteError = ref('');
const authStore=useAuthStore();
let validationTimeout = null;

const validPassword = () => {
    if (!password.value.match(/^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{6,}$/)) {
  passwordError.value = 'Password must be at least 6 characters long and contain at least one letter, one number, and one special character.';
  } else {
    passwordError.value = '';
    return true;
  }
};

const isPasswordVisible = ref(false);

const togglePasswordVisibility = () => {
  isPasswordVisible.value = !isPasswordVisible.value;
};

function Validation() {
  clearTimeout(validationTimeout)

  if (!username.value) usernameError.value = '';
  if (!email.value) emailError.value = '';
  if (!cemail.value) emailError.value = '';
  if (!contact.value) contactError.value = '';
  if (!website.value) websiteError.value = '';
  if (!dob.value) dobError.value = '';

  validationTimeout = setTimeout(async () => {
    if (!username.value && !email.value && !contact.value) return;

    try {
      const response = await fetch('http://127.0.0.1:5000/validate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: username.value,
          email: email.value,
          cemail: cemail.value,
          contact: contact.value,
          website: website.value,
          dob: dob.value
        })
      });

      const data = await response.json();

      if (response.ok) {
        usernameError.value = data.usernameError || '';
        emailError.value = data.emailError || '';
        cemailError.value = data.cemailError || '';
        contactError.value = data.contactError || '';
        websiteError.value = data.websiteError || '';
        dobError.value = data.dobError || '';
      }
    } catch (error) {
      console.error("Validation failed:", error);
    }
  }, 500);
};

const selectedCV = ref(null);

const handleFileChange = (event) => {
  const file = event.target.files[0];
  if (file) {
    selectedCV.value = file;
  }
};

async function registerStudent() {
  if (username.value === '' || fname.value === '' || lname.value === '' || contact.value === '' || dob.value === '' || email.value === '' || password.value === '') {
    alert('Please fill in all fields.');
    return;
  }
  if (!validPassword()) {
    alert('Password must be at least 6 characters long and contain at least one letter, one number, and one special character.');
    return;
  }
  if (usernameError.value=="Username already exists" || emailError.value || contactError.value || dobError.value) {
    alert('Please fix the validation errors before submitting.');
    return;
  }
 authStore.startLoading()
try{
    const formData = new FormData();
    formData.append('username', username.value);
    formData.append('fname', fname.value);
    formData.append('lname', lname.value);
    formData.append('contact', contact.value);
    formData.append('dob', dob.value);
    formData.append('email', email.value);
    formData.append('password', password.value);
    
    if (selectedCV.value) {
      formData.append('cv', selectedCV.value);
    }
    const response = await fetch('http://127.0.0.1:5000/student/register', {
      method: 'POST',
      body: formData
    });
    if (response.ok) {
        router.push({ name: 'login' });
        toast.success('User registered , You can login')
    } else {
        const errorData = await response.json();
        console.error('Registration failed:', errorData);
        alert('Registration failed: ' + (errorData.message || 'Unknown error'));
    }
} catch (error) {
    console.error('Network error reaching backend:', error);
}
authStore.stopLoading()
};
async function registerCompany() {
  if (!validPassword()) {
    alert('Password must be at least 6 characters long and contain at least one letter, one number, and one special character.');
    return;
  }
  if (username.value === '' || companyName.value === '' || hrname.value === '' || contact.value === '' || website.value === '' || industry.value === '' || password.value === ''|| cemail.value) {
    alert('Please fill in all fields.');
    return;
  }
   if (usernameError.value=="Username already exists" || websiteError.value || contactError.value || cemailError.value) {
    alert('Please fix the validation errors before submitting.');
    return;
  }
   authStore.startLoading()
  try{
    const companyUser = {
        username: username.value,
        name: companyName.value,
        hr_name: hrname.value,
        contact: contact.value,
        cemail: cemail.value,
        website: website.value,
        password: password.value,
        industry: industry.value
    };
    
    const response = await fetch('http://127.0.0.1:5000/company/register', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(companyUser)
    });
    
    if (response.ok) {
        toast.success('User registered , Try logging in')
      setTimeout(() => {
        router.push('/login');
      }, 20);
    } else {
        const errorData = await response.json();
        console.error('Registration failed:', errorData);
        alert('Registration failed: ' + (errorData.message || 'Unknown error'));
    }
  } catch (error) {
    console.error('Network error reaching backend:', error);
  }
  authStore.stopLoading()
};
</script>
<template>
<div class="container-fluid min-vh-100 bg-light p-4 m-0">
<div class="form-container mb-5">
<h1 style="font-family: 'Trebuchet MS'; margin-bottom: 0; text-align: center;">Zentry</h1>
    

        
            <label for="user_role" class="mb-3 fw-bold">Tell us who you are:</label>
            
            <select v-model="selectedRole" class="form-select mb-4" name="role" id="user_role">
                <option value="0" disabled>Select your role</option>
                <option value="1" >Student</option>
                <option value="2">Company</option>
            </select>
    <div v-if="selectedRole === '1'">
    <h2 class="mb-4 text-center">Register as Student</h2>
    
    <div>
        <div class="form-group mb-3">
            <label for="username" class="mb-1">Username:</label>
            <input type="text" class="form-control" v-model="username" @input="Validation" required>
            <div v-if="usernameError" :class="{'text-danger mt-1': usernameError==='Username already exists','text-success mt-1': usernameError==='Username available'}">{{ usernameError }}</div>
        </div>
        <div class="form-group mb-3">
            <label for="fname" class="mb-1">First Name:</label>
            <input type="text" class="form-control" v-model="fname" required>
        </div>
        <div class="form-group mb-3">
            <label for="lname" class="mb-1">Last Name:</label>
            <input type="text" class="form-control" v-model="lname" required>
        </div>
        <div class="form-group mb-3">
            <label for="contact" class="mb-1">Contact:</label>
            <input type="text" class="form-control" @input="Validation" v-model="contact" required>
            <div v-if="contactError" class="text-danger mt-1">{{ contactError }}</div>
        </div>
        <div class="form-group mb-3">
            <label for="dob" class="mb-1">Date of Birth:</label>
            <input type="date" class="form-control" @input="Validation()" v-model="dob" required>
            <div v-if="dobError" class="text-danger mt-1">{{ dobError }}</div>
        </div>
        <div class="form-group mb-3">
            <label for="email" class="mb-1">Email:</label>
            <input type="email" class="form-control" @input="Validation()" v-model="email" required>
            <div v-if="emailError" class="text-danger mt-1">{{ emailError }}</div>
        </div>
        <div class="form-group mb-3">
        <label for="cvUpload" class="form-label text-muted small fw-medium mb-1">Upload CV (PDF, DOCX)</label>
            <input type="file" id="cvUpload" class="form-control" @change="handleFileChange" accept=".pdf,.doc,.docx">
        </div>
        <div class="form-group mb-3">
            <label for="password" class="mb-1">Password:</label>
        <div class="input-group">
            <input :type="isPasswordVisible ? 'text' : 'password'" class="form-control" v-model="password" @input="validPassword" required>
            <button class="btn btn-outline-light" type="button" @click="togglePasswordVisibility">
                <i :class="isPasswordVisible ? 'bi bi-eye-slash' : 'bi bi-eye'"></i></button>
            </div>
            <div v-if="passwordError" class="text-danger mt-1">{{ passwordError }}</div>
            </div>
        <button type="button" class="btn btn-light w-100 py-2 fw-bold" @click="registerStudent">Register</button>
    <br>
    </div>
    </div>
<div v-else-if="selectedRole === '2'">
    <h2 class="mb-4 text-center">Register as Company</h2>
    
    <div>
        <div class="form-group mb-3">
            <label for="username" class="mb-1">Username:</label>
            <input type="text" class="form-control" v-model="username" @input="Validation" required>
            <div v-if="usernameError" :class="{'text-danger mt-1': usernameError==='Username already exists','text-success mt-1': usernameError==='Username available'}">{{ usernameError }}</div>
        </div>
        
        <div class="form-group mb-3">
            <label for="fname" class="mb-1">Company Name:</label>
            <input type="text" class="form-control" v-model="companyName" required>
        </div>
        
        <div class="form-group mb-3">
            <label for="Hrname" class="mb-1">HR Name:</label>
            <input type="text" class="form-control" v-model="hrname" required>
        </div>
        <div class="form-group mb-3">
            <label for="Industry" class="mb-1">Industry:</label>
            <input type="text" class="form-control" v-model="industry" required>
        </div>
        
        <div class="form-group mb-3">
            <label for="contact" class="mb-1">Contact:</label>
            <input type="text" class="form-control" v-model="contact" @input="Validation" required>
            <div v-if="contactError" class="text-danger mt-1">{{ contactError }}</div>
        </div>
        <div class="form-group mb-3">
            <label for="cemail" class="mb-1">Contact Email:</label>
            <input type="email" class="form-control" @input="Validation()" v-model="cemail" required>
            <div v-if="emailError" class="text-danger mt-1">{{ emailError }}</div>
        </div>
        <div class="form-group mb-3">
            <label for="website" class="mb-1">Website:</label>
            <input type="url" class="form-control" v-model="website" @input="Validation" required>
            <div v-if="websiteError" class="text-danger mt-1">{{ websiteError }}</div>
        </div>
        
        <div class="form-group mb-3">
            <label for="password" class="mb-1">Password:</label>
            <div class="input-group">
            <input :type="isPasswordVisible ? 'text' : 'password'" class="form-control" v-model="password" @input="validPassword" required>
            <button class="btn btn-outline-light" type="button" @click="togglePasswordVisibility">
            <i :class="isPasswordVisible ? 'bi bi-eye-slash' : 'bi bi-eye'"></i>
        </button>
    </div>
            <div v-if="passwordError" class="text-danger mt-1">{{ passwordError }}</div>
        </div>
        
        <button type="button" class="btn btn-light w-100 py-2 fw-bold" @click="registerCompany">Register</button>
    </div>
    <br>
</div>
</div>
</div>
</template>
<style scoped>
.form-container { 
        background-color: rgb(35, 35, 35);
        color: white;
        height: auto;
        max-width: 750px;
        width: 95%;
        margin: 0 auto;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 0 10px rgba(0,0,0,0.1);
    }
    #button {
        margin-top: 20px;
        text-align: center;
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
    </style>