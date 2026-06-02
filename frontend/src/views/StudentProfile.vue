<template>
  <div class="container mt-4 mb-5">
    <div class="mb-4">
      <button @click="$router.back()" class="btn btn-outline-dark">
        &larr; Go Back
      </button>
    </div>
    <div v-if="student" class="row">
      <div class="col-12 col-md-4 mb-4">
        <div class="card border-dark shadow-sm h-100">
          <div class="card-body text-center d-flex flex-column align-items-center justify-content-center">
            
            <div class="bg-secondary text-white rounded-circle d-flex align-items-center justify-content-center mb-3" style="width: 120px; height: 120px; font-size: 3rem;">
              {{ getInitials(student.fname, student.lname) }}
            </div>
            
            <h3 class="card-title mb-1">{{ student.fname }} {{ student.lname }}</h3>
            <p class="text-muted mb-3">@{{ student.username }}</p>
            
            <span :class="['badge rounded-pill px-3 py-2 mb-4', student.blacklisted === 'yes' ? 'bg-danger' : 'bg-success']">
              {{ student.blacklisted === 'yes' ? 'Blacklisted' : 'Active Student' }}
            </span>

            <div class="w-100 d-grid gap-2 mt-auto">
              <button 
                :class="['btn', student.blacklisted === 'yes' ? 'btn-success' : 'btn-outline-danger']"
                @click="toggleBlacklist"
              >
                {{ student.blacklisted === 'yes' ? 'Unblacklist Student' : 'Blacklist Student' }}
              </button>
            </div>
          </div>
        </div>
      </div>

      <div class="col-12 col-md-8">
        <div class="card border-dark shadow-sm mb-4">
          <div class="card-header bg-dark text-white">
            <h5 class="mb-0">Personal Information</h5>
          </div>
          <div class="card-body">
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Full Name</div>
              <div class="col-sm-8 fw-semibold">{{ student.fname }} {{ student.lname }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Email Address</div>
              <div class="col-sm-8">{{ student.email }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Phone Number</div>
              <div class="col-sm-8">{{ student.contact || 'Not provided' }}</div>
            </div>
            <div class="row">
              <div class="col-sm-4 text-muted">Roll Number / ID</div>
              <div class="col-sm-8">{{ student.id }}</div>
            </div>
          </div>
        </div>
        
        </div>
    </div>

    <div v-else class="alert alert-warning text-center">
      Student profile could not be found.
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { toast } from 'vue3-toastify';

const route = useRoute();
const authStore = useAuthStore();
const student = ref(null);
const loading = ref(true);

function getInitials(fname, lname) {
  if (!fname && !lname) return '?';
  return `${(fname || '').charAt(0)}${(lname || '').charAt(0)}`.toUpperCase();
}

async function fetchStudentProfile() {
  loading.value = true;
  try {
    const studentId = route.params.id; 
    
    const response = await fetch(`http://127.0.0.1:5000/student/profile/${studentId}`, {
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });

    if (response.ok) {
      student.value = await response.json();
    } else {
      toast.error("Failed to load student profile");
    }
  } catch (error) {
    console.error("Error fetching student:", error);
    toast.error("Network error");
  } finally {
    loading.value = false;
  }
}

async function toggleBlacklist() {
  const action = student.value.blacklisted === 'yes' ? 'unblacklist' : 'blacklist';
  
  try {
    const response = await fetch('http://127.0.0.1:5000/user/blacklist', {
      method: 'POST',
      body: JSON.stringify({
        "username": student.value.username,
        "status": action
      }),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });

    if (response.ok) {
      toast.success(`Student successfully ${action}ed`);
      student.value.blacklisted = action === 'blacklist' ? 'yes' : 'no';
    } else {
      toast.error("Failed to update status");
    }
  } catch (e) {
    toast.error("Network Error");
  }
}


onMounted(() => {
  fetchStudentProfile();
});
</script>

<style scoped>
.hover-card:hover {
  transform: translateY(-2px);
  transition: transform 0.2s ease-in-out;
}
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>