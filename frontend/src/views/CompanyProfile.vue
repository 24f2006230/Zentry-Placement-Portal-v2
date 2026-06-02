<template>
  <div class="container mt-4 mb-5">
    <div class="mb-4">
      <button @click="$router.back()" class="btn btn-outline-dark">
        &larr; Go Back
      </button>
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <div v-else-if="company" class="row">
      <div class="col-12 col-md-4 mb-4">
        <div class="card border-dark shadow-sm h-100">
          <div class="card-body text-center d-flex flex-column align-items-center justify-content-center">
            
            <div class="bg-secondary text-white rounded-circle d-flex align-items-center justify-content-center mb-3" style="width: 120px; height: 120px; font-size: 3rem;">
              {{ getInitials(company.name) }}
            </div>
            
            <h3 class="card-title mb-1">{{ company.name }}</h3>
            <p class="text-muted mb-3">{{ company.industry }}</p>
            
            <span :class="['badge rounded-pill px-3 py-2 mb-4', company.blacklisted === 'yes' ? 'bg-danger' : 'bg-success']">
              {{ company.blacklisted === 'yes' ? 'Blacklisted' : 'Active Company' }}
            </span>

            <div class="w-100 d-grid gap-2 mt-auto">
              <button 
                :class="['btn', company.blacklisted === 'yes' ? 'btn-success' : 'btn-outline-danger']"
                @click="toggleBlacklist"
              >
                {{ company.blacklisted === 'yes' ? 'Unblacklist Company' : 'Blacklist Company' }}
              </button>
              <button class="btn btn-primary" @click="visitWebsite">
                Visit Website
              </button>
            </div>
          </div>
        </div>
      </div>

      <div class="col-12 col-md-8">
        <div class="card border-dark shadow-sm mb-4">
          <div class="card-header bg-dark text-white">
            <h5 class="mb-0">Company Information</h5>
          </div>
          <div class="card-body">
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Company Name</div>
              <div class="col-sm-8 fw-semibold">{{ company.name }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">HR Representative</div>
              <div class="col-sm-8">{{ company.hr_name }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Contact Number</div>
              <div class="col-sm-8">{{ company.contact }}</div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Website</div>
              <div class="col-sm-8">
                <a v-if="company.website" :href="company.website.startsWith('http') ? company.website : 'https://' + company.website" target="_blank">
                  {{ company.website }}
                </a>
                <span v-else>Not provided</span>
              </div>
            </div>
            <div class="row mb-3">
              <div class="col-sm-4 text-muted">Approval Status</div>
              <div class="col-sm-8">
                <span :class="['badge text-capitalize', company.approval_status === 'pending' ? 'bg-warning text-dark' : (company.approval_status === 'approved' ? 'bg-success' : 'bg-danger')]">
                  {{ company.approval_status }}
                </span>
              </div>
            </div>
            <div class="row">
              <div class="col-sm-4 text-muted">Job Posting Status</div>
              <div class="col-sm-8 text-capitalize">{{ company.job_posting_status }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="alert alert-warning text-center">
      Company profile could not be found.
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { toast } from 'vue3-toastify';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const company = ref(null);
const loading = ref(true);

function getInitials(name) {
  if (!name) return '?';
  const words = name.trim().split(' ');
  if (words.length > 1) {
    return `${words[0].charAt(0)}${words[1].charAt(0)}`.toUpperCase();
  }
  return name.substring(0, 2).toUpperCase();
}

async function fetchCompanyProfile() {
  loading.value = true;
  try {
    const companyId = route.params.id; 
    
    const response = await fetch(`http://127.0.0.1:5000/company/profile/${companyId}`, {
      headers: {
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });

    if (response.ok) {
      company.value = await response.json();
    } else {
      toast.error("Failed to load company profile");
    }
  } catch (error) {
    console.error(error);
    toast.error("Network error");
  } finally {
    loading.value = false;
  }
}

async function toggleBlacklist() {
  const action = company.value.blacklisted === 'yes' ? 'unblacklist' : 'blacklist';
  
  try {
    const response = await fetch('http://127.0.0.1:5000/user/blacklist', {
      method: 'POST',
      body: JSON.stringify({
        "username": company.value.username,
        "status": action
      }),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.auth_token}`
      }
    });

    if (response.ok) {
      toast.success(`Company successfully ${action}ed`);
      company.value.blacklisted = action === 'blacklist' ? 'yes' : 'no';
    } else {
      toast.error("Failed to update status");
    }
  } catch (e) {
    toast.error("Network Error");
  }
}

function visitWebsite() {
  if (company.value?.website) {
    let url = company.value.website;
    if (!url.startsWith('http://') && !url.startsWith('https://')) {
      url = 'https://' + url;
    }
    window.open(url, '_blank');
  } else {
    toast.info("No website available for this company.");
  }
}

onMounted(() => {
  fetchCompanyProfile();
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